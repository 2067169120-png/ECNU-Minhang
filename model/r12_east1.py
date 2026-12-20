"""闵行河东本科公寓七至十二号。所有定位均相对 R11 内院原墙和棚架。"""
from studio import *
from math import atan2, cos, hypot, radians, sin, tau
from types import SimpleNamespace


_PREFIX = 'R12·east1·'
_NAMES = {7: '七', 8: '八', 9: '九', 10: '十', 11: '十一', 12: '十二'}
# 世界坐标，已做图纸 y 翻转。门段首尾、门轴距、洞宽和 R11 跨数。
# build 从零起依次 42、43、44、45、47、46。
_WALLS = {
    7: ((-172.3593, 515.2359), (-150.4403, 551.1388), 16., 5.45, 12),
    8: ((-113.7966, 424.5386), (-149.5772, 443.6876), 20., 5.35, 12),
    9: ((-97.6168, 552.5528), (-67.9168, 582.7824), 25., 5.35, 13),
    10: ((-63.5818, 510.5000), (-39.7483, 536.2445), 12.5, 5.25, 10),
    11: ((-34.3417, 485.0664), (-7.2111, 470.3024), 11., 5.15, 9),
    12: ((-29.6430, 431.0400), (-65.4933, 449.3850), 22., 5.70, 11),
}
# 二层起逐层列出由左至右的 0 基跨号。R11 已有织物的杆不再挂衣。
_HANG = {
    7: ((3, 6), (2, 5), (4, 9), (8,)),
    8: ((4, 6), (5, 7), (3, 5), (4, 7)),
    9: ((5, 7, 9), (6, 8), (5, 7), (8, 10)),
    10: ((1, 3, 5), (2, 4), (0, 4)),
    11: ((1, 5), (2, 3), (1, 4, 6), (2, 5)),
    12: ((2, 5), (4, 6, 8), (5, 9), (6, 7)),
}
_SLIDE = {
    7: ((2, 4, 7), (1, 3, 6), (2, 5), (3, 6), (5, 7)),
    8: ((3, 5, 7), (4, 6), (2, 4, 6), (3, 5), (4, 7)),
    9: ((4, 6, 8), (5, 7, 9), (6, 8), (5, 7), (7, 10)),
    10: ((2, 4), (1, 3, 5), (2, 5, 7), (1, 4)),
    11: ((0, 2, 6), (1, 4, 5), (2, 3, 7), (1, 4, 6)),
    12: ((3, 4, 8), (3, 5, 7), (4, 6, 8), (3, 5), (4, 7)),
}


def _finishes():
    def finish(name, color, rough=.60, metal=.0):
        return mat(_PREFIX + name, color, rough, metal)
    return SimpleNamespace(
        render=finish('门侧暖白抹面', 'e1dbd0', .81),
        edge=finish('浅灰挑口', 'c8c3b9', .76),
        graphite=finish('七号门框深铝', '293036', .39, .45),
        light=mat(_PREFIX + '门厅漫射灯罩', 'e9f0de', .37, glow=.54),
        canopy=finish('车棚白漆弧撑', 'e7e6d9', .40, .28),
        rim=finish('棚口银灰卷边', 'b7bcb8', .38, .51),
        blade=finish('门扇护板槽', '807b75', .46, .28),
        silver=finish('拉丝银铝', 'b7b7ae', .36, .53),
        seal=finish('玻璃压条', '343c3d', .49, .27),
        bronze=finish('烟灰铝框', '666760', .42, .48),
        mist=finish('侧窗天光', '90a6aa', .24, .31),
        shade=finish('开启扇内暗部', '1d272b', .82),
        sky=finish('推拉扇青灰反光', '657e83', .26, .26),
        pane=finish('半掩窗浅光', '9aa9a8', .32, .16),
        enamel=finish('外机浅灰釉', 'dbd9cb', .50, .23),
        duct=finish('保温套管', 'c8bfaa', .72),
        fan=finish('风口冲孔暗边', '495053', .56, .31),
        wire=finish('阳台晾具', 'aaa9a1', .37, .51),
        cloth=tuple(finish('棉布' + s, rgb0, .92) for s, rgb0 in (
            ('素白', 'e9e1d2'), ('靛蓝', '344658'), ('湖蓝', '84adbc'),
            ('烟粉', 'c68e89'), ('浅杏', 'd4b790'), ('墨灰', '46444a'))),
    )


