"""闵行信息楼与数统楼群。按各独立楼体的墙面坐标增补，保留原有门组和通道。"""
from studio import *
import math

_BASE='R12·stats·'
_GROUP=_BASE+'信息楼、数统楼、数统南楼'
_NOTE='闵行信息楼与数统楼群外观。校图和公开影像校对楼位，构件分格按已有墙面推演。'

# Directed from left to right as seen outside. Footprint vertices use world north.
_INFO=((-145.61,-469.40),(-97.42,-468.59))
_INORTH=((-45.17,-386.97),(-86.86,-413.64))
_EAST=((-73.24,-332.63),(-74.87,-317.27))
# Actual upper window centre pitch, first and last margins, from the R11 mesh.
# The shared edge (-125.21,-337.21) / (-120.61,-335.32) is never traversed.
_MATH_N=(
    ((-116.28,-318.08),(-151.47,-328.05),11,.846,3.697),
    ((-74.87,-317.27),(-97.88,-324.55),7,.849,3.747))
_MATH_S=(
    ((-120.61,-335.32),(-91.37,-338.55),9,.842,3.618),
    ((-91.37,-338.55),(-73.24,-332.63),6,.833,3.463),
    ((-162.57,-339.90),(-136.85,-340.98),8,.838,3.553))
_SOUTH_MAIN=(
    ((-136.04,-380.84),(-111.95,-366.57),8,.890,3.397),
    ((-111.95,-366.57),(-85.96,-366.03),7,.916,3.569),
    ((-83.79,-369.80),(-61.33,-362.26),6,.944,3.755))
_SOUTH_COURT=(
    ((-85.69,-355.25),(-111.95,-353.91),7,.922,3.606),
    ((-117.63,-356.06),(-139.83,-370.61),7,.926,3.637))


class _Face:
    def __init__(self,g,a,b):
        self.a=a
        self.g=g
        self.length=math.dist(a,b)
        self.angle=atan2(b[1]-a[1],b[0]-a[0])

    def at(self,x,d,z):
        return pt(self.a,self.angle,x,-d,z)

    def block(self,l,r,back,front,z,h,m):
        assert l<r and back<front and z<h
        self.g.box(self.at((l+r)/2,(back+front)/2,z),r-l,front-back,h-z,self.angle,m)

    def pane(self,l,r,z,h,d0,d1,m):
        self.g.face([self.at(l,d0,z),self.at(r,d0,z),
                     self.at(r,d1,h),self.at(l,d1,h)],m)

    def strut(self,a,b,w,h,m):
        self.g.beam(self.at(*a),self.at(*b),w,h,m)


class _Palette:
    def __init__(self):
        def make(name,colour,rough=.56,metal=.0,grain=0.):
            return mat(_BASE+name,colour,rough,metal,grain=grain)
        self.edge=make('银灰压条','a3acaf',.36,.58)
        self.gasket=make('玻璃嵌条','293e44',.41,.35)
        self.ice=make('信息楼冷白铝板','d2d9de',.41,.24)
        self.reveal=make('信息楼深窗侧板','7c909a',.48,.27)
        self.top=make('信息楼上亮玻璃','7a9da9',.226,.38)
        self.sill=make('信息楼映天玻璃','597c88',.20,.38)
        self.ink=make('檐下深钢','3e4b4a',.37,.56)
        self.visor=make('挑棚浅青夹胶玻璃','9aafaa',.31,.24)
        self.shade=make('挑棚灰绿夹胶玻璃','697e78',.25,.28)
        self.olive=make('橄榄灰窗间板','829287',.60,.09)
        self.math=make('数统楼青灰金属边','486665',.39,.43)
        self.chalk=make('数统楼细砂石','d4d2c1',.72,grain=13.)
        self.moss=make('采光厅灰绿玻璃','5b827f',.21,.33)
        self.cyan=make('采光厅浅青玻璃','72918e',.20,.35)
        self.back=make('院面灰绿窗槛','667c70',.49,.21)
        self.recess=make('院侧深色窗洞','435953',.55,.17)
        self.lime=make('南楼浅米窗套','ddd7c5',.66,grain=10.)
        self.buff=make('南楼暖灰窗间板','b9ac98',.67,grain=14.)
        self.bronze=make('南楼褐色铝框','80654e',.42,.45)
        self.gold=make('南楼香槟侧边','ac967b',.40,.45)
        self.sky=make('南楼浅灰绿玻璃','698779',.23,.32)


