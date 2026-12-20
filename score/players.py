"""Small offline stereo sample player. No loop points, MIDI device or plug-in."""
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
import hashlib, io, json, math, random, warnings, zipfile
import numpy as np
from scipy import signal
from scipy.io import wavfile

FS=48000
def amp(db):
    return 10**(db/20.)
def sec(t):
    return round(t*FS)
def hp(x,freq,order=2,sr=FS):
    return signal.sosfilt(signal.butter(order,freq,'highpass',fs=sr,output='sos'),x,axis=0).astype('f')
def lp(x,freq,order=2,sr=FS):
    return signal.sosfilt(signal.butter(order,freq,'lowpass',fs=sr,output='sos'),x,axis=0).astype('f')
def peak_eq(x,f,q,g):
    a=10.**(g/40.)
    w=2*math.pi*f/FS
    alpha=math.sin(w)/(2*q)
    b=[1+alpha*a,-2*math.cos(w),1-alpha*a]
    d=[1+alpha/a,-2*math.cos(w),1-alpha/a]
    return signal.lfilter(b,d,x,axis=0).astype('f')
def pan_stereo(x,pan,width):
    """Mid/side narrowing before equal-power placement on stage."""
    pan=min(.93,max(-.93,pan))
    mid=(x[:,0]+x[:,1])*.5
    side=(x[:,0]-x[:,1])*(.5*width)
    x[:,0]=(mid+side)*math.sqrt(1.-pan)
    x[:,1]=(mid-side)*math.sqrt(1.+pan)
    return x
def paste(buf,x,start,level=1.):
    j=sec(start)
    a=max(0,-j);b=min(len(x),len(buf)-j)
    if a<b:buf[j+a:j+b]+=x[a:b]*level

def ramps(n,attack,release):
    out=np.ones(n,dtype='f')
    a=max(1,min(n,sec(attack)))
    b=max(1,min(n,sec(release)))
    out[:a]*=.5-.5*np.cos(np.linspace(0.,np.pi,a,dtype='f'))
    out[-b:]*=.5+.5*np.cos(np.linspace(0.,np.pi,b,dtype='f'))
    return out
def rms(x):
    return float(np.sqrt(np.mean(x*x,dtype=np.float64)+1.e-18))

# Desired near-mic reference dB, pan, width, room send, high-pass corner.
CHAIRS={
    'p':(-22.0,-.035,.73,.276,37), 'pL':(-24.8,-.035,.73,.255,37),
    'harp':(-24.0,.34,.59,.345,78), 'mb':(-24.1,-.29,.38,.26,68),
    'bc':(-24.0,.11,.37,.215,33), 'vc':(-27.3,.28,.64,.334,66),
    'va':(-27.6,.07,.63,.405,113), 'vn':(-27.5,-.29,.67,.435,135),
    'cl':(-24.8,.145,.27,.372,103), 'fl':(-25.3,-.17,.41,.401,224),
    'cp':(-23.9,.25,.46,.27,53), 'ap':(-25.1,.04,.49,.34,92),
    'vp':(-25.6,-.28,.44,.37,130), 'sp':(-26.9,-.32,.49,.38,147),
}
DRUMS=[
    (-21.7,-.026,.32,.21,33),   # concert bass drum
    (-31.6,-.39,.79,.34,540),   # suspended cymbal
    (-32.1,.31,.72,.41,475),    # soft roll into cut
    (-33.7,.26,.35,.32,180),    # fingertips
    (-31.4,.17,.41,.32,97),     # snares off
    (-37.1,-.33,.47,.39,2250),  # tambourine
    (-31.9,-.23,.39,.32,144),   # tumba
]
BOW={'vc','va','vn','bc'}
WIND={'fl','cl'}

