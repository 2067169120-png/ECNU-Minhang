"""沿着樱桃河 / The light under the arch. Original score in concert pitch.
Zero-based bars. The beat is a dotted quarter in 12/8, a quarter elsewhere.
"""
import math
import random
from dataclasses import dataclass

# Picture starts, measured in 24-fps frames, including the exclusive end.
CUTS = (0,185,325,417,556,707,800,904,1066,1194,1344,1460,
        1599,1762,1889,2017,2144,2248,2376,2503,2619,2747,2874,
        2990,3094,3210,3315,3431,3581,3709,3848,3975,4091,4207,4323,4427,
        4555,4671,4798,4902,5041,5157,5273,5412,5551,5760)
def cut(shot):
    return CUTS[shot-1]/24

# Shorten the middle beats, let a bow or the last syllable broaden.
# Only the phrase boundaries are locked. Each new section consumes
# the exact interval to the indicated shot's first frame.
grid=[0.]
meter=[]
bar=[]
def to(shot, measures, weights):
    assert len(measures)==len(weights)
    d=(cut(shot)-grid[-1])/sum(weights)
    for m,w in zip(measures,weights):
        a=len(meter)
        bar.append(len(grid)-1)
        meter.append(m)
        breath=[1.016+.013*math.sin((a+1)*2.05),.979,1.005,.992,1.016][:m]
        breath[-1]+=.029 if w>1.015 else .009
        for t in breath:
            grid.append(grid[-1]+d*w*t/sum(breath))
    grid[-1]=cut(shot)

to(2,[4,4],[1.05,.95])                          # 0–1    on water
to(4,[4]*3,[1.06,.949,.991])                    # 2–4    east gate
to(6,[4]*4,[.97,.95,.985,1.095])                # 5–8    west gate
to(8,[4]*3,[.962,.971,1.067])                   # 9–11
to(10,[4]*3,[1.033,.99,.977])                   # 12–14  river, 12/8
to(12,[4]*3,[1.012,.97,1.018])                  # 15–17
to(13,[4,4],[.955,1.045])                       # 18–19
to(14,[5,5],[1.023,.977])                       # 20–21  tower
to(16,[4]*4,[1.035,.96,.958,1.047])             # 22–25
to(19,[4]*6,[.989,.974,.967,1.01,1.,1.06])      # 26–31  windows
to(22,[4]*6,[1.03,.987,.993,.995,.96,1.035])    # 32–37
to(25,[4]*6,[1.04,.998,.988,.963,.982,1.029])   # 38–43  east bank
to(28,[4]*6,[1.012,.97,.962,.974,.992,1.09])    # 44–49
to(29,[4]*2,[.949,1.051])                       # 50–51  facade
to(31,[4]*4,[.977,.942,.983,1.098])             # 52–55  bridge, 12/8
to(33,[4]*4,[1.023,.987,.964,1.026])            # 56–59  residences
to(35,[4]*4,[.986,.957,.976,1.081])             # 60–63
to(36,[3]*2,[1.055,.945])                       # 64–65  bicycle
to(37,[4]*2,[1.055,.945])                       # 66–67
to(40,[4]*6,[1.02,.977,.965,.967,1.008,1.063])  # 68–73  athletics
to(43,[4]*6,[1.009,.974,.95,.944,1.009,1.114])  # 74–79  gold
to(45,[4]*4,[.96,.938,.985,1.117])              # 80–83  through the arch
to(46,[4,4],[.898,1.102])                       # 84–85  river at dusk
bar.append(len(grid)-1)
assert len(meter)==86 and grid[-1]==240

def time(b,at=0):
    t=bar[b]+at
    if t>=len(grid)-1:return grid[-1]+(t-len(grid)+1)
    j=math.floor(t)
    return grid[j]+(grid[j+1]-grid[j])*(t-j)

def pitch(key):
    if type(key)==int:return key
    return 12*(1+int(key[-1]))+"C D EF G A B".index(key[0])+{"":0,"#":1,"b":-1}[key[1:-1]]

@dataclass
class Event:
    voice:str
    key:int
    start:float
    length:float
    vel:float
    weight:float
    pan:float
    seed:int
    part:int
    legato:bool=False

notes=[]
rand=random.Random(165271)
def emit(v,b,pos,key,length,vel,weight=1.,pan=0.,late=0.,leg=False):
    jitter=.008 if v in ('p','pL','harp','mb') else .011
    start=time(b,pos)+late+rand.triangular(-jitter*1.8,jitter*1.8,0)
    dur=time(b,pos+length)-time(b,pos)
    assert 0<=pos<meter[b] and dur>0, (v,b,pos,key,length)
    notes.append(Event(v,pitch(key),start,dur,vel*rand.uniform(.976,1.023),weight,
                       pan,rand.getrandbits(32),b,leg))

# A voicing per bar, with the bass at index 0. Mid-bar alterations
# and all countermelodies are written separately below.
voicings={
'D':'D2 A2 D3 F#3 A3 E4',    'D6':'D2 A2 F#3 A3 B3 E4',
'Ds':'D3 A3 D4 E4 F#4 A4',   'Df':'F#2 A2 D3 A3 D4 E4',
'Da':'A2 D3 F#3 A3 D4 E4',   'D7a':'A2 D3 F#3 C4 D4 F#4',
'A':'A2 E3 A3 B3 C#4 E4',    'A9':'A2 E3 G3 B3 C#4 E4',
'As':'A2 E3 G3 A3 D4 E4',    'Ag':'G2 E3 A3 C#4 E4 A4',
'Ac':'C#2 A2 E3 A3 B3 E4',   'Ae':'E2 A2 E3 A3 B3 C#4',
'Bm':'B2 F#3 A3 D4 E4 F#4',  'Bl':'B1 F#2 D3 F#3 A3 E4',
'Bf':'F#2 B2 D3 A3 B3 F#4', 'Be':'E2 B2 F#3 A3 B3 D4',
'G':'G2 D3 F#3 A3 B3 D4',    'Gb':'B2 D3 G3 A3 D4 F#4',
'Ga':'A2 D3 G3 A3 B3 D4',    'Gm':'Bb2 D3 G3 A3 D4 E4',
'Gm6':'G2 D3 E3 Bb3 D4 G4', 'Em':'E2 B2 G3 B3 D4 F#4',
'Eg':'G#2 B2 E3 B3 D4 F#4', 'Ed':'D2 B2 E3 G#3 B3 F#4',
'E':'E2 B2 G#3 B3 D4 F#4',  'F':'F#2 C#3 F#3 A3 C#4 E4',
'Fa':'A2 C#3 F#3 A3 C#4 E4','Fc':'C#2 A2 C#3 F#3 A3 E4',
'F7':'A#2 C#3 F#3 A#3 C#4 E4','Cme':'E2 B2 E3 G#3 B3 C#4',
'C7':'C#2 G#2 E#3 G#3 B3 C#4','Cd':'D2 G2 C3 E3 B3 F#4',
}
chart="""
Ds Da | D Ac Bl | G Df Em As | G Bf Ga
D Ac Bm D7a G Df Em As
D6 Cd Gb Gm Da F7
Bl Fa G Df Eg A9 F Bm Em A9 G Ag
F Cme D Ac Bm C7 F Ae D Ed Fc Be
A Ag Df G Gm Da
D6 Ac Bl G Em Df G As Bm Da G As
D Ed Gb Bl Em As G Df Em Bm G Gm6
Da Ac Bl G Da D6
""".replace('|','').split()
assert len(chart)==len(meter)
chords=[[pitch(x) for x in voicings[s].split()] for s in chart]

