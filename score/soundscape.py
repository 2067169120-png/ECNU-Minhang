"""原创环境声 / synthetic location sound. No sound effects library or loops.
Low-level isolated gestures are positioned relative to the picture cuts.
"""
import math
import numpy as np
from scipy import signal
from players import FS,amp,sec,hp,lp,paste,ramps,rms,space
from composition import cut

def color(rng,n,low,high,order=2):
    # Burn in the initial state; each call is a new draw, never a tiled bed.
    warm=min(2100,int(FS*2/low))
    y=rng.standard_normal(n+warm,dtype='f')
    filt=signal.butter(order,[low,high],fs=FS,btype='bandpass',output='sos')
    y=signal.sosfilt(filt,y)[warm:].astype('f')
    y/=max(1e-8,rms(y))
    return y

def vary(rng,n,step,lo=0.,hi=1.):
    freq=max(3,math.ceil(n/FS/step)+1)
    q=rng.uniform(lo,hi,freq)
    xx=np.linspace(0,freq-1,n,dtype='f')
    return np.interp(xx,np.arange(freq),q).astype('f')

def put(bus,y,at,point,db,spread=None):
    # Equal-power trajectory. A fractional millisecond arrival offset gives
    # close incidents direction without widening the entire sound field.
    if spread is None:spread=point
    pan=np.linspace(point,spread,len(y),dtype='f')
    level=amp(db)
    for ear,side in enumerate([-1,1]):
        offset=.00037*max(0,-side*point)
        paste(bus[:,ear],y*np.sqrt(1.+pan*side),at+offset,level)

def wind(bus):
    rng=np.random.default_rng(3983)
    # Quiet far field around the campus. Long changes as the lens approaches
    # foliage, water, the gates, the hard walls of the tower, or the track.
    times=[0,6.9,9,16,18,24,30,37,42,45,53,62,66,76,85,91,95,106,114,120,
           124,127,130,136,144,149,155,161,167,176,180,184,190,198,201,
           204,212,217,219,224,229,234,240]
    levels=[-48,-49,-53,-54,-58,-52,-50,-54,-57,-48,-47,-49,-54,-58,
            -56,-52,-58,-56,-51,-54,-52,-49,-55,-51,-53,-48,-48,-55,-52,
            -54,-48,-51,-54,-53,-47,-48,-49,-55,-49,-50,-51,-47,-47]
    assert len(times)==len(levels)
    for start in range(-4,240,10):
        n=sec(13.)
        t=start+np.arange(n,dtype='f')/FS
        env=np.power(10.,np.interp(t,times,levels).astype('f')*.05)
        env*=np.sqrt(ramps(n,3.,3.))
        far=color(rng,n,57,181,3)
        air=color(rng,n,142,640)
        slow=vary(rng,n,1.6,.2,.95)
        gust=vary(rng,n,.59,.72,1.13)*slow
        far*=.56+slow*.39
        for ch in range(2):
            palms=color(rng,n,307,1360)*(.48+gust)
            leaves=color(rng,n,1470,6860)*vary(rng,n,.073,.4,1.26)
            y=(far*.69+air*gust*.56+palms*.45+leaves*(.028+gust*.173)+
               color(rng,n,67,263)*.33)
            paste(bus[:,ch],y*env,start)

def leaves(bus):
    # Individual dry rustles close to trees, with a little air movement
    # across the lens. The curve is not tied to the music grid.
    rng=np.random.default_rng(49372)
    for shot,slip,dur,pan,db in [
        (1,.24,3.55,-.5,-47),(2,1.86,2.91,.4,-50),(5,.4,3.4,-.55,-48),
        (6,.86,2.56,.32,-49),(9,-.2,3.65,-.75,-47),(11,.37,2.91,.65,-49),
        (12,.17,4.7,-.52,-48),(17,.64,1.97,.37,-51),(24,-.14,3.1,.57,-45),
        (26,.24,2.07,-.38,-47),(29,.47,3.5,-.65,-47),(30,1.95,2.7,.48,-47),
        (32,1.45,2.67,-.68,-49),(35,-.24,3.08,.46,-46),(36,.9,3.09,-.67,-48),
        (39,-.25,4.36,-.7,-46),(41,.43,2.41,.62,-48),(43,.13,4.28,.59,-47),
        (45,2.73,4.47,-.49,-48)]:
        n=sec(dur)
        r=ramps(n,dur*.38,dur*.59)
        b=vary(rng,n,.27,.47,1.28)*vary(rng,n,.073,.53,1.16)
        high=color(rng,n,1560,6140,3)*vary(rng,n,.009,.29,1.4)
        soft=color(rng,n,430,1620)
        y=(.68*soft+.47*high)*r*b
        put(bus,y,cut(shot)+slip,pan,db,pan*-.38)

