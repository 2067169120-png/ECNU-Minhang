"""闵行校区艺术学院 · build[27]。世界 +Y 向北，尺寸为米。
只增补艺术学院。来源、实测基面及推演边界见 qa/r12_arts/sources.md。
"""
from studio import *
from math import atan2, cos, sin, radians, hypot


_PREFIX = 'R12·arts·'


class _Material:
    def __init__(self):
        def colour(key, value, rough=.61, metal=0., grain=0.):
            return mat(_PREFIX+key, value, rough, metal, grain=grain)
        self.ceramic = colour('赤褐陶板', '98503c', .66, .045, 12.)
        self.clay = colour('深赤陶板', '844432', .68, .04, 10.)
        self.umber = colour('赭褐侧板', '733e32', .61, .12, 12.)
        self.copper = colour('褐铜折边', '956044', .36, .57)
        self.bronze = colour('暗古铜窗框', '504039', .39, .48)
        self.stone = colour('浅米石材', 'd2c6b4', .73, grain=8.6)
        self.pale = colour('浅灰檐板', 'd8d3c7', .57, .19)
        self.pier = colour('浅砂色柱身', 'b7a695', .72, grain=8.1)
        self.base = colour('灰岩基座', '817a72', .78, grain=12.)
        self.dark = colour('凹槽深影', '393433', .72)
        self.soffit = colour('灰褐檐底', '8e8072', .69)
        self.zinc = colour('钛灰金属屋面', '797d7b', .48, .46)
        self.edge = colour('银灰铝合金', 'a6aca8', .35, .58)
        self.iron = colour('石墨钢梁', '484b4a', .49, .41)
        self.sky = colour('灰青天窗玻璃', '62797d', .205, .39)
        self.sun = colour('烟蓝天窗玻璃', '54696f', .19, .36)
        self.glass = colour('灰绿上悬玻璃', '445455', .225, .285)
        self.pane = colour('烟灰上悬玻璃', '535c59', .215, .27)


