"""闵行东区研一至研九。坐标取自 R11 实体外墙，米制，世界 Y 向北。"""
from studio import *
from math import atan2, hypot
from types import SimpleNamespace


_PREFIX = 'R12·grad1·'
# 每条阳台记录为墙段、现有开间数、门轴、门厅全宽。
# 楼号，层数，原墙脚折点，阳台，端墙（+1 朝末端续挑，-1 朝首端）。
# 端墙与阳台同一索引系。六个体量对应 campus_r11.build[1:7]。
_GROUPS = (
    ('一二', 6, ((581.6492,411.891), (579.0995,435.4282), (660.9496,447.5098),
                (660.333,458.5501), (566.146,445.2526), (572.4706,410.6647)),
     ((0,6,11.15,4.5), (1,23,47.5,5.2)), ((5,1), (2,-1))),
    ('三四', 6, ((669.0944,460.519), (675.4014,424.0313), (686.5013,425.8716),
                (681.3792,451.3314), (766.4383,461.5238), (765.2148,472.5452)),
     ((2,7,11.,4.7), (3,23,48.,5.25)), ((1,1), (4,-1))),
    ('五六', 6, ((772.0206,476.4298), (777.7173,439.936), (792.0114,441.1604),
                (788.8136,464.0547), (868.12,476.789), (868.12,489.0806)),
     ((2,6,9.,4.8), (3,22,48.,5.35)), ((1,1), (4,-1))),
    ('七', 6, ((597.3996,397.3051), (654.9388,405.5764), (659.498,381.6202),
              (585.3135,372.0882), (587.1827,356.5992), (673.0758,369.2663),
              (664.1981,419.7448), (594.2983,410.2532)),
     ((0,16,None,0), (4,24,59.,5.8), (5,14,None,0)), ((7,1), (3,1))),
    ('八', 6, ((698.4864,425.5223), (700.3498,411.9451), (759.1736,419.5843),
              (763.083,396.2606), (691.4679,386.7099), (693.3178,373.7702),
              (774.743,386.4357), (767.7716,435.6417)),
     ((1,16,None,0), (5,23,46.,5.8), (6,14,None,0)), ((0,1), (4,1))),
    ('九', 5, ((802.0674,442.7071), (803.3,429.1098), (861.4776,434.8486),
              (864.7394,413.4432), (791.8524,402.6237), (794.3341,387.7724),
              (878.9644,397.9033), (871.9887,451.5554)),
     ((1,15,None,0), (5,23,59.,5.65), (6,14,None,0)), ((0,1), (4,1))),
)


def _palette():
    return SimpleNamespace(
        chalk=mat(_PREFIX+'象牙白抹面', 'eee9dc', .77, grain=4.1),
        lime=mat(_PREFIX+'米白挑梁', 'e3daca', .74, grain=3.7),
        wash=mat(_PREFIX+'石灰色压顶', 'c2b9a9', .73, grain=9.),
        clay=mat(_PREFIX+'陶粉转墙', 'b87262', .79, grain=4.),
        brick=mat(_PREFIX+'红褐面砖', 'a05e50', .8, grain=6.2),
        joint=mat(_PREFIX+'砖色灰缝', 'bf8873', .83),
        trim=mat(_PREFIX+'褐色窗框', '625247', .45, .4),
        glass=mat(_PREFIX+'上悬窗玻璃', '59727a', .23, .23),
        edge=mat(_PREFIX+'缎面不锈钢', 'cabfb1', .31, .72),
        milk=mat(_PREFIX+'浅灰水斗', 'e0ddd2', .55),
    )


class _Wall:
    """x 沿墙，y 朝外，z 自地面算起。"""
    def __init__(self, g, a, b):
        self.g = g
        self.x, self.y = a
        dx, dy = b[0]-a[0], b[1]-a[1]
        self.length = hypot(dx, dy)
        self.u, self.v = dx/self.length, dy/self.length
        self.angle = atan2(dy, dx)

    def p(self, x, y, z):
        return self.x+self.u*x+self.v*y, self.y+self.v*x-self.u*y, z

    def block(self, x0, x1, y0, y1, z0, z1, material):
        self.g.box(self.p((x0+x1)*.5, (y0+y1)*.5, z0),
                   x1-x0, y1-y0, z1-z0, self.angle, material)

    def face(self, a, b, c, d, material):
        self.g.face([self.p(*v) for v in (a,b,c,d)], material)

    def strip(self, x0, x1, depth, z0, z1, material):
        self.face((x0,depth,z0), (x1,depth,z0),
                  (x1,depth-.0027,z1), (x0,depth-.0027,z1), material)


