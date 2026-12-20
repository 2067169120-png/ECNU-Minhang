"""闵行教师之家及五组青年教师公寓，接在 R11 civic / residence 之后。"""
from studio import *
from math import atan2, hypot, sin, cos, pi
from types import SimpleNamespace


_PREFIX = 'R12·hotel·'
_NORTH = ((646.35,227.30),(597.88,238.66))
_BOOK = ((634.85,181.84),(680.35,186.49))
_END = ((631.56,188.05),(634.85,181.84))

# 依 build[15:20] 排列。世界坐标，原模型南、北窗跨数，入口所在边，
# 入口轴线，入口面楼梯窗所在跨，南面实栏阳台所在跨，原中门雨棚类型。
_FLATS = (
    ('十三至十五', ((690.50,225.55),(735.88,226.92),(736.34,235.12),(690.50,236.04)),
     (13,12), 2, (7.642,22.925,38.208), (1,6,9,10), (0,3,6,9,12), False),
    ('十至十二', ((747.34,227.83),(795.48,227.83),(796.40,239.69),(748.72,239.23)),
     (13,12), 0, (8.023,24.070,40.117), (2,5,6,10,11), (0,3,9,12), True),
    ('七至九', ((812.90,231.93),(853.70,237.86),(851.40,248.81),(811.06,242.43)),
     (12,11), 0, (6.871,20.614,34.357), (1,2,5,10), (0,3,6,9), False),
    ('一至三', ((795.48,203.65),(839.03,208.67),(837.20,217.34),(793.65,211.86)),
     (12,12), 2, (7.316,21.947,36.578), (1,6,9,10), (0,3,6,9), False),
    ('四至六', ((731.76,193.62),(775.77,200.01),(773.93,209.59),(731.30,202.74)),
     (12,11), 0, (7.412,22.236,37.060), (1,2,5,10), (0,3,6,9), True),
)


def _palette():
    return SimpleNamespace(
        ivory=mat(_PREFIX+'象牙白窗套','ede9dc',.74,grain=4.8),
        sand=mat(_PREFIX+'米砂门膀','d4c2a6',.79,grain=6.8),
        stone=mat(_PREFIX+'灰米滴水','c5bcb0',.79,grain=8.2),
        dark=mat(_PREFIX+'深褐铝框','59483d',.38,.45),
        olive=mat(_PREFIX+'橄榄灰铝框','626354',.39,.41),
        rail=mat(_PREFIX+'拉丝不锈钢','b3b3a9',.31,.68),
        silver=mat(_PREFIX+'雾银窗框','b9c4c2',.32,.52),
        oak=mat(_PREFIX+'栗褐遮阳板','784f39',.58,.18,grain=7.1),
        edge=mat(_PREFIX+'深棕折边','533f34',.46,.38),
        glaze=mat(_PREFIX+'外启扇玻璃','638494',.22,.27),
        linen=mat(_PREFIX+'亚麻卷帘','b5ab98',.81),
        blind=mat(_PREFIX+'背光卷帘','958d7d',.8),
        wood=mat(_PREFIX+'书架浅木','ad865f',.56,grain=5.7),
        pages=mat(_PREFIX+'书脊暖白','d3cab0',.7),
        blue=mat(_PREFIX+'书脊靛蓝','455863',.73),
        rust=mat(_PREFIX+'书脊陶红','945d4b',.69),
    )


