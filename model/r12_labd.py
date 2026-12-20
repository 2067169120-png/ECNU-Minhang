"""华东师范大学闵行校区 · 实验D楼。仅增加弧厅构件，保留原门、柱、台阶和石牌。"""
from studio import *
import math

_PREFIX='R12·labd·'
_GROUP=_PREFIX+'实验D楼'
_NOTE='闵行实验D楼 · 取化学实验教学中心公开视频的入口形态，尺寸依原有椭圆和门轴推定。'
_C=(-233.2,246.05)
_A=20.15
_B=11.75
_T=.085

def _at(j,r,z=0.):
    # 55 straight chords plus a rear closing edge. All scales use the same
    # local parameter, which is not the polar angle in world space.
    t=j*pi/55.
    a,b=_A*r*sin(t),-_B*r*cos(t)
    return (_C[0]+a*cos(_T)-b*sin(_T),_C[1]+a*sin(_T)+b*cos(_T),z)


class _Bay:
    def __init__(self,g,j,r=1.):
        self.g=g
        self.a=_at(j,r)
        b=_at(j+1,r)
        self.length=math.dist(self.a,b)
        self.az=atan2(b[1]-self.a[1],b[0]-self.a[0])

    def p(self,u,d,z):
        return pt(self.a,self.az,u,-d,z)

    def block(self,l,r,d,e,z,h,m):
        self.g.box(self.p((l+r)/2,(d+e)/2,z),r-l,e-d,h-z,self.az,m)


class _Finish:
    def __init__(self):
        def mk(s,c,r=.47,k=0.,grain=0.):
            return mat(_PREFIX+s,c,r,k,grain=grain)
        self.coat=mk('弧顶浅米石面','e0d0c4',.72,grain=10.5)
        self.parapet=mk('粉灰压顶','d3c0b3',.65,grain=12)
        self.seam=mk('背阴凹槽','535357',.72)
        self.frame=mk('石墨色窗框','343e40',.35,.53)
        self.zinc=mk('哑光弧铝板','9da5a1',.42,.35)
        self.steel=mk('细拉丝窗边','b8bcb9',.31,.58)
        self.edge=mk('雨棚深钢梁','344247',.35,.47)
        self.soffit=mk('挑檐灰绿底板','89978e',.61,.20)
        self.visor=mk('夹胶玻璃浅青面','92c7c7',.205,.25)
        self.sky=mk('夹胶玻璃映天面','a3cfd1',.20,.31)
        self.slice=mk('夹胶玻璃深边','548583',.23,.35)
        self.plate=mk('门廊浅灰面板','acc1ba',.53,.23)
        self.spandrel=mk('层间深青玻璃','456060',.24,.34)
        self.window=tuple(mk('上层青灰玻璃'+k,h,.19,.35) for k,h in
                          zip('甲乙丙丁',('71888c','788f94','637f85','829499')))
        self.foot=tuple(mk('首层侧窗玻璃'+k,h,.235,.34) for k,h in
                        zip('甲乙丙',('475851','394d4c','526260')))
        self.inside=mk('侧窗阴影','354747',.27,.23)
        self.reveal=mk('上沿退台','686c6c',.54,.27)


def _sweep(g,start,end,section,material,other=None):
    # Walk the outside of a convex cross-section from the inside bottom corner.
    # Matching radii on both sides of a joint avoid duplicate end faces.
    prev=None
    for j in range(start,end+1):
        curr=[_at(j,r,z) for r,z in section]
        if prev is None:
            g.face(curr,material)
        else:
            for k in range(len(curr)):
                h=(k+1)%len(curr)
                g.face((prev[k],curr[k],curr[h],prev[h]),
                       other.get(k,material) if other else material)
        prev=curr
    g.face(prev[::-1],material)


def _band(g,start,end,rin,rout,z0,z1,mat0,under=None):
    _sweep(g,start,end,((rin,z0),(rout,z0),(rout,z1),(rin,z1)),mat0,
           {0:under} if under is not None else None)


