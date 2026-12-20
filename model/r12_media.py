"""传播学院，build[28]。世界米制，门及主体保留，新增各批次均独立。
依据与推演范围见 qa/r12_media/sources.md。仅在 R11 上执行一次。
"""
from studio import *


_P = 'R12·media·'
# Directed sides of the R11 footprint, in Blender XY. x is facade-right,
# d is exterior. The two doors use exactly the R11 wall midpoints.
_EDGES = {
    3: ((84.34,134.15),(48.52,102.97)),
    6: ((101.60,124.61),(92.33,136.06)),
    8: ((117.90,96.30),(96.16,119.52)),
    9: ((135.16,116.98),(117.90,96.30)),
    10: ((148.27,104.57),(135.16,116.98)),
    11: ((113.42,59.08),(148.27,104.57)),
    14: ((94.24,67.67),(106.07,57.49)),
    15: ((106.71,82.94),(94.24,67.67)),
    16: ((84.01,109.97),(106.71,82.94)),
    17: ((58.76,87.71),(84.01,109.97)),
}


class _Side:
    def __init__(self, g, k):
        a,b = _EDGES[k]
        self.g = g
        self.x, self.y = (a[0]+b[0])/2, (a[1]+b[1])/2
        self.a = atan2(b[1]-a[1], b[0]-a[0])
        self.c, self.s = cos(self.a), sin(self.a)
        self.L = hypot(b[1]-a[1], b[0]-a[0])

    def p(self,x,d,z):
        return (self.x+self.c*x+self.s*d, self.y+self.s*x-self.c*d, z)

    def box(self,x,d,z,w,t,h,m):
        self.g.box(self.p(x,d,z),w,t,h,self.a,m)

    def bar(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def pipe(self,a,b,r,m,n=8):
        self.g.tube(self.p(*a),self.p(*b),r,m,n)


class _Palette:
    def __init__(self):
        def finish(name,color,rough=.58,metal=0.,grain=0.):
            return mat(_P+name,color,rough,metal,grain=grain)
        self.stone = finish('浅米石板','d6ccbb',.72,grain=10.)
        self.sand = finish('暖灰石材','b2a998',.75,grain=8.)
        self.plinth = finish('柱脚灰石','827e75',.68,grain=13.)
        self.white = finish('暖白压檐','e8e4d9',.47,.12)
        self.lime = finish('浅灰外墙','d5d5ce',.74,grain=6.)
        self.dark = finish('框内深灰铝板','354852',.42,.39)
        self.gray = finish('背阴板','616c6d',.56,.21)
        self.zinc = finish('哑光金属折边','849194',.42,.46)
        self.silver = finish('浅银铝框','c3c8c5',.34,.47)
        self.steel = finish('不锈钢节点','d2d0c7',.32,.57)
        self.glass = finish('灰青玻璃','476672',.21,.31)
        self.light = finish('天光玻璃','819ba2',.24,.27)
        self.sky = finish('磨砂采光板','a8babb',.36,.18)
        self.roof = finish('深灰屋面','767974',.76,grain=9.)
        self.cap = finish('石灰色屋面压顶','c7c5b9',.63)
        self.ridge = finish('深锌灰脊板','555f62',.52,.29)


def _front(c,m):
    g=Craft()
    p=_Side(g,11)
    # Eighteen 3.109 m bays. Do not extend the lower facade in the cycle
    # strip on the left (first stall edge at d=1.034). R11 sills end at .563.
    pitch=3.10908
    for i in range(19):
        x=(i-9)*pitch
        bottom=4.148 if abs(x)<6.53 else .471
        wide=i%3==0
        width=.306 if wide else .122
        depth=.812 if wide else .629
        p.box(x,(depth+.023)/2,bottom,width,depth-.023,16.933-bottom,
              m.stone if wide else m.white)
        if wide:
            p.box(x,depth+.018,bottom+.056,.208,.056,16.822-bottom,m.lime)
            if bottom<1.:
                p.box(x,.389,-.018,.355,.833,.592,m.plinth)
            for j in range(1,4):
                z=4.27*j+.025
                p.box(x,depth+.053,z,.214,.032,.029,m.gray)
    # Recessed cream spandrel courses leave the actual panes and deep
    # black mullions in place. A smaller upper reveal catches grazing light.
    for j in range(4):
        z=j*4.27
        for i in range(6):
            x=(i-2.5)*3*pitch
            if j==0 and i in (2,3):
                continue
            w=3*pitch-.322
            p.box(x,.289,z+.499,w,.572,.91,m.stone)
            p.box(x,.536,z+1.391,w-.014,.157,.088,m.gray)
            p.box(x,.323,z+1.472,w-.016,.655,.116,m.white)
            for k in (-1,0,1):
                u=x+k*pitch
                p.box(u,.491,z+3.593,2.829,.469,.113,m.silver)
                p.box(u,.691,z+3.533,2.837,.081,.086,m.dark)
                p.box(u,.388,z+1.582,2.855,.608,.064,m.zinc)
                for side in (-1,1):
                    p.box(u+side*1.415,.431,z+1.619,.055,.436,1.936,m.gray)
        for x,w in ((-17.33,21.412),(17.33,21.412)) if j==0 else ((0,56.148),):
            p.box(x,.461,z+3.978,w,.581,.208,m.lime)
            p.box(x,.728,z+4.127,w+.021,.134,.083,m.white)
    # A deepened cornice with a visible edge and short returns on both ends.
    p.box(0,.44,16.844,57.418,1.182,.264,m.dark)
    p.box(0,.355,17.062,57.536,1.711,.267,m.stone)
    p.box(0,1.137,17.268,57.553,.219,.142,m.white)
    p.box(0,.973,16.809,57.49,.122,.118,m.silver)
    for sign in (-1,1):
        p.box(sign*28.358,.332,.01,.523,.831,16.914,m.stone)
        p.box(sign*28.355,.744,.07,.555,.099,.572,m.plinth)
        p.box(sign*28.558,.674,.592,.126,.314,16.237,m.white)
    g.save(c,_P+'东南翼深窗与分跨挑檐','保留原窗、东南门、车列及十八跨轴线。窗肩进深、浅色层间板、三跨分组为推演。')


def _entries(c,m):
    g=Craft()
    p=_Side(g,11)
    # R11 lettering occupies d=2.920..2.955, z=3.609..3.937.
    # All returns stop behind its face; the cap starts above the lettering.
    for side in (-1,1):
        x=side*6.241
        p.box(x,.288,.342,.437,.818,3.25,m.stone)
        p.box(x,.706,.534,.275,.113,2.939,m.silver)
        p.box(x,.48,3.277,.486,.937,.278,m.gray)
        p.box(x,.825,3.499,.534,1.427,.149,m.white)
        p.bar((x,.816,2.985),(x,2.371,3.55),.121,.133,m.steel)
        p.box(x,1.808,3.535,.208,1.953,.096,m.dark)
        p.box(side*6.371,1.692,3.632,.128,2.373,.375,m.silver)
        p.box(side*6.361,1.59,3.999,.17,2.608,.094,m.white)
        # Paired stainless ties attach the existing canopy edge to the wall.
        for u in (side*3.105,side*5.736):
            p.box(u,.473,4.397,.24,.777,.372,m.dark)
            p.box(u,.882,4.473,.155,.098,.217,m.silver)
            p.pipe((u,.888,4.598),(u,2.486,4.041),.032,m.steel,10)
            p.box(u,2.479,3.924,.182,.271,.151,m.zinc)
        # Small jamb returns, in the existing fixed sidelights, never the leaves.
        for j in range(4):
            p.box(side*4.967,.594,.503+j*.704,.363,.46,.68,m.sand)
        p.box(side*4.958,.618,3.289,.384,.524,.235,m.white)
    p.box(0,2.769,4.038,12.852,.354,.114,m.white)
    p.box(0,2.703,3.511,12.562,.209,.066,m.silver)
    p.box(0,.663,4.176,12.914,.697,.273,m.stone)
    for x in (-5.59,-3.111,-1.563,0.,1.563,3.111,5.59):
        p.box(x,1.5,3.496,.074,2.219,.121,m.gray)
    p.box(0,1.083,3.473,12.453,.133,.096,m.silver)
    # Side entrance on the short southwest return. The front edge is
    # picked up by the two existing stone cheeks, clear of the ramp rail.
    p=_Side(g,14)
    for sign in (-1,1):
        x=sign*3.697
        p.box(x,.424,-.012,.329,1.226,3.546,m.sand)
        p.box(x,1.032,.491,.203,.148,2.937,m.stone)
        p.box(x,.914,3.291,.463,1.483,.207,m.gray)
        p.bar((x,1.031,2.923),(x,1.956,3.455),.091,.103,m.silver)
        p.box(sign*3.29,.738,3.73,.174,.857,12.809,m.white)
        p.box(sign*3.365,1.185,3.81,.057,.08,12.661,m.zinc)
    p.box(0,1.067,3.676,8.213,1.963,.104,m.stone)
    p.box(0,2.013,3.597,8.26,.168,.208,m.silver)
    p.box(0,1.985,3.785,8.292,.215,.064,m.white)
    for j in range(3):
        p.box(0,.773,5.999+4.22*j,5.913,.507,.112,m.dark)
    g.save(c,_P+'东南门撑架及西南门石框','两门沿用原门位、门牌和台阶。雨棚收边、节点及两侧进深为配合原洞口的局部推演。')


def _slot_wall(p,m,x0,x1,n,offset=.0):
    # Pale walls, narrow lights and a light belt visible beyond the glass in
    # the 2019 anniversary image. Each opening is a real recessed assembly.
    mid=(x0+x1)/2
    space=(x1-x0)/n
    p.box(mid,.296+offset,.359,x1-x0,.629,16.764,m.gray)
    p.box(mid,.315+offset,-.026,x1-x0+.03,.828,.434,m.plinth)
    for row in range(4):
        bot=.407+row*4.159
        pitch=4.159
        top=bot+pitch
        p.box(mid,.645+offset,bot-.037,x1-x0+.042,.524,.189,m.white)
        for j in range(n):
            x=x0+(j+.5)*space
            pane=.795 if row else .72
            drift=.069*space*(-1 if row==0 else 1)
            for side in (-1,1):
                w=(space-pane)/2-side*drift
                u=x+side*(space-w)*.5
                p.box(u,.706+offset,bot+.137,w-.009,.299,pitch-.162,m.stone)
                if j in (0,n-1) and side==(-1 if j==0 else 1):
                    p.box(x+side*(space*.5-.087),.843+offset,bot+.186,.154,.131,pitch-.248,m.sand)
            x+=drift
            p.box(x,.647+offset,bot+.168,pane+.013,.094,pitch-.216,m.glass)
            for side in (-1,1):
                p.box(x+side*(pane-.044)*.5,.726+offset,bot+.158,.042,.088,pitch-.249,m.dark)
            p.box(x,.694+offset,bot+2.099,pane-.052,.033,.741,m.light)
            for z in (bot+.212,bot+2.084,bot+2.804,top-.14):
                p.box(x,.737+offset,z,pane-.011,.102,.06,m.silver)
            p.box(x,.769+offset,bot+.159,pane+.036,.314,.064,m.zinc)
    p.box(mid,.458+offset,17.021,x1-x0+.083,1.073,.253,m.white)
    p.box(mid,.513+offset,17.258,x1-x0+.14,1.184,.083,m.zinc)


def _court(c,m):
    g=Craft()
    p=_Side(g,16)
    # Open-sided sheltered gallery along the court, between the two inner
    # corners. No penetration into the existing occupied shell or its windows.
    # Lower beams at +3.37 sit below the R11 sill band, the floor is untouched.
    dx=3.087
    span=10*dx
    p.box(0,1.486,3.735,span+.617,3.166,.377,m.sand)
    p.box(0,1.627,3.683,span+.545,2.806,.076,m.white)
    p.box(0,2.866,3.423,span+.612,.382,.347,m.lime)
    p.box(0,3.103,3.651,span+.697,.133,.459,m.stone)
    p.box(0,3.146,4.071,span+.752,.174,.139,m.white)
    p.box(0,1.751,4.103,span+.686,2.714,.067,m.roof)
    p.box(0,3.117,3.578,span+.649,.132,.089,m.gray)
    for i in range(6):
        x=(i-2.5)*2*dx
        p.box(x,2.74,-.016,.61,.631,.424,m.plinth)
        p.box(x,2.74,.38,.469,.502,3.122,m.lime)
        p.box(x,2.755,3.258,.587,.609,.229,m.sand)
        p.box(x,1.517,3.353,.377,2.858,.357,m.lime)
        p.box(x,1.981,3.314,.416,1.596,.057,m.white)
        p.box(x,2.986,.465,.207,.054,2.739,m.white)
        if i in (0,5):
            p.box(x,1.666,3.668,.61,2.887,.43,m.stone)
            p.box(x,1.591,4.109,.623,2.942,.109,m.white)
    for j in range(10):
        x=(j-4.5)*dx
        p.box(x,1.51,3.535,.133,2.47,.163,m.zinc)
        p.box(x,.465,4.111,.237,.651,12.898,m.white)
        for floor in range(1,4):
            p.box(x,.721,4.27*floor+.049,.328,.266,.185,m.sand)
    for j in range(1,4):
        z=4.27*j
        p.box(0,.375,z+.266,span+.481,.669,.965,m.sand)
        p.box(0,.471,z+1.199,span+.582,.779,.165,m.white)
        p.box(0,.492,z+3.513,span+.485,.735,.164,m.dark)
    p.box(0,.393,16.899,span+.576,1.194,.36,m.stone)
    p.box(0,.621,17.223,span+.687,1.037,.142,m.white)
    p=_Side(g,8)
    _slot_wall(p,m,-12.297,12.297,8)
    p=_Side(g,10)
    _slot_wall(p,m,-8.596,8.596,5)
    g.save(c,_P+'内院架空柱廊和窄窗端墙','院内设五个开间的开敞外廊，保留原首层。窄窗、白腰带与暖色墙据院庆照片推演，照片未注明朝向。')


def _older(c,m):
    g=Craft()
    # Northwest wing and its courtyard face have different real pitches.
    # Use the old bays to leave the original sash and glazing visible.
    for edge,n,dx in ((3,15,3.07665),(17,10,3.2319),(15,6,3.0624),(9,8,3.1997)):
        p=_Side(g,edge)
        L=n*dx
        for j in range(n+1):
            x=(j-n/2)*dx
            # The courtyard tree on the facade line is kept away from new piers.
            base=4.084 if edge==17 and abs(x+1.58)<3.5 else .396
            big=(j==0 or j==n or j%2==0)
            p.box(x,.407,base,.287 if big else .146,.856 if big else .528,
                  17.061-base,m.lime if big else m.sand)
            if big:
                p.box(x,.846,base+.032,.16,.098,16.911-base,m.white)
                if base<1:
                    p.box(x,.342,-.018,.393,1.004,.524,m.plinth)
            for row in range(1,4):
                z=row*4.27
                if z>base:
                    p.box(x,.794 if big else .641,z+.093,.302 if big else .172,.221,.183,m.cap)
        for row in range(4):
            z=row*4.27
            for j in range(n):
                x=(j+.5-n/2)*dx
                if row==0 and edge==17 and abs(x+1.57)<2.25:
                    continue
                # A recessed panel below each opening and a cap that projects
                # beyond the old frame. Each pair is held by the outer ribs.
                p.box(x,.309,z+.511,dx-.217,.63,.903,m.stone)
                p.box(x,.619,z+1.378,dx-.238,.142,.109,m.sand)
                p.box(x,.481,z+1.475,dx-.201,.715,.141,m.white)
                p.box(x,.452,z+3.545,dx-.196,.811,.162,m.sand)
                if row>=1 and (j+2*row)%5==1 and edge in (3,17):
                    # Small, top-hung vent leaf in an existing upper bay.
                    for side in (-1,1):
                        p.bar((x+side*.396,.361,z+3.526),
                              (x+side*.396,.645,z+2.97),.043,.055,m.silver)
                    p.bar((x,.357,z+3.522),(x,.65,z+2.968),.763,.04,m.light)
                    p.box(x,.648,z+2.937,.844,.068,.065,m.dark)
            p.box(0,.441,z+3.899,L+.277,.716,.235,m.lime)
            p.box(0,.706,z+4.102,L+.342,.331,.138,m.white)
        p.box(0,.451,16.946,L+.348,1.181,.352,m.white)
        p.box(0,.783,17.248,L+.522,.758,.104,m.zinc)
    g.save(c,_P+'西北及庭院翼楼窗间柱和深窗台','分段依十五、十、六、八跨原轴。立面框深和局部开扇为推演。')


def _roof(c,m):
    g=Craft()
    p=_Side(g,3)
    # Two rows of elongated highlights in the aerial image. Omit stretches
    # occupied by old R11 plant, then key each curb into the existing deck.
    for x0,x1,d in ((-19.956,-7.345,-5.646),(-5.146,8.717,-5.646),
                    (10.581,20.249,-5.646),(-10.914,1.317,-14.612),
                    (2.678,15.327,-14.612)):
        mid=(x0+x1)*.5
        length=x1-x0
        p.box(mid,d,17.234,length+.264,2.421,.279,m.ridge)
        p.box(mid,d,17.458,length+.129,2.289,.308,m.cap)
        p.box(mid,d,17.703,length+.158,2.34,.149,m.gray)
        # Asymmetric standing roof monitor with a short raised glazed return.
        run=2.015
        rise=.972
        low=17.833
        for x in (x0,x1):
            p.box(x,d,17.747,.174,2.195,.173,m.silver)
            p.bar((x,d-1.01,low),(x,d+1.005,low+rise),.14,.132,m.white)
            p.box(x,d+1.003,17.761,.128,.118,rise+.063,m.white)
        n=max(4,round(length/1.48))
        for i in range(n):
            x=x0+(i+.5)*length/n
            p.bar((x,d-1.024,low),(x,d+1.024,low+rise),length/n-.018,.089,
                  m.sky if i%3 else m.light)
            p.box(x,d+1.006,17.804,length/n-.017,.083,.957,m.glass)
        for i in range(1,n):
            x=x0+i*length/n
            p.bar((x,d-1.056,low+.033),(x,d+1.042,low+rise+.033),.061,.124,m.silver)
            p.box(x,d+1.052,17.833,.058,.118,.945,m.zinc)
        p.box(mid,d+1.025,18.765,length+.244,.21,.143,m.white)
        p.box(mid,d-1.049,17.768,length+.257,.202,.124,m.silver)
        # Closed triangular end returns. x,d,z is the reflected facade frame.
        for side,u in ((-1,x0),(1,x1)):
            face=[p.p(u,d-1.023,17.784),p.p(u,d+1.013,17.784),p.p(u,d+1.013,18.784)]
            g.face(face if side<0 else face[::-1],m.zinc)
    g.save(c,_P+'西北翼双列高侧采光顶','航空影像的两行浅色长条按采光屋脊解释，实际用途、分段、剖面与设备间隔未实测。')
    g=Craft()
    p=_Side(g,11)
    # A broader flat mineral surface on the long wing. Its rear strip is
    # reserved for the original duct, vents and the pitched skylight.
    start,end=-26.997,27.922
    n=15
    step=(end-start)/n
    for i in range(n):
        x=start+(i+.5)*step
        for j in range(3):
            p.box(x,-2.258-j*2.709,17.239,step-.031,2.677,.127,m.roof)
        if i:
            p.box(x-step/2,-4.968,17.251,.063,8.189,.087,m.ridge)
    for d in (-.891,-9.05):
        p.box((start+end)/2,d,17.235,end-start+.143,.187,.172,m.zinc)
        p.box((start+end)/2,d,17.382,end-start+.204,.253,.092,m.cap)
    # Central roof of the connecting bar, retaining the two old machine rooms.
    p=_Side(g,16)
    for j in range(9):
        x=(j-4)*3.443
        p.box(x,-4.19,17.233,3.414,6.263,.118,m.ridge)
        p.box(x,-4.19,17.335,3.345,6.172,.077,m.roof)
    for d in (-1.049,-7.336):
        p.box(0,d,17.241,31.027,.189,.238,m.zinc)
        p.box(0,d,17.427,31.104,.21,.101,m.cap)
    g.save(c,_P+'东南平顶及中翼退台','沿已有屋面标高做平顶分仓与中段深灰屋面，保留原设备和检修空间。')


def decorate(s):
    c=col(s,'R12·media·传播学院')
    m=_Palette()
    _front(c,m)
    _entries(c,m)
    _court(c,m)
    _older(c,m)
    _roof(c,m)