class _Wall:
    """原外墙面为 y=0，向院内为正。x=0 对准门心，z 绝对标高。"""
    def __init__(self, k, g, span=None):
        a, b, self.door, self.width, self.count = span or _WALLS[k]
        self.k, self.g = k, g
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        self.u, self.v = dx / length, dy / length
        self.x, self.y = a[0] + self.u*self.door, a[1] + self.v*self.door
        self.step, self.angle = (length - .92) / self.count, atan2(dy, dx)

    def center(self, i):
        return .46 + (i + .5)*self.step - self.door

    def p(self, x, y, z):
        return (self.x + self.u*x + self.v*y, self.y + self.v*x - self.u*y, z)

    def box(self, x, y, z, w, d, h, m):
        self.g.box(self.p(x, y, z), w, d, h, self.angle, m)

    def face(self, coords, m):
        self.g.face([self.p(*v) for v in coords], m)

    def panel(self, x, y, z, w, h, m):
        l, r = x - w*.5, x + w*.5
        self.face(((l, y, z), (r, y, z), (r, y, z+h), (l, y, z+h)), m)

    def beam(self, a, b, w, h, m):
        self.g.beam(self.p(*a), self.p(*b), w, h, m)


def _seven(q, m):
    # 59959 图 2。左侧窗与右侧窗有多道深色横梃，门上有亮带。
    # 保留 R11 圆牌、门洞和双扇。横亮只在原玻璃框外缘收口。
    clear = q.width - .42
    for side in (-1, 1):
        width = clear*.5 - .946
        center = side*(.946 + width*.5)
        for z in (1.304, 2.119):
            q.box(center, -.464, z, width-.069, .074, .068, m.graphite)
            q.box(center, -.424, z+.061, width-.093, .022, .011, m.bronze)
        for x in (.969, clear*.5-.019):
            q.box(side*x, -.470, .446, .027, .104, 2.205, m.graphite)
        for off in (-1, 1):
            x = center + off*width*.242
            q.box(x, -.525, 2.197, width*.443, .112, .383,
                  m.sky if side*off > 0 else m.mist)
    q.box(0., -.469, 2.609, clear-.02, .075, .084, m.graphite)
    for x in (-clear*.25, 0., clear*.25):
        q.box(x, -.498, 2.693, .067, .078, .212, m.graphite)
    # 灯槽接在门洞内侧原混凝土顶板，避开两只已有嵌灯。
    q.box(0., -.258, 2.864, 2.694, .178, .085, m.bronze)
    q.box(0., -.243, 2.849, 2.573, .154, .024, m.light)
    q.box(0., -.163, 2.867, 2.568, .021, .043, m.light)


def _door(q, m):
    # 门扇细槽与下档按既有双扇或四扇分段。原按键、手柄和防撞带不动。
    n = 2 if q.k in (7, 11, 12) else 4
    mid = .17 if q.k in (11, 12) else 0.
    sill = .405 if q.k in (7, 9) else .375
    frame = m.graphite if q.k == 7 else m.silver
    for i in range(n):
        x = mid + (i-(n-1)*.5)*.946
        q.box(x, -.487, sill+.068, .789, .014, .137, frame)
        for j in range(-6, 7):
            q.box(x+j*.057, -.48, sill+.078, .007, .006, .117, m.blade)
        q.box(x, -.466, sill+1.007, .790, .018, .049, frame)
    if q.k == 7:
        _seven(q, m)
    else:
        for side in (-1, 1):
            q.box(side*(q.width*.5-.242), -.462, sill+.054, .043, .018, 2.111, frame)


def _eleven(q, m):
    # 60152 图 4：11 号旁粉橙墙脚与竖向连续玻璃。原网格在牌右至
    # 邻柱之间整跨无窗。限定在未占用墙面 x=3.56..5.43，保留两侧粉墙。
    x = 4.498
    q.box(x, .065, .622, 1.824, .114, 2.249, m.render)
    q.box(x, .13, .678, 1.706, .022, 2.132, m.seal)
    for i in range(2):
        u = x + (i-.5)*.834
        q.box(u, .146, .736, .794, .018, 1.463, m.sky if i else m.pane)
        q.box(u, .145, 2.245, .794, .019, .503, m.mist)
    for u in (-.836, 0., .836):
        q.box(x+u, .162, .69, .048, .078, 2.096, m.silver)
    for z in (.683, 2.193, 2.747):
        q.box(x, .167, z, 1.717, .081, .053, m.silver)
    q.box(x, .160, .596, 1.886, .302, .093, m.edge)
    q.box(x, .148, 2.803, 1.875, .286, .078, m.edge)
    # 原坡道向左。照片中细横杆有三道，补在原立柱之间，保留原始净通行面。
    for y in (1.165, 2.520):
        start = -(q.width+.16)*.5
        end = start - (.375-.094)*12.2
        q.g.tube(q.p(start,y,1.045), q.p(end,y,.764), .014, m.silver, 8)
        for j in range(4):
            xx = start + j*(end-start)/3
            z = 1.045 - j*.281/3
            q.g.tube(q.p(xx,y,z-.034), q.p(xx,y,z+.034), .031, m.bronze, 8)