def _light(q, x, z, tilt, m):
    # R11 原小窗玻璃在 0.041，框唇在 0.114。保留后窗和上口。
    q.block(x-.354, x+.354, .009, .201, z-.091, z-.017, m.wash)
    if not tilt:
        return
    a, b = x-.262, x+.262
    lo, hi = z+.055, z+.739
    q.face((a,.249,lo), (b,.249,lo), (b,.108,hi), (a,.108,hi), m.glass)
    q.block(a-.021,b+.021,.203,.261,lo-.019,lo+.022,m.trim)
    for side in (a,b):
        q.g.beam(q.p(side,.245,lo),q.p(side,.105,hi),.031,.038,m.trim)


def _end(q, floors, sign, m, finish, phase):
    """沿既有透光挑檐的轴距续做开放式端格，避开高侧窗上框。"""
    length = q.length
    mid, span = .427*length, min(.568*length,6.84)
    left, right = mid-span/2, mid+span/2
    top = .18+floors*3.2
    # 米白薄抹面止于原窗洞内框之前，红褐竖窗带保持可见。
    q.block(.016, .774*length, -.003, .013, .355, top-.174, m.chalk)
    q.block(.774*length-.086,.774*length+.083,.009,.085,.348,top-.179,finish)
    if sign > 0:
        start, stop = right, length-.156
    else:
        start, stop = left, .156
    n = round(abs(stop-start)/(span/max(7,round(span/.493))))
    l, r = min(start,stop), max(start,stop)
    first, last = min(left-.117, l-.094), max(right+.117, r+.094)
    for f in range(floors):
        z = .18+f*3.2
        _light(q, mid-.124*span, z+1.205, (f+phase)%3 == 1, m)
        # 原格边梁止于末根齿片轴外 115.5 mm，补段不叠旧顶面。
        a,b = (l+.1155,r+.094) if sign>0 else (l-.094,r-.1155)
        q.block(a,b,.918,1.060,z+2.668,z+2.831,m.lime)
        for i in range(1,n+1):
            x = start+(stop-start)*i/n
            half = .094 if i==n else .072
            q.block(x-half,x+half,.009,.955,z+2.677,z+2.824,m.chalk)
        q.block(first+.023,last-.023,.933,1.043,z+2.569,z+2.671,m.lime)
        q.block(first-.011,last+.011,.887,1.084,z+2.829,z+2.888,m.wash)
        # 末端的下翻梁回到墙面，保持透空，顶上的窄压条接原边梁。
        q.block(stop-.079,stop+.079,.011,.937,z+2.577,z+2.679,m.lime)

def _balcony(q, n, floors, door, width, detailed, m, finish, left, right, tree_bay):
    step = (q.length-1.38)/n
    a, b = .554, q.length-.554
    # 原有落水管位于每五跨的第二柱左侧，压顶在立管处断开。
    pipes = [.69+i*step-.184 for i in range(2,n,5)
             if door is None or abs(.69+i*step-door) >= width/2+.955]
    for f in range(1,floors+1):
        z = .18+f*3.2-(.065 if f==floors else 0.)
        # 檐下退台与细出沿，首层门楣和原牌位完全让开。
        spans = [(a,b)]
        if f==1 and door is not None:
            spans = [(a,door-width/2-.541),(door+width/2+.541,b)]
        for lo,hi in spans:
            lo,hi = max(lo,left),min(hi,q.length-right)
            # 研二门东首层的树轴在本墙 x=52.056，梁底从下一柱恢复。
            start = .69+15*step if tree_bay and f==1 and lo>door else lo
            q.block(start,hi,.992,1.102,z-.285,z-.135,m.lime)
            point = lo
            for p in pipes:
                if lo < p < hi:
                    if p-.062>point:
                        q.block(point,p-.062,1.189,1.252,z-.062,z+.019,m.chalk)
                    point = p+.062
            if point<hi:
                q.block(point,hi,1.189,1.252,z-.062,z+.019,m.chalk)
    if not detailed and door is None:
        return
    # 原栏两扇同向，补对角短扁钢，钢条从上下横档接至原斜撑。
    # 加深入口上方的中竖梃，室外机、晾杆及窗扇均保留。
    for i in range(n):
        x = .69+step*(i+.5)
        w = step-.212
        if (left>.69 and i==0) or (right>.69 and i==n-1):
            continue
        near = door is not None and abs(x-door)<9.1
        for f in range(1,floors):
            z = .18+f*3.2
            # 柱后退进的陶红隔墙端头。止于扶手背面，避开晾杆与机架。
            if i and ((detailed and door is not None) or (near and i%2)):
                post = .69+i*step
                end = z+2.922-(.065 if f==floors-1 else 0.)
                q.block(post+.201,post+.311,.803,1.044,z+.002,end,finish)
            if detailed or near:
                q.block(x-.043,x-.009,1.076,1.114,z+.002,z+1.032,m.edge)
            for side in (-1,1):
                mid = x+w*.249*side
                dx = w*.231
                # 平行短斜纹从上、下档分别搭接至既有主斜杆。
                for sg in (-1,1):
                    x0 = mid+sg*dx*.19
                    x1 = mid+sg*dx*.595
                    z0 = z+.605+sg*.432
                    z1 = z+.605+sg*.2606
                    p = [(x0-.021,1.084,z0), (x0+.021,1.084,z0),
                         (x1+.021,1.0696,z1), (x1-.021,1.0696,z1)]
                    q.face(*(p if sg<0 else p[::-1]), m.edge)


