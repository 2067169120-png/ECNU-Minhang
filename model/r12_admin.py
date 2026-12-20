"""闵行办公楼。原门、窗玻璃、楼名及院地不动，按 R11 世界坐标附加独立外装。"""
from studio import *
from types import SimpleNamespace

_PREFIX = 'R12·admin·'
# build[37] 取反平面 y 后的原轮廓。0 与 15 是两片内院直墙。
_OUTLINE = ((299.59,-544.20),(252.57,-544.74),(252.96,-542.34),
            (258.74,-531.75),(267.72,-523.66),(278.88,-519.00),
            (290.97,-518.28),(302.18,-521.37),(311.82,-527.87),
            (318.87,-537.08),(322.61,-548.05),(322.63,-559.63),
            (318.94,-570.62),(311.93,-579.86),(302.33,-586.40),(299.60,-587.17))


class _Plane:
    """从室外望向墙面，u 向右，d 向外。正门以 R11 门廊基线放样。"""
    def __init__(self, g, i=None):
        self.g = g
        if i is None:
            self.x,self.y = 276.0834,-544.7699
            self.az = .011486
            self.length = 47.0231
        else:
            self.x,self.y = _OUTLINE[(i+1)%16]
            x,y = _OUTLINE[i]
            self.az = atan2(y-self.y,x-self.x)
            self.length = hypot(x-self.x,y-self.y)
        self.c,self.s = cos(self.az),sin(self.az)

    def at(self,u,d,z):
        return (self.x+self.c*u+self.s*d,self.y+self.s*u-self.c*d,z)

    def box(self,l,r,a,d,b,t,m):
        self.g.box(self.at(.5*(l+r),.5*(a+d),b),r-l,d-a,t-b,self.az,m)

    def face(self,pts,m):
        self.g.face([self.at(*p) for p in pts],m)

    def beam(self,a,b,w,h,m):
        self.g.beam(self.at(*a),self.at(*b),w,h,m)


def _palette():
    def make(name,code,rough=.56,metal=0.,grain=0.):
        return mat(_PREFIX+name,code,rough,metal,grain=grain)
    return SimpleNamespace(
        stone=make('浅米石材','d7d2c5',.68,grain=12.),
        returnstone=make('暖灰窗侧石','b9b6aa',.72,grain=15.),
        base=make('灰石基座','888981',.73,grain=20.),
        reveal=make('窗套暗口','434b4b',.49,.27),
        rail=make('深灰铝合金窗框','303d41',.33,.55),
        satin=make('哑光银铝板','a8b1b1',.38,.50),
        lip=make('暖白檐板','e6e4db',.42,.22),
        soffit=make('深灰檐底','566163',.44,.34),
        seam=make('金属嵌缝','2c393d',.59,.15),
        cloth=make('浅灰侧帘','979e9a',.79),
        fold=make('帘布暗褶','687575',.81),
        shade=make('灰青窗间背板','465961',.28,.32),
        brushed=make('门柱拉丝钢','9da6a4',.29,.66))


def _curtain(p,m,x,d,z,w,side):
    # 只占一侧，避开中梃。窗片本身仍用原网格。进深留在新增套框以内。
    for j in range(6):
        a=x+side*w*j/6
        b=x+side*w*(j+1)/6
        if b<a:
            a,b=b,a
        y=d+.025
        y0,y1=(y,y+.023) if j%2==0 else (y+.023,y)
        p.face(((a,y0,z+.085),(b,y1,z+.085),(b,y1,z+1.487),(a,y0,z+1.487)),
               m.cloth if j%2==0 else m.fold)