def ripple(rng,n,depth):
    # A shallow wash followed by a drier second edge.
    t=np.arange(n,dtype='f')/(n-1)
    crest=(t**1.6)*np.exp(-6.5*t)
    crest/=max(crest)
    back=np.exp(-((t-.59)/.159)**2)
    low=color(rng,n,120*depth,720*depth)*vary(rng,n,.098,.68,1.22)
    mid=color(rng,n,460*depth,2090*depth)*vary(rng,n,.019,.54,1.28)
    high=color(rng,n,1900*depth,8200*depth,3)*vary(rng,n,.007,.32,1.35)
    out=(low*.47*crest+mid*.265*(crest*.77+back*.48)+
         high*.112*(crest+back*.37))*vary(rng,n,.079,.74,1.16)
    return out*ramps(n,.015,.23)

def pearl(rng,f):
    # A small trapped air pocket. Its resonances rise slightly as it
    # breaks free. Damping scales with the radius and onset is turbulent.
    T=rng.uniform(.042,.163)*np.sqrt(1100/f)
    n=sec(T)
    t=np.arange(n,dtype='f')/FS
    inst=f*(1.+rng.uniform(.031,.153)*(1.-np.exp(-t/.019)))
    ph=np.cumsum(inst,dtype=np.float64)*(math.tau/FS)
    ring=(np.sin(ph)+.23*np.sin(ph*1.84+.84)+.14*np.sin(ph*2.61+1.1))
    excitation=rng.standard_normal(n,dtype='f')
    y=ring*(.775+.16*excitation)+excitation*.203
    return (y*np.exp(-6.7*t/T)*ramps(n,.0018,.005)).astype('f')

def water(bus):
    rng=np.random.default_rng(71744)
    # Only ground-level bank shots have audible close detail.
    for start,stop,level in [
        (-1,cut(2)+.58,-37.9),(cut(9)-.5,cut(10)+.75,-41.5),
        (cut(10)+3.95,cut(12)+.35,-40),(cut(22)-.1,cut(22)+3.94,-46),
        (cut(26)-.21,cut(27)+.18,-43),(cut(29)-.82,cut(31)+.42,-39.5),
        (cut(45)-1.34,242.,-38.1)]:
        n=sec(stop-start)
        wash=np.zeros((n,2),'f')
        for ch in range(2):
            body=color(rng,n,181,1250)*.26+color(rng,n,833,4930)*.105
            wash[:,ch]=body*vary(rng,n,.092,.33,.83)*vary(rng,n,.71,.58,1.14)
        at=-.32
        while at<stop-start:
            span=rng.uniform(.73,2.61)
            p=rng.uniform(-.87,.87)
            y=ripple(rng,sec(span),rng.uniform(.67,1.36))
            put(wash,y,at,p,rng.uniform(-5.,1.1),p*.82)
            # Groups of asynchronous tiny bubble releases, not pitched notes.
            for i in range(rng.integers(14,41)):
                offset=span*(.09+.54*rng.beta(1.4,2.8))
                freq=math.exp(rng.uniform(math.log(353),math.log(2770)))
                z=pearl(rng,freq)
                # With the last chord gone the near bubbles fall behind the air.
                trail=1.-.61*np.clip((start+at+offset-234.35)/3.05,0.,1.)
                z*=.66*trail
                pan=np.clip(p+rng.normal(0,.19),-.91,.91)
                put(wash,z,at+offset,pan,rng.uniform(-8.,2.8))
            at+=rng.uniform(.61,1.43)
        wash*=ramps(n,.99 if start<0 else 1.2,1.25)[:,None]
        paste(bus,wash,start,amp(level))