def _grille(q, m, i):
    # 原底层竖栏为薄片，杆顶停在梁下约 11 cm。用顶轨、侧框与短挂耳接至梁。
    x = q.center(i)
    w = q.step-.269
    q.box(x, .816, 2.944, w+.014, .071, .054, m.silver)
    q.box(x, .820, 1.083, w+.014, .064, .046, m.silver)
    for side in (-1, 1):
        xx = x + side*(w*.5-.018)
        q.box(xx, .821, 1.126, .044, .072, 1.821, m.silver)
        q.box(xx, .816, 2.967, .044, .06, .135, m.bronze)
    q.box(x, .803, 2.967, .049, .048, .135, m.bronze)
    # 刚性压条置于原栏杆背面，首层两侧原竖柱不动。
    q.box(x, .801, 1.798, w-.026, .036, .032, m.silver)



def _unit(q, m, center, base):
    # R11 入口附近机身 0.748×0.323×0.506，本九缩尺 0.80，其余 0.91。保留网罩及原托架。
    x = center - .5*q.step + .63
    z = base + 1.79
    scale = .8 if q.k == 9 else .91
    y = .024 + .323*scale
    fx, fz = x - .071*scale, z + .509*.506*scale
    # 冲压的风口外圈和斜向侧散热孔。风口不盖住原有条栅和轴心。
    for i in range(12):
        a, b = tau*i/12, tau*(i+1)/12
        q.face([(fx+r*scale*cos(t), y+d, fz+r*scale*sin(t)) for r, t, d in
                ((.235, a, -.001), (.235, b, -.001),
                 (.213, b, .018), (.213, a, .018))], m.enamel)
    for j in range(6):
        zz = z + scale*(.109 + j*.054)
        q.face(((x+.173*scale, y-.001, zz+.017), (x+.285*scale, y-.001, zz+.017),
                (x+.285*scale, y+.012, zz), (x+.173*scale, y+.012, zz)), m.fan)
    # 白色保温弯管循左侧留白下行，入墙，不跨过窗扇或原钢托。
    path = ((x-.357*scale, .188, z+.216), (x-.391, .188, z+.177),
            (x-.391, .174, z-.10), (x-.37, -.004, z-.244))
    for a, b in zip(path, path[1:]):
        q.g.tube(q.p(*a), q.p(*b), .024, m.duct, 6, cap=False)
    q.box(x-.372, .019, z-.272, .077, .045, .093, m.enamel)


def _sash(q, m, i, level):
    # 旧三联窗的右侧扇。左边界为原分梃中心，避开左侧外机及所有横亮。
    w = min(2.325, q.step - 1.221)
    x = q.center(i) + .816*.43
    l, r = x + w/6 + .058, x + w*.5 - .025
    z = .18 + 3.05*level + .148 + .022
    h = 2.35*.779 - .027
    seed = q.k + i*7 + level*3
    gap = (.27, .43, .62, .76)[seed % 4] * (r-l)
    # 层间玻璃为不透视的旧幕面，室内暗部压到原玻璃上，亮扇单独做轨深。
    edge = m.bronze if q.k == 7 else m.silver
    q.box((l+r)*.5, .076, z, r-l, .063, h, m.shade)
    q.box((l+r-gap)*.5, .118, z+.019, r-l-gap, .024, h-.031,
          m.pane if seed % 3 == 1 else m.sky)
    q.box(r-gap, .150, z, .043, .072, h, edge)
    q.box(l, .133, z, .039, .093, h, edge)
    q.box((l+r)*.5, .132, z+h-.025, r-l+.036, .079, .039, edge)
    q.box(r-gap+.023, .175, z+1.098, .021, .022, .169, m.seal)
    # 少量窗帘收在开启扇内侧。
    if seed % 3 == 2:
        for j in range(3):
            a, b = r-.030*(j+1), r-.030*j
            q.face(((a, .108, z+.074), (b, .108, z+.074),
                    (b, .126, z+h-.021), (a-.019, .108, z+h-.021)), m.cloth[0])


