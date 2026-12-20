"""闵行河口海岸大楼。仅增加独立外装，位置按 R11 世界坐标计，单位米。"""
from studio import *
from types import SimpleNamespace

_PREFIX = 'R12·coast·'
_COLLECTION = _PREFIX + '河口海岸大楼（A、B及两连廊）'
# 从门玻璃中心放样，局部正向向外。每座楼均有自己的方位。
_EL = ((-87.4178, -655.4505), (.9430967, .3325185))
_EW = ((-151.5173, -676.8913), (-.9619875, -.2730936))
_EA = ((-95.2504, -616.5455), (.8425221, .5386617))


class _Plane:
    def __init__(self, g, origin, normal):
        self.g = g
        self.x, self.y = origin
        length = hypot(*normal)
        self.a, self.b = normal[0]/length, normal[1]/length
        self.az = atan2(self.a, -self.b)

    def at(self, u, d, z):
        return (self.x-self.b*u+self.a*d, self.y+self.a*u+self.b*d, z)

    def box(self, l, r, back, front, bottom, top, m):
        self.g.box(self.at((l+r)*.5, (back+front)*.5, bottom),
                   r-l, front-back, top-bottom, self.az, m)

    def beam(self, p, q, w, h, m):
        self.g.beam(self.at(*p), self.at(*q), w, h, m)

    def tube(self, p, q, rad, m):
        self.g.tube(self.at(*p), self.at(*q), rad, m, 8)

    def pane(self, l, r, d, b, t, m):
        self.g.face([self.at(x,d,z) for x,z in ((l,b),(r,b),(r,t),(l,t))], m)


def _edge(g, a, b):
    return _Plane(g, a, (b[1]-a[1], a[0]-b[0]))


def _palette():
    def make(name, value, rough=.6, metal=0., grain=0.):
        return mat(_PREFIX+name, value, rough, metal, grain=grain)
    return SimpleNamespace(
        pale=make('塔身白石', 'e0dfd8', .66, grain=11.),
        side=make('白石侧口', 'c5c6c0', .65, grain=13.),
        stone=make('浅灰横拼石板', 'aaaead', .72, grain=14.),
        granite=make('深灰横拼石板', '848784', .73, grain=17.),
        seam=make('石板深缝', '515657', .72),
        steel=make('银灰金属包边', 'aeb6b7', .30, .64),
        frame=make('细框深钛', '313b40', .34, .52),
        head=make('深檐金属底板', '465154', .42, .46),
        black=make('深窗暗槽', '1e282c', .57, .14),
        band=make('楼层间深色背板', '424849', .44, .27),
        glass=tuple(make('窗玻璃'+tag,c,.151,.46) for tag,c in
                    (('深青','273d45'),('树影','354d52'),('灰蓝','425861'),('淡青','557079'))))


def _coursed(p,m,l,r,back,front,b,t,rows,cols,finish,gap=.034):
    # 衬板形成内凹的通长横缝。竖缝窄于横缝，避免把石材做成百叶。
    p.box(l,r,back,front-.043,b,t,m.seam)
    dx=(r-l)/cols
    dz=(t-b)/rows
    for i in range(rows):
        for j in range(cols):
            p.box(l+j*dx+.006,l+(j+1)*dx-.006,front-.045,front,
                  b+i*dz+gap/2,b+(i+1)*dz-gap/2,finish)