def _joint(a, b, floors, m, finish):
    # 两翼阳台正面的实际交点。通过窄倒角将两侧梁底接到同一根折柱。
    dot = a.u*b.u+a.v*b.v
    turn = (a.v*b.u-a.u*b.v)/(1.+dot)
    run = 1.202*turn
    l, r = a.length-run-.334, run+.334
    low, high = .362, .18+floors*3.2-.196
    def fold(z, h, d, material):
        p0,p1 = a.p(l,d,z), b.p(r,d,z)
        length = hypot(p1[0]-p0[0],p1[1]-p0[1])
        angle = atan2(p1[1]-p0[1],p1[0]-p0[0])
        a.g.box(((p0[0]+p1[0])*.5,(p0[1]+p1[1])*.5,z),length+.028,.134,h,angle,material)
    fold(low, high-low, 1.192, finish)
    for q, x in ((a,l),(b,r)):
        q.block(x-.075,x+.075,1.034,1.262,low,high,m.chalk)
    for f in range(1,floors+1):
        z = .18+3.2*f-(.065 if f==floors else 0.)
        fold(z-.232,.245,1.239,m.lime)
    return run+.319


def _masonry(q, a, b, depth, high, finish, m):
    # 五皮砖约 0.42 米，选取间隔灰缝和错开的竖缝，渲染不依赖贴图。
    q.block(a,b,-.002,depth,.359,high,finish)
    for i in range(1,int((high-.38)/.4167)+1):
        z = .37+i*.4167
        q.strip(a+.003,b-.003,depth+.0025,z,z+.012,m.joint)
        u = a+.112+(i%2)*.126
        while u<b-.033:
            q.strip(u,u+.009,depth+.0025,z-.078,z,m.joint)
            u += .504


def _outer(a, b, floors, m, finish):
    # 围院南翼与东翼外阳角。砖红端柱、白色落水斗、挑出的双层梁口。
    top = .18+floors*3.2-.21
    _masonry(a,a.length-.523,a.length+.083,.251,top,finish,m)
    _masonry(b,.322,.576,.299,top,finish,m)
    # 原立管后面补浅色陶土衬底，与东面窄砖垛相咬。
    b.block(-.014,.329,-.003,.064,.357,top-.008,finish)
    # R11 东面第一根管轴 x=.215，不另起管，水斗下口搭回原管。
    x = .215
    b.block(x-.084,x+.084,.039,.237,top-.428,top-.242,m.milk)
    b.block(x-.106,x+.106,.006,.286,top-.247,top-.035,m.milk)
    b.block(x-.117,x+.117,.013,.298,top-.079,top-.019,m.wash)
    for f in range(1,floors+1):
        z = .18+3.2*f-(.065 if f==floors else 0.)
        a.block(a.length-.559,a.length+.007,.036,1.188,z-.219,z-.008,m.lime)
        # 外挑边梁在直角两腿间斜接，避开立管和抱箍。
        a.g.beam(a.p(a.length-.055,1.112,z-.117),
                 b.p(.055,1.112,z-.117),.143,.195,m.chalk)
        # 窄压檐止于管道外侧。
        b.block(-.005,.559,.308,1.183,z-.218,z-.009,m.lime)
        b.block(.008,.119,.009,.318,z-.207,z-.016,m.lime)
        b.block(.312,.542,.022,.316,z-.207,z-.016,m.lime)


def decorate(s):
    """一次装入六组外立面，不修改已有物件、材质或地面。"""
    c = col(s,'R12·grad1·研究生公寓一至九号')
    m = _palette()
    for group, (name,floors,points,bays,ends) in enumerate(_GROUPS):
        g = Craft()
        walls = [_Wall(g,a,b) for a,b in zip(points,points[1:]+points[:1])]
        finish = m.brick if name in ('五六','八','九') else m.clay
        trim = .554
        if len(bays)==2:
            trim = _joint(walls[bays[0][0]],walls[bays[1][0]],floors,m,finish)
        else:
            _outer(walls[bays[1][0]],walls[bays[2][0]],floors,m,finish)
        for i,(j,n,door,width) in enumerate(bays):
            _balcony(walls[j],n,floors,door,width,name=='八',m,finish,
                     trim if i==1 else .554, trim if i==0 else .554,
                     tree_bay=(name=='一二' and i==1))
        for i,(j,sign) in enumerate(ends):
            _end(walls[j],floors,sign,m,finish,group+i)
        g.save(c,_PREFIX+'研'+name+'号·折翼阳台与透光挑檐',
               '按闵行研宿照片及原模型墙轴推演，保留既有门窗与通道。')