def line(v,b,s,vel=65,weight=1.,pan=0.,at=0.,offset=0,legato=False,ring=0.):
    """Pitch[+pitch][/beats][:velocity]. '-' is silence. A dot before the
    slash marks a detached note. Every bar is checked against its own meter.
    """
    for tok in s.split():
        if tok=='|':
            assert abs(at-meter[b])<1.e-3, (v,b,at,meter[b],s)
            b+=1;at=0;continue
        tok,_,vv=tok.partition(':')
        name,_,d=tok.partition('/')
        d=float(d or 1)
        if name!='-':
            detach=name.endswith('.')
            names=name.strip('.').split('+')
            for j,n in enumerate(names):
                k=pitch(n)+offset
                gate=.45 if detach else (.993 if legato else .935)
                dur=max(.075,d*gate+(0 if detach else ring))
                late=.016*j+(.017 if v=='p' else .0)
                emit(v,b,at,k,dur,float(vv or vel),weight,pan,late,legato and not detach)
        at+=d
        assert at<=meter[b]+.001, (v,b,at,tok)
    return at

def bars(v,b,s,vel=65,**kw):
    for i,txt in enumerate(s.strip().split('|')):
        d=line(v,b+i,txt,vel,**kw)
        assert abs(d-meter[b+i])<.001, (v,b+i,d,txt)
def top(b,s,vel=70,**kw):
    bars('p',b,s,vel,ring=.13,**kw)

# Dawn. The fourth up and a fourth down frame the river: A–D–E–B–A.
top(0,"-/1.41 A4/.59:49 D5/1.58:58 E5/.42:49 | B4/1.35:54 A4/1.65:50 -/.47 F#4/.53:48")
line('pL',0,"-/.8 D3/3.2:39 | A2/1.35:42 E3/1.15:34 F#3/1.5:42",ring=.66)
line('harp',1,"-/.58 D4/2.65",37,.73)
# The east gate, a three-bar question.
top(2,"A4/1.5:63 D5/.5:67 E5/.75:70 D5/.25:53 B4/1:62 | A4/2:66 -/.5 F#4/.5:52 E4/.5:54 F#4/.5:57 | B4/1.5:66 C#5/.5:60 D5/1.5:69 F#5/.5:59")
# The second phrase looks through the west arch.
top(5,"E5/1.5:71 D5/.5:64 B4/1.5:59 A4/.5:53 | F#4/1.5:63 A4/.5:56 E5/1:67 D5/1:62 | B4/.75:69 A4/.25:56 G4/1:59 F#4/1:62 E4/1:55 | A4/1.5:68 B4/.5:57 C#5/1.5:64 -/.5")
top(9,"D5/1.5:69 A4/.5:58 B4/1:61 F#4/1:54 | -/.5 D4/.5:53 F#4/1:60 A4/1.5:66 C#5/.5:59 | B4/1:64 A4/1:58 E5/1.42:63 -/.58")

def wind(v,b,s,vel=65,**kw):
    bars(v,b,s,vel,legato=True,**kw)
# On the river. The flute enters on the final eighth of the gate scene.
# Dotted quarters are counted in three, so each .667 + .333 = one beat.
line('fl',11,"-/3.49 A4/.51:54",legato=True)
wind('fl',12,"D5/1.667:70 E5/.333:63 B4/1:64 A4/.667:61 -/.333 | C#5/1.333:66 B4/.667:59 A4/1.667:64 F#4/.333:53 | B4/1.667:66 D5/.333:60 F#5/1.333:71 -/.667")
# Piano answers in the space the flautist takes for a breath.
top(12,"F#4/1.667:56 -/1.333 A4/.667:50 F#4/.333:46 | E4/1:57 -/1 E5/.667:58 C#5/.333:54 B4/.667:50 -/.333 | F#4/1:50 -/1.667 E5/.667:58 D5/.333:56 B4/.333:48")
wind('fl',15,"A5/1.333:69 F#5/.667:63 E5/.667:61 D5/.333:58 C5/.667:55 -/.333 | B4/1.333:65 D5/.667:63 G5/1.333:67 F#5/.667:60 | E5/1.667:69 D5/.333:61 A4/1:55 -/1")
top(15,"C4+D4/1.667:55 -/.333 F#4/1:51 A4/1:55 | D4/1:52 -/1 B4/1.333:56 -/.667 | A4/1:56 -/1 B4/.667:59 A4/.333:55 F#4/.667:52 E4/.333:49")
top(18,"G4/1.5:68 B4/.5:62 E5/1.5:73 F#5/.5:61 | D5/1.5:73 C#5/.5:67 B4/1:60 A4/.5:55 -/.5")
wind('cl',18,"B3/2:54 D4/1.5:59 E4/.5:53 | G4/1:63 F#4/1:59 E4/1.5:58 -/.5",weight=.87)

# Library. Two wide, asymmetric bars. Bass holds D through the change
# from D6/9 to the borrowed C major chord while the camera orbits.
top(20,"F#4+A4+D5/1.5:72 E5/.5:68 B4/1.5:67 A4/.5:59 F#4/1:58 | G4/1:65 B4/1:67 E5/1.5:75 D5/.5:63 C5/1:62")
wind('cl',20,"D4/2:54 A3/2:52 B3/1:47 | C4/2:54 -/1.5 G3/1.5:52",weight=.76)
top(22,"B4/1.5:68 A4/.5:59 G4/1:61 D5/1:65 | Bb4/1.5:67 A4/.5:61 G4/1:57 E4/1:56 | F#4/1:64 D4/1:57 A4/1.5:69 -/.5 | A#4/1:67 C#5/.75:71 E5/.25:54 F#5/1:73 C#5/.5:63 A#4/.5:61")
# A separate stair-step figure on the inside of the piano.
line('pL',24,"-/.5 A3/.5:48 D4/1:49 F#4/.5:47 E4/.5:48 D4/1:47")
line('harp',25,"-/.5 E4/.5:52 F#4/1:61 -/.75 F#3/.5:48 C#4/.75:51")
# Long windows. The clarinet takes the original upbeat a sixth lower,
# plays over the bar line, then trades two bars with piano and muted wood.
wind('cl',26,"B3/1:70 D4/.5:69 F#4/1:75 E4/.5:64 D4/1:59 | C#4/1.5:65 A3/.5:61 E4/1:70 -/1 | B3/.5:62 D4/.5:68 G4/1.5:73 F#4/.5:65 D4/1:60 | A3/1:64 D4/1:68 E4/1.5:72 -/.5")
top(26,"F#5/.5:57 -/1 A4/.5:53 -/1.5 B4/.5:54 | -/1.5 C#5/.5:56 -/.5 B4/.5:61 A4/1:57 | G4/1:61 -/2 B4/.5:56 A4/.5:54 | F#4/1:58 -/.5 A4/.5:63 D5/1.5:70 E5/.5:62")
top(30,"F#5/1.5:73 E5/.5:65 B4/1:66 G#4/1:58 | A4/.5:70 C#5/.5:68 B4/1.5:63 A4/.5:56 E4/1:55")

