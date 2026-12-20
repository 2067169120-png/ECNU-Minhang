"""R12 河西本科公寓，build[55:61]。沿 R11 门心、墙线和各跨已有设备补件。
照片与推演边界见 qa/r12_west/sources.md。只增六组网格，不回写原楼或车辆。
"""
from studio import *
from math import atan2, cos, hypot, sin
from types import SimpleNamespace


_PREFIX = 'R12·west·'
_LABELS = ('一号南折翼与北外廊', '二号北院与西外廊', '三号双翼与长廊',
           '四号花园与车棚侧立面', '五号宽跨阳台与外廊', '六号折廊与长翼')
# 边号取自 residence._PLAN，两个端点为米制世界坐标。其后为跨数和逐跨记录。
# 每跨三个整数依次标出原室外机、晾杆和已挂织物，最低位为首层。
# 由 R11 原网格分材质逐跨量取，空元组表示外廊。只有存在原杆的跨才挂衣物。
_FACES = {
    1: (
        (0, (-558.906, 388.0043), (-547.0025, 392.4536), 4,
         ((6,40,0), (30,50,0), (63,20,0), (63,2,2))),
        (2, (-549.5634, 404.6875), (-530.3702, 411.3888), 6,
         ((63,50,2), (7,46,0), (30,46,4), (62,30,2), (30,46,8), (15,38,32))),
        (5, (-517.3724, 421.7282), (-533.4171, 424.7122), 5,
         ((61,56,0), (57,16,0), (60,20,16), (63,24,0), (7,14,0))),
        (6, (-533.4171, 424.7122), (-557.9254, 414.5519), 8, ()),
    ),
    2: (
        (5, (-538.4604, 342.625), (-513.3208, 353.1326), 8,
         ((47,14,0), (47,62,18), (20,12,0), (26,20,0), (30,2,2), (24,10,0), (59,10,0), (54,2,0))),
        (11, (-516.9864, 369.1637), (-540.7235, 358.3878), 8,
         ((29,58,16), (63,30,0), (62,62,0), (62,30,4), (62,38,4), (63,46,32), (31,26,0), (63,62,0))),
        (0, (-557.2284, 365.6613), (-551.2575, 349.3214), 5, ()),
    ),
    3: (
        (1, (-492.8968, 411.0008), (-465.8576, 434.3636), 11,
         ((47,26,0), (59,20,0), (39,10,10), (55,62,62), (46,12,4), (47,62,0), (22,46,8), (62,6,0), (46,62,10), (63,6,2), (7,18,0))),
        (2, (-465.8576, 434.3636), (-447.9682, 424.6956), 6,
         ((63,54,16), (63,38,0), (30,12,0), (31,56,32), (57,12,0), (63,38,0))),
        (4, (-440.0008, 436.5882), (-463.245, 449.655), 8,
         ((30,8,0), (21,12,0), (6,38,4), (30,10,10), (51,30,4), (63,38,0), (55,10,0), (63,32,32))),
        (7, (-468.9855, 452.0821), (-502.9444, 418.796), 15, ()),
    ),
    4: (
        (0, (-445.85, 357.14), (-427.41, 382.11), 10,
         ((6,62,42), (2,62,0), (58,62,2), (18,62,8), (62,62,0), (26,62,0), (54,62,22), (12,62,24), (62,62,6), (46,62,16))),
        (4, (-443.8, 385.17), (-451.99, 370.9), 5,
         ((14,62,10), (12,62,34), (18,62,16), (46,62,0), (54,62,12))),
        (5, (-451.99, 370.9), (-484.27, 380.6), 11,
         ((62,62,16), (62,62,6), (62,62,0), (62,62,6), (62,62,24), (62,62,40), (62,62,2), (62,62,0), (62,62,16), (62,62,2), (62,62,0))),
        (9, (-492.46, 369.88), (-445.85, 357.14), 16,
         ((62,62,24), (60,62,12), (38,62,0), (22,62,54), (22,62,20), (14,62,32), (62,62,0), (20,62,52), (38,62,0), (22,62,16), (58,62,18), (62,62,0), (28,62,8), (62,62,16), (62,62,8), (60,62,0))),
    ),
    5: (
        (1, (-415.5956, 434.4436), (-385.4467, 464.9516), 12,
         ((63,32,0), (29,0,0), (63,10,0), (46,30,0), (63,4,0), (15,46,32), (30,46,32), (62,54,16), (47,38,2), (46,6,2), (53,40,0), (31,38,32))),
        (2, (-385.4467, 464.9516), (-361.9196, 451.72), 8,
         ((57,50,16), (53,30,2), (54,6,0), (56,4,4), (53,62,40), (35,62,0), (46,24,8), (25,48,32))),
        (4, (-353.9591, 464.1031), (-388.4498, 482.7695), 11,
         ((31,58,0), (17,54,0), (47,24,0), (31,26,8), (61,60,0), (47,42,0), (10,36,0), (31,14,0), (46,44,36), (21,36,0), (46,26,0))),
        (5, (-388.4498, 482.7695), (-428.137, 441.761), 16, ()),
    ),
    6: (
        (0, (-365.4996, 369.6142), (-340.1544, 396.839), 11,
         ((25,42,0), (52,54,0), (39,42,8), (63,38,0), (31,44,0), (62,22,0), (27,24,0), (26,14,0), (53,24,8), (51,62,16), (45,26,16))),
        (5, (-369.4635, 384.9202), (-408.3489, 398.678), 13,
         ((39,54,32), (45,10,0), (63,54,0), (63,2,0), (23,14,0), (54,30,0), (54,22,0), (62,62,40), (7,46,32), (27,42,2), (61,46,0), (62,38,0), (54,28,0))),
        (9, (-419.4205, 388.8625), (-365.4996, 369.6142), 18,
         ((23,30,8), (57,60,8), (54,16,0), (63,48,0), (15,46,40), (57,24,0), (61,44,0), (47,6,0), (55,44,8), (3,42,2), (59,40,0), (47,24,0), (31,6,4), (63,54,20), (45,18,18), (22,4,4), (46,32,0), (63,62,6))),
        (4, (-356.6974, 402.2007), (-369.4635, 384.9202), 6, ()),
    ),
}
_DOORS = {1: (2, 11.0, 5.25), 2: (11, 11.75, 5.1), 3: (1, 24.0, 5.6), 4: (5, 24.4, 5.9), 5: (1, 25.0, 5.75), 6: (5, 21.0, 5.55)}

