"""闵行河东本科公寓。沿 R11 已核对的门厅墙线装配，不改底模。"""
from studio import *
from math import atan2, cos, hypot, sin, tau
from types import SimpleNamespace


_PREFIX = 'R12·east2·'
# R11 residence._PLAN 中正门墙段两端（世界坐标）、门轴偏距、洞宽和跨数。
# 校图 build 索引依次为 67、68、66、48、49、50、51、52。墙线已翻转图纸 Y。
_WALLS = {
    13: ((-23.2334, 609.1955), (12.4942, 622.0716), 14.25, 5.60, 11),
    14: ((24.9009, 592.1062), (-13.3910, 579.2310), 20.50, 5.50, 12),
    15: ((35.5789, 497.6962), (61.4495, 477.5080), 17.00, 5.60, 9),
    16: ((52.8093, 442.7677), (15.9808, 460.5876), 15.25, 5.35, 12),
    19: ((110.6083, 518.7002), (137.2003, 506.4877), 16.50, 5.40, 8),
    20: ((142.4442, 457.0357), (106.1394, 475.8619), 17.00, 5.35, 12),
    21: ((180.7535, 532.9693), (207.8648, 522.7900), 14.00, 5.30, 8),
    22: ((221.8732, 469.2668), (183.5210, 484.0208), 21.00, 5.65, 12),
}
_NAMES = {13: '十三', 14: '十四', 15: '十五', 16: '十六',
          19: '十九', 20: '二十', 21: '二十一', 22: '二十二'}

# 各行从二层起，每层按面对正门时从左到右的跨号（从 0 起）。
# 只在 R11 已有杆且没有旧织物的跨内挂衣。推拉扇与挂衣分开排布。
_HANG = {
    13: ((2, 5), (3, 6), (4, 7), (2, 6)),
    14: ((5, 7), (4, 6), (4, 8)),
    15: ((2, 4), (5,), (3, 7)),
    16: ((3, 6), (2, 4), (6,), (5,)),
    19: ((3, 6), (4,), (3, 7), (0, 6)),
    20: ((4,), (3, 6), (4, 7), (4,)),
    21: ((2, 5), (1, 3), (4,), (4, 6)),
    22: ((8,), (4, 7), (8,), (3, 5)),
}
_SLIDE = {
    13: ((1, 3, 6), (2, 5), (5, 8), (4, 7), (3, 5)),
    14: ((4, 6, 8), (3, 5, 7), (4, 7), (5, 9), (4, 6)),
    15: ((3, 6), (2, 4, 6), (4, 6), (3, 5)),
    16: ((2, 4, 5), (3, 6), (3, 5), (4, 6), (2, 5)),
    19: ((2, 4, 7), (1, 3, 5, 6), (2, 4, 6), (3, 7)),
    20: ((2, 3, 6), (4, 5), (3, 6), (2, 5), (3, 6)),
    21: ((1, 3, 4), (2, 4, 5), (1, 3), (3, 5)),
    22: ((3, 4, 5), (5, 6, 8), (4, 7), (5, 8), (4, 7)),
}


