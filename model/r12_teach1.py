"""华师大闵行第一教学楼。R11 后追加，单位米，详见 qa/r12_teach1/sources.md。

局部 u 沿第 7 边向北，d 向楼外，z 为世界高程。原墙、窗、檐和门厅各有
自己的出挑量，不能以同一平面外推。全部尺寸来自原工程配准或照片比例估计。
"""
from studio import *
from types import SimpleNamespace

_P = 'R12·teach1·'
_BATCH = ('东门两翼与五层方窗', '通高门厅与折面侧窗', '长翼窗墙与分层挑檐',
          '东门折边雨篷', '门后自习区')
_PITCH = 4.12


def _palette():
    def make(label, color, rough=.58, metal=0., grain=0.):
        return mat(_P + label, color, rough, metal, grain=grain)

    return SimpleNamespace(
        red=tuple(make(n, c, .735, grain=15.5) for n, c in (
            ('陶红面砖', 'ad594d'), ('陶红面砖浅烧', 'b15d50'), ('陶红面砖沉色', 'a95549'))),
        joint=make('砖缝背衬', '694037', .81),
        reveal=make('陶红窗膀', '864539', .77, grain=12.5),
        edge=make('压口暗边', '2e393d', .42, .35),
        rail=make('灰铝窗框', '687678', .35, .53),
        slim=make('内扇细框', '495554', .39, .37),
        silver=make('缎面铝板', 'afb7b6', .37, .45),
        chalk=make('暖白挑檐', 'e6e4db', .50, .17),
        under=make('檐底象牙灰', 'cbc9c1', .66, .10),
        cap=make('压顶银边', 'c6c8c4', .34, .56),
        frost=make('灰青层间釉玻璃', '88999c', .33, .24),
        glass=tuple(make(n, c, .20, .30) for n, c in (
            ('折窗明玻', '617b82'), ('折窗青玻', '485f68'), ('折窗烟玻', '3d535d'))),
        white=make('柜格暖白', 'f0ede5', .51),
        wood=make('浅橡木隔板', 'd7b18c', .56, grain=11.),
        birch=make('木色柜门', 'c99b73', .56, grain=9.5),
        felt=make('灰褐吸音背板', '635d5a', .86),
        table=make('白色自习桌面', 'f6f4eb', .41),
        leg=make('桌脚银灰方管', 'a5adb0', .39, .32))


class _Wall:
    def __init__(self, a, b):
        x, y = a
        dx, dy = b[0] - x, b[1] - y
        length = hypot(dx, dy)
        self.x, self.y = x, y
        self.c, self.s = dx / length, dy / length
        self.angle = atan2(dy, dx)
        self.g = Craft()

    def xyz(self, u, d, z):
        return self.x + u*self.c + d*self.s, self.y + u*self.s - d*self.c, z

    def box(self, l, r, a, b, z, t, material):
        if min(r-l, b-a, t-z) < .0009:
            raise ValueError(('一教尺寸', l, r, a, b, z, t))
        self.g.box(self.xyz((l+r)/2, (a+b)/2, z), r-l, b-a, t-z, self.angle, material)

    def face(self, pts, material):
        self.g.face([self.xyz(*q) for q in pts], material)

    def skin(self, l, r, back, depth, z, top, material, side=None, bevel=0.):
        """向外的面板与四壁；靠已有基层的一面开口，避免重合内面。"""
        if min(r-l-2*bevel, depth-back, top-z-2*bevel) < .0008:
            raise ValueError(('一教折板尺寸', l, r, back, depth, z, top))
        rim = [(l, back, z), (r, back, z), (r, back, top), (l, back, top)]
        front = [(l+bevel, depth, z+bevel), (r-bevel, depth, z+bevel),
                 (r-bevel, depth, top-bevel), (l+bevel, depth, top-bevel)]
        self.face(front, material)
        for i in range(4):
            j = (i+1) % 4
            self.face((rim[i], rim[j], front[j], front[i]), side or material)

    def fold(self, l, r, section, materials):
        """沿 u 挤出的凸折板，截面按 (d,z) 逆时针，端头闭合。"""
        for j, ((a, z), (b, t)) in enumerate(zip(section, section[1:]+section[:1])):
            self.face(((l, a, z), (r, a, z), (r, b, t), (l, b, t)), materials[j])
        self.face([(l, d, z) for d, z in section], materials[1])
        self.face([(r, d, z) for d, z in reversed(section)], materials[1])