# Contours for two distances of birds crossed by the river. Values are
# pressure-controlled pitch landmarks (Hz), not recordings or species claims.
CALLS={
    'a':( .131,[2320,2510,2980,3170,2790,2270],.31),
    'b':( .093,[2610,3130,3570,3690,3050],.25),
    'c':( .198,[3110,2770,2270,2460,2950,3010,2410],.39),
    'd':( .077,[3500,3850,4430,4180,3450],.56),
    'e':( .184,[2240,2040,1810,1980,2100,1980,1650],.2),
    'f':( .086,[3200,2860,2310,2430],.32),
    'g':( .113,[2500,2790,3120,3390,3450,3010],.28),
    'h':( .230,[1880,1950,2040,2020,2110,1930,1580],.22),
    'j':( .055,[4040,4240,4970,4720,4210],.47),
}
def syllable(rng,shape,tune):
    length,points,rough=CALLS[shape]
    n=sec(length*rng.uniform(.86,1.14))
    u=np.linspace(0.,1.,n,dtype='f')
    t=np.arange(n,dtype='f')/FS
    pitch=np.interp(u,np.linspace(0.,1.,len(points)),points)*tune
    pitch=signal.savgol_filter(pitch,175,2)
    trill=np.sin(math.tau*t*rng.uniform(22.,48.)+u*2.)
    pitch*=1.+.013*trill+vary(rng,n,.0031,-.008,.008)
    pressure=(np.maximum(0.,np.sin(np.pi*u))**.69)*vary(rng,n,.011,.85,1.14)
    pressure*=.91+.09*trill
    phase=math.tau/FS*np.cumsum(pitch,dtype=np.float64)
    breath=color(rng,n,1820,9100,2)
    # A soft asymmetric pulse train driven by air, with varying upper
    # harmonics, a noisy edge, and a short noisy consonant at the attack.
    driver=np.sin(phase+.047*breath)
    aperture=np.tanh((driver+.22+.36*pressure)*(1.11+rough))
    voice=aperture+.10*rough*np.sin(phase*2.016+.46)
    voice=hp(voice,1150)
    crackle=breath*(rough*.22+np.exp(-75*u)*.77)
    return ((voice+crackle)*pressure*ramps(n,.003,.003)).astype('f')

def birds(bus):
    rng=np.random.default_rng(47306)
    # Seconds relative to each shot, so a bird can finish across a cut.
    for shot,at,pan,tune,db,phrase in [
        (1,.40,-.49,1.014,-37,"g.0 b.163 c.394 f.709"),
        (1,2.61,.65,.86,-42,"a.0 a.202 e.526"),
        (1,5.39,-.34,1.08,-44,"d.0 j.093 d.282"),
        (2,2.63,.42,.98,-45,"c.0 f.31 g.52"),
        (5,2.31,-.63,1.07,-46,"g.0 a.22"),
        (6,1.32,.58,1.08,-46,"d.0 d.087 j.172"),
        (9,.64,.56,.94,-42,"c.0 a.29 g.59 b.701"),
        (10,3.54,-.61,1.04,-43,"d.0 j.15 d.25"),
        (11,2.58,-.45,.86,-42,"e.0 g.265 a.618"),
        (12,2.31,.39,1.11,-45,"j.0 d.13 b.221"),
        (15,3.21,-.42,.92,-46,"a.0 c.262"),
        (24,1.39,-.52,1.05,-42,"g.0 a.224 b.421"),
        (26,2.47,.51,.93,-45,"d.0 a.19"),
        (29,1.07,.53,1.02,-39,"a.0 b.181 c.429"),
        (30,3.34,-.62,.87,-42,"e.0 a.25 e.479"),
        (32,1.59,.5,1.14,-45,"b.0 d.109"),
        (36,2.41,-.54,.9,-45,"a.0 g.181"),
        (39,1.03,.65,.97,-45,"d.0 j.099 d.24"),
        (43,2.51,-.58,.9,-45,"a.0 h.251"),
        (45,1.63,.59,.89,-43,"e.0 g.32"),
        (45,5.47,-.61,.83,-42,"e.0 h.344")]:
        for i,tok in enumerate(phrase.split()):
            z=syllable(rng,tok[0],tune*rng.uniform(.985,1.025))
            when=cut(shot)+at+float(tok[1:])+rng.uniform(-.007,.007)
            vol=db+rng.uniform(-1.5,1.5)
            put(bus,z,when,pan+i*.014,vol)
            put(bus,lp(z,3980),when+rng.uniform(.074,.133),-pan*.68,vol-15.4)