def _window(p,m,x,z,d,w,curtain=0):
    # 原框宽比玻璃宽 0.14 m，洞高 2.028 m。外套折入原洞，保留透光区。
    l,r = x-w/2,x+w/2
    for a,b in ((l-.118,l-.003),(r+.003,r+.118)):
        p.box(a,b,d-.025,d+.227,z-.008,z+2.103,m.returnstone)
    p.box(l-.119,r+.119,d-.028,d+.229,z+2.103,z+2.213,m.stone)
    p.box(l-.108,r+.108,d+.186,d+.317,z-.061,z+.015,m.lip)
    # 原横压条比玻璃外凸 13 mm，框背外移到 19 mm，留出 6 mm。
    for u in (l+.030,x,r-.030):
        p.box(u-.035,u+.035,d+.019,d+.135,z+.015,z+2.043,m.rail)
    for h in (.023,1.480,1.972):
        p.box(l+.062,r-.062,d+.019,d+.114,z+h,z+h+.058,m.rail)
    if curtain:
        _curtain(p,m,l+.051 if curtain>0 else r-.051,d,z,.435,curtain)


def _court(g,m):
    p=_Plane(g)
    # 主立面原玻璃至门廊放样线为 -0.189，地层中间三跨已开门或被裁成半窗。
    for k in range(5):
        z=.86+3.90*k
        for j in range(-5,6):
            if not k and abs(j)<2:
                continue
            side=1 if (j,k) in ((-3,1),(0,2),(4,3),(-5,4),(2,0)) else (
                -1 if (j,k) in ((-2,1),(1,2),(3,3),(-4,4),(5,0)) else 0)
            _window(p,m,j*4.21664,z,-.18895,2.57215,side)
    # 连接原先只在楼层挑板处着力的竖框。沿原竖框放样，不跨过玻璃。
    for u in (-18.15,-13.99,-9.83,-5.73,5.73,9.83,13.99,18.15):
        for j in range(5):
            z=3.9*j
            p.box(u-.073,u+.073,-.302,.214,z+3.236,z+3.707,m.soffit)
    # 四层相同层间带在内院转角处收口。入口上方为跨过三扇窗的完整暗带。
    for j in range(5):
        z=3.90*j
        spans=((-23.277,-6.661),(6.661,23.015)) if not j else ((-23.277,23.015),)
        for a,b in spans:
            p.box(a,b,-.304,.068,z+3.126,z+3.755,m.returnstone)
            p.box(a+.002,b-.002,.065,.113,z+3.127,z+3.196,m.soffit)
            p.box(a+.002,b-.002,.067,.123,z+3.690,z+3.755,m.stone)
        if j:
            p.box(-5.497,5.497,.061,.166,z+3.206,z+3.678,m.shade)
            for i in range(1,6):
                x=-5.497+10.994*i/6
                p.box(x-.019,x+.019,.161,.199,z+3.208,z+3.675,m.satin)
    # 门厅正上方三跨以浅石侧口对齐，不遮挡二层拉杆端部。
    for s in (-1,1):
        x=s*2.107
        for k in range(1,5):
            z=k*3.9
            p.box(x-.161,x+.161,-.305,.270,z+.378,z+3.012,m.stone)
            p.box(x-.089,x+.089,.267,.345,z+.431,z+2.971,m.satin)


def _wing(g,m):
    # 东翼内侧面向西。原窗中心距 4.233 m，与正面不同。
    p=_Plane(g,15)
    for k in range(5):
        z=.86+3.90*k
        for j in range(10):
            x=2.43651+4.23299*j
            side=(1 if (j+k)%2 else -1) if (j+2*k)%5==1 else 0
            _window(p,m,x,z,.111,2.5822,side)
        # 层间连续压边和分开的横向浅石单元，内角留给原主墙挑板。
        p.box(1.706,42.823,.205,.618,z+2.999,z+3.121,m.lip)
        p.box(1.710,42.819,.041,.211,z+3.010,z+3.092,m.returnstone)
        if k==4:
            continue
        p.box(1.729,42.797,-.009,.231,z+3.172,z+3.821,m.seam)
        for j in range(10):
            l=max(1.731,.32+j*4.233)
            r=.32+(j+1)*4.233-.021
            p.box(l,r,.228,.296,z+3.186,z+3.808,m.stone)
    for j in range(1,10):
        x=.320+j*4.233
        p.box(x-.146,x+.146,.277,.667,.327,19.728,m.stone)
        p.box(x-.063,x+.063,.665,.732,.399,19.691,m.satin)
        for k in range(5):
            z=.86+3.90*k
            p.box(x-.132,x+.132,-.008,.286,z+.018,z+2.126,m.returnstone)
    p.box(1.756,42.819,.215,.607,.267,.717,m.base)
    p.box(1.752,42.820,.230,.639,.708,.761,m.stone)