def _laundry(q, m, i, level):
    # R11 杆中心 y=.702，杆顶距本层板面 2.715。吊点按旧杆的实际区间布置。
    root = q.center(i)
    seed = q.k*3 + i*11 + level*7
    z = .18 + 3.05*level + 2.703
    # 门厅外缘部分旧杆只有杆身。补吊筋，顶端落入上层挑板底面。
    if abs(root) >= 8.3 or level > 2:
        for side in (-1, 1):
            q.box(root+side*(q.step*.5-.353), .702, z-.007, .021, .022, .222, m.wire)
    side = 1 if seed % 2 else -1
    count = (2, 1, 3, 2, 2)[(q.k*level+i) % 5]
    for j in range(count):
        x = root + side*(.122 + .026*(seed % 7) + (j - (count-1)*.5)*.538)
        y = .695 + .03*(j % 2)
        hem = z - (.81, .99, 1.10, .93, .762)[(seed+j) % 5]
        col0 = m.cloth[(seed//3 + level + j*(2+i % 3)) % 6]
        # 衣架挂钩和肩线。只添到原杆上，避开已有杆端吊筋。
        q.beam((x, .702, z+.009), (x, y, z-.113), .013, .014, m.wire)
        for s in (-1, 1):
            q.beam((x, y, z-.102), (x+s*.185, y, z-.191), .014, .015, m.wire)
        if (seed//5+j) % 3 == 0:
            # 长巾搭过横杆。
            q.box(x, y, z-.19, .362, .024, .017, m.wire)
            top = z-.172
            w = .17
        else:
            top = z-.144
            w = .159 + .009*((seed+j) % 3)
            for s in (-1, 1):
                arm = [(x+s*a, y+b, z-c) for a, b, c in
                       ((.144, .012, .36), (.224, .032, .397),
                        (.247, .001, .232), (.101, .0, .151))]
                q.face(arm[::s], col0)
        # 交替折面，衣摆有少量不齐。无材质贴片。
        strips = []
        for u in range(6):
            a = (u*.4 - 1)*w
            h = hem + .021*sin(seed+u)
            strips.append(((x + a*1.11 + .025*side, y+.043*(u % 2), h),
                           (x + a, y+.007*(u % 2)-.003, top-.04*abs(a)/w)))
        for (a,b), (c,d) in zip(strips, strips[1:]):
            q.face((a,c,d,b), col0)


def _court(q, m):
    for i in range(q.count):
        x = q.center(i)
        # 入口 ±8.3 m 内的常规跨，R11 强制布机。首层洞口和二层号牌跨例外。
        if abs(x) >= 8.3:
            continue
        for f in range(3):
            if f == 0 and abs(x) < (q.step-.141)*.5 + q.width*.5 + .538:
                continue
            if f == 0:
                _grille(q, m, i)
            if (f == 1 and q.k in (11, 12)
                    and abs(x - q.width*.5 - .334) < .51*q.step + .33):
                continue
            _unit(q, m, x, .18+3.05*f)
    for level, bays in enumerate(_SLIDE[q.k], 1):
        for i in bays:
            _sash(q, m, i, level)
    for level, bays in enumerate(_HANG[q.k], 1):
        for i in bays:
            _laundry(q, m, i, level)



# 楼梯原侧窗，起终点、中心距、玻璃宽、开扇朝向及楼层（底层为零）。
# 11 号两端分别校准。12 号为较窄的二联窗，不套用三联窗边格。
_STAIRS = {
    8: (((-89.1260, 427.8198), (-100.6501, 438.6328), 4.01389, 3.729, -1, (1, 3)),),
    10: (((-72.1591, 524.8177), (-84.9147, 530.9118), 10.545902, 3.729, 1, (2, 4)),),
    11: (((-7.2111, 470.3024), (.7273, 481.1680), 3.417971, 3.729, -1, (1, 2, 4)),
         ((-57.0529, 479.2455), (-48.1418, 472.3448), 2.862743, 3.444665, -1, (1, 3))),
    12: (((-5.4469, 434.8634), (-11.7531, 439.6903), 2.017136, 2.329396, -1, (1, 4)),
         ((-74.2136, 446.8398), (-79.0239, 442.0484), 5.064923, 1.943463, 1, (2, 3))),
}


def _vent(k, g, m, span):
    a, b, center, width, side, floors = span
    q = _Wall(k, g, (a, b, center, 0., 1))
    out = width*.5-.03
    inner = width/6+.078 if width > 3 else .023
    x = side*(inner+out)*.5
    half = (out-inner)*.5
    for f in floors:
        z = .18 + 3.05*f + .428 + 2.24
        y = .972 + (.185, .245, .31)[(k+f) % 3]
        q.box(x, .909, z-.574, 2*half, .051, .548, m.shade)
        q.box(x, .963, z-.045, 2*half, .048, .046, m.silver)
        q.box(x, y, z-.523, 2*half, .046, .048, m.silver)
        for s in (-1, 1):
            xx = x + s*(half-.021)
            q.beam((xx, .971, z-.021), (xx, y, z-.501), .041, .041, m.silver)
            q.beam((xx, .924, z-.547), (xx, .971+(y-.971)*.74, z-.376),
                   .019, .016, m.bronze)
        u = half-.030
        q.face(((x-u, y, z-.504), (x+u, y, z-.504),
                (x+u, .971, z-.021), (x-u, .971, z-.021)), m.mist)


def _shelter(g, m):
    # 本十二西南 B25。沿 R11 的 185° 局部坐标，用棚后四根柱子做定位。
    # 不加立柱、充电器或标牌。原车棚地面、符号、斜撑、排水管原位保留。
    angle = radians(185)
    u, v = cos(angle), sin(angle)
    def p(x, y, z):
        return (-74.22+u*x-v*y, 416.62+v*x+u*y, .027+z)

    def top(y):
        return 2.536-.015*y-.118*y*y

    def band(x, y, z, w, d, h, mat0):
        g.box(p(x,y,z), w, d, h, angle, mat0)

    w = 7.4123*.5
    xs = [(w-.141)*(2*j/3-1) for j in range(4)]
    for x in xs:
        # 64376 图 8 仅作同校白漆弧撑的构造参考。弧撑从后柱接至弧肋。
        for z in (1.735, 2.041):
            g.tube(p(x,1.246,z-.052), p(x,1.246,z+.052), .082, m.canopy, 12)
        pts = []
        for i in range(9):
            a = i/8
            y = 1.195-1.212*a
            z = 2.041+.379*(2*a-a*a)
            pts.append(p(x,y,z))
        for a,b in zip(pts,pts[1:]):
            g.tube(a,b,.032,m.canopy,8,cap=False)
        # 正面檐条端部下翻压边，扣住旧横檩。内侧三角连接板设在原撑头。
        for offset in (-.026, .026):
            xx = x+offset
            tri = [p(xx,1.210,1.735), p(xx,1.210,1.928), p(xx,.920,1.926)]
            g.face(tri if offset>0 else tri[::-1],m.canopy)
        band(x,-1.469,top(-1.48)-.129,.106,.098,.064,m.rim)
        for sign in (-1,1):
            g.tube(p(x+sign*.030,-1.512,top(-1.48)-.100),
                   p(x+sign*.030,-1.531,top(-1.48)-.100),.010,m.bronze,6)
    band(0,-1.509,top(-1.48)-.103,2*w+.025,.035,.027,m.rim)
    # 开敞端与顶板下沿的窄槽，随原拱形顶板折线走，不叠盖原青色饰带。
    for end in (-1,1):
        x = end*(w+.016)
        for i in range(20):
            a = -1.48 + i*.148
            b = a+.148
            g.beam(p(x,a,top(a)-.037),p(x,b,top(b)-.037),.023,.024,m.rim)
    # 檩间浅色接缝与短压片。保留原顶面的可见厚度。
    for y in (-1.099, -.341, .396, 1.097):
        z = top(y)-.019
        band(0,y,z,2*w-.048,.035,.026,m.canopy)
        for x in xs:
            band(x,y,z-.114,.128,.063,.057,m.rim)


def decorate(s):
    c = col(s, 'R12·east1·河东本科公寓七至十二号')
    m = _finishes()
    for k in _WALLS:
        g = Craft()
        q = _Wall(k, g)
        _door(q, m)
        _court(q, m)
        if k == 11:
            _eleven(q, m)
        for span in _STAIRS.get(k, ()):
            _vent(k, g, m, span)
        g.save(c, _PREFIX+'本'+_NAMES[k]+'号楼·门窗与内院阳台',
               '以原墙线、门轴及设备实位装配。七号门框和十一号转角参考校方实景，其余窗序、开扇与晾晒为推演。')
    g = Craft()
    _shelter(g, m)
    g.save(c, _PREFIX+'本十二西南·弧撑与檐口',
           '依既有短棚原柱和顶板补节点。认领区方位有校方记录，棚型和节点为推演。')