# A new sentence for the humanities buildings. Three rising sixths, with
# different distances between the peaks; the third leads to the labs.
top(32,"-/.5 C#4/.5:58 A4/1.5:72 G#4/.5:62 F#4/1:62 | D4/.5:65 F#4/.5:68 B4/1:75 A4/.5:70 F#4/.5:61 D4/1:57 | -/.5 E4/.5:62 C#5/.5:74 B4/1:67 A4/.5:63 G4/1:62 | A4/.75:69 G4/.25:59 E4/1:57 C#5/1.5:71 -/.5")
wind('cl',32,"A3/1.5:53 C#4/.5:60 E4/1.5:58 -/.5 | F#4/2:60 -/1.5 A3/.5:54 | B3/1.5:61 G3/.5:53 D4/1.5:60 -/.5 | E4/1:62 C#4/1:61 B3/1.5:55 -/.5",weight=.8)
top(36,"-/.5 F#4/.5:64 D5/1:73 B4/.5:64 A4/.5:60 G4/1:55 | E4/1:59 A4/.5:67 B4/.5:66 C#5/1.5:70 -/.5")
wind('fl',36,"B4/1.5:56 -/.5 G5/1:65 F#5/1:60 | E5/2.5:63 -/.5 C#5/1:57",weight=.75)

# The sun is high. An answer in F# minor turns the river cell inside out.
# Sparse piano at the arc of the laboratory, then violins and a faster inner hand.
top(38,"C#5/1.5:69 F#4/.5:63 A4/1.5:67 G#4/.5:64 | E4/1.5:59 -/.5 C#4/.5:56 E4/.5:60 G#4/1:63 | A4/1.5:69 D5/.5:73 C#5/.75:67 B4/.25:55 A4/1:60 | B4/1:68 C#5/1:70 E5/1:76 A4/.5:65 F#4/.5:56")
wind('cl',38,"A3/2:56 C#4/1.5:62 -/.5 | B3/1:58 G#3/1:53 E3/1:52 -/1 | F#3/1.5:54 A3/.5:60 D4/1:64 F#4/1:62 | E4/1.5:64 -/.5 C#4/1.5:57 -/.5",weight=.85)
top(42,"B4/1.5:62 -/1.5 F#4/.5:54 A4/.5:56 | G#4/1.5:63 E#4/.5:58 C#4/1:54 G#4/.5:59 B4/.5:58")
wind('fl',41,"-/3 E5/1:54 | D5/1.5:60 C#5/.5:56 B4/1.5:57 -/.5 | -/2 E#5/1:63 G#5/1:60",weight=.79)
top(44,"C#5+F#5/1.5:76 E5/.5:69 C#5/1:68 A4/1:63 | -/.5 A4/.5:64 B4/1:65 C#5/1.5:71 E5/.5:70 | F#5/1:76 D5/.5:68 A4/1:62 B4/.5:60 F#4/1:59 | G#4/1:65 B4/1:69 E5/1.5:74 D5/.5:66 | C#5/1.5:73 A4/.5:64 F#4/.5:60 G#4/.5:65 A4/.5:66 C#5/.5:68 | B4/1.5:71 A4/.5:65 G#4/1.5:59 -/.5")
wind('fl',44,"A5/2.5:68 -/.5 F#5/1:61 | E5/1.5:66 C#5/.5:59 B4/1:55 -/1 | A4/1.5:56 B4/.5:59 D5/1:62 F#5/1:67 | E5/2:68 -/1 B4/1:55 | C#5/1.5:63 E5/.5:66 F#5/1.5:70 -/.5 | E5/2:67 D5/1:59 B4/1:53",weight=.85)
# At the materials building the A-major cadence is allowed to resonate.
# The seventh G turns it into the way home. Air and distant water return.
top(50,"A4+C#5+E5/2.5:73 B4/.5:59 A4/1:61 | -/.5 G4/1.5:56 E4/1:53 C#4/1:50")
top(52,"D4/.667:54 A4/.333:58 D5/1.333:66 E5/.667:63 B4/1:57 | A4/1.333:59 G4/.667:55 -/.667 B4/.333:54 D5/1:60 | E5/1.333:63 D5/.667:57 Bb4/.667:54 A4/.333:48 G4/1:49 | F#4/1.333:58 D4/.667:49 E4/1.333:55 -/.667")
wind('cl',52,"-/2 A3/1.333:47 D4/.667:51 | E4/1.333:53 D4/.667:50 B3/1.667:46 -/.333 | Bb3/1.333:51 D4/.667:56 E4/1:52 -/1 | A3/1:47 -/1 G3/1:49 E3/1:47",weight=.79)

# West and east residences. Pizzicato plays in the gaps.
top(56,"A4/.5:68 -/.5 D5/.75:74 E5/.25:62 B4/1:67 A4/1:62 | -/.5 E4/.5:58 A4/.5:66 C#5/.5:68 B4/1:65 E4/1:57 | F#4/1:67 B4/.5:70 D5/1:74 C#5/.5:63 B4/1:61 | A4/.5:65 B4/.5:67 D5/.75:71 B4/.25:58 G4/1:62 -/1")
wind('cl',56,"-/2 F#4/1:61 E4/1:59 | C#4/1.5:63 -/.5 E4/.5:62 F#4/.5:65 A4/1:67 | D4/1.5:61 -/1.5 F#4/1:60 | G4/1.5:64 -/1 D4/.5:55 B3/1:57",weight=.84)
top(60,"-/.5 G4/.5:66 B4/1:68 E5/.75:74 D5/.25:62 B4/1:65 | F#4/.5:65 A4/.5:66 D5/1.5:75 C#5/.5:67 A4/1:61 | B4/1:70 D5/.5:74 G5/1:76 F#5/.5:70 D5/1:67 | E5/1.5:71 D5/.5:66 C#5/1:62 -/1")
wind('fl',60,"B4/1.5:57 G5/.5:63 F#5/1:64 E5/1:60 | D5/1.5:66 A4/.5:57 -/1 F#5/1:63 | G5/1.5:69 -/1 D5/.5:62 B4/1:57 | A4/1.75:60 -/2.25",weight=.78)
# Two bars of 3/4. Leave the bicycle room on the right.
top(64,"B4/1.5:58 -/1.5 | -/.5 A4/1:54 F#4/.5:48 E4/1:49")
top(66,"D4/1:57 B4/1.5:68 A4/.5:63 G4/1:62 | E4/.5:60 A4/.5:68 B4/1:70 C#5/1.5:75 A4/.5:68")