def _crown(g,m):
    # The front of the low parapet was too shallow compared with the glass.
    # Its existing cap becomes a recessed horizontal joint. The upper lip
    # sits below the lowest retained sill at +9.165 m on the taller wing.
    _sweep(g,0,41,((.995,8.548),(1.004,8.548),(1.008,8.576),
                   (1.008,9.035),(.995,9.035)),m.coat,{0:m.seam,1:m.parapet})
    _band(g,0,41,.995,1.004,8.5193,8.5476,m.reveal)
    _sweep(g,0,41,((.990,9.0355),(1.009,9.0355),(1.010,9.072),
                   (1.009,9.087),(.990,9.087)),m.zinc,{0:m.seam})
    # The original dark strips in the top edge are read as a fine recessed
    # register, not a second row of rooms.
    for j in range(41):
        bay=_Bay(g,j)
        right=bay.length-.105
        bay.block(.105,right,.00045,.033,7.148,7.422,m.seam)
        for k in range(4):
            z=7.156+.066*k
            bay.block(.106,right-.001,.0334,.083,z,z+.021,m.zinc)


def _top_windows(g,m):
    # Keep the original two glass heights, the original 55 chords and the
    # steel hangers. The neutral high lights reflect more sky than the door.
    for j in range(41):
        bay=_Bay(g,j)
        w=bay.length
        side=.104
        left,right=side,w-side
        high=(0,1,1,3,1,0,2,2,0,1,1,2,0)[j%13]
        low=(2,0,0,1,2,2,0,0,1,1,2,2,0)[j%13]
        bay.block(left,right,.00042,.018,5.855,7.146,m.window[high])
        bay.block(left,right,.00042,.018,4.172,5.585,m.window[low])
        bay.block(left,right,.00042,.018,5.587,5.676,m.spandrel)
        bay.block(left,right,.00042,.018,5.743,5.853,m.window[high])
        # Narrow pressure caps over the pane edges, clear of the old bolts
        # at the odd hanger stations.
        for x in (left,right-.021):
            for lo,hi in ((4.173,5.563),(5.857,7.145)):
                bay.block(x,x+.021,.0184,.045,lo,hi,m.frame)
        cut0=.206 if j%4==3 else left
        cut1=w-.206 if j%4==2 else right
        bay.block(cut0,cut1,.0184,.053,5.744,5.785,m.zinc)