def _outer(g,m):
    # 外弧十二个有窗折面各三跨，内侧沿原玻璃收口，外侧退让银白遮阳肋。
    for i in range(2,14):
        p=_Plane(g,i)
        pitch=(p.length-.640)/3
        for j in range(3):
            x=.320+pitch*(j+.5)
            w=pitch*.61
            _window(p,m,x,.86,.111,w)
            l,r=x-w*.5,x+w*.5
            for k in range(1,5):
                z=.860+3.90*k
                # 侧口背面距原玻璃 20 mm，避开 d=.124 的旧压条和 d=.286 的遮阳肋。
                # 窗头的回墙段仅在原框顶（z+2.113）以上，避开整块窗片。
                for u in (l,r):
                    p.box(u-.057,u+.057,.131,.268,z+.029,z+2.123,m.reveal)
                p.box(l-.062,r+.062,-.005,.269,z+2.119,z+2.201,m.stone)
                p.box(l+.050,r-.050,.132,.215,z+1.481,z+1.537,m.rail)
        for k in range(5):
            z=.86+3.90*k
            p.box(.043,p.length-.043,-.008,.221,z+2.215,z+2.925,m.returnstone)
            p.box(.050,p.length-.050,.216,.255,z+2.231,z+2.294,m.soffit)


def _ring(g,m):
    # 沿真实折角取相邻法线的等距交线，檐口不留锯齿或互相穿出的方端。
    planes=[_Plane(g,i) for i in range(1,15)]
    def knot(i,d,z):
        x,y=_OUTLINE[i]
        a=planes[max(0,i-2)]
        b=planes[min(13,i-1)]
        f=d/(1+a.c*b.c+a.s*b.s)
        return (x+f*(a.s+b.s),y-f*(a.c+b.c),z)
    section=((.293,19.901),(.293,20.095),(.499,20.095),(.499,20.253),
             (1.374,20.253),(1.374,20.152),(1.324,20.123),(1.324,19.962),
             (1.263,19.921),(1.263,19.870),(1.029,19.870),(1.029,19.901))
    colors=(m.returnstone,m.stone,m.stone,m.lip,m.satin,m.satin,m.lip,
            m.satin,m.soffit,m.soffit,m.soffit,m.soffit)
    # 断面按逆向外墙切线扫过，底板外挑，内部保持封闭。
    for i in range(1,15):
        left=[knot(i+1,*q) for q in section]
        right=[knot(i,*q) for q in section]
        for j,ma in enumerate(colors):
            h=(j+1)%len(colors)
            g.face((left[j],left[h],right[h],right[j]),ma)
    # 复用完全相同的断面顶点，按凸多边形封头，包括两道倒角。
    for i in (1,15):
        cap=[knot(i,*q) for q in section]
        for ids in ((0,1,2,11),(2,3,4,6),(4,5,6),(2,6,7,8,11),(11,8,9,10)):
            vs=[cap[k] for k in ids]
            g.face(vs if i==1 else vs[::-1],m.satin)
    for p,l,r,back,d in ((_Plane(g),-23.438,22.452,.112,1.537),
                         (_Plane(g,15),-.113,42.925,.421,1.083)):
        p.box(l,r,back,d,19.979,20.159,m.soffit)
        p.box(l,r,back+.074,d+.058,20.157,20.263 if p.az>0 else 20.260,m.lip)
        p.box(l,r,d-.053,d+.024,19.946,20.068,m.satin)
        p.box(l+.071,r-.071,back+.149,d-.128,19.917,19.985,m.returnstone)
    p=_Plane(g,15)
    p.box(.144,42.814,.201,.606,19.729,19.939,m.returnstone)