# The running track. Violin I sings over moving eighths; the piano answers
# below. The final ascent on the roof gives the tallest note to the flute.
top(68,"D4+F#4/1:74 A4/.5:70 D5/1:78 E5/.5:72 B4/1:67 | G#4/.75:68 A4/.25:61 B4/1:72 E5/1.5:78 -/.5 | D5/1:76 G4/.5:62 B4/1:69 D5/.5:71 F#5/1:78 | E5/1.5:76 D5/.5:68 B4/1:71 F#4/1:64 | G4/.5:66 B4/.5:68 E5/.75:77 D5/.25:66 B4/1:69 G4/1:63 | A4/1:70 D5/1:75 C#5/.75:73 B4/.25:60 A4/.5:67 -/.5")
top(74,"B4+D5/1.5:76 G5/.5:82 F#5/1:76 D5/1:71 | A4/1.5:70 F#4/.5:62 D5/1:74 E5/1:75 | F#5/.75:80 E5/.25:70 B4/1:70 G4/.5:67 B4/.5:70 E5/1:77 | D5/1:78 B4/.5:66 F#4/1:68 A4/.5:70 D5/1:73 | G4+B4+E5/1.5:72 D5/.5:68 B4/1:64 A4/1:60 | Bb4/1.5:66 G4/.5:57 E4/1:55 -/1")
wind('fl',68,"F#5/2:66 E5/1:61 -/1 | B4/1.5:62 E5/.5:68 F#5/1:67 G#5/1:71 | G5/2:72 -/1 D5/1:60 | F#5/1.5:67 E5/.5:62 D5/1.5:60 -/.5 | B4/1.5:57 E5/.5:64 G5/1:69 B5/1:71 | A5/2:70 E5/1.5:64 -/.5",weight=.8)
wind('fl',74,"D5/1:65 G5/1:69 B5/1.5:70 A5/.5:65 | F#5/2:68 -/1 A5/1:69 | B5/1.5:71 D6/.5:69 B5/1:66 G5/1:64 | F#5/1.5:66 E5/.5:61 D5/1:58 -/1 | B4/2:56 D5/1.5:60 -/.5 | Bb4/2.4:56 -/1.6",weight=.79)

# No percussion past the last building. Morning's question in the low
# register goes one turn farther, into a gentle sixth over D.
top(80,"A3/1:58 D4/1.5:64 E4/.5:56 B3/1:52 | A3/1.5:57 -/.5 E4/1:57 A4/1:59 | F#4/1.5:61 B4/.5:62 D5/1.5:68 C#5/.5:57 | B4/1:62 A4/1:54 Bb4/1:60 G4/.5:51 -/.5")
top(84,"-/.25 A4/.75:51 D5/1.28:61 E5/.39:55 B4/.73:55 A4/.6:48 | F#4+D5/3.53:54 -/.47")
line('pL',85,"D2+A2/3.9:48",ring=.42)
emit('pL',85,.067,'E3',3.55,39)
emit('pL',85,.116,'B3',3.37,41)
emit('harp',85,.48,'A5',2.2,35,.66)

# Left hand, pedal catches, and occasional arpeggios that change hands.
# This is a compact fingering notation, not a chord generator. Each slot
# is one subdivision; '14' strikes both the 1st and 4th voicing positions,
# '-' leaves a gap, '+' takes one note on to its upper octave.
def fig(v,b,frames,levels,step=.5,weight=1.,pan=0.,transpose=0):
    cells=frames.strip().split('|')
    assert len(levels)==len(cells)
    short=v in ('cp','vp','ap','sp')
    for j,c in enumerate(cells):
        m=b+j
        a=c.split()
        assert abs(len(a)*step-meter[m])<1.e-3,(m,v,c)
        prev={}
        # Mark overlapping keys so a repeated pitch releases before the next strike.
        for i,tok in enumerate(a):
            if tok=='-':continue
            sharp=tok.startswith('!')
            soft=tok.startswith('~')
            tok=tok.strip('!~')
            dt=i*step
            dyn=1. if i==0 else .95 if dt==2 else .903 if dt%1==0 else .814
            if sharp:dyn=1.025
            if soft:dyn*=.8
            height=12 if tok[-1]=='+' else 0
            for ii,h in enumerate(tok.rstrip('+')):
                k=chords[m][int(h)]+height+transpose
                if v=='sp' or (v=='cp' and k<36) or (v=='vp' and k<62):k+=12
                if k in prev:
                    last=notes[prev[k]]
                    last.length=min(last.length,time(m,dt)-last.start-.055)
                shift=-.015 if v=='pL' and i==0 else 0.
                if short:hold=.56 if v=='cp' else .34
                elif v=='pL':hold=min(meter[m]-dt+.025,2.85 if i==0 else 2.04)
                elif v=='mb':hold=.81
                else:hold=min(meter[m]-dt+.32,2.39 if i==0 else 1.83)
                prev[k]=len(notes)
                emit(v,m,dt,k,hold,levels[j]*dyn*(.92 if len(tok)>1 else 1.),
                     weight,pan,shift+ii*.016)
fig('pL',2,"0 - 1 3 4 - 3 - | 0 - 1 2 3 - - 2 | 0 1 2 - 34 - 1 -",
    [55,52,58])
fig('pL',5,"0 - 1 3 4 - 23 - | 0 1 2 3 - 4 2 - | 0 1 2 - 3 - 12 - | 0 - 1 2 3 - - -",
    [58,56,59,57])
fig('pL',9,"0 1 2 - 4 - 3 1 | 0 - 1 2 3 - 2 1 | 0 - 1 2 - 4 - -",
    [54,56,57])
line('harp',3,"-/2 E5/.5:50 C#5/.5:44 A4/1:39")
line('harp',6,"-/1.5 D4/.5:49 F#4/1:45 A4/1:45",weight=.8)
line('pL',8,"-/2.25 C#4/.75:44 E4/1:47")
line('harp',8,"-/2.66 E5/.47:49 A5/.87:51")
line('pL',11,"-/3 C#4/1:47")