def _finishes():
    def finish(name, color, rough=.60, metal=.0):
        return mat(_PREFIX + name, color, rough, metal)
    return SimpleNamespace(
        render=finish('门侧暖白抹面', 'e1dbd0', .81),
        edge=finish('浅灰挑口', 'c8c3b9', .76),
        void=finish('百叶内衬', '383837', .84),
        blade=finish('灰褐斜百叶', '807b75', .46, .28),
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


def _nineteen(q, m):
    # 60152 图 8：以既有圆牌为锚，左凹百叶、右折窗。旧牌背板前沿 1.128，
    # 左右边 2.6225、3.4455。二层旧窗下缘 4.759，保留整幅旧窗。
    # 三面包口靠在实墙上。原一层百叶、下檐和牌面完全外露。
    q.box(1.895, .877, 3.242, .233, .366, 1.411, m.render)
    q.box(2.484, .909, 3.242, .279, .430, 1.411, m.render)
    q.box(2.178, .755, 3.242, .333, .121, 1.411, m.void)
    for x in (2.033, 2.323):
        q.box(x, .896, 3.245, .032, .164, 1.394, m.bronze)
    for j in range(16):
        z = 3.304 + j*.084
        q.face(((2.040, .998, z-.031), (2.316, .998, z-.031),
                (2.316, .908, z+.031), (2.040, .908, z+.031)), m.blade)
        q.panel(2.178, .998, z-.046, .276, .015, m.silver)
    # 右侧在原实墙范围内做凹进的磨砂边窗，不向下侵入坡道或门头。
    q.box(3.705, .907, 3.242, .521, .427, 1.411, m.render)
    q.box(4.535, .904, 3.827, 1.142, .422, .826, m.render)
    q.box(4.942, .876, 3.242, .328, .366, .586, m.render)
    q.box(4.371, .817, 3.242, .815, .245, .586, m.seal)
    q.box(4.371, .941, 3.286, .764, .009, .496, m.mist)
    q.box(4.371, .994, 3.242, .815, .114, .045, m.silver)
    q.box(4.371, .988, 3.778, .815, .103, .048, m.bronze)
    for x in (3.991, 4.752):
        q.box(x, .986, 3.286, .041, .098, .494, m.silver)
    q.box(4.655, .961, 3.287, .023, .040, .493, m.silver)
    q.box(3.034, .905, 4.536, .821, .422, .117, m.render)
    q.box(3.444, .898, 4.653, 3.324, .502, .068, m.edge)


def _doors(q, m):
    # 门扇原宽、内退及门扇数与 R11 _lobby 一致。只在既有下横档上收口，
    # 保留胶条、合页、闭门器、拉手和玻璃色带。各扇之间留出真实扇缝。
    h = .405 if q.k % 2 else .375
    pair = q.k in (15, 20)
    n = 2 if pair else 4
    mid = .17 if pair else 0.
    frame = m.bronze if q.k in (19, 22) else m.silver
    for i in range(n):
        x = mid + (i - (n-1)*.5)*.946
        q.box(x, -.487, h+.068, .789, .014, .137, frame)
        for j in range(-6, 7):
            q.box(x + j*.057, -.480, h+.078, .007, .006, .117, m.blade)
        q.box(x, -.466, h+1.007, .790, .018, .049, frame)
    # 林荫下镀铝侧框包边，绕开外侧门禁和横亮窗。
    for side in (-1, 1):
        q.box(side*(q.width*.5-.242), -.462, h+.054, .043, .018, 2.111, frame)
    if q.k == 19:
        _nineteen(q, m)

def _unit(q, m, center, base):
    # R11 入口附近机身 0.748×0.323×0.506，缩尺 0.91。保留网罩及原托架。
    x = center - .5*q.step + .63
    z = base + 1.79
    y = .024 + .323*.91
    fx, fz = x - .071*.91, z + .509*.506*.91
    # 冲压的风口外圈和斜向侧散热孔。风口不盖住原有条栅和轴心。
    for i in range(12):
        a, b = tau*i/12, tau*(i+1)/12
        q.face([(fx+r*cos(t), y+d, fz+r*sin(t)) for r, t, d in
                ((.214, a, -.001), (.214, b, -.001),
                 (.194, b, .018), (.194, a, .018))], m.enamel)
    for j in range(6):
        zz = z + .099 + j*.049
        q.face(((x+.157, y-.001, zz+.017), (x+.259, y-.001, zz+.017),
                (x+.259, y+.012, zz), (x+.157, y+.012, zz)), m.fan)
    # 白色保温弯管循左侧留白下行，入墙，不跨过窗扇或原钢托。
    path = ((x-.33, .188, z+.216), (x-.391, .188, z+.177),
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
    edge = m.bronze if q.k in (13, 19) else m.silver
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
            if (f == 1 and q.k in (15, 19, 20, 22)
                    and abs(x - q.width*.5 - .334) < .51*q.step + .33):
                continue
            _unit(q, m, x, .18+3.05*f)
    for level, bays in enumerate(_SLIDE[q.k], 1):
        for i in bays:
            _sash(q, m, i, level)
    for level, bays in enumerate(_HANG[q.k], 1):
        for i in bays:
            _laundry(q, m, i, level)



# 60152 图 4 的端部上悬小气窗只作类型参照。两端点、窗轴（自段首），
# 外侧分格方向及推开层（底层记 0）。只取带原折角玻璃的楼梯端墙。
_STAIRS = {
    15: ((16.2980, 492.7986), (27.7562, 485.6966), 3.42409, -1, (1, 3)),
    16: ((78.4776, 447.0582), (64.0828, 453.4710), 4.00269, -1, (2, 4)),
    19: ((87.9239, 514.9141), (98.8478, 507.5088), 9.84522, 1, (1, 2, 4)),
    20: ((168.7200, 462.3502), (156.7714, 470.2738), 10.69548, 1, (1, 4)),
    21: ((158.0584, 527.6560), (169.0108, 518.7445), 3.58644, -1, (2, 3)),
    22: ((246.0864, 476.1020), (233.6153, 485.0293), 11.44144, 1, (1, 3, 4)),
}


def _vent(k, g, m):
    a, b, center, side, floors = _STAIRS[k]
    q = _Wall(k, g, (a, b, center, 0., 1))
    # R11 楼梯窗宽 3.729 m，三联，中间格较宽，两边气窗各净宽约 1.13 m。
    x = side*1.265
    for level in floors:
        z = .18 + 3.05*level + .428 + 2.24
        depth = (.186, .246, .303)[(k+level) % 3]
        y = .972 + depth
        q.box(x, .909, z-.574, 1.112, .051, .544, m.shade)
        q.box(x, .963, z-.045, 1.145, .048, .046, m.silver)
        q.box(x, y, z-.523, 1.144, .046, .048, m.silver)
        for s in (-1, 1):
            xx = x + s*.553
            q.beam((xx, .971, z-.021), (xx, y, z-.501), .041, .041, m.silver)
            q.beam((xx, .924, z-.547), (xx, .971+depth*.74, z-.376),
                   .019, .016, m.bronze)
        q.face(((x-.545, y, z-.504), (x+.545, y, z-.504),
                (x+.545, .971, z-.021), (x-.545, .971, z-.021)), m.mist)


def decorate(s):
    c = col(s, 'R12·east2·河东本科公寓十三至十六及十九至二十二号')
    m = _finishes()
    for k in _WALLS:
        g = Craft()
        q = _Wall(k, g)
        _doors(q, m)
        _court(q, m)
        if k in _STAIRS:
            _vent(k, g, m)
        g.save(c, _PREFIX + '本' + _NAMES[k] + '号楼·门厅与内院阳台',
               '沿原门轴与实有阳台配件装配。十九号牌侧百叶依据校方现场图，其余开扇、管线与晾衣分布为推演。')