def _info_front(g,m):
    # The punched lights, including the outward tilted opening leaves, are
    # retained. Build white board returns behind the black perimeter frames.
    f=_Face(g,*_INFO)
    pitch=f.length/23
    for j in range(23):
        x=(j+.5)*pitch
        for k in range(3):
            z=4.965+4.157*k
            for side in (-1,1):
                a=x+side*.648
                f.block(a-.026,a+.026,.30693,.490,z+.038,z+2.7657,m.ice)
                a=x+side*.580
                f.block(a-.024,a+.024,.30705,.408,z+.034,z+2.736,m.reveal)
            # Horizontal stone header with a dark, recessed underside.
            f.block(x-.673,x+.673,.32096,.508,z+2.766,z+2.826,m.ice)
            f.block(x-.462,x+.462,.37094,.384,z+2.139,z+2.576,
                    m.top if (j//3+k)%3 else m.sill)
            f.block(x-.454,x+.454,.37094,.384,z+.052,z+.853,
                    m.sill if (j//4+k)%3 else m.top)
            # Retain the old sash opening pattern rather than clipping inclined plates.
            if (j+2*k)%7 not in (0,3) or j in (0,22):
                f.block(x-.468,x+.468,.37094,.381,z+.951,z+2.013,
                        m.sill if (j//2+k)%5 else m.top)
    # A slight return to the top of each panel produces the narrow shadow
    # below the lintel without thickening any of the open leaves.
    for j in range(23):
        x=(j+.5)*pitch
        for k in range(3):
            z=4.965+4.157*k
            f.block(x-.601,x+.601,.5084,.628,z+2.771,z+2.815,m.reveal)
    # A fine folded cap above the last tier unifies the existing panel joints.
    f.block(.14,f.length-.14,.5524,.698,16.654,16.740,m.edge)
    f.block(.14,f.length-.14,.5524,.731,16.742,16.781,m.ice)


def _info_entrance(g,m):
    # Existing sign is off the centre of the main south wall. Use its own
    # original portal centre; no text, door or upright is re-authored here.
    south=_Face(g,*_INFO)
    u=math.dist(_INFO[0],(-118.0155,-468.9362))
    for k in range(-10,10):
        # Deep ribs and light wells seen from beneath the steel canopy.
        x=u+k
        south.block(x+.082,x+.918,1.204,3.406,3.678,3.7106,
                    m.visor if k%2 else m.shade)
        south.block(x+.084,x+.916,3.414,3.902,3.664,3.7106,m.shade)
        if abs(k) not in (6,10):
            south.block(x-.046,x+.046,1.766,3.344,3.418,3.54065,m.ink)
            south.block(x-.069,x+.069,1.766,3.344,3.392,3.4176,m.edge)
    for k in range(-9,10,2):
        x=u+k+.5
        # The end shoe sits on the underside, behind the unchanged gold name.
        south.g.tube(south.at(x,3.617,3.627),south.at(x,3.617,3.6636),.038,m.edge,8)
    # Split fixed glazing either side of the opening into upper and lower
    # reflection zones. The original frosted strip is left completely clear.
    for sign in (-1,1):
        for j in range(4):
            x=u+sign*(6.401+j*1.024)
            south.block(x-.433,x+.433,1.1104,1.135,.389,1.123,m.ink)
            south.block(x-.433,x+.433,1.1104,1.133,1.401,3.231,
                        m.shade if j%3 else m.visor)
            south.block(x-.435,x+.435,1.1104,1.142,1.139,1.186,m.gasket)


def _info_back(g,m):
    # The diagonal rear wing faces the access road between the buildings.
    # Its 24 double lights match the original glazing and not the front grid.
    f=_Face(g,*_INORTH)
    d=(f.length-.076)/24
    for k in range(3):
        z=4.683+k*4.21
        for bay in range(6):
            l=.038+bay*d*4
            r=l+4*d
            f.block(l+.1,r-.1,.7644,1.113,z+3.176,z+3.332,m.ice)
            f.block(l+.1,r-.1,1.1134,1.131,z+3.178,z+3.224,m.reveal)
            f.pane(l+.12,r-.12,z+3.2244,z+3.314,1.131,1.1134,m.edge)
            f.strut((l+.12,1.094,z+3.156),(r-.12,1.094,z+3.156),.034,.039,m.reveal)
            # Vertical blade at the start of a four-window run.
            f.block(l-.058,l+.058,.8901,1.059,z-.373,z+3.174,m.reveal)
            f.block(l-.057,l+.057,1.0594,1.088,z-.367,z+3.166,m.ice)
        for j in range(24):
            x=.038+(j+.5)*d
            for sign in (-1,1):
                centre=x+sign*.480
                f.block(centre-.404,centre+.404,.58292,.607,z+1.958,z+2.519,
                        m.top if (j//4+k)%3 else m.sill)
            f.block(x-.843,x+.843,.74994,.797,z+.125,z+.192,m.edge)


def _math_foyer(g,m):
    f=_Face(g,*_EAST)
    x=f.length/2
    # Alternate shallow panels follow the six existing half-levels of the
    # central well. Slim standing caps turn them into three full-height bays.
    for k in range(6):
        z=4.261+k*2.071
        for j in range(7):
            c=x+(j-3)*1.128
            f.block(c-.488,c+.488,.71994,.743,z+.081,z+1.917,
                    m.moss if (j+k//2)%4 else m.cyan)
        f.block(x-3.977,x+3.977,.901,1.108,z-.061,z+.052,m.math)
    for j in (-3,-1,1,3):
        c=x+j*1.128-.563
        for k in range(6):
            bottom=4.261+2.071*k
            f.block(c-.033,c+.033,.9004,1.112,bottom+.053,min(bottom+2.009,16.5725),m.chalk)
    # Side reveals beside the clear glazed centre.
    for sign in (-1,1):
        for u in (4.217,7.492):
            c=x+sign*u
            f.block(c-.113,c+.113,.7901,1.201,4.241,16.559,m.chalk)
            f.block(c-.079,c+.079,1.2014,1.232,4.251,16.538,m.olive)
        for row in range(3):
            z=5.071+row*4.261
            c=x+sign*5.954
            f.block(c-1.243,c+1.243,.5301,.854,z-.046,z+.025,m.math)
    # Depth above the east entrance. Keep the lettering at the front free.
    for k in range(-3,3):
        u=x+(k+.5)*1.101
        f.block(u-.473,u+.473,.822,3.119,3.688,3.8515,m.shade)


def _math_fold(g,m):
    # Window strips toward the north and quieter, grouped reveals toward
    # the inner court share the actual outgoing angles of the two wings.
    for north,lines in ((True,_MATH_N),(False,_MATH_S)):
        for a,b,n,begin,end in lines:
            f=_Face(g,a,b)
            step=(f.length-2*begin-(end-begin))/(n-1)
            for row in (1,2,3):
                z=1.769+4.32*row
                if north:
                    f.block(.232,f.length-.232,.6321,1.007,z+2.028,z+2.145,m.chalk)
                    f.block(.233,f.length-.233,.6321,.899,z+2.146,z+2.156,m.math)
                    f.block(.318,f.length-.318,.5791,.669,z-.748,z-.671,m.olive)
                for j in range(n):
                    lo=begin+j*step
                    hi=end+j*step
                    # Across each bay the old low sill runs to +0.5305 m.
                    f.block(lo-.115,hi+.115,.53095,.673 if north else .713,
                            z-.101,z-.044,m.math if north else m.chalk)
                    f.block(lo-.062,hi+.062,.29445,.472,z+1.738,z+1.812,
                            m.olive if north else m.math)
                    # Recessed green transoms and shadowed cheeks retain the
                    # thin original posts on both sides of the court.
                    w=hi-lo
                    for start,stop in ((.035,.247),(.317,.553),(.634,.716),(.807,.965)):
                        f.block(lo+w*start,lo+w*stop,.2315,.258,z+1.318,z+1.72755,
                                m.moss if north else m.cyan)
                    if north:
                        f.block(lo-.061,hi+.061,.4724,.551,z+1.740,z+1.784,m.edge)
                    elif j%2==0:
                        # The inward side has paired vertical reveals aligned
                        # to the side of every other window.
                        c=lo-.065
                        f.block(c-.018,c+.018,.29445,.553,z+.015,z+1.731,m.recess)
                        f.block(c-.017,c+.017,.5534,.584,z+.021,z+1.71,m.olive)


def _southern(g,m):
    # The southern wing has taller openings than the north building. Folded
    # stone hoods pair with the warm side return only on its sunward side.
    for main,lines in ((True,_SOUTH_MAIN),(False,_SOUTH_COURT)):
        for a,b,n,begin,end in lines:
            f=_Face(g,a,b)
            pitch=(f.length-begin-end)/(n-1)
            for k in (1,2,3):
                z=1.668+4.2*k
                for j in range(n):
                    l=begin+j*pitch
                    r=end+j*pitch
                    side=l-.063 if j%2==0 else r+.063
                    f.block(l-.075,r+.075,.29445,.842 if main else .594,
                            z+1.978,z+2.054,m.lime if main else m.buff)
                    f.block(l-.075,r+.075,.8425 if main else .5945,.869 if main else .629,
                            z+1.980,z+2.026,m.bronze if main else m.back)
                    f.block(side-.018,side+.018,.29445,.779 if main else .431,
                            z+.022,z+1.976,m.buff if main else m.back)
                    count=3 if main and n==6 else 2
                    for pos in range(count):
                        left=l+(r-l)*pos/count+.092
                        right=l+(r-l)*(pos+1)/count-.092
                        f.block(left,right,.2315,.258,z+1.504,z+1.97355,
                                m.sky if main else m.moss)
                    f.block(l-.113,r+.113,.53095,.715 if main else .603,z-.102,z-.041,
                            m.gold if main else m.lime)
                if main:
                    f.block(.276,f.length-.276,.5951,.825,k*4.2+.146,k*4.2+.259,m.lime)
            if main:
                f.block(.26,f.length-.26,.5521,.789,16.635,16.731,m.bronze)


def _south_turn(g,m):
    # The stair at the north-facing return is separate from the narrow joint
    # between the two footprints. Existing bronze uprights stay in position.
    f=_Face(g,(-67.28,-345.28),(-75.94,-347.18))
    x=f.length/2
    for row in range(8):
        z=.86+1.865*row
        for j in range(3):
            c=x+(j-1)*4.184/3
            f.block(c-.598,c+.598,.46793,.486,z+.055,z+1.482,
                    m.sky if (row+j)%3 else m.moss)
        for j in range(-3,3):
            f.block(x+j*.623+.054,x+(j+1)*.623-.054,.63493,.898,z-.045,z+.025,m.gold)
    for j in (-2,-1,0,1,2):
        c=x+j*.623
        f.block(c-.047,c+.047,.9824,1.127,.675,15.828,m.bronze)
    # The north court reads as several grouped half-landings rather than
    # another copy of the long south window band.
    for j in (-3,3):
        c=x+j*.623
        f.block(c-.042,c+.042,.9824,1.061,.674,15.824,m.gold)
    # A narrow metal return at the sheltered entrance.
    f=_Face(g,*_SOUTH_MAIN[0][:2])
    x=f.length*.5
    for sign in (-1,1):
        for k in range(3):
            u=x+sign*(.615+k*1.116)
            f.block(u-.477,u+.477,.799,1.685,3.662,3.71755,m.buff)


def decorate(s):
    old=s.collection.children.get(_GROUP)
    if old is not None:
        if old.get('完成'):
            return old
        raise RuntimeError('信息与数统独立集合已存在且未完成')
    c=col(s,_GROUP)
    style=_Palette()
    total=0
    for title,draw in (('信息楼南翼分格与窄窗',_info_front),
                       ('信息楼门廊钢肋与侧窗',_info_entrance),
                       ('信息楼北翼斜向长窗',_info_back),
                       ('数统楼东端双层窗格',_math_foyer),
                       ('数统楼折翼窗带与庭院面',_math_fold),
                       ('数统南楼向阳窗套与院面',_southern),
                       ('数统南楼转角梯窗与门檐',_south_turn)):
        g=Craft()
        draw(g,style)
        total+=len(g.f)
        g.save(c,_BASE+title,_NOTE)
    c['新增三角面']=total
    c['说明']=_NOTE
    c['完成']=True
    return c