class Bank:
    def __init__(self):
        self.arc=zipfile.ZipFile(Path(__file__).with_name('chamber.zip'))
        self.meta=json.loads(self.arc.read('index.json'))['samples']
        self.map={}
        for a in self.meta:
            self.map.setdefault(a['key'],[]).append(a)
        self.byname={e['file']:e for e in self.meta}
        self.played=set()

    def pick(self,voice,n,layer,seed):
        # Prefer the closest recorded pitch within a layer. Use prepared
        # alternates for repeated pizzicato and short bow strokes.
        k='kw' if voice in ('pL','p') else voice
        rs=self.map[k]
        if k=='perc':rs=[a for a in rs if a['root']==n]
        def cost(a):
            return abs(a['root']-n)+(2.8 if k=='kw' else 1.13)*abs(a['layer']-layer)
        low=min(cost(a) for a in rs)
        eq=[a for a in rs if cost(a)==low]
        return eq[seed%len(eq)]

    @lru_cache(125)
    def wave(self,filename,n):
        m=self.byname[filename]
        k=m['key']
        data=self.arc.read('waves/'+filename)
        assert hashlib.sha256(data).hexdigest()==m['sha256'],filename
        self.played.add(filename)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',wavfile.WavFileWarning)
            r,y=wavfile.read(io.BytesIO(data))
        x=y.astype('f')*(1./(1<<(y.dtype.itemsize*8-1)))
        if x.ndim==1:x=np.column_stack((x,x))
        # Correct the measured average pitch, keeping a few cents of
        # ensemble spread and the piano's stretch in the upper register.
        residual=(np.clip((n-63)*.19,-3.6,4.) if k=='kw' else
                  .19*m['cents'] if k in BOW|WIND else .12*m['cents'])
        tuning=(n-m['root'])/12.+(residual-m['cents'])/1200
        speed=2**tuning
        if k=='perc':speed=(.93,1,.97,1.05,.87,.99,.94)[n]
        ratio=Fraction(float(FS/(r*speed))).limit_denominator(800)
        length=(6.65 if k in BOW|{'kw'} else 4.4 if k in WIND|{'harp'} else
                7.3 if k=='perc' and n in (1,2) else 2.3)
        x=x[:int(length*r*speed)+128]
        x=signal.resample_poly(x,ratio.numerator,ratio.denominator,axis=0,
                               window=('kaiser',8.)).astype('f')
        cutoff=(DRUMS[n] if k=='perc' else CHAIRS['p' if k=='kw' else k])[4]
        x=hp(x,cutoff)
        if k in BOW:
            x=peak_eq(x,2920,1.04,-1.35 if k=='vn' else -.9)
            x=lp(x,7500 if k=='vn' else 6950)
        elif k=='kw':
            x=peak_eq(x,2440,.89,-.5)
            x=peak_eq(x,361,1.05,-1.65)
        elif k=='fl':
            x=peak_eq(x,3200,.92,-.6)
        elif k=='perc' and n==0:x=lp(x,1250)
        elif k=='perc' and n in (3,4,6):x=lp(x,4700)
        elif k=='perc' and n==5:x=lp(x,7800)
        elif k in {'sp','cp','ap','vp','mb'}:x=lp(x,4950)
        # Normalize to an attack window for plucks and a stable interval
        # for held voices. A phase-coherent center is preserved on fold-down.
        delay=m['delay']/speed
        if k in BOW|WIND:
            a=x[sec(.57):sec(2.25)]
            scale=.56*rms(a)+.44*rms(x[sec(.38):sec(1.14)])
        elif k=='perc' and n==2:
            a=x[sec(1.25):sec(2.12)]
            scale=rms(a)
        else:
            win=.16 if k in ('kw','harp','mb') else .096
            a=x[sec(delay):sec(delay+win)]
            scale=max(rms(a),rms(x[:sec(win)])*.9)
        x/=max(scale,float(abs(x).max())/(11. if k in BOW else 7.5),1e-8)
        return x,delay

    def render(self,n):
        r=random.Random(n.seed)
        v,k,vel,L=n.voice,n.key,n.vel,n.length
        ref,pan,width,send,corner=DRUMS[k] if v=='perc' else CHAIRS[v]
        layer=2 if ((v in ('p','pL') and vel+r.uniform(-2.3,2.3)>69.5)
                    or (v=='vn' and vel>60.8) or (v=='cl' and vel>65.)
                    or (v=='perc' and k==0 and vel>48.)) else 1
        m=self.pick(v,k,layer,n.seed)
        raw,delay=self.wave(m['file'],k)
        advance=delay
        extra=0.
        shape=None
        if v in BOW|WIND:
            wind=v in WIND
            # Join at a moving point in the sustained bow/air column.
            # The preceding note releases through the join, not into silence.
            seek=(.115 if wind else (.57 if v in ['vn','va'] and layer==1 else .18))
            if n.legato:seek+=r.uniform(.08,.46 if wind else .37)
            else:seek*=r.uniform(.14,.54)
            offset=sec(min(delay+seek,max(.02,len(raw)/FS-L-.35)))
            attack=min(L*.49, (.078 if n.legato else .125) if wind else
                       (.17 if n.legato else .32))*r.uniform(.86,1.14)
            advance=attack*(.64 if n.legato else .29)
            release=min(L*.53,.121 if wind else .262)*r.uniform(.87,1.09)
            end=sec(advance+L+release*.51)
            y=raw[offset:offset+end].copy()
            shape=ramps(len(y),attack,release)
            belly=r.uniform(.43,.68)
            energy=[.71 if not n.legato else .86,r.uniform(.86,.97),
                    r.uniform(1.01,1.13),.9,r.uniform(.61,.79)]
            env=np.interp(np.linspace(0,1,len(y)),[0,.22,belly,.85,1.],energy)
            shape*=env
            # Compensate for the quiet beginning of a natural swell.
            corr=(1./max(.31,rms(y)))**(.61 if wind else .65)
            extra=20*math.log10(np.clip(corr,.68,1.79))
            if v=='vn' and k>=76:extra-=1.
            if v=='fl' and k>=81:extra-=1.5
            if v=='cl' and k<59:extra+=.55
            pan+=r.uniform(-.025,.025)
        elif v in ('p','pL','harp','mb'):
            # Each pedal release has its own decay. For a high note the
            # string will often die before the damper returns.
            release=(.59 if v=='harp' else .23 if v=='mb' else
                     (.4 if k<60 else .51))*r.uniform(.9,1.16)
            y=raw[:sec(delay+L+release)].copy()
            shape=ramps(len(y),.0019 if v in ('p','pL') else .0011,release)
            if v in ('p','pL'):
                y=lp(y,np.clip(3690+(vel-39)*102+(k-57)*35,2990,8940))
                # A touch of hammer noise, less of the room under low notes.
                pan+=np.clip((k-59)*.009,-.178,.218)
                if k<48:extra-=.55
                if k>=75:extra-=.7
            elif v=='harp':
                pan+=(k-64)*.003
                if k>76:extra-=1.2
            else:y=lp(y,2700)
        else:
            sustain=v=='perc' and k in (1,2)
            if v=='perc' and k==2:advance=1.55
            elif v=='sp':advance+=.026
            elif v=='perc':advance+=.012
            release=.87 if sustain else .18 if v=='cp' else .11
            duration=(3.18 if k==2 else 4.2) if sustain else 1.32 if v=='perc' else L+.14
            y=raw[:sec(delay+duration+release)].copy()
            shape=ramps(len(y),.0008,release)
            pan+=r.uniform(-.038,.038)
        gain=amp(ref+extra)*n.weight*(vel/68.)**(1.75 if v in ('p','pL','harp') else 1.42)
        y*=np.float32(gain)*shape[:,None]
        pan_stereo(y,pan+n.pan,width)
        return y,n.start-advance,send