def _entry(g,m):
    p=_Plane(g)
    # 裁门后左右余下各半扇旧窗。用折入的成对石垛封边，灯仍位于石口之外。
    for s in (-1,1):
        a,b=sorted((s*4.514,s*5.512))
        p.box(a,b,.016,.247,.483,3.638,m.seam)
        p.box(a+.015,b-.015,-.096,.025,.508,.736,m.seam)
        p.box(a+.015,b-.015,-.302,.025,3.073,3.615,m.seam)
        for j in range(5):
            z=.495+j*.627
            p.box(a+.004,b-.004,.245,.417,z,z+.609,m.stone)
        x=s*5.387
        p.box(x-.057,x+.057,.413,.507,.507,3.620,m.satin)
        # 壁灯背距新石面 455 mm，两道托臂接到原钢壳背面，灯罩留空。
        x=s*4.558
        for z in (2.054,2.335):
            p.box(x-.031,x+.031,.413,.876,z,z+.042,m.brushed)
        # 原圆柱中心和外径保持不变。柱顶接回玻璃雨篷下的承托梁。
        x=s*4.848
        p.g.tube(p.at(x,2.291,3.627),p.at(x,2.291,3.747),.325,m.brushed,20)
        p.g.tube(p.at(x,2.291,3.743),p.at(x,2.291,3.812),.373,m.stone,20)
        p.box(x-.242,x+.242,.417,3.418,3.807,3.928,m.soffit)
        p.box(x-.182,x+.182,.422,3.423,3.924,4.009,m.satin)
        p.box(x-.293,x+.293,.395,.638,3.615,3.815,m.returnstone)
        # 雨篷两边返边止于既有门楣背侧，保留楼名与香槟色下沿。
        x=s*5.782
        p.box(x-.055,x+.055,1.353,3.436,3.843,4.036,m.rail)
        p.box(x-.070,x+.070,1.342,3.426,3.810,3.856,m.satin)
    # 入口内侧设置浅色分格顶板，原五盏门灯在其外侧。中间保留通透玻璃。
    p.box(-4.616,4.616,.770,1.206,3.735,3.947,m.reveal)
    for j in range(8):
        x=-4.56+j*1.14
        p.box(x+.009,x+1.131,.792,1.198,3.694,3.741,m.stone)
    p.box(-4.615,4.615,1.181,1.254,3.712,3.932,m.brushed)
    # 五盏灯的背板紧贴原灯顶，向前接到分格檐底，灯面下方保持通透。
    for j in range(-2,3):
        x=j*1.175
        p.box(x-.193,x+.193,2.799,3.245,3.663,3.722,m.soffit)
    p.box(-5.752,5.752,3.292,3.438,3.735,3.890,m.soffit)
    for j in range(9):
        x=-5.74+j*11.48/9
        p.box(x+.013,x+11.48/9-.013,3.182,3.415,3.702,3.743,m.satin)


def decorate(s):
    c=col(s,'R12·admin·办公楼')
    m=_palette()
    for label,fn,desc in (
            ('内庭南面深窗',_court,'基于原十一跨及办公楼会议照片中的深框、侧帘。位置按原跨推演。'),
            ('东翼分层窗套',_wing,'沿内庭东侧十跨，原挑板下加浅石侧口与层带。'),
            ('弧墙折面窗带',_outer,'保留原十二段有窗折面和竖向遮阳，补窗套与层间板。'),
            ('连续折檐',_ring,'按原屋面和折点放样，外挑深度为场景推演。'),
            ('内庭门廊收口',_entry,'沿旧门廊圆柱接梁与雨篷收边，门、楼名和台阶保持原位。')):
        name=_PREFIX+label
        if s.objects.get(name) is None:
            g=Craft()
            fn(g,m)
            g.save(c,name,desc)