# A 12/8 ripple rises from the piano and returns on the other bank in the harp.
fig('pL',12,"0 1 2 3 - 4 1 3 4 - 2 1 | 0 - 1 2 3 - 4 - 3 1 2 - | 0 1 2 3 - 4 - 3 2 1 - 2",
    [62,58,59],1/3)
fig('pL',15,"0 - 1 2 3 - 4 - 3 2 - 1 | 0 1 2 4 - 3 1 - 4 2 3 - | 0 - 1 2 - 3 4 - 3 - 2 -",
    [59,61,58],1/3)
fig('harp',12,"- - - - 5 - - - - 3+ - 2+ | - - - - - 5 - 2+ - - - 1+ | - - - - 2+ - !5 - - - 3 -",
    [54,51,52],1/3)
fig('harp',15,"- - - - - 5 - 2+ - - 4+ - | - - - - 5 - - 3+ - - - 2+ | - - - - 4 - - 3+ - 2+ - 3",
    [53,56,52],1/3)
fig('pL',18,"0 1 2 3 - 2 1 - | 0 1 2 - 3 - 12 - | 0 - 1 3 4 - 2 3 1 - | 0 - 1 2 3 - 4 - 23 -",
    [62,60,66,61])
fig('pL',22,"0 - 1 2 4 - 3 2 | 0 - 1 2 5 - 1 - | 0 - - - - - - - | 0 1 2 - 34 - 2 -",
    [61,56,58,60])
line('harp',19,"-/2.5 E4/.33:48 A4/.34:52 C#5/.33:56 E5/.5:58")
line('harp',21,"-/2.75 G4/.25:48 B4/.5:49 E5/.5:51 F#5/1:52",weight=.88)
line('harp',23,"-/1.5 G4/.5:43 D5/.5:50 E5/1.5:46",weight=.9)

# The classroom windows move in threes against the bar. Short notes at the
# ends of the bars are played by the violas, with a different answer in wood.
fig('pL',26,"0 - - 23 - - 4 - | 0 - 12 - - 3 - - | 0 - 1 - - 24 - - | 0 - - 23 - - 2 - | 0 1 2 - 3 - 14 - | 0 - 1 2 - 4 - -",
    [58,55,57,56,58,56])
fig('pL',32,"0 1 2 - - 3 1 - | 0 - 1 2 3 - 1 - | 0 - 2 - 1 3 - - | 0 1 2 - 34 - - 1 | 0 - 1 3 - 4 2 1 | 0 - 12 - 3 4 - -",
    [58,59,56,57,58,56])
fig('cp',26,"0 - - 1 - - !0 - | - - 0 - - 1 - 2 | 0 - 1 - - 2 - - | - 2 - - 0 - !1 - | 0 - - !2 - - 0 - | 0 - 1 - - 0 - -",
    [70,61,69,67,71,65],weight=.85)
fig('ap',26,"- 3 - - 4 - - 3 | - 3 - 4 - - 3 - | - - - 4 - - !3 2 | - - 3 - - 2 - 4 | - 3 - - 4 - - 3 | - 4 - 3 - - 2 -",
    [64,62,66,64,66,60])
fig('vp',29,"- - - - - 5 - 3 | - - - 4 - - - 5 | - - 5 - - !3 - -",
    [58,60,64],weight=.9)
fig('cp',32,"0 - 1 - 0 - - 1 | 0 - - 1 - 0 - - | 0 - - 2 - - 1 - | - - 0 - - 1 !0 - | 0 - - 1 - - 0 - | 0 - 2 - - 0 - -",
    [66,68,65,64,68,63],weight=.92)
fig('ap',32,"- 4 - - - 3 - - | - - 2 - 3 - - 1 | - - 3 - 4 - - 2 | - 3 - - 4 - - - | - 3 - - 4 - - 2 | - - - 3 - - 2 -",
    [62,65,62,60,64,60])
fig('mb',27,"- - - - 3 - 4 5 | - - 4 - - 5 - 3 | - - 2 - - - 3 - | - - - - 4 - - 5 | - - - - - - 3 1",
    [51,55,48,50,51],weight=.8)
fig('harp',33,"- - - - - 5 - 4 | - - - - 3 - - 4 | - - - - - 5 3+ - | - - - - 2+ - - 5 | - - - - - - 4 2",
    [52,49,55,47,50],weight=.83)
# The west side of the labs runs in the relative minor of A.
fig('pL',38,"0 1 2 - 3 4 - 2 | 0 1 2 3 - 4 1 - | 0 1 2 4 - 3 2 1 | 0 - 1 3 2 - 34 - | 0 - 1 3 - - - - | 0 - 1 - 2 - 4 1",
    [59,56,61,58,49,52])
fig('mb',38,"- - - 4 - - 3 - | - - - - 5 - - 3 | - - - - 3 - 5 - | - - - - - 4 - 2 | - - - - - 5 2 - | - - - 3 - 4 - -",
    [59,57,58,54,46,52],weight=.85)
fig('sp',38,"- 3 - - 4 - 3 - | - 4 - 3 - - 4 - | - 4 - - 3 - - 4 | - - 3 - - - 4 -",
    [54,55,57,52],weight=.74)
# Momentum builds with a faster hand at the physics terrace.
fig('pL',44,"0 1 2 3 4 3 1 - | 0 1 2 - 3 4 2 1 | 0 1 2 3 4 2 1 3 | 0 1 2 - 3 4 3 1 | 0 1 2 3 4 - 3 2 | 0 1 2 3 - 1 - -",
    [64,59,63,62,64,58])
fig('cp',44,"0 - - !2 - - 1 - | 0 - 1 - - 2 - - | 0 - - 1 - - !2 - | 0 - 2 - - 1 - - | 0 - - !2 - 1 - 2 | 0 - 1 - 0 - - -",
    [71,64,73,66,68,62],weight=.88)
fig('sp',44,"- 3 - 4 - 3 - 5 | - 3 - - 5 - !3 - | - 4 - 3 - 4 - 5 | - 2 - 4 - - !3 - | - 4 - 3 - 4 - 3 | - 4 - 3 - - - -",
    [65,62,65,61,68,58],weight=.8)
fig('harp',44,"- - - - - - 5 3+ | - - - 5 - - - 3+ | - - - - - - 3+ 2+ | - - - - 5 - - 4 | - - - - - 3+ - 2+ | - - - - - - 4 5",
    [52,47,52,49,54,48],weight=.78)
line('pL',49,"-/2 G#3/1:56 B3/1:50")