def _palette():
    def paint(name, code, rough=.59, metal=0., grain=0.):
        return mat(_PREFIX+name, code, rough, metal, grain=grain)
    return SimpleNamespace(
        chalk=paint('浅米水泥压顶', 'eee8dc', .74, grain=6.2),
        pink=paint('浅粉裙板折边', 'deb0a9', .78, grain=5.),
        shadow=paint('灰米滴水口', 'a79584', .72),
        room=paint('阳台米白分户墙', 'ded6c5', .76, grain=5.4),
        shade=paint('浅灰侧壁', 'c2beb0', .73),
        alloy=paint('银灰铝合金折框', 'b8b9af', .4, .36),
        porcelain=paint('瓷白防护钢框', 'e3e0d7', .42, .23),
        steel=paint('灰钢角托', '737c7d', .49, .5),
        wire=paint('晾衣架细钢丝', 'aaa89d', .38, .54),
        seal=paint('窗扇灰黑胶边', '314043', .66),
        mesh=paint('灰青纱扇', '62787a', .48, .18),
        dark=paint('阳台深色窗影', '2d4045', .32, .16),
        drape=paint('米灰内帘', '9c9a87', .86),
        cotton=[paint('晾晒棉布'+n, c, .91) for n,c in (
            ('霜白','f2ede1'), ('靛蓝','2f445e'), ('浅天蓝','80adbf'),
            ('褐红','a04a48'), ('石墨','373d45'), ('浅杏','ddbb9b'),
            ('烟紫','9087a4'), ('湖绿','518681'))])