def space(bus,seed,rt=2.23,wide=.81):
    """Stereo early reflections and an absorptive late field. The impulse
    is generated once per return, never repeated or modulated in the music."""
    rng=np.random.default_rng(seed)
    out=np.zeros_like(bus)
    for ch in range(2):
        N=sec(rt*1.09)
        t=np.arange(N,dtype='f')/FS
        w=rng.standard_normal(N,dtype=np.float32)
        low=lp(w,550,order=1)
        high=w-lp(w,3800,order=1)
        mid=w-high-low
        ir=(low*np.exp(-6.91*t/(rt*1.10))*1.08+mid*np.exp(-6.91*t/rt)
            +high*np.exp(-6.91*t/(rt*.56))*.54)
        ir*=np.clip((t-.03)/.055,0.,1.)**1.32
        ir=hp(ir,159)
        ir=lp(ir,7500)
        ir/=np.linalg.norm(ir)
        for delay,weight in [(17,.32),(25,-.26),(31,.23),(36,.19),(44,-.18),
                             (54,.14),(58,.11),(67,-.096),(81,.073),(92,.055)]:
            ir[sec((delay+rng.uniform(-2.4,2.4))*.001)]+=weight
        signal_in=bus[:,ch]*wide+bus[:,1-ch]*(1.-wide)
        out[:,ch]=signal.oaconvolve(signal_in,ir)[:len(bus)]
    return out
def orchestra(events,start=0.,stop=240.,bank=None,solo=None,room=True):
    bank=bank or Bank()
    direct=np.zeros((sec(stop)-sec(start),2),'f')
    aux=np.zeros_like(direct)
    for n in events:
        if n.start<start-8. or n.start>stop+2. or (solo and n.voice not in solo):continue
        y,where,send=bank.render(n)
        paste(direct,y,where-start)
        paste(aux,y,where-start,send)
    if room:direct+=space(aux,26859)*.786
    direct=peak_eq(direct,423,.79,-1.27)
    direct=peak_eq(direct,3700,.6,1.96)
    return hp(direct,28)