# The materials facade is allowed to open up to a single, widely spaced chord.
fig('pL',50,"01 - 24 - - - 1 - | 0 - 1 2 3 - - -",[58,49])
line('harp',50,"-/1.64 A4/.36:47 C#5/.33:57 E5/.33:53 A5/1.34:48",weight=.85)
fig('pL',52,"0 - 1 2 - 3 - - 4 - 3 - | 0 - 1 3 - 2 - - 1 - 2 - | 0 - 1 2 - 3 - - 1 2 - - | 0 - 1 2 - 3 - - - - - -",
    [52,49,49,51],1/3)
fig('harp',52,"- - - - 5 - - 3+ - 4 - - | - - - - 5 - - 3+ - - - 2+ | - - - - 5 - - 4 - - 3 - | - - - - 4 - 5 - - - - -",
    [48,45,44,42],1/3)
line('pL',55,"-/2 E3/.667:46 G3/.667:45 C#4/.666:49")
# Lanes between residences, with a staggered pizzicato choir.
fig('pL',56,"0 - 1 2 - - 34 - | 0 - - 2 3 - - 1 | 0 1 - 3 - 4 - 2 | 0 - 1 - 24 - - - | 0 - 1 2 3 - 12 - | 0 - - 2 - 1 3 - | 0 1 2 - 3 - 4 2 | 0 - 1 2 3 - - -",
    [58,54,59,55,57,58,61,55])
fig('cp',56,"0 - - 1 - - 2 - | 0 - 1 - 0 - - 2 | 0 - 1 - - 2 !0 - | 0 - - 1 - 0 - 2 | 0 - - 2 - - 0 - | 0 - !2 - - 1 - 2 | 0 - - 1 - - 0 - | 0 - 1 - 0 - - -",
    [69,67,70,65,67,68,70,62])
fig('ap',56,"- 4 - - !3 - - 3 | - 3 - 2 - - 4 - | - - - 3 4 - - 2 | - 3 - - !4 - 2 - | - 2 - - 3 - - 4 | - 3 - 4 - - 2 - | - - 4 - 3 - - 4 | - 2 - 3 - 1 - -",
    [66,64,67,61,65,66,65,56])
fig('vp',56,"- - - 5 - - 3+ - | - - - - - 5 - 3 | - 3+ - - - 5 - - | - - - 5 - - !3+ 5 | - - 5 - - 3+ - - | - - - - 5 - - 4 | - 5 - - - 3+ - - | - - - - - - 5 -",
    [62,60,64,63,61,63,67,51],weight=.86)
fig('mb',56,"- - - - 4 - - 2 | - - 3 - - - 2 - | - 2 - - - - 3 - | - - - - - 3 - 4 | - - - - 3 - 4 - | - - - - - - - 2 | - - 3 - - - 4 - | - - - - - 5 - -",
    [50,51,52,54,51,49,55,47],weight=.82)
line('pL',63,"-/2 C#4/.75:50 E4/.75:45 -/.5")
line('pL',64,"B2/1.1:46 F#3/.9:40 -/1 | A2/1.5:44 D3/1.5:45",ring=.5)
line('harp',64,"-/.52 D4/.48:44 F#4/1:46 -/1",weight=.8)
fig('pL',66,"0 - 1 2 4 - 3 1 | 0 1 2 3 4 - 1 -",[54,62])
fig('ap',66,"- - - 3 - 4 - - | - 2 - 3 - 1 - 3",[52,62])
line('pL',67,"-/2.5 C#4/1.5:56")
line('harp',67,"-/1.5 A3/.5:50 E4/.333:54 A4/.334:57 C#5/.333:61 E5/.5:65 A5/.5:63")

# Stadium, cross accents uncoupled from the edit rhythm.
fig('pL',68,"0 1 2 !3 4 2 !1 3 | 0 1 2 3 4 - 1 2 | 0 1 2 !4 3 1 !2 3 | 0 1 2 3 4 - 2 1 | 0 1 2 3 4 3 1 2 | 0 1 2 4 - 1 2 -",
    [67,64,66,65,66,63])
fig('cp',68,"0 - - 1 - - !2 - | 0 - 2 - - 1 - - | 0 - - 1 - - !0 - | 0 - 1 - - 2 - 1 | 0 - - !2 - - 0 - | 0 - 1 - 0 - - -",
    [73,68,72,70,73,68])
fig('sp',68,"- 3 - 4 - 3 - 4 | - 4 - 3 - - 4 2 | - 4 - 3 - 4 - 3 | - 3 - 4 - - !3 4 | - 3 - 4 - 3 - 4 | - 2 - 4 - 3 - -",
    [67,65,70,66,71,63],weight=.82)
line('pL',73,"-/2 C#4/1:55 E4/1:51")
fig('pL',74,"0 1 2 !4 3 - 1 2 | 0 1 2 3 4 2 3 1 | 0 1 2 3 !4 - 3 1 | 0 - 1 2 3 - 1 2 | 0 1 2 - 4 3 1 - | 0 - 1 2 3 - - -",
    [67,64,68,63,59,53])
fig('harp',74,"- - - - - 5 3+ 4+ | - - - - - 4 - 2+ | - - - - - 3+ - 5 | - - - - - 3+ 2+ 5 | - - - - 4 - - 3 | - - - - - - 4 -",
    [60,54,58,56,49,47],weight=.77)
line('pL',79,"-/2.5 A2/.5:49 E3/.5:41 C#4/.5:42")

# Evening. The two hands close in toward a single octave.
fig('pL',80,"0 - 1 - 2 - 1 - | 0 - 1 2 - 3 1 - | 0 - 1 2 3 - - 1 | 0 - 1 - - - - -",
    [45,48,52,47])
line('pL',83,"-/2 G2/.5:43 D3/.5:39 E3/1:38",ring=.4)
line('pL',84,"A2/.68:47 D3/.63:41 F#3/.67:45 E3/.74:41 G3/.7:37 C#4/.58:39",ring=.64)
line('harp',81,"-/1.5 A4/.5:43 E5/.6:49 F#5/1.4:42",weight=.7)

# Strings, written horizontally. Slur identical pitches through the cut when
# the bow allows, stagger fresh bows, and let the inner parts take breaths.
def arco(v,b,phrase,levels,w=1.):
    cs=phrase.strip().split('|')
    assert len(levels)==len(cs)
    previous=None
    for j,(q,dyn) in enumerate(zip(cs,levels)):
        i=b+j
        tokens=q.strip().split()
        at=0.
        for m,tok in enumerate(tokens):
            k,_,e=tok.partition('/')
            d=float(e) if e else (meter[i]-at if m==len(tokens)-1 else 1.)
            assert d>.04 and at+d<=meter[i]+.001, (v,i,tok,q)
            if k=='-':previous=None
            elif (previous and previous.key==pitch(k) and
                  time(i,at+d)-previous.start<4.65):
                previous.length=time(i,at+d)-previous.start-.014
                previous.vel=(previous.vel+dyn)*.5
            else:
                emit(v,i,at,k,d,dyn*(.94 if m else 1.),w,
                     late=(-.025 if previous else -.047),leg=previous is not None)
                previous=notes[-1]
            at+=d
        assert abs(at-meter[i])<1.e-3,(v,i,q,at)