def bell(rng,strength):
    # Damped, split partials of a small steel dome. The same striker returns
    # with less force. Air loss is faster in the crown modes than at the rim.
    n=sec(1.7)
    t=np.arange(n,dtype='f')/FS
    z=np.zeros(n,'f')
    for freq,power,decay in [(1510.,.51,.395),(1525.,.35,.46),(2838.,.21,.179),
                              (3735.,.185,.138),(4276.,.097,.097),(5781.,.063,.067),
                              (7354.,.031,.029),(753.,.23,.068),(452.,.25,.036)]:
        phase=rng.uniform(-.1,.1)+math.tau*freq*(t+.000021*(1-np.exp(-t/.016)))
        z+=np.sin(phase)*np.exp(-t/decay)*power
    z+=color(rng,n,441,3970)*np.exp(-t/.007)*.7
    return z*ramps(n,.0011,.36)*strength

def cycle(bus):
    # An off-screen rider coasts through the shot of parked shared bikes.
    # One moving perspective for the tread, hub pawls and two parts of the bell.
    rng=np.random.default_rng(25462)
    a=cut(35)-.32
    n=sec(5.36)
    t=np.arange(n,dtype='f')/FS
    u=t-2.29
    pan=-.85*u/np.sqrt(u*u+.89)
    distance=1./np.sqrt(1.+1.82*u*u)
    road=color(rng,n,145,710)*.53+color(rng,n,900,4230)*.41
    road*=vary(rng,n,.043,.6,1.19)
    spokes=color(rng,n,1820,3910,3)*.12
    z=(road+spokes)*distance*ramps(n,.82,1.28)
    free=np.zeros(n,'f')
    where=.42
    while where<4.64:
        d=rng.uniform(.006,.013)
        q=sec(d)
        friction=color(rng,q,2300,7910)*.55+color(rng,q,790,2020)*.37
        tooth=friction*np.exp(-np.linspace(0.,6.,q))*rng.uniform(.59,1.38)
        paste(free,tooth,where)
        where+=rng.uniform(.96,1.05)/(30.8-where*1.46)
    z+=free*distance*ramps(n,1.,1.04)*1.08
    for ch,side in enumerate((-1,1)):
        paste(bus[:,ch],z*np.sqrt(1.+side*pan),a,amp(-41.2))
    for offset,force in [(1.72,1.),(1.943,.66)]:
        y=bell(rng,force)
        # Doppler fall-off over the pass, just under a semitone.
        tt=np.arange(len(y),dtype='f')/FS+offset-2.29
        read=np.cumsum(1.-.013*tt/np.sqrt(tt**2+.95))
        y=np.interp(read,np.arange(len(y)),y).astype('f')
        put(bus,y,a+offset,.4,-33.5,-.57)
        put(bus,lp(y,2950),a+offset+.083,-.29,-46.7)

def location():
    n=sec(240.)
    bus=np.zeros((n,2),'f')
    wind(bus)
    leaves(bus)
    water(bus)
    dry=np.zeros_like(bus)
    birds(dry)
    cycle(dry)
    bus+=dry+space(dry,2164,1.13,.87)*.169
    bus*=ramps(n,.33,1.49)[:,None]
    bus=hp(bus,47)
    assert np.isfinite(bus).all() and bus.shape==(11520000,2)
    return bus