class _Wall:
    # 从室外面对该段墙，x 向右，d 朝向观察者，z 向上。
    def __init__(self, g, a, b):
        self.g = g
        self.x, self.y = a
        dx, dy = b[0]-a[0], b[1]-a[1]
        self.length = hypot(dx, dy)
        self.angle = atan2(dy, dx)
        self.c, self.s = cos(self.angle), sin(self.angle)

    def p(self, x, d, z):
        return self.x+self.c*x+self.s*d, self.y+self.s*x-self.c*d, z

    def box(self, l, r, back, front, low, high, material):
        if min(r-l, front-back, high-low) < .0005:
            raise ValueError(('河西构件尺寸', l, r, back, front, low, high))
        self.g.box(self.p((l+r)*.5, (front+back)*.5, low),
                   r-l, front-back, high-low, self.angle, material)

    def quad(self, pts, material):
        self.g.face([self.p(*v) for v in pts], material)

    def band(self, l, r, d, low, high, material):
        self.quad(((l,d,low),(r,d,low),(r,d,high),(l,d,high)), material)

    def side(self, x, back, front, low, high, material, right=False):
        pts = ((x,back,low),(x,front,low),(x,front,high),(x,back,high))
        self.quad(pts[::-1] if right else pts, material)

    def lip(self, l, r, back, front, low, high, material):
        # 贴在实体上的折板，正面及上、下返边，端部嵌进两侧柱边。
        self.band(l, r, front, low, high, material)
        self.quad(((l,front,high),(r,front,high),(r,back,high),(l,back,high)),material)
        self.quad(((l,back,low),(r,back,low),(r,front,low),(l,front,low)),material)


def _guard(w, m, x, width, four, near, metal):
    # 接回首层既有竖栏。四号的外皮在 d=0 左右，其余各楼为外挑式。
    if four:
        low, high, d, span = 1.248, 3.296, -.110, width-.278
        w.lip(x-span/2, x+span/2, -.146, -.052, 1.239, 1.289, metal)
        # 补上原来没有折边的钢条，供四号车棚侧与内院斜视。
        for k in range(17):
            if k%3!=1:
                u = x+span*((k+.5)/17-.5)+.0115
                w.side(u,-.141,-.110,1.252,3.288,metal,True)
        w.lip(x-span/2, x+span/2, -.148, -.068, 3.275, 3.406, metal)
    else:
        low, high, d, span = 1.087, 2.965, .820, width-.269
        w.lip(x-span/2, x+span/2, .785, .849, 2.940, 3.094, metal)
    for sign in (-1,1):
        a = x+sign*(span*.5-.024)
        w.band(a-.022, a+.022, d+.018, low, high, metal)
        w.side(a-sign*.022, d-.045, d+.018, low, high, metal, sign<0)
    if four or near:
        # 在原格栅上补一道中横撑。端点压在框内，门洞范围不布栏。
        w.lip(x-span/2+.012, x+span/2-.012, d-.017, d+.025,
              low+.757, low+.789, m.alloy)
    if not four:
        # R11 首层为十或十四根。保留原条，间隙内再插一根浅色竖条。
        n = 14 if near else 10
        for k in range(1,n):
            u = x+span*(k/n-.5)
            w.band(u-.010, u+.010, d+.002, low-.002, high-.019, metal)