# Lower strings enter as the gate comes into focus. The first violin only
# catches the top of the phrase. Thin the texture before returning to water.
arco('vc',2,"-/1.5 A2 | E3 | F#3/2 D3 | G2/2 D3 | F#3/2 A3 | G3/2 E3 | E3/2 C#3 | D3 | B2/2 F#3 | E3/2 -",
     [38,43,49,55,51,52,48,51,47,45],.8)
arco('va',4,"-/2 A3 | B3 | A3/2 D4 | B3 | D4/2 C#4 | B3 | A3 | G3/2.5 -",
     [37,47,44,48,51,50,44,41],.72)
arco('vn',5,"D4 | F#4 | G4/2 F#4 | E4 | D4/2 -",[43,44,48,46,37],.59)
arco('bc',5,"G2 | F#2 | E2/3 - | A1/2 -",[42,41,43,37],.65)

arco('bc',12,"D2 | C#2 | B1/3 - | A1 | G1 | F#2 | E2 | A1/3 -",
     [55,47,49,46,51,49,51,49],.72)
arco('vc',12,"F#3/2 A3 | E3/2 C#3 | D3/2 F#3 | F#3/2 E3 | D3/2 B2 | A2/2 D3 | G3/2 B3 | A3/2 E3",
     [55,53,59,58,56,54,62,58],.84)
arco('va',12,"A3/2 D4 | C#4 | D4/3 E4 | F#4/2 D4 | B3/2 D4 | A3 | E4/2 D4 | D4/2 C#4",
     [52,49,52,54,55,47,54,56],.68)
arco('vn',12,"F#4 | E4/2 - | F#4/2 A4 | C5/2 A4 | G4/2 B4 | A4/3 F#4 | G4/2 B4 | A4/2 E4",
     [49,44,49,55,54,47,56,56],.66)
# The tower: a stationary D and a contrary motion winding out of it.
arco('bc',20,"D2 | D2 | B1 | Bb1 | A1/3 - | A#1/2 -",[57,54,48,45,44,42],.76)
arco('vc',20,"D3/3 E3 | G3/3 E3 | D3/2 B2 | Bb2/2 G2 | A2/2 D3 | C#3/2 F#3",
     [62,60,56,54,50,55],.87)
arco('va',20,"A3/2 B3/2 D4 | E4/3 C4 | B3/2 D4 | D4/2 E4 | F#4/2 D4 | C#4/2 A#3",
     [55,56,54,50,47,50],.71)
arco('vn',20,"F#4/3 A4 | G4/3 F#4 | G4/2 B4 | Bb4/2 G4 | F#4/2 A4 | E4/3 -",
     [58,59,55,51,47,43],.7)

# Upper strings step back behind the clarinet's winding line. In the labs
# their short figures turn back to a long bow on the last sloping facade.
arco('bc',26,"B1 | A1 | G1/3 - | F#2/2 - | G#2 | A1/2 -",[50,46,47,46,50,43],.7)
arco('va',26,"D4/2 - | E4/2 C#4 | B3 | A3/3 - | B3/2 D4 | C#4/2 -",
     [46,45,49,48,52,46],.6)
arco('vn',29,"-/2 F#4 | G#4/2 B4 | A4/2 E4 | C#4 | D4/2 F#4 | G4/2 B4 | A4/2 E4 | D4/2.5 -",
     [39,47,50,44,49,53,51,47],.68)
arco('vc',32,"F#3/2 C#3 | B2/2 F#3 | G3/2 E3 | A2/2 C#3 | D3/2 G3 | E3/2 C#3",
     [52,54,55,56,57,52],.76)
arco('va',34,"-/1.5 B3 | C#4 | D4/2 B3 | C#4/2 A3",[43,47,50,48],.6)
arco('bc',35,"A1/3 - | G1 | G1 | F#1 | E2 | D2 | C#2 | B1/1.5 -",
     [42,52,49,53,48,52,48,43],.74)
arco('vc',38,"F#3/3 E3 | G#3/2 E3 | D3/2 F#3 | E3/3 - | D3/2 - | -/2 G#2",
     [53,52,55,52,48,46],.79)
arco('va',38,"C#4/2 A3 | B3/2 C#4 | D4/2.5 A3 | B3/2 A3 | F#3/2 - | -/2 C#4",
     [47,49,51,47,44,46],.7)
arco('vn',38,"A4/2 C#5 | B4/2 G#4 | F#4/2 A4 | E4 | - | -/2 B4",
     [50,48,52,49,0,47],.65)
arco('bc',44,"F#1 | E2 | D2 | D2 | C#2 | E2 | A1 | G1/2 -",
     [54,51,56,53,54,50,56,44],.75)
arco('vc',44,"A3/2 C#4 | B3/2 A3 | F#3/2 A3 | G#3/2 E3 | F#3/2 A3 | B3/2 G#3 | E3/3 A3 | G3/2 E3",
     [59,53,60,58,59,58,57,49],.83)
arco('va',44,"C#4/2 F#4 | E4/2 C#4 | D4/2 A3 | B3/2 D4 | C#4/2 F#4 | D4 | C#4/2 B3 | A3/2 -",
     [54,52,55,56,57,54,52,46],.67)
arco('vn',44,"F#4/2 A4 | B4/2 A4 | D5/2 C#5 | B4/2 G#4 | A4/2 C#5 | B4/2 G#4 | A4/2 E4 | C#4/2 -",
     [59,54,61,57,60,55,53,44],.76)
arco('vc',52,"D3 | B2/2 G2 | Bb2/2 D3 | A2/2 -",[45,42,44,39],.77)
arco('va',53,"-/2 B3 | Bb3/2 G3 | F#3/2 -",[37,39,36],.64)

# Student life: rests in the long bows expose the distance between attacks.
arco('bc',56,"D2/3 - | C#2/3 - | B1 | G1/2 - | E2/3 - | F#2/2 - | G2 | A1/2 -",
     [50,46,49,46,50,49,54,44],.74)
arco('va',56,"F#3 | A3/2 E3 | D3/2 F#3 | G3/2 - | B3 | A3/3 - | B3/2 D4 | C#4/2 -",
     [46,46,49,47,49,50,53,46],.66)
arco('vn',58,"-/2 F#4 | D4/2 - | E4/2 G4 | A4/2 F#4 | G4/2 B4 | A4/2 -",
     [41,43,49,51,56,49],.66)
