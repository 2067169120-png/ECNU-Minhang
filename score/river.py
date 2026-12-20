"""沿着樱桃河 · render the two 240 s stems offline, or verify an existing pair.
Run with Python 3.12, NumPy and SciPy. See README.md. No playback or network.
"""
import os
import sys
sys.dont_write_bytecode=True
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[var]='1'
from pathlib import Path
import argparse
import hashlib
import wave
import math
import time
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile

from composition import notes
from players import FS,sec,rms,orchestra,Bank
from soundscape import location

N=FS*240
CEILING=-1.60
TARGET=-16.02
BLOCK=FS*4
STEP=FS//1000        # samples per ms
TRACKS=('river.wav','river_music.wav')

def db(a):
    return 20*math.log10(max(1.e-15,a))
def chunks(x):
    for j in range(0,len(x),BLOCK):
        yield j,x[j:j+BLOCK]

def integrated(x):
    """48 kHz two-channel K weighting, 400 ms windows, 100 ms spacing.
    Energy is gated at -70 LUFS and 10 LU below the absolute-gated mean.
    """
    filt=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,
                    1.,-1.69065929318241,.73248077421585],
                   [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
    states=np.zeros((2,2,2))
    blocks=[]
    for j,s in chunks(x):
        w,states=signal.sosfilt(filt,s,axis=0,zi=states)
        blocks.append(np.sum((w*w).reshape((-1,FS//10,2)),axis=(1,2))/(FS//10))
    energies=np.convolve(np.concatenate(blocks),np.ones(4)*.25,'valid')
    gate=10.**((-70+.691)/10.)
    passing=energies[energies>gate]
    assert passing.size, 'Silent master'
    second=passing[passing>passing.mean()*.1]
    return float(-.691+10*np.log10(second.mean()))

def interpolation_peaks(x):
    # Fourfold sinc interpolation, overlapping at chunk boundaries. We reduce
    # both channels to the larger true peak in each millisecond of programme.
    out=[]
    for j,s in chunks(x):
        lo=max(j-128,0)
        padded=x[lo:j+len(s)+128]
        high=signal.resample_poly(padded,4,1,axis=0,window=('kaiser',8.6))
        part=high[(j-lo)*4:(j-lo+len(s))*4]
        out.append(np.max(np.abs(part).reshape((-1,4*STEP,2)),axis=(1,2)))
    return np.concatenate(out)

def gain_curve(x,idx,values):
    for j,s in chunks(x):
        t=np.arange(j,j+len(s),dtype='f')
        env=np.interp(t,idx,values).astype('f')
        s*=env[:,None]

def prepare(music,bed):
    for stem in [music,bed]:
        assert stem.shape==(N,2) and np.isfinite(stem).all()
    # Gentle section rides. Keep the track open and the dawn almost bare.
    seconds=np.array([0.,6.,14.,28.,38.,52.,67.,87.,108.,125.,132.,141.,149.,
                      160.,178.,181.,185.,189.,193.,201.,205.,211.,218.,225.,232.,240.])
    dbs=np.array([.95,.9,.64,.19,.12,.07,-.14,0.,.03,.15,-.35,-.24,.4,
                  .16,-.08,.45,.36,-.61,-.84,-.63,-.42,-.49,.27,.56,.69,.55])
    gain_curve(music,seconds*FS,10.**(dbs/20.))
    music[-sec(2.76):]*=(
        .5+.5*np.cos(np.linspace(0.,np.pi,sec(2.76),dtype='f')))[:,None]
    full=music+bed
    # The two files get identical trim and linked transient control. An
    # editor may switch directly between them or difference out the location.
    initial=integrated(full)
    trim=TARGET-initial
    peaks=np.maximum(interpolation_peaks(full),interpolation_peaks(music))
    delta=np.maximum(0.,20*np.log10(np.maximum(1e-9,peaks))+trim-CEILING)
    # 7 ms lookahead, 3 ms plateau and a 90 ms recovery at most. Nothing
    # is boosted by the peak control, including the soft tail of the score.
    reduction=np.zeros_like(delta)
    for j in np.flatnonzero(delta>0.):
        a=max(0,j-8)
        b=min(len(delta),j+94)
        off=np.arange(a,b)-j
        shape=np.where(off<0,np.clip((off+8)/6.,0.,1.),
                       np.clip((94.-off)/91.,0.,1.)**2)
        np.maximum(reduction[a:b],shape*delta[j],out=reduction[a:b])
    reduction=ndimage.gaussian_filter1d(reduction,.72,mode='nearest')
    env=10.**((trim-reduction)/20.)
    idx=(np.arange(len(env))+.5)*STEP
    for x in [full,music]:
        gain_curve(x,idx,env)
        assert np.isfinite(x).all() and np.max(abs(x))<.96
    print(f'Pre-trim {initial:.3f} LUFS, shared gain {trim:+.3f} dB, '
          f'max peak reduction {reduction.max():.2f} dB for '
          f'{np.count_nonzero(reduction>.1)/1000:.3f}s above 0.1 dB',flush=True)
    return full,music

def save24(path,x):
    # Fixed, uncorrelated L/R triangular dither, shared across both editions.
    rng=np.random.default_rng(51473)
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(3)
        f.setframerate(FS)
        for pos,w in chunks(x):
            tpdf=rng.random(w.shape)-rng.random(w.shape)
            q=np.rint(w.astype('d')*8388608.+tpdf).astype('<i4')
            if pos==0:q[:8]=0
            if pos+len(w)==N:q[-8:]=0
            assert np.max(abs(q))<8388607
            f.writeframesraw(q.view('u1').reshape((-1,4))[:,:3].tobytes())

def inspect(path):
    with wave.open(str(path),'rb') as f:
        assert (f.getframerate(),f.getnframes(),f.getnchannels(),f.getsampwidth(),
                f.getcomptype())==(48000,11520000,2,3,'NONE')
    rate,q=wavfile.read(path)
    assert rate==FS and q.dtype==np.int32 and q.shape==(N,2)
    assert not q[0].any() and not q[-1].any()
    x=q.astype('f')/np.float32(2147483648.)
    del q
    assert np.isfinite(x).all()
    spl=db(float(np.max(np.abs(x))))
    tp=db(float(interpolation_peaks(x).max()))
    loud=integrated(x)
    mid=rms(x.mean(axis=1))
    diff=db(mid/rms(x))
    imbalance=db(rms(x[:,0])/rms(x[:,1]))
    print(f'{path.name}  {len(x)} frames at {FS} Hz  {loud:.3f} LUFS  '
          f'{tp:.2f} dBTP  {spl:.2f} dBFS  mono {diff:+.2f} dB  L-R {imbalance:+.2f} dB',flush=True)
    assert tp< -1.1 and spl< -1.1 and abs(loud+16.)<.22
    assert abs(imbalance)<1.1 and diff>-3.1
    with path.open('rb') as f:print(hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
    return x

def verify(out):
    full=inspect(out/TRACKS[0])
    pure=inspect(out/TRACKS[1])
    diff=full-pure
    assert -62<db(rms(diff))<-35.
    # No dropped block anywhere in the film. The music itself comes in
    # after the first bank sound, and the last second is a written fade.
    assert np.min(np.max(abs(full[FS:N-FS]).reshape((-1,FS*2)),axis=1))>1.e-4
    assert np.min(np.max(abs(pure[FS:N-FS]).reshape((-1,FS*2)),axis=1))>1.e-4
    print(f'Ambience residual RMS {db(rms(diff)):.2f} dBFS; 5760 frames, 2000 samples/frame.',flush=True)

def render(out):
    t=time.monotonic()
    bank=Bank()
    music=orchestra(notes,bank=bank)
    print(f'{len(notes)} events from {len(bank.played)} one-shot recordings '
          f'in {time.monotonic()-t:.1f}s',flush=True)
    bank.wave.cache_clear()
    bank.arc.close()
    bed=location()
    print(f'Ambience done at {time.monotonic()-t:.1f}s',flush=True)
    full,music=prepare(music,bed)
    out.mkdir(exist_ok=True,parents=True)
    save24(out/TRACKS[0],full)
    save24(out/TRACKS[1],music)
    del full,music,bed
    verify(out)
    print(f'Render + verification complete in {time.monotonic()-t:.1f}s',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out',type=Path,help='Directory for river.wav and river_music.wav')
    ap.add_argument('--verify',action='store_true',help='Only check an existing render')
    args=ap.parse_args()
    if args.verify:verify(args.out)
    else:render(args.out)