class _Face:
    """以立面左端为零，x 为面向建筑时的右方，d 向外，z 使用绝对标高。"""
    def __init__(self, g, a, b):
        self.g = g
        self.x, self.y = a
        dx, dy = b[0]-a[0], b[1]-a[1]
        self.w = hypot(dx,dy)
        self.u, self.v = dx/self.w, dy/self.w
        self.angle = atan2(dy,dx)

    def p(self,x,d,z):
        return self.x+self.u*x+self.v*d, self.y+self.v*x-self.u*d, z

    def box(self,a,b,d,e,z,h,m):
        if not (a<b and d<e and z<h):
            raise ValueError((a,b,d,e,z,h))
        self.g.box(self.p((a+b)/2,(d+e)/2,z),b-a,e-d,h-z,self.angle,m)

    def beam(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def rod(self,a,b,r,m,n=8):
        self.g.tube(self.p(*a),self.p(*b),r,m,n)


def _fan():
    # 导出 obj_745 的 58 个玻璃开间。按旧弧片重建节点，避免另套一个圆。
    pts = ((55.88,62.26),(70.59,43.17),(86.25,44.13),(89.45,57.17),
           (77.62,71.81),(68.67,74.67),(60.99,75.62))
    def normal(a,b):
        x,y = b[0]-a[0],b[1]-a[1]
        l = hypot(x,y)
        return y/l,-x/l

    def bisect(a,b):
        return tuple((x+y)/(1+a[0]*b[0]+a[1]*b[1]) for x,y in zip(a,b))

    ns = [normal(a,b) for a,b in zip(pts,pts[1:])]
    offsets = [tuple(.32*x for x in ns[0])]
    for a,b in zip(ns,ns[1:]):
        offsets.append(tuple(.716*x for x in bisect(a,b)))
    offsets.append(tuple(.36*x for x in ns[-1]))
    ctrl = [(x+u,y+v) for (x,y),(u,v) in zip(pts,offsets)]
    xy = []
    for j,(count,depth) in enumerate(((14,1.21),(10,1.06),(10,.82),(12,1.03),
                                         (6,.56),(6,.39))):
        for k in range(count):
            q = k/count
            xy.append(tuple((1-q)*a+q*b+4*q*(1-q)*n*depth
                            for a,b,n in zip(ctrl[j],ctrl[j+1],ns[j])))
    xy.append(ctrl[-1])
    seg = [normal(a,b) for a,b in zip(xy,xy[1:])]
    nn = [seg[0]]+[bisect(a,b) for a,b in zip(seg,seg[1:])]+[seg[-1]]
    return xy,nn


class _Ribbon:
    """沿同一条控制线扫掠环带。转角共用截面，内部没有重复封口。"""
    def __init__(self,g):
        self.g = g
        self.xy,self.n = _fan()

    def p(self,i,d,z):
        x,y = self.xy[i]
        u,v = self.n[i]
        return x+u*d,y+v*d,z

    def span(self,i,j,back,front,z,h,finish,top=None,under=None):
        if i>=j or back>=front or z>=h:
            raise ValueError((i,j,back,front,z,h))
        cross = ((back,z),(back,h),(front,h),(front,z))
        self.sweep(i,j,cross,(finish,top or finish,finish,under or finish))

    def sweep(self,i,j,cross,materials):
        # 每个截面从内下角起，先向上，再向外，最后返回。
        ring = [self.p(i,d,z) for d,z in cross]
        self.g.face(ring[::-1],materials[0])
        for station in range(i+1,j+1):
            following = [self.p(station,d,z) for d,z in cross]
            for k,finish in enumerate(materials):
                r = (k+1)%len(ring)
                self.g.face([ring[k],ring[r],following[r],following[k]],finish)
            ring = following
        self.g.face(ring,materials[0])


def _arcade(r,m):
    # 旧玻璃最外表面在 d=.0335，最深的铜肋到 .434，层距 4.21。
    # 首道廊板在东门原弧形挑檐两端断开；转入北院侧缩窄，不压低圆体。
    runs = ((1,25),(33,45))
    for i,j in runs:
        r.span(i,j,-.061,1.624,3.765,4.126,m.umber,m.base,m.soffit)
        r.span(i,j,1.544,1.713,4.118,4.24,m.stone)
        r.span(i,j,1.601,1.69,3.711,3.772,m.copper)
        r.span(i,j,.352,1.609,4.126,4.185,m.base)
        # 透空护栏与原窗列之间保留一米左右的退距。
        r.span(i,j,1.415,1.515,4.182,4.356,m.ceramic,m.copper)
        r.span(i,j,1.426,1.487,4.496,4.536,m.bronze)
        r.span(i,j,1.406,1.513,5.123,5.192,m.bronze,m.copper)
        for k in range(i,j):
            f = _Face(r.g,r.p(k,1.458,0)[:2],r.p(k+1,1.458,0)[:2])
            # 横向细杆随切线分段，立柱脚落在廊板上。
            f.box(.048,.088,-.032,.032,4.219,5.159,m.bronze)
            f.box(f.w*.5-.016,f.w*.5+.016,-.02,.02,4.335,5.136,m.bronze)
            for z in (4.708,4.917):
                f.rod((.054,0,z),(f.w-.008,0,z),.014,m.copper,6)
                f.rod((f.w-.011,0,z),(f.w+.072,0,z),.014,m.copper,6)
        for end in (i,j):
            q = _Face(r.g,r.p(end,.124,0)[:2],r.p(end,1.466,0)[:2])
            q.box(.051,q.w-.002,-.037,.037,5.112,5.178,m.bronze)
            q.box(q.w-.049,q.w+.004,-.029,.029,4.231,5.134,m.bronze)
            q.box(.074,.12,-.029,.029,4.171,5.154,m.bronze)
            for z in (4.509,4.708,4.917):
                q.rod((.08,0,z),(q.w-.01,0,z),.015,m.copper,6)

    # 首层廊下的实体支承退在外缘之后，基座不进入门廊的步行口。
    support = (2,6,10,14,18,22,24,34,38,42,44)
    for k in support:
        x,y = r.p(k,1.03,0)[:2]
        a,b = r.n[k]
        turn = atan2(a,-b)
        r.g.box((x,y,-.036),.411,.487,.554,turn,m.base)
        r.g.box((x,y,.51),.369,.446,.122,turn,m.stone)
        r.g.box((x,y,.622),.299,.384,3.064,turn,m.pier)
        r.g.box((x,y,3.629),.413,.632,.153,turn,m.stone)
        r.g.beam(r.p(k,.026,3.654),r.p(k,1.594,3.654),.282,.25,m.soffit)
        # 西南段向上的折板与水平窗带构成可辨的外廊柱网。
        r.g.box((x,y,4.17),.196,.337,12.983,turn,m.ceramic)
        ox,oy = r.p(k,1.204,0)[:2]
        r.g.box((ox,oy,4.231),.121,.047,12.868,turn,m.copper)
        for z in (8.146,12.356,16.574):
            r.g.beam(r.p(k,.106,z),r.p(k,1.202,z),.195,.229,m.umber)
    # 上层陶板、浅石板口与深色退缝。远离东门吊索的低层口。
    for f in (1,2,3):
        z = f*4.21
        for i,j in (runs if f==1 else ((1,46),)):
            r.span(i,j,.042,.542,z+.033,z+.615,m.ceramic,m.copper)
            r.span(i,j,.518,.555,z+.405,z+.428,m.umber)
            r.span(i,j,.319,.604,z+.607,z+.651,m.dark)
        if f>1:
            r.span(1,46,.005,1.274,z-.451,z-.165,m.umber,m.zinc,m.soffit)
            r.span(1,46,1.202,1.339,z-.173,z-.047,m.pale)
            r.span(1,46,1.228,1.341,z-.474,z-.441,m.copper)
    # 旧弧片的南向大玻璃保留。双层横梃与窄上悬扇落在原净格内。
    for k in range(1,46):
        q = _Face(r.g,r.xy[k],r.xy[k+1])
        for floor in range(4):
            if floor==0 and 25<=k<=32:
                continue
            z = 4.21*floor
            if (k+floor)%3==1:
                q.box(.061,q.w-.058,.024,.094,z+3.106,z+3.626,
                      m.glass if floor%2 else m.pane)
                for x in (.085,q.w-.083):
                    q.box(x-.023,x+.023,.079,.16,z+3.087,z+3.651,m.bronze)
                q.box(.105,q.w-.102,.075,.155,z+3.593,z+3.641,m.copper)
                q.box(.104,q.w-.101,.079,.169,z+3.083,z+3.127,m.bronze)
            if k in (4,7,11,15,19,23,26,29,32,36,40,43):
                q.box(q.w/2-.023,q.w/2+.023,.022,.13,z+.902,z+3.01,m.bronze)
            if floor in (1,3) and k%2==0:
                q.box(.025,q.w-.02,.02,.122,z+1.32,z+1.38,m.bronze)


def _crown(r,m):
    # 原女儿墙顶约 17.47，圆厅外沿约 17.12。上折檐接回旧屋面，
    # 不跨到 735 的北侧低圆体，也不向东侧传播学院延伸。
    r.sweep(1,46,((-.046,16.841),(-.046,17.589),(1.627,17.589),
                  (1.627,17.258),(1.133,16.841)),
            (m.umber,m.zinc,m.ceramic,m.soffit,m.umber))
    r.span(1,46,1.601,1.718,17.472,17.668,m.pale,m.edge)
    r.span(1,46,1.611,1.661,17.268,17.321,m.copper)
    # 实际影像可见浅色弧带和窄深色内圈。后端以全高折板覆盖原屋缘。
    r.sweep(2,45,((-2.115,17.495),(-2.115,17.685),(1.552,17.855),
                  (1.552,17.587)),(m.iron,m.zinc,m.edge,m.soffit))
    r.span(2,45,-2.128,-1.982,17.681,17.794,m.edge)
    r.span(2,45,1.495,1.612,17.837,17.932,m.edge)
    for k in range(2,46):
        r.g.beam(r.p(k,-2.037,17.704),r.p(k,1.539,17.87),.044,.064,m.edge)
        if k%3==2:
            r.g.beam(r.p(k,-2.022,17.176),r.p(k,-2.022,17.55),.17,.176,m.iron)
    # 屋顶沿弧带向后的落地返边，内侧斜接至屋面。
    r.span(3,44,-2.104,-1.969,17.005,17.523,m.iron)


def _skylight(g,m):
    # 与原采光罩共用 -51.2 度轴线。中央保留宽 3.6 m 的旧天窗及机电区。
    a = radians(-51.2)
    f = _Face(g,(75.3,56.9),(75.3+cos(a),56.9+sin(a)))
    # 影像的深浅分区分列在中轴两边。小坡面向内抬起，端头用实心挡板。
    for side in (-1,1):
        for j,(left,right) in enumerate(((-13.13,-8.53),(-8.12,-3.59),
                                         (-3.18,1.31),(1.72,6.12),(6.53,9.87))):
            start = 3.52 if side>0 and j==4 else (2.02 if j!=4 else 2.29)
            end = (5.88,8.61,9.02,8.16,5.81)[j]
            lo,hi = sorted((side*start,side*end))
            f.box(left,right,lo,hi,17.009,17.236,m.iron)
            f.box(left+.052,right-.052,lo+.048,hi-.048,17.231,17.326,m.zinc)
            # 玻璃带与不透光斜板交错。保留旧构件变化，避免整屋顶变为玻璃。
            if j in (1,3):
                f.box(left+.09,right-.09,lo+.091,hi-.091,17.323,17.398,m.iron)
                for k in range(4):
                    pitch = (right-left-.22)/4
                    u = left+.11+k*pitch
                    f.box(u+.018,u+pitch-.018,lo+.104,hi-.104,
                          17.391,17.445,m.zinc)
                continue
            x0,x1 = left+.103,right-.103
            count = 4 if j!=4 else 3
            pitch = (x1-x0)/count
            h0,h1 = ((17.945,17.469) if side>0 else (17.469,17.945))
            # 每片斜向构件均为有厚度的实体，沿同坡度压住玻璃。
            for k in range(count):
                u = x0+pitch*(k+.5)
                f.beam((u,lo+.118,h0),(u,hi-.118,h1),pitch-.021,.098,
                       m.sky if (j+k)%3 else m.sun)
            for k in range(count+1):
                x = x0+k*pitch
                f.beam((x,lo+.08,h0+.015),(x,hi-.08,h1+.015),.063,.149,m.edge)
            for d,h in ((lo+.09,h0),(hi-.09,h1)):
                f.box(x0-.066,x1+.066,d-.061,d+.061,17.304,h+.051,m.iron)
                f.box(x0-.079,x1+.079,d-.073,d+.073,h+.044,h+.099,m.edge)
            for x in (x0-.054,x1+.054):
                wall = _Face(g,f.p(x,hi-.085,0)[:2],f.p(x,lo+.085,0)[:2])
                _wedge(wall,-.053,.053,17.305,h1+.01,h0+.01,m.zinc)
            mid = (lo+hi)*.5
            f.box(x0-.015,x1+.015,mid-.036,mid+.036,17.691,17.801,m.edge)


def _wedge(f,d0,d1,z,h0,h1,m):
    # 封闭的梯形端板。外表面按 x,z 正向绕序。
    pts = ((0,z),(f.w,z),(f.w,h1),(0,h0))
    a = [f.p(x,d1,h) for x,h in pts]
    b = [f.p(x,d0,h) for x,h in pts]
    f.g.face(a,m)
    f.g.face(b[::-1],m)
    for i in range(4):
        f.g.face([a[i-1],b[i-1],b[i],a[i]],m)


def _studio(g,m):
    # obj_722、410、746 实测。玻璃 d=.22，窗台 d=.531，旧陶肋 d=.709。
    # 只做河侧与北院长面。南墙靠右的 aw 门厅从地面一直避开到挑檐以上。
    south = (1.3741,2.8862,4.2136,6.7674,7.5739,10.1278,10.9343,13.4881,
             14.2946,16.8485,18.1758,19.688,21.0153,23.5692,24.3756,26.9295,
             27.736,30.2898,31.0963,33.6502,34.9775,36.4897)
    north = (1.4338,3.0437,4.4567,7.1756,8.0342,10.7531,11.6117,14.3305,
             15.1891,17.908,19.3211,20.9309,22.344,25.0629,25.9215,28.6403,
             29.4989,32.2178,33.0764,35.7953,37.2083,38.8182,40.2313,42.9502,
             43.8087,46.5276)
    for front,a,b,openings in ((True,(16.24,46.35),(53.97,49.53),south),
                               (False,(52.69,77.53),(6.01,69.26),north)):
        f = _Face(g,a,b)
        bays = list(zip(openings[::2],openings[1::2]))
        for story in range(4):
            z = 4.21*story
            # 窗间水平实墙包陶板，窗侧后退露出浅色窄垛。每跨留 18 mm 竖缝。
            for j,(l,r) in enumerate(bays):
                left = .472 if j==0 else (l+bays[j-1][1])/2
                right = f.w-.458 if j==len(bays)-1 else (r+bays[j+1][0])/2
                if front and not story and 6<=j<=9:
                    continue
                matl = m.clay if j%4==0 else m.ceramic
                f.box(left+.009,right-.009,.069,.289,z+.163 if story else .473,z+1.159,matl)
                f.box(left+.014,right-.014,.083,.319,z+1.145,z+1.21,m.umber)
                f.box(left+.009,right-.009,.066,.271,z+3.498,z+3.89,matl)
                f.box(left+.021,right-.021,.249,.312,z+3.445,z+3.509,m.copper)
                # 贴合原窗，避免重复覆盖外挑窗台。
                if front:
                    for x0,x1 in ((left+.012,l-.164),(r+.164,right-.012)):
                        if x1-x0>.065:
                            f.box(x0,x1,.074,.183,z+1.202,z+3.494,m.clay)
                if r-l>2.1:
                    for x in (l+(r-l)*.245,l+(r-l)*.755):
                        f.box(x-.02,x+.02,.214,.292,z+1.373,z+3.301,m.bronze)
                if front:
                    f.box(l+.04,r-.04,.217,.317,z+2.699,z+2.736,m.edge)
            if not front:
                f.box(.36,f.w-.352,.056,.327,z+3.886,z+4.163,m.umber)
                f.box(.333,f.w-.33,.283,.389,z+4.151,z+4.198,m.pale)
        if front:
            # 窗垛加强件在原垛两侧以外的三跨间回接，折边下留阴影缝。
            for j in (1,4,7,9):
                x = .45+j*(f.w-.9)/11
                z = 4.397 if j>=7 else .413
                f.box(x-.098,x+.098,.132,.606,z,16.631,m.umber)
                f.box(x-.064,x+.064,.598,.667,z+.054,16.568,m.copper)
            f.box(-.02,f.w+.02,.116,1.265,16.838,17.105,m.umber)
            f.box(-.065,f.w+.065,1.204,1.317,17.093,17.229,m.pale)
            for j in range(12):
                x = .45+j*(f.w-.9)/11
                f.beam((x,.233,16.541),(x,1.14,16.904),.107,.135,m.copper)
        else:
            f.box(.218,f.w-.263,.011,.834,16.829,17.089,m.clay)
            f.box(.196,f.w-.246,.774,.91,17.081,17.182,m.pale)
    # 连接扇厅的侧向墙，保留原窄窗与靠河侧六片旧肋。
    f = _Face(g,(53.97,49.53),(51.72,61.63))
    for k in range(4):
        z = 4.21*k
        for l,r in ((3.41,4.626),(6.284,9.277),(9.3,11.784)):
            f.box(l,r,.031,.214,z+.192,z+3.914,m.clay if l<5 else m.ceramic)
        f.box(3.368,11.826,.038,.316,z+3.909,z+4.086,m.umber)
        f.box(3.36,11.825,.304,.343,z+4.064,z+4.132,m.pale)


def decorate(s):
    label = 'R12·arts·扇形弧廊、采光带与临河窗垛'
    if hasattr(s,'objects') and s.objects.get(label) is not None:
        return
    c = col(s,'R12·arts·艺术学院')
    m = _Material()
    g = Craft()
    r = _Ribbon(g)
    _arcade(r,m)
    _crown(r,m)
    _skylight(g,m)
    _studio(g,m)
    g.save(c,label,'闵行艺术传播楼艺术学院分区。保留两门、原天窗和西侧车位。'
           '弧廊构造和红褐分格为推演，依据见 qa/r12_arts/sources.md。')