arco('vc',60,"G3/2 E3 | F#3/2 A3 | B3/2 G3 | E3/2 C#3 | B2/1.5 - | -/1 A2 | D3/2 G3 | E3/2 A3",
     [53,55,57,53,38,37,50,58],.82)
arco('va',66,"B3/2 D4 | E4/2 C#4",[45,54],.69)
arco('vn',66,"-/2 G4 | A4/2 B4/1 C#5",[44,59],.76)
arco('bc',66,"G1/3 - | A1",[46,53],.78)

# Track and amber light. Moving inner voices keep the long build open.
arco('bc',68,"D2 | D2 | B1 | B1 | E2 | A1 | G1 | F#1 | E2 | B1 | G1 | G1/2 A1",
     [63,56,59,55,60,54,64,61,63,57,55,49],.81)
arco('vc',68,"F#3/2 A3 | G#3/2 B3 | G3/2 D3 | F#3/2 D3 | E3/2 G3 | A3/2 E3 | G3/2 B3 | A3/2 F#3 | G3/2 E3 | F#3/2 D3 | G3/2 B3 | Bb3/2 G3",
     [65,64,66,64,67,63,69,65,68,65,59,55],.86)
arco('va',68,"A3/2 D4 | E4/2 D4 | B3/2 G3 | D4/2 F#4 | E4/2 D4 | D4/2 C#4 | D4/2 F#4 | E4/2 D4 | B3/2 E4 | D4/2 A3 | B3/2 D4 | D4/2 C#4",
     [59,58,60,61,63,57,64,61,65,59,53,50],.75)
arco('vn',68,"A4/1.5 D5/.5 E5 B4 | G#4/2 B4/1 E5 | D5/2 B4/1 A4 | F#4/1.5 A4/.5 B4/2 | B4/1 E5/1 G5/1 E5 | D5/2 C#5/2 | D5/1.5 G5/.5 F#5/1 D5 | A4/2 D5/1 E5 | G5/1.5 F#5/.5 E5/1 B4 | F#5/2 D5/2 | B4/1.5 D5/.5 E5/1.5 D5 | Bb4/2 A4/1 -",
     [68,65,69,64,70,65,73,69,72,65,61,52],.92)
# Sunset. The first two bars of the original are answered from afar.
arco('vc',80,"D3/2 A2 | E3/2 C#3 | D3/2 F#3 | G3/2 E3 | D3/2 A2 | D3/2.15 -",
     [48,44,49,48,40,34],.76)
arco('va',80,"F#3/2 A3 | E3/2 A3 | A3/2 D4 | B3/2 Bb3 | A3/2 -",
     [44,41,46,43,36],.65)
arco('vn',80,"D4 | E4/2 - | F#4/2 A4 | G4/2 E4 | D4/2 -",
     [43,40,45,44,34],.58)
arco('bc',82,"B1 | G1/2 - | A1/2 - | D2/1.75 -",[42,40,36,33],.65)

# Percussion keys: 0 concert bass drum, 1 suspended cymbal, 2 short roll,
# 3 conga fingertip, 4 snare with snares off, 5 tambourine, 6 tumba rim.
def accent(b,pos,drum,vel,weight=1.):
    emit('perc',b,pos,drum,6 if drum in [1,2] else 1.3,vel,weight)
for b,drum,vel in [(5,0,39),(12,0,48),(12,1,36),(16,0,39),(20,0,53),(20,2,40),
                   (22,0,36),(26,0,45),(32,0,42),(36,0,45),(38,0,43),(40,0,45),
                   (44,0,54),(44,1,44),(46,0,50),(48,0,49),(50,0,52),(50,2,43),
                   (56,0,47),(60,0,49),(62,0,47),(67,0,44),(68,2,56),
                   (68,0,64),(70,0,57),(71,0,49),(72,0,54),(74,0,62),(74,1,50),
                   (76,0,58),(77,0,50),(78,0,45)]:
    accent(b,0,drum,vel)
for b,taps in [
    (26,'1.5 3'),(27,'1 3.5'),(28,'1.5 2.5 3.5'),(29,'1 2.5'),(30,'1.5 3'),(31,'1'),
    (32,'1 2.5 3'),(33,'1.5 3'),(34,'1 2.5'),(35,'1.5 3.5'),(36,'1 3'),(37,'1.5'),
    (38,'1.5 2.5'),(39,'1 3.5'),(40,'1.5 3'),(41,'1'),(43,'3.5'),
    (44,'1 2.5 3'),(45,'1.5 3.5'),(46,'1 2.5 3'),(47,'1.5 2.5 3.5'),
    (48,'1 1.75 2.5'),(49,'1.5'),(56,'1 2.5 3'),(57,'1.5 3.5'),(58,'1.5 3'),
    (59,'1 2.5 3.5'),(60,'1.5 2.5 3'),(61,'1 3.5'),(62,'1.5 3'),(63,'1'),
    (66,'2.5'),(67,'1 2.5 3 3.5'),(68,'1 1.75 2.5 3'),(69,'1.5 2.5 3.5'),
    (70,'1 2.5 3'),(71,'1.5 2.5 3.5'),(72,'1 1.75 2.5 3'),(73,'1 2.5'),
    (74,'1 2.5 3'),(75,'1.5 2.5 3.5'),(76,'1 2.5 3'),(77,'1.5 3'),(78,'1')]:
    for i,s in enumerate(taps.split()):
        t=float(s)
        strong=t in (1,3) or t==1.5 and i==0
        d=(4 if b>=67 or b in (44,46,48) else 6) if strong else 3
        accent(b,t,d,(52 if b>=67 else 44) if strong else (39 if b>=67 else 34))
for b,t in [(26,2),(30,2),(36,2),(44,2),(48,2),(56,2),(58,2),(60,2),(62,2),
            (67,3.5),(68,2),(69,1.5),(70,2),(71,3),(72,2),(73,2),(74,2),(76,2)]:
    accent(b,t,5,43 if b>=67 else 33)
# End all coincident piano key releases before the next contact on the same key.
notes.sort(key=lambda n:n.start)
sounding={}
for n in notes:
    if n.voice not in ('p','pL','harp'):continue
    k=(n.voice=='harp',n.key)
    if k in sounding:
        a=sounding[k]
        gap=n.start-a.start
        if gap<.080:
            # If lines meet on a unison, one hammer strikes.
            if a.vel<n.vel:a.vel=n.vel
            a.length=max(a.length,n.length+gap)
            n.weight=0
            continue
        a.length=min(a.length,gap-.036)
    sounding[k]=n
notes=[n for n in notes if n.weight>0]
if __name__=='__main__':
    for b,name in enumerate(chart):
        print(f'{b:02d}  {time(b):7.3f}  {name:4}  {meter[b]} beats   '
              f'{60*meter[b]/(time(b+1)-time(b)):5.1f} bpm   '
              f'{sum(s.part==b for s in notes):2} events')