def _curtain(p,m,l,r,depth,b,t,n):
    # 固定侧窗在原墙外收口，双层高度共用竖梃。内侧原窗只作暗衬。
    p.box(l,r,depth-.049,depth-.009,b,t,m.black)
    dx=(r-l)/n
    levels=(b, b+1.16, 3.59, 4.17, t-.82, t)
    for i in range(n):
        x=l+i*dx
        for j,(z0,z1) in enumerate(zip(levels,levels[1:])):
            ma=m.band if j==2 else m.glass[min(3,(i//2)%2+(j>2)+(j==4))]
            p.pane(x,x+dx,depth,z0,z1,ma)
    for i in range(n+1):
        x=l+i*dx
        p.box(x-.042,x+.042,depth-.026,depth+.113,b,t,m.frame)
        p.box(x-.021,x+.021,depth+.109,depth+.132,b+.004,t-.004,m.head)
    for z in levels:
        p.box(l,r,depth-.018,depth+.070,z-.036,z+.036,m.frame)
    p.box(l-.055,r+.055,depth-.060,depth+.201,b-.149,b-.030,m.granite)
    p.box(l-.058,r+.058,depth+.174,depth+.222,b-.084,b-.028,m.steel)


def _rail(p,m,l,r,d,z,n):
    # 照片能读到细顶线及分段立柱。保持透空，不加厚实不透明挡板。
    for i in range(n+1):
        x=l+(r-l)*i/n
        p.box(x-.067,x+.067,d-.080,d+.080,z-.018,z+.057,m.head)
        p.box(x-.026,x+.026,d-.033,d+.033,z+.049,z+.932,m.steel)
    p.tube((l-.026,d,z+.936),(r+.026,d,z+.936),.033,m.steel)
    for h in (.151,.778):
        p.box(l,r,d-.017,d+.017,z+h,z+h+.035,m.frame)


def _east(g,m):
    p=_Plane(g,*_EL)
    # 东廊实测墙线 d=1.700，旧挑台最远 d=2.230，灰石门柱至 2.399。
    # 门头文字在 d=3.021，留出中央整块名字和原柱灯。
    for l,r,n in ((-13.86,-8.095,5),(8.095,16.55,7)):
        a,b=l+.47,r-.47
        _curtain(p,m,a,b,2.291,.508,7.064,n)
        for u,v in ((l,a-.045),(b+.045,r)):
            _coursed(p,m,u,v,1.754,2.567,.295,7.069,13,1,m.granite,.058)
        for z0,z1 in ((.315,.395),(3.701,3.896),(6.916,7.017)):
            p.box(a+.011,b-.011,1.769,2.254,z0,z1,m.head)
        p.box(a-.054,b+.054,1.732,2.248,.288,.372,m.granite)
    # 四面折回的灰石挑檐。中间与原楼名底衔接，避让全部字形。
    for l,r,n in ((-13.878,-8.404,4),(8.404,16.574,6)):
        _coursed(p,m,l,r,1.773,2.978,7.045,7.925,2,n,m.stone,.045)
        p.box(l,r,2.521,2.969,6.971,7.049,m.head)
    _coursed(p,m,-13.879,16.575,1.912,2.990,7.927,8.840,2,22,m.stone,.038)
    p.box(-13.83,16.54,1.839,1.917,8.333,8.473,m.head)
    p.box(-13.90,16.596,1.904,3.014,8.840,8.920,m.steel)
    p.box(-13.89,16.59,2.852,2.988,7.908,7.932,m.seam)
    _rail(p,m,-13.58,16.15,1.605,8.953,21)
    # 上层通长玻璃的金属窗套与下层门扇成组。原内门与门槛不动。
    for s in (-1,1):
        x=s*5.383
        p.box(x-.071,x+.071,1.972,2.421,4.274,7.035,m.frame)
        p.box(x-.041,x+.041,2.415,2.459,4.293,7.032,m.steel)
        a,b=sorted((s*6.189,s*8.044))
        _coursed(p,m,a,b,2.390,2.491,.271,7.035,13,1,m.granite,.055)
        # 原门侧窄灯保持露出，近平面回折到内侧。
        u,v=sorted((s*5.492,s*5.681))
        p.box(u,v,2.542,2.615,.274,3.887,m.frame)
    p.box(-5.422,5.422,1.964,2.403,6.896,7.043,m.head)
    p.box(-5.478,5.478,2.387,2.475,6.917,7.024,m.frame)
    # 深檐接现有雨篷。按实拍下皮做深色矩形板、浅色横向接缝与折边。
    p.box(-6.134,6.134,4.997,5.654,3.987,4.266,m.head)
    p.box(-6.157,6.157,5.638,5.704,3.964,4.289,m.frame)
    p.box(-6.143,6.143,5.685,5.727,4.246,4.304,m.steel)
    for j in range(6):
        x=-5.916+1.972*j
        p.box(x+.063,x+1.909,4.079,5.639,3.931,3.995,m.head)
    for j in range(7):
        x=-5.916+1.972*j
        p.box(x-.046,x+.046,4.811,5.652,3.909,3.991,m.steel)
    for x in (-6.112,6.112):
        p.box(x-.035,x+.035,2.575,5.638,3.881,4.014,m.frame)
    # A 楼下折回的 9.264 米短廊，接原退台，深灰石框读成两层通窗。
    a=_edge(g,(-91.50,-638.76),(-91.174,-629.502))
    _curtain(a,m,.527,8.713,.428,.621,7.509,7)
    for x in (.266,8.974):
        _coursed(a,m,x-.212,x+.212,.012,.617,.308,7.759,14,1,m.granite,.049)
    a.box(.481,8.760,.016,.391,.365,.530,m.granite)
    a.box(.471,8.771,.014,.390,3.720,3.943,m.head)
    _coursed(a,m,.043,9.209,.013,.694,7.553,8.526,2,7,m.stone,.043)


def _west(g,m):
    p=_Plane(g,*_EW)
    # 西侧保留既有开口节奏，实测窗台 d=1.461。层间重新做连续灰石腰带。
    for l,r,n in ((-11.253,-3.405,6),(3.405,17.174,10)):
        _coursed(p,m,l,r,1.003,1.378,.287,1.507,3,n,m.granite,.039)
        _coursed(p,m,l,r,1.004,1.404,3.661,5.509,4,n,m.granite,.048)
        for z in (1.493,5.490):
            p.box(l,r,1.353,1.514,z,z+.047,m.steel)
        for j in range(n+1):
            x=l+(r-l)*j/n
            for z in (1.664,5.684):
                p.box(x-.032,x+.032,1.127,1.282,z,z+1.601,m.frame)
    _coursed(p,m,-11.264,17.184,1.143,1.729,7.423,8.586,2,21,m.stone,.040)
    p.box(-11.22,17.11,1.036,1.148,8.052,8.182,m.head)
    p.box(-11.272,17.192,1.167,1.783,8.586,8.647,m.steel)
    p.box(-11.267,17.187,1.178,1.713,7.351,7.426,m.head)
    _rail(p,m,-11.107,16.971,.783,8.673,20)
    # 西廊门楣后缩，保持下方原牌和原灯。开口右边补与左边不等宽的石材折口。
    _coursed(p,m,-3.335,3.330,.990,1.413,3.986,5.511,3,5,m.granite,.043)
    _coursed(p,m,-3.255,-2.245,2.333,2.426,.291,3.311,6,1,m.granite,.050)
    _coursed(p,m,2.404,3.185,1.048,2.329,.292,3.311,6,1,m.granite,.050)
    for x in (-3.986,3.266):
        p.box(x-.066,x+.066,1.451,2.612,3.226,3.348,m.frame)
    p.box(-4.092,3.351,2.618,2.714,3.593,3.680,m.steel)
    p.box(-4.087,3.345,2.542,2.685,3.236,3.328,m.head)
    a=_edge(g,(-156.410,-661.012),(-155.610,-665.880))
    _curtain(a,m,.523,4.367,.416,.632,7.485,3)
    for x in (.265,4.632):
        _coursed(a,m,x-.209,x+.209,.010,.546,.314,7.562,13,1,m.granite,.044)
    a.box(.457,4.431,.015,.381,.402,.514,m.granite)
    a.box(.463,4.423,.019,.382,3.717,3.951,m.head)
    _coursed(a,m,.026,4.857,.022,.612,7.549,8.269,2,4,m.stone,.040)


def _folded(g,m):
    # 取原 obj_815 对应洞口的首跨、净宽和节距，分两段放样，保留原九层。
    for a,b,start,width,pitch,n in (
        ((-107.79,-650.14),(-91.50,-638.76),1.036,3.495,4.768,4),
        ((-91.50,-638.76),(-77.13,-628.70),.959,3.068,4.1853,4),
        ((-137.06,-659.78),(-107.79,-650.14),.901,2.750,3.7521,8)):
        p=_edge(g,a,b)
        for j in range(n):
            x=start+j*pitch
            for level in range(9):
                z=11.870+4.1045*level
                top=z+(2.524 if level>=4 else 2.709)
                # 白色深框外翻，宽跨分出较窄的固定侧窗。窄跨保留原窗扇。
                for y in (x-.079,x+width+.079):
                    p.box(y-.095,y+.095,-.026,.196,z-.062,top+.073,m.pale)
                p.box(x+.018,x+width-.018,-.023,.193,top-.019,top+.072,m.pale)
                if width>3.0 and j in (0,2):
                    y=x+width*.49
                    p.box(y-.113,y+.113,-.114,.196,z+.023,top-.015,m.pale)
                    p.box(y-.155,y+.155,-.165,-.105,z+.023,top-.015,m.side)
                p.box(x-.173,x+width+.173,-.008,.238,z-.093,z+.032,m.side)
    # 实拍折线内侧有一列很深的开口。保留原窗作后壁，逐层做侧壁、顶板与细栏杆。
    p=_edge(g,(-137.06,-659.78),(-107.79,-650.14))
    for j in range(9):
        z=11.870+4.1045*j
        h=2.524 if j>=4 else 2.709
        p.box(27.004,30.089,.192,1.021,z-.098,z+.060,m.pale)
        p.box(27.012,30.081,.190,1.019,z+h+.066,z+h+.180,m.pale)
        for x in (27.058,30.035):
            p.box(x-.055,x+.055,.185,1.018,z+.060,z+h+.067,m.pale)
        for x in (27.168,28.012,29.080,29.923):
            p.box(x-.019,x+.019,.843,.886,z+.048,z+.983,m.steel)
        for k in range(3):
            p.box(27.091,29.997,.835,.879,z+.238+.263*k,z+.261+.263*k,m.frame)
        p.tube((27.090,.861,z+.991),(30.0,.861,z+.991),.034,m.steel)


def _river(g,m):
    p=_Plane(g,*_EA)
    # A 座东端 V 形支承后方。石柱面对应实拍的横向阴缝，留出原门扇和暗廊。
    # 原门轴在塔座几何中心以右约 1.87 m。
    a=_edge(g,(-87.5,-626.7),(-99.2,-608.4))
    for j in (0,1,2,5,6):
        x=j*3.620
        l,r=max(.004,x-.356),min(21.715,x+.356)
        _coursed(a,m,l,r,.050,.302,.405,7.758,14,1,m.granite,.052)
    _coursed(a,m,.016,21.693,.051,.284,7.777,9.694,4,14,m.granite,.051)
    for j in (0,1,5):
        x=(j+.5)*3.620
        a.box(x-1.391,x+1.391,.171,.278,3.576,4.536,m.band)
        for z in (3.575,4.472):
            a.box(x-1.400,x+1.400,.271,.345,z,z+.064,m.frame)
    for s in (-1,1):
        x=s*2.061
        p.box(x-.084,x+.084,1.608,2.501,3.345,3.512,m.head)
    for l,r in ((-2.273,-.601),(.601,2.273)):
        p.box(l,r,2.486,2.567,3.408,3.502,m.steel)
    # 大挑空现有格栅只覆盖中部。向两侧收边，避开斜撑柱头。
    for l,r in ((-14.552,-2.008),(.232,12.898)):
        a.box(l+10.860,r+10.860,7.416,7.540,9.681,9.864,m.head)


def _gable(g,m):
    for a,b,offset in (((-72.35,-691.43),(-81.12,-668.20),.74),
                       ((-147.63,-693.99),(-139.32,-717.18),-1.25)):
        p=_edge(g,a,b)
        length=hypot(b[0]-a[0],b[1]-a[1])
        center=length*.5+offset
        # B 座三道竖窗外有宽浅色石边，深色层间板在窗后连成整道。
        for j in (-1,0,1):
            x=center+j*4.033
            for s in (-1,1):
                u=x+s*1.457
                p.box(u-.082,u+.082,.639,.856,4.689,24.902,m.pale)
                p.box(u-.053,u+.053,.475,.653,4.717,24.883,m.frame)
            for k in range(4):
                z=4.745+k*4.031+2.956
                p.box(x-1.356,x+1.356,.462,.602,z,z+.883,m.band)
                p.box(x-1.363,x+1.363,.585,.663,z+.869,z+.945,m.frame)
            p.box(x-1.370,x+1.370,.497,.861,4.545,4.690,m.side)
        for l,r in ((.024,center-5.608),(center+5.608,length-.026)):
            _coursed(p,m,l,r,.644,.788,4.710,24.977,22,max(2,round((r-l)/1.54)),m.pale,.016)
        _coursed(p,m,.021,length-.021,.675,.881,4.042,4.705,1,16,m.pale,.018)
        _coursed(p,m,.023,length-.023,.681,.878,24.979,25.457,1,16,m.pale,.018)
        p.box(.033,length-.033,.724,.880,3.921,4.046,m.side)


def decorate(s):
    group=col(s,_COLLECTION)
    m=_palette()
    for name,build,basis in (
        ('东廊石檐及双层侧窗',_east,'东广场外景与深檐照片，分缝和顶栏间距推演。'),
        ('西廊窗带与内折门廊',_west,'西廊保留原横窗和门位，灰石及细栏取同组建筑语汇。'),
        ('主楼折角深窗与白框',_folded,'九排窗沿原折翼洞口，凹口以外伸边框近似。'),
        ('河畔架空层灰石窗墙',_river,'保留斜撑、刻石和原门，补深檐下的柱面与窗间板。'),
        ('南楼三竖窗石材山墙',_gable,'东端按实验室外景，西端沿既有轴网类推。')):
        if s.objects.get(_PREFIX+name) is None:
            g=Craft()
            build(g,m)
            g.save(group,_PREFIX+name,basis)