def _wing_window(g,m):
    # Retained entrance spans lower segments 3 ... 8. At the threshold the
    # front faces, handles, safety strips and all six movable leaves are old.
    for j in tuple(range(3))+tuple(range(9,38)):
        bay=_Bay(g,j,.89)
        w=bay.length
        front=.01892 if j<25 else .00042
        a,b=.058,w-.058
        dark=m.foot[(j//2)%3]
        for z,h,ma in ((.782,1.493,m.inside),(1.663,2.807,dark)):
            bay.block(a,b,front,.033,z,h,ma)
        # Shallow side returns lie behind the yellow warning strip.
        bay.block(a,a+.024,.0333,.057,1.668,2.801,m.frame)
        bay.block(b-.024,b,.0333,.057,1.668,2.801,m.frame)
        bay.block(a,b,.0333,.058,1.418,1.485,m.spandrel)
        if j<25:
            # A second, visually continuous transom catches the daylight over
            # the very dark jambs. Preserve the centre clips on every third bay.
            if j%3==1:
                pieces=((a,w*.5-.051),(w*.5+.051,b))
            else:
                pieces=((a,b),)
            for l,r in pieces:
                bay.block(l,r,.0154,.032,2.955,3.268,m.foot[(j+1)%3])
                bay.block(l,r,.0324,.082,2.957,2.995,m.zinc)
        else:
            bay.block(a,b,.00042,.030,2.946,3.235,m.foot[2])
            if j!=25:bay.block(a,b,.0304,.069,2.954,2.997,m.zinc)


def _apron(g,m):
    # Short, segment-matched underside following the original visor nosing.
    # Returns before the two nearest trees; all surfaces clear the columns
    # and the top of the three pairs of doors.
    _sweep(g,0,19,((1.070,3.054),(1.093,3.054),(1.098,3.082),
                   (1.098,3.35365),(1.070,3.35365)),m.plate,
           {0:m.soffit,1:m.zinc,4:m.edge})
    _band(g,0,19,1.09804,1.100,3.094,3.128,m.zinc)
    _band(g,0,19,1.09804,1.1002,3.315,3.351,m.frame)
    for j in range(1,19):
        if j%2:continue
        q=_Bay(g,j,1.098)
        q.block(.013,.028,.0004,.017,3.1285,3.3145,m.edge)
    # A coffered lining over the central door pairs. Viewed from below,
    # the underside follows the same centreline as the curved lower threshold.
    _sweep(g,5,9,((.932,3.363),(1.06997,3.318),
                  (1.06997,3.352),(.932,3.397)),m.soffit)
    # Narrow reveals between successive panels of the metal underside.
    for j in range(5,9):
        a=_at(j+.0,.937,3.3596)
        b=_at(j+.0,1.066,3.3176)
        g.beam(a,b,.023,.003,m.reveal)


def _roof_panel(g,a,b,r0,r1,za,zb,depth,m,edge):
    # Parameter interpolation is along each original straight chord.
    def point(t,r,z):
        j=math.floor(t)
        s=t-j
        p,q=_at(j,r,z),_at(j+1,r,z)
        return tuple(x+(y-x)*s for x,y in zip(p,q))
    ring=[point(t,r,z) for r,z,t in ((r0,za,a),(r1,zb,a),(r1,zb,b),(r0,za,b))]
    top=[(x,y,z+depth) for x,y,z in ring]
    g.face(ring[::-1],m)
    g.face(top,m)
    for i in range(4):
        k=(i+1)%4
        g.face((ring[i],ring[k],top[k],top[i]),edge)


def _glass_canopy(g,m):
    # The existing supporting bar is at radius factor 1.10. A short glass
    # overhang rests on it; the two final bays stop before the tree at right.
    # The beams, inclined panes and edge seals are all independent solids.
    for j in range(1,10):
        _roof_panel(g,j+.104,j+.896,1.10085,1.165,3.57665,3.6402,.030,
                    m.visor if j%3 else m.sky,m.slice)
        _roof_panel(g,j+.104,j+.896,1.16503,1.1664,3.6402,3.6412,.030,m.edge,m.slice)
        for t in (j+.109,j+.852):
            _roof_panel(g,t,t+.037,1.109,1.160,3.47937,3.52985,.105,m.edge,m.edge)
            # Bolted joints along the projecting steel shoe, not decals.
            for scale in (1.122,1.148):
                s=t+.0185-j
                a,b=_at(j,scale),_at(j+1,scale)
                x,y=(a[i]+(b[i]-a[i])*s for i in (0,1))
                h=3.47937+(scale-1.109)*.05048/.051
                g.tube((x,y,h-.015),(x,y,h-.001),.011,m.steel,8)
    # Solid steel tips follow the chord breaks instead of a flat straight rail.
    for k in range(2,10):
        for l,r in ((k-.1035,k-.001),(k+.001,k+.1035)):
            _roof_panel(g,l,r,1.111,1.156,3.5798,3.6239,.040,m.slice,m.slice)


def decorate(s):
    old=s.collection.children.get(_GROUP)
    if old is not None:
        if old.get('完成'):
            return old
        raise RuntimeError('实验D楼独立集合已存在且未完成')
    c=col(s,_GROUP)
    palette=_Finish()
    total=0
    for name,fn in (('双层弧檐与压顶',_crown),
                    ('弧厅上层天光与细框',_top_windows),
                    ('门侧转折玻璃与横披',_wing_window),
                    ('门廊弧楣与檐底',_apron),
                    ('入口玻璃挑棚与斜撑',_glass_canopy)):
        g=Craft()
        fn(g,palette)
        total+=len(g.f)
        g.save(c,_PREFIX+name,_NOTE)
    c['新增三角面']=total
    c['完成']=True
    c['说明']=_NOTE
    return c