def _tile(w, m, l, r, z, t, d, i):
    # 缝底和釉面分别建模，避免在墙上叠画一套穿过窗洞的线。
    c = m.red[(0, 1, 0, 2, 0, 0, 1, 2, 0, 0, 0)[i % 11]]
    w.skin(l, r, d-.013, d, z, t, c, m.joint, .008)


def _cheeks(w, m):
    # 旧贴面 d=.135，旧嵌缝最高 .1435。折边留通风腔，挂接点避开旧嵌缝。
    # 雨篷两侧及门斗框须留槽。旧方窗玻璃 .180、框 .2635、下槛 .361。
    for right, grid in enumerate(((.076, 1.095, 2.285, 3.302),
                                  (12.698, 13.877, 15.05, 16.223, 17.402))):
        for k in range(5):
            off = k*_PITCH
            levels = [off+z for z in (.522, 1.085, 1.673, 2.342, 3.023, 3.823, 4.642)]
            if k == 4:
                levels[-1] = 20.49
            for colno, (x0, x1) in enumerate(zip(grid, grid[1:])):
                opening = not right and colno == 1
                end = (not right and colno == 2) or (right and colno == 0)
                for j, (z0, z1) in enumerate(zip(levels, levels[1:])):
                    if opening and j in (2, 3):
                        continue
                    notch = k == 0 and j == 5 and end
                    cuts = (z0, 4.095, 4.405, z1) if notch else (z0, z1)
                    for za, zb in zip(cuts, cuts[1:]):
                        l, r = x0, x1
                        if notch and za == 4.095:
                            if right:
                                l = 12.906
                            else:
                                r = 3.094
                        _tile(w, m, l, r, za, zb, .315, 5*colno+3*j+7*k+right)
                # 侧板下翻至墙面前。每一开间直接搁在原墙上，方窗保持洞口。
                intervals = [(levels[0], levels[2]), (levels[4], levels[-1])] if opening else [
                    (levels[0], levels[-1])]
                if end and k == 0:
                    intervals = [(levels[0], 4.095), (4.405, levels[-1])]
                    a, b = (12.906, x1) if right else (x0, 3.094)
                    w.box(a+.003, b-.003, .135, .302, 4.098, 4.402, m.reveal)
                for bottom, top in intervals:
                    w.box(x0+.002, x1-.002, .146, .302, bottom+.0015, top-.0015, m.reveal)
                    # 避让 1.17 米间距的老水平缝以及旧窗台。
                    z = bottom+.053
                    if z % 1.17 < .045 or z % 1.17 > 1.075:
                        z += .095
                    w.skin(x0+.21, x0+.32, .135, .146, z, z+.056, m.reveal)
    for k in range(5):
        h = k*_PITCH
        # 压入内口的阴边，向外续出金属下槛，原玻璃全保留。
        for l, r in ((1.095, 1.149), (2.231, 2.285)):
            w.box(l, r, .179, .302, 1.768+h, 2.970+h, m.reveal)
        w.box(1.095, 2.285, .179, .302, 2.970+h, 3.023+h, m.reveal)
        w.skin(1.105, 2.275, .361, .397, 1.699+h, 1.757+h, m.silver, m.rail, .005)
        w.skin(1.674, 1.706, .180, .219, 1.811+h, 2.917+h, m.slim, m.edge, .003)
        # 折入窗膀的端面，衔接原有 .176 米的陶红底板。
        for a, b in ((1.122, 1.146), (2.234, 2.258)):
            w.skin(a, b, .176, .179, 1.777+h, 2.989+h, m.reveal)
    # 将门上原 8 格中最外侧两格收进红色窗膀。留下的 6 格与 6.72 米玻璃门对位。
    for n, (l, r) in enumerate(((3.302, 4.624), (11.376, 12.698))):
        w.box(l+.002, r-.002, .451, .540, 4.407, 20.487, m.reveal)
        courses = [4.405] + [k*_PITCH+h for k in range(1, 5)
                              for h in (.522, 1.085, 1.673, 2.342, 3.023, 3.823)] + [20.49]
        for j, (z, t) in enumerate(zip(courses, courses[1:])):
            _tile(w, m, l, r, z, t, .553, 3*j+n)
        # .442 是既有竖向浅框的最外皮。外折边和窄暗缝分别收住两侧通风腔。
        u = 3.40 if n == 0 else 12.60
        w.skin(u-.054, u+.054, .442, .451, 4.417, 20.184, m.rail)
        x = 3.302 if n == 0 else 12.698
        w.face(((x, .302, 4.406), (x, .451, 4.406), (x, .451, 20.488),
                (x, .302, 20.488))[::1 if n == 0 else -1], m.reveal)
        x = 4.622 if n == 0 else 11.378
        w.face(((x, .451, 4.406), (x, .350, 4.406), (x, .350, 20.129),
                (x, .451, 20.129))[::1 if n == 0 else -1], m.edge)
    w.box(3.304, 12.696, .451, .559, 20.49, 20.538, m.cap)
    # 幕墙的上端原来距墙顶下的红带约 0.37 m。折盖退在窗膀之后，向内接原墙。
    w.box(4.626, 11.374, .021, .450, 20.175, 20.490, m.reveal)
    w.skin(4.633, 11.367, .450, .486, 20.184, 20.489, m.red[0], m.reveal, .005)