def _gallery(w, m, i, n, left, step):
    # 楼梯竖窗跨不设连续扶手，不让其横穿凸出的楼梯窗。
    metal = m.porcelain if i in (2,3,6) else m.alloy
    for k in range(n):
        if n>7 and k in (n//3,2*n//3):
            continue
        x = left+(k+.5)*step
        half = step*.3235
        w.lip(x-half-.076, x+half+.076, -.003, .177, .969, 1.051, m.chalk)
        w.lip(x-half-.076, x+half+.076, -.003, .167, 2.517, 2.589, m.chalk)
        for f in range(1,6):
            z = .18+f*3.05
            w.lip(x-step*.5+.052, x+step*.5-.052, .567, .633,
                  z+1.037, z+1.088, m.steel)
            # 一、三、五号的长廊有楼梯间，二、六号短廊保持整排通透。
            w.lip(x-half+.022, x+half-.022, .033, .116,
                  z+1.927, z+1.978, metal)
            if (k+2*f+i)%4==1:
                w.band(x-.004, x+half-.028, .064, z+.967, z+1.930, m.mesh)


def _condenser(w, m, x, back, z, scale, four, detail):
    # 仅补实有外机。四号原小托板未回到 -1.122 m 的背墙，托件落在左侧实体带。
    wall = -1.124 if four else -.002
    u = x-(.165 if four else .132)
    bottom = z-.036*scale
    end = back+.191*scale
    w.quad(((u,wall,bottom-.181),(u,end,bottom-.017),
            (u,end,bottom+.012),(u,wall,bottom-.152)),m.steel)
    w.quad(((u-.020,wall,bottom-.181),(u+.020,wall,bottom-.181),
            (u+.020,end,bottom-.017),(u-.020,end,bottom-.017)),m.alloy)
    if detail:
        # 金属外壳侧面冲孔。上部弯管接回墙面，与扇面和扇框错开。
        side = x-.374*scale-.001
        for k in range(4):
            d = back+(.061+.046*k)*scale
            w.quad(((side+.002,d,z+.069*scale),(side,d+.017*scale,z+.069*scale),
                    (side,d+.017*scale,z+.434*scale),(side+.002,d,z+.434*scale)),m.steel)
        a = x-.28*scale
        w.side(a, wall, back+.032, z+.429*scale, z+.463*scale, m.porcelain)
        w.quad(((a-.021,back+.032,z+.452*scale),(a+.021,back+.032,z+.452*scale),
                (a+.021,wall,z+.452*scale),(a-.021,wall,z+.452*scale)),m.porcelain)


def _slider(w, m, x, width, z, seed, four, join):
    # 原玻璃上方的小横亮保留。按原两扇或三扇的分格加一道错位纱扇。
    if four:
        centre, span, depth = x-.0015*width, width*.701, -1.033
        sill, head, n = z+1.111, z+2.299, 3
    else:
        centre = x+.816*.43
        span = min(2.325, width-.816-.405)
        depth, sill, head = .046, z+.205, z+.148+2.35*.779
        n = 3 if span>1.96 else 2
    right = centre+span*.5-.036
    wide = span/n-.081
    offset = (.05,.29,.16,.40)[seed%4]*wide
    l, r = right-wide-offset, right-offset
    d = depth+(.107 if four else .097)
    layer = (m.mesh, m.dark, m.drape, m.mesh, m.dark)[seed%5]
    w.band(l-.018,r+.018,d-.011,sill,head,layer)
    w.band(l-.018,l+.023,d,sill,head,join)
    w.side(l-.018,depth-.002,d,sill,head,join)
    w.band(r-.021,r+.018,d,sill,head,join)
    w.side(r+.018,depth-.002,d,sill,head,join,True)
    w.band(l+.023,r-.021,d,head-.044,head,join)
    w.band(l+.023,r-.021,d,sill,sill+.035,join)
    if seed%3==1:
        w.band(l+.023,l+.041,d-.003,sill+.035,head-.044,m.seal)
        w.side(l+.023,d-.012,d,sill+.035,head-.044,m.seal)


def _drying(w, m, x, d, top, seed):
    # 短衫的衣领、肩线、袖口和衣褶。挂钩落在已有钢杆上，颜色按跨错开。
    hue = m.cotton[seed%len(m.cotton)]
    other = m.cotton[(seed+3)%len(m.cotton)]
    h = .625+.043*(seed%4)
    angle = (-.19,.12,.29,-.26,.05)[seed%5]
    def pos(u, outward, drop):
        return (x+u, d+angle*u+outward, top-drop)
    w.quad((pos(-.010,0,-.003),pos(-.010,0,.109),
            pos(.010,0,.109),pos(.010,0,-.003)),m.wire)
    # 袖片和衣身共用肩线。少量长裤在晾杆下分成两片裤腿。
    if seed%4==0:
        w.quad((pos(-.176,.001,.107),pos(-.161,.022,.358),
                pos(.167,.009,.358),pos(.176,-.001,.107)),hue)
        for sign in (-1,1):
            u = -.161 if sign<0 else .167
            v = .022 if sign<0 else .009
            w.quad((pos(u,v,.358),pos(u*1.09,.013,1.001),
                    pos(.035*sign,-.022,.996),pos(0,.01562,.358))[::-sign],hue)
    else:
        us = (-.204,-.118,-.038,.035,.122,.208)
        depths = (-.020,.042,0.,0.,.008,-.015)
        def edge(j):
            u = us[j]
            return (pos(u,depths[j]*.27,.107+.38*max(0.,abs(u)-.038)),
                    pos(u*(1.01+.033*sin(seed+j)),depths[j],h+.128+.021*sin(seed+2*j)))
        for k in range(5):
            a,b = edge(k)
            c,f = edge(k+1)
            w.quad((a,b,f,c),hue)
        for sign in (-1,1):
            a,hem = edge(0 if sign<0 else 5)
            b = tuple(p+.264*(r-p) for p,r in zip(a,hem))
            c = pos(.301*sign,-.026,.392)
            f = pos(.351*sign,.013,.275)
            w.quad((a,b,c,f)[::sign],hue)
    # 小件搭过同一根杆。折回的后片与正面下摆错开。
    if seed%3:
        a = x+.405
        for j in range(3):
            def cloth(k):
                u = a+.094*k
                return (u,d+.022,top-.002),(u,d+.033*(k%2),top-.488-.045*cos(seed+k))
            p,b = cloth(j)
            c,f = cloth(j+1)
            w.quad((p,b,f,c),other)
        w.quad(((a,d+.022,top-.002),(a+.282,d+.022,top-.002),
                (a+.282,d-.025,top+.003),(a,d-.025,top+.003)),other)
        w.band(a,a+.282,d-.025,top-.347,top+.003,other)


def _balconies(w, m, i, j, n, left, step, records):
    four = i==4
    edge, door, opening = _DOORS[i]
    main = j==edge
    metal = m.porcelain if i in (2,3,4,6) else m.alloy
    for k,(ac,rod,occupied) in enumerate(records):
        l = left+step*k
        x = l+step*.5
        skip = main and abs(x-door)<(3.726 if four else .5*(step-.141+opening)+.538)
        near = main and abs(x-door)<8.3
        if not skip:
            _guard(w,m,x,step,four,near,metal)
        # 原四号的粉栏后退，保留旧腰线和窗台。补上两侧柱与背墙之间的折墙。
        if four:
            for f in range(6):
                if not f and (skip or (main and abs(l-door)<opening*.5+.21)):
                    continue
                bottom, cap = .656+3.06*f, 3.404+3.06*f
                w.side(l+.106,-1.124,-.208,bottom,cap,m.room,True)
                w.side(l+step-.113,-1.124,-.208,bottom,cap,m.shade)
                if f:
                    a,b = l+step*.076,l+step*.924
                    z = 1.618+3.06*f
                    w.lip(a,b,.113,.153,z-.080,z+.003,m.chalk)
            if not skip:
                # 四号低窗下的浅粉实墙与原米白底板搭接，不接地。
                w.lip(l+step*.083,l+step*.913,.023,.096,.626,.712,m.pink)
                w.lip(l+step*.076,l+step*.924,.116,.155,1.178,1.262,m.chalk)
        elif k and (k+i)%5:
            # 原楼已有间墙的跨跳过。避开入口处中断的底层竖柱。
            for f in range(6):
                if not f and main and abs(l-door)<opening*.5+step*.65:
                    continue
                bottom = .18+3.05*f
                top = bottom+3.05-.138-(.065 if f==5 else 0)
                w.side(l-.066,-.002,.780,bottom,top,m.shade)
                w.side(l+.066,-.002,.780,bottom,top,m.room,True)
        for f in range(6):
            bit = 1<<f
            seed = i*167+j*37+k*43+f*19+k*f*3
            z = (.53+3.06*f) if four else (.18+3.05*f)
            strong = four and j in (5,9) or main and abs(x-door)<11
            if ac&bit:
                _condenser(w,m,l+.163*step if four else l+.63,
                           -1.007 if four else .024,z+(1.892 if four else 1.79),
                           .797 if four else .91 if step>3.19 else .80,
                           four,strong and f<=2)
            if not f:
                continue
            if (seed%7 in (1,4) or strong and seed%3==1):
                _slider(w,m,x,step,z,seed,four,metal)
            if not rod&bit:
                continue
            d = -.481 if four else .702
            high = z+(2.802 if four else 2.715)
            ceil = z+(2.874 if four else 2.913-(.065 if f==5 else 0))
            if four or not (near and f<=2):
                for sign in (-1,1):
                    a = x+sign*(step*.5-.299)
                    w.band(a-.014,a+.014,d,high-.006,ceil,m.steel)
                    w.side(a+.014,d-.023,d,high-.006,ceil,m.wire,True)
            if not occupied&bit and seed%10<(6 if strong else 3):
                dx = (-.47,-.18,.045,.205)[(seed//11)%4]
                _drying(w,m,x+dx,d,high,seed)
    if not four:
        # 仅在原门洞截断的长跨续接低裙墙。门洞范围不加窗，不占坡道。
        if main:
            cut = [k for k in range(n) if abs(left+(k+.5)*step-door)<.5*(step-.141+opening)+.538]
            for a,b in ((left+min(cut)*step+.112, door-opening*.5-1.006),
                        (door+opening*.5+1.006, left+(max(cut)+1)*step-.112)):
                if b-a>.25:
                    w.box(a,b,-.002,.095,.358,1.019,m.pink)
                    w.box(a-.007,b+.007,-.003,.131,1.019,1.085,m.chalk)
        # 旧挑板顶与栏板底之间有 13 mm 通缝。压入两面，留出原有雨水管。
        for f in range(1,6):
            z = .18+3.05*f
            w.lip(left,left+n*step,.829,.954,z+.002,z+.021,m.shadow)
    elif j in (9,5):
        # 只补实墙柱边的竖向管及管箍，避让原有第 2、8、14 跨管线。
        for k in ((5,11,15) if j==9 else (5,)):
            x = k*step-.121
            w.g.tube(w.p(x,.216,.582),w.p(x,.216,18.646),.044,m.porcelain,8)
            for f in range(6):
                z = .736+f*3.06
                w.box(x-.056,x+.056,.155,.274,z,z+.049,m.alloy)


def decorate(s):
    if s.objects.get(_PREFIX+_LABELS[0]) is not None:
        return
    c = col(s,'R12·west·河西本科公寓一至六号')
    m = _palette()
    groups = []
    for i,rows in _FACES.items():
        g = Craft()
        for j,a,b,n,records in rows:
            w = _Wall(g,a,b)
            left = 0. if i==4 else .46 if w.length>18 else .26
            step = (w.length-2*left)/n
            if records:
                _balconies(w,m,i,j,n,left,step,records)
            else:
                _gallery(w,m,i,n,left,step)
        groups.append(g)
    total = sum(len(g.f) for g in groups)
    if total>35000:
        raise ValueError(('河西新增三角形超限',total))
    for i,g in enumerate(groups,1):
        ob = g.save(c,_PREFIX+_LABELS[i-1],
                    '按原楼开间、原外机与杆位补足分户折墙、格栏和晾晒。分扇及衣物分布推演。')
        ob['楼号'] = '河西本科公寓%d号'%i
    say(_PREFIX+'河西本科公寓',total,'新增三角形')