class _Wall:
    """沿 R11 墙轴向右，进深向室外，标高自地面计，均为米。"""
    def __init__(self,g,ends):
        self.g=g
        (self.x,self.y),(x,y)=ends
        self.length=hypot(x-self.x,y-self.y)
        self.u,self.v=(x-self.x)/self.length,(y-self.y)/self.length
        self.angle=atan2(self.v,self.u)

    def p(self,x,d,z):
        return self.x+x*self.u+d*self.v, self.y+x*self.v-d*self.u, z

    def block(self,x,y,z,w,d,h,m):
        self.g.box(self.p(x,y,z),w,d,h,self.angle,m)

    def beam(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def pane(self,x,y,z,w,h,m):
        a,b=x-w/2,x+w/2
        self.g.face([self.p(a,y,z),self.p(b,y,z),self.p(b,y,z+h),self.p(a,y,z+h)],m)


def _casement(q,x,d,z,w,h,throw,m):
    """局部上悬扇。保留原玻璃作为内侧暗面，侧边从上铰点向外张开。"""
    a,b=x-w/2,x+w/2
    if throw:
        q.g.face([q.p(a,d+throw,z),q.p(b,d+throw,z),
                  q.p(b,d,z+h),q.p(a,d,z+h)],m.glaze)
        for t in (a,b):
            q.beam((t,d+throw,z),(t,d,z+h),.034,.046,m.silver)
        q.block(x,d+throw,z-.017,w+.031,.053,.042,m.silver)
    else:
        for t in (a,b):
            q.pane(t,d+.006,z,.031,h,m.silver)
        q.pane(x,d+.007,z,w,.037,m.silver)
        q.g.face([q.p(a,d-.033,z),q.p(b,d-.033,z),
                  q.p(b,d+.007,z),q.p(a,d+.007,z)],m.silver)
    q.block(x,d-.008,z+h-.013,w+.025,.062,.033,m.silver)


def _book_windows(front,end,m):
    # 美慧树圆墙旁的四大格、八小扇和腰窗。原长窗分隔位置取 civic._book。
    for row in range(3):
        z=.59+3.881*row
        for i in range(8):
            x=3.034+(i-3.5)*.581
            if (row,i) in ((0,4),(1,3),(2,6)):
                _casement(end,x,.548,z+.72,.491,.856,.198,m)
            else:
                end.pane(x,.552,z+.741,.51,.024,m.silver)
        # 深色外止口约束两边四联窗，避开原横向压带。
        for s in (-1,1):
            end.block(3.034+s*2.349,.513,z,.036,.106,3.192,m.edge)
    for row,z in enumerate((4.314,8.184)):
        for i in range(3):
            mid=4.812+4.109*i
            front.block(mid,.562,z+2.104,3.86,.054,.041,m.silver)
            for j in range(4):
                x=mid+(j-1.5)*.965
                for side in (-1,1):
                    leaf=i*8+2*j+(side+1)//2
                    # 入门的黄色弧罩在首排窗的下部，开启扇避开弧罩。
                    gap=.229 if (row,leaf) in ((0,15),(0,20),(1,4),(1,17)) else 0.
                    _casement(front,x+.234*side,.566,z+1.038,.411,1.025,gap,m)
    # 原弧形侧墙 16 段，上沿双金属栏沿同一半径收口。
    def node_at(i,z):
        a=i*pi/32
        return 1.325-1.485*cos(a),-.788+1.485*sin(a),z
    for i in range(16):
        for z in (11.936,12.116):
            front.beam(node_at(i,z),node_at(i+1,z),.034,.031,m.rail)
    for i in range(0,17,4):
        front.beam(node_at(i,11.852),node_at(i,12.129),.032,.032,m.rail)
    for s in (-1,1):
        end.block(3.034+s*2.355,.483,.545,.083,.081,.095,m.stone)


def _screen(q,m):
    # 校方仰视图：近端长窗下方的通透条带，远端另有两层高的褐色遮阳屏。
    # 用既有六道低百叶作下沿，上部屏只对准右侧三跨。分层支座落回实体墙。
    for i in range(17):
        x=9.117+i*1.145
        q.block(x,.652,3.972,.042,.068,.814,m.silver)
        q.block(x,.342,3.957,.086,.69,.064,m.edge)
    q.block(18.296,.637,4.773,18.484,.112,.058,m.silver)
    q.block(18.296,.428,3.843,18.59,.87,.097,m.ivory)
    q.block(18.296,.846,3.876,18.61,.082,.083,m.stone)
    # 左边框贴合 R11 绘本馆长窗终点。梁底与开扇留出净距。
    x0,x1=18.811,31.116
    for level in (4.556,7.963,11.777):
        for i in range(7):
            x=x0+(x1-x0)*i/6
            q.block(x,.584,level,.096,1.18,.098,m.edge)
        q.block((x0+x1)/2,1.118,level,x1-x0+.177,.144,.119,m.edge)
    for i in range(13):
        x=x0+(x1-x0)*i/12
        q.block(x,1.172,4.573,.066,.164,7.326,m.edge)
    for x in (x0,x1):
        q.block(x,.326,4.623,.074,.078,7.203,m.edge)
    for start,stop,n in ((4.764,7.895,20),(8.131,11.739,23)):
        for i in range(n):
            z=start+(stop-start)*(i+.5)/n
            q.block((x0+x1)/2,1.246,z,x1-x0+.135,.188,.061,m.oak)
            for x in (x0,x1):
                q.block(x,.765,z+.004,.064,.94,.053,m.oak)
    # 相邻客房原为一整块玻璃，接原框中挺，留出下亮。
    for i in (8,9,10):
        x=2.37+4.1*i
        for level in range(3):
            z=.86+3.9*level
            q.block(x,.134,z+.668,3.052,.065,.043,m.silver)
            for side in (-1,1):
                q.block(x+side*.758,.139,z,.046,.067,2.305,m.silver)


def _reading(q,m):
    # 北门通高书窗。原玻璃并不透明，用玻璃与金属压条间约 15 mm 表示帘与书影。
    for side in (-1,1):
        for i in range(3):
            mid=24.892+side*13.984+(i-1)*4.099
            for j in range(4):
                x=mid+(j-1.5)*3.877/4
                bottom=(4.67,4.41,4.82,5.01,4.21)[(i*3+j+side)%5]
                q.pane(x,.466,bottom,.894,7.28-bottom,m.linen if j%3 else m.blind)
                q.block(x,.477,bottom-.035,.932,.048,.051,m.silver)
            for row in range(2):
                height=1.002+row*.496
                q.block(mid,.499,height,3.633,.086,.056,m.wood)
                for j in range(6):
                    x=mid+(j-2.5)*.591
                    for slot in range(4):
                        n=i+row*3+j*7+slot+side
                        book=(m.pages,m.blue,m.pages,m.wood,m.rust,m.pages)[n%6]
                        q.pane(x+(slot-1.5)*.111,.469,height+.054,.101,.264+.031*(n%5),book)
            # 靠内侧的高窗留出无书脊的上半段，木色竖格由旧楼体提供。
            q.block(mid,.496,2.011,3.648,.083,.052,m.wood)
    # 在原门牌两侧的金属檐头收口，不占雨棚下净空。
    for sign in (-1,1):
        q.block(24.892+sign*6.591,2.328,3.831,.111,4.286,.219,m.edge)
        q.block(24.892+sign*6.599,2.362,4.050,.125,4.36,.048,m.silver)


def _hotel(c,m):
    g=Craft()
    _reading(_Wall(g,_NORTH),m)
    g.save(c,_PREFIX+'教师之家·北廊阅览窗','沿原北门雨棚与入口，书影和卷帘参考闵行研创空间室内照。')
    g=Craft()
    front=_Wall(g,_BOOK)
    _book_windows(front,_Wall(g,_END),m)
    _screen(front,m)
    g.save(c,_PREFIX+'教师之家·绘本馆窗扇与遮阳屏','校方绘本馆实景，南翼方位及三跨遮阳屏范围为推演。')

def _entry(q,x,mid,truss,metal,m):
    # 三个单元分别对齐原门心。中门两种雨棚深度不同，门禁、灯和原组号留在原位。
    half=1.875 if mid else 1.475
    depth=1.21 if truss else 1.028
    z=3.174 if truss else 3.222
    for s in (-1,1):
        jamb=x+s*(half+(.188 if truss else .112))
        # 门膀外侧收边在坡道扶手上方，端面退于门禁后方。
        q.block(jamb,.216,1.529,.106,.448,z-1.508,m.sand)
        q.block(jamb,.453,1.576,.058,.042,z-1.574,metal)
        q.block(jamb,.495,z-.141,.113,.589,.146,m.ivory)
        q.block(x+s*(half+.163),depth*.492,z+.085,.066,depth+.016,.099,metal)
    # 原门牌在雨棚前缘中心，只补檐上防水边和两旁短线脚。
    q.block(x,depth*.435,z+(.153 if truss else .202),2*half+.342,.893*depth,.048,m.stone)
    for s in (-1,1):
        w=half-.99 if mid else half-.125
        q.block(x+s*(half+.163-w/2),depth+.043,z+.009,w,.078,.046,m.rail)


def _stairs(q,x,step,metal,m):
    # 楼梯窗核心在原墙外 0.748 m，原有横档在净高 53.5%。
    half=.557*step/2
    for f in range(1,5):
        z=.45+3.42*f
        bot=z+.319
        for s in (-1,1):
            q.block(x+s*(half+.088),.827,bot,.118,.226,2.795,m.sand)
            q.block(x+s*(half+.039),.908,bot+.024,.042,.083,2.738,metal)
        q.block(x,.822,z+3.104,2*half+.331,.269,.089,m.ivory)
        # 原窗台托住矮护栏，横档两端收至回边，不覆盖下部整片玻璃。
        q.block(x,.886,z+.977,2*half+.15,.051,.044,metal)
        for s in (-1,0,1):
            q.block(x+s*half*.762,.878,z+.291,.033,.056,.709,m.rail)
        q.block(x,.888,z+.575,2*half+.098,.035,.03,m.rail)


def _balconies(q,x,step,metal,m):
    # 仅跟随已存在的实栏，原栏顶距本层基准 0.812 m。
    half=(step-.212)/2
    for f in range(1,5):
        z=.45+3.42*f
        q.block(x,.901,z+1.097,2*half-.052,.058,.051,metal)
        for side in (-1,0,1):
            q.block(x+side*(half-.061),.903,z+.805,.044,.043,.307,m.rail)
        q.block(x,.904,z+.948,2*half-.12,.039,.027,m.rail)
        # 在实栏上做内退的一道浅色压线和分块，留出旧栏面。
        q.block(x,.975,z+.128,2*half-.146,.052,.057,m.stone)
        for side in (-1,1):
            q.block(x+side*(half-.103),.974,z+.155,.062,.04,.58,m.ivory)
        # 原晾杆和机位不动，贴前柱内面加挑板下翻边。
        q.block(x,.794,z+2.501,2*half-.095,.093,.079,m.ivory)


def _bay(q,x,step,metal,m):
    # 原凸窗有三联正面及两片侧窗，保留侧面采光。
    w=min(step-.392,2.875)
    for f in range(1,5):
        z=.45+3.42*f
        for sign in (-1,1):
            q.block(x+sign*(w/2+.071),.544,z+.594,.101,.184,1.884,m.ivory)
        # 侧向开启缝与下亮窗限位件。接原三联窗内侧，保留顶亮横梃。
        q.block(x,.564,z+1.107,w+.046,.071,.047,metal)
        q.pane(x,.534,z+.742,w-.122,.356,m.glaze if f%2 else m.blind)
        q.pane(x,.538,z+.766,w-.055,.021,m.stone)


def _apartments(c,m):
    for name,points,counts,entry,axes,stairs,balconies,truss in _FLATS:
        g=Craft()
        metal=m.olive if name in ('四至六','七至九') else m.dark
        south=_Wall(g,points[:2])
        north=_Wall(g,points[2:])
        hall=north if entry==2 else south
        for i,x in enumerate(axes):
            _entry(hall,x,i==1,i==1 and truss,metal,m)
        for j,(q,count) in enumerate(zip((south,north),counts)):
            step=(q.length-.92)/count
            for i in range(count):
                x=.46+step*(i+.5)
                if 2*j==entry and i in stairs:
                    _stairs(q,x,step,metal,m)
                elif j==0 and i in balconies:
                    _balconies(q,x,step,metal,m)
                elif i%3==1 or (j==1 and i%3==2):
                    _bay(q,x,step,metal,m)
        g.save(c,_PREFIX+'青教'+name+'号·单元门与层窗',
               '沿五层公寓原有门、凸窗、楼梯窗和实栏阳台逐跨适配，局部构造推演。')


def decorate(s):
    """只增设本区网格。供主场景组装时调用一次。"""
    c=col(s,'R12·hotel·教师之家与青年教师公寓')
    m=_palette()
    _hotel(c,m)
    _apartments(c,m)