def _glazing(w, m):
    # 旧门上幕墙实测网格 1.1125 × 1.22769。压条设于格内，原竖梃保持外露。
    step = 15.96/13
    for i in range(6):
        x = 4.6625 + 1.1125*i
        l, r = x+.036, x+1.1125-.036
        for j in (0, 3, 6, 9):
            z = 4.17 + step*j
            w.skin(l, r, .269, .352, z+(.241 if j == 0 else .036),
                   z+step-.035, m.frost, m.rail, .012)
        for j in (2, 5, 8, 11):
            z = 4.17 + step*j
            w.skin(l, r, .269, .351, z+.656, z+.701, m.rail, m.edge, .004)
            for a, b in ((l+.006, l+.032), (r-.032, r-.006)):
                w.skin(a, b, .269, .324, z+.736, z+step-.036, m.rail)
            w.skin(l+.006, r-.006, .269, .327, z+.705, z+.736, m.silver)
    # 右侧原玻璃竖带前缘 .693，坡道内扶手最近 .9397。抬到二道横梃以上
    # 才展开三个折面；1.66 米以下不增加任何进深。分格对准既有横梃。
    z0, dz = .59, 19.94/15
    zmin, zmax = z0+dz+.038, 20.565
    profile = [(17.45, .693), (17.962, .981), (19.738, .981), (20.25, .693)]
    for i, ((a, da), (b, db)) in enumerate(zip(profile, profile[1:])):
        div = 2 if i == 1 else 1
        # 折角的横向压框与两道斜侧玻璃同向。
        for j in range(1, 15):
            z, t = z0+j*dz+.038, z0+(j+1)*dz-.033
            for k in range(div):
                l, d = a+(b-a)*k/div, da+(db-da)*k/div
                r, e = a+(b-a)*(k+1)/div, da+(db-da)*(k+1)/div
                shade = m.frost if j in (3, 6, 9, 12) else m.glass[(i+(j//3)+k) % 3]
                w.face(((l, d, z), (r, e, z), (r, e, t), (l, d, t)), shade)
            w.face(((a, da, t), (b, db, t), (b, db, t+.071), (a, da, t+.071)), m.rail)
        for j in range(2, 16):
            z = z0+j*dz
            w.face(((a, da, z-.022), (b, db, z-.022), (b, db+.023, z-.022),
                    (a, da+.023, z-.022)), m.edge)
            w.face(((a, da+.023, z-.022), (b, db+.023, z-.022), (b, db+.023, z+.022),
                    (a, da+.023, z+.022)), m.silver if j % 3 == 0 else m.rail)
            w.face(((a, da+.023, z+.022), (b, db+.023, z+.022),
                    (b, db, z+.022), (a, da, z+.022)), m.rail)
    for u in (17.962, 18.85, 19.738):
        for j in range(1, 15):
            b, t = z0+j*dz+.038, z0+(j+1)*dz-.022
            w.skin(u-.021, u+.021, .981, 1.028, b, t, m.rail, m.edge, .004)
    for z, mat0 in ((zmin, m.under), (zmax+.003, m.cap)):
        loop = [(a, d, z) for a, d in profile]
        w.face(loop[::-1] if z == zmin else loop, mat0)
    for a, b in ((17.418, 17.45), (20.25, 20.282)):
        w.skin(a, b, .693, .725, zmin, zmax, m.silver, m.rail, .003)


def _classrooms(w, m):
    l, r = 20.28, 53.5
    bay = (r-l)/12
    # 首个窗间带原为白板，沿用原分层高程。上三道白带仍透出原有浅色窗台。
    # 新红带在窗台银边 d=.359 之外落下，接住一、二层之间的折边。
    for j in range(24):
        a, b = l+j*bay/2, l+(j+1)*bay/2
        for k, (bottom, top) in enumerate(((3.975, 4.685), (4.685, 5.373))):
            _tile(w, m, a+.018 if j == 0 else a, b, bottom, top, .382, j*7+k)
    w.box(l+.019, r-.002, .351, .369, 3.978, 5.372, m.reveal)
    for j in range(12):
        a = l+(j+.5)*bay
        w.skin(a-.032, a+.032, .2955, .351, 4.737, 5.318, m.reveal)
    for k in range(5):
        z = k*_PITCH
        # 24 扇既有玻璃及上悬开启面保留；新合扇只落到原横梃下沿。
        for i in range(24):
            x = l+(i+.5)*bay/2
            w.skin(x-.016, x+.016, .100, .149, z+1.473, z+3.045, m.slim, m.edge, .003)
        if k == 0:
            continue
        # 原窗头 d=.294，第二道滴水边 .4615。折檐接原窗头，向北跨过端部
        # 红垛，止于旧白垂带 (u=55.875)。上唇与下唇错开，阴缝可透出。
        x0, x1 = 20.305, 55.853
        w.fold(x0, x1, [(.294, z+3.512), (.841, z+3.512), (.868, z+3.547),
                         (.868, z+3.605), (.294, z+3.605)],
               [m.under, m.silver, m.chalk, m.chalk, m.under])
        w.fold(x0, x1, [(.465, z+3.631), (.858, z+3.631), (.889, z+3.655),
                         (.889, z+3.842), (.864, z+3.877), (.465, z+3.923)],
               [m.edge, m.cap, m.chalk, m.chalk, m.cap, m.under])
        # 内缩暗槽和桁端；不碰上悬扇最外缘 d=.406、最高点 z+3.4753。
        w.box(x0+.007, x1-.007, .496, .812, z+3.605, z+3.631, m.edge)
        # 端部红垛上的折檐回口。最后一条竖带封至既有 .135 米墙面。
        for x in (53.853, 55.635):
            w.box(x-.053, x+.053, .135, .294, z+3.521, z+3.592, m.under)
        if k >= 2:
            for i in range(12):
                x = l+bay*i
                w.skin(max(20.307, x+.003), x+bay-.003, .2955, .343,
                       z+.482, z+1.257, m.chalk, m.under, .006)
        # 收住原来穿过白挑檐的第二条过亮细边，基线后退到 .4615。
        w.skin(20.314, 53.497, .4615, .465, z+3.883, z+3.912, m.under)
    # 教室末端白色竖带，顺已有宽 0.75 m 的转角梁收边，端缝与檐尖对位。
    for i in range(10):
        bottom = .531+i*2.0
        w.skin(55.881, 56.607, .565, .618, bottom, bottom+1.991, m.chalk, m.under, .009)


def _canopy(w, m):
    # 楼名在 d=2.067..2.111、z=3.806..4.240。仅封前、侧边，保留上玻璃。
    axis, split = 8., 9.58/8
    for j in range(8):
        l = axis-4.79+split*j
        r = l+split
        w.fold(l+.005, r-.005, [(3.132, 4.095), (3.168, 4.095), (3.211, 4.140),
                                (3.211, 4.350), (3.189, 4.372), (3.132, 4.372)],
               [m.edge, m.rail, m.silver, m.cap, m.cap, m.rail])
        w.skin(l+.069, r-.069, 3.0865, 3.132, 4.130, 4.244, m.edge)
    w.box(3.135, 12.865, 3.134, 3.168, 4.064, 4.095, m.edge)
    for l, r in ((3.099, 3.123), (12.877, 12.901)):
        w.box(l, r, .341, 3.188, 4.101, 4.385, m.silver)
        a, b = (r, 3.1575) if l < 8. else (12.8425, l)
        w.box(a, b, .364, 2.92, 4.173, 4.329, m.rail)
    # 篷侧受力收头延续两片柱顶，前端保留 0.04 m 阴缝，避开灯、字及阶下视线。
    for l, r in ((3.635, 3.975), (12.025, 12.365)):
        w.fold(l, r, [(2.059, 3.793), (2.203, 3.793), (2.907, 4.034),
                      (2.907, 4.110), (2.059, 4.110)],
               [m.under, m.under, m.silver, m.rail, m.under])


def _study(w, m):
    # 柜列与旧横板的边缘相接。旧格内保留原木色，补灰背板、白柜门和开放格；
    # 避开旧墙背后的分隔竖条、软座靠背及环灯。
    for l, r in ((5.124, 6.670), (9.061, 10.874)):
        w.box(l, r, -6.464, -6.234, .731, .827, m.felt)
        stride = (r-l-.045)/3
        for j in range(4):
            a = l+stride*j
            w.box(a, a+.045, -6.466, -6.227, .827, 2.559, m.white)
        for j in range(3):
            a = l+j*stride+.045
            b = l+(j+1)*stride
            for h in (.827, 1.225, 1.706, 2.146):
                w.box(a, b, -6.462, -6.233, h, h+.047, m.wood)
            for k, (z, t) in enumerate(((.874, 1.225), (1.272, 1.706),
                                         (1.753, 2.146), (2.193, 2.559))):
                n = (j+2*k+(1 if l > 8 else 0)) % 5
                if n in (0, 3):
                    w.box(a, b, -6.465, -6.462, z, t, m.wood)
                    w.skin(a+.007, b-.007, -6.462, -6.232, z+.007, t-.007,
                           m.white if n == 0 else m.birch, m.wood, .004)
                else:
                    w.box(a, b, -6.464, -6.443, z, t, m.felt if n == 2 else m.white)
        w.box(l, r, -6.464, -6.224, 2.559, 2.609, m.white)
    w.box(6.684, 9.047, -6.464, -6.245, .731, 1.215, m.white)
    for j in range(3):
        a = 6.82812+j*.71232
        b = a+.65032
        for k, (z, t) in enumerate(((1.278, 1.706), (1.759, 2.146), (2.199, 2.556))):
            if (j, k) in ((0, 1), (1, 2), (2, 0)):
                w.box(a+.001, b-.001, -6.663, -6.461, z, t, m.wood)
                w.skin(a+.009, b-.009, -6.461, -6.228, z+.007, t-.007,
                       m.birch if k == 0 else m.white, m.wood, .004)
            else:
                w.box(a+.001, b-.001, -6.659, -6.644, z, t, m.felt if j == 1 else m.white)
    # 照片中的窄白桌与银灰方腿。两张桌都留在各自座前，中央通道完整贯通。
    for x in (6.40, 9.60):
        a, b = x-.497, x+.497
        w.box(a, b, -5.272, -4.680, 1.412, 1.459, m.table)
        w.box(a+.038, b-.038, -5.227, -4.722, 1.378, 1.412, m.leg)
        for u in (a+.068, b-.068):
            for d in (-5.188, -4.766):
                w.box(u-.018, u+.018, d-.018, d+.018, .731, 1.378, m.leg)


def decorate(s):
    """只追加独立网格；不更新、隐藏或替换任何原对象、材质或数据块。"""
    if s.objects.get(_P + _BATCH[0]) is not None:
        return
    if s.objects.get('R11 · 教学 · 第一教学楼 · 东侧主门') is None:
        raise RuntimeError('请先加载 R11 闵行第一教学楼东侧主门')
    building = json.loads((ROOT / 'docs' / 'data' / 'campus.json').read_text('utf8'))['build'][30]
    assert building['n'] == '第一教学楼'
    footprint = [(x, -y) for x, y in building['p'][0]]
    a, b = footprint[7], footprint[6]
    if a != (242.26, -104.44) or b != (224.04, -47.18):
        raise ValueError('第一教学楼东墙轮廓已变化，需重新配准')
    m = _palette()
    group = col(s, 'R12·teach1·第一教学楼')
    total = 0
    for label, build in zip(_BATCH, (_cheeks, _glazing, _classrooms, _canopy, _study)):
        w = _Wall(a, b)
        build(w, m)
        total += len(w.g.f)
        o = w.g.save(group, _P + label, '闵行一教东翼。柜格配色有题注实拍。立面分格、构造与尺寸按原模和同组影像推演。')
        o['建筑'] = building['n']
    assert total <= 35000
