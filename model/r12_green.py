"""闵行绿色化学材料大楼。沿用 science.py 的东、南局部轴，单位米。"""

import math

from studio import *

_P = "R12·green·"
_GROUP = _P + "绿色化学材料大楼（两楼、东西裙房）"
_A = math.atan2(0.3106764, 0.9505157)
_C, _S = math.cos(_A), math.sin(_A)
_AX = np.array(((_C, _S, 0.0), (_S, -_C, 0.0), (0.0, 0.0, 1.0)))
_ZERO = np.array((20.0, -642.0, 0.0))


def _world(x, s, z):
    return (20.0 + x * _C + s * _S, -642.0 + x * _S - s * _C, z)


def _box(g, x0, x1, s0, s1, z0, z1, m):
    if min(x1 - x0, s1 - s0, z1 - z0) < 0.0005:
        raise ValueError(("绿材构件尺寸不符", x0, x1, s0, s1, z0, z1))
    g.box(_world((x0 + x1) / 2, (s0 + s1) / 2, z0), x1 - x0, s1 - s0, z1 - z0, _A, m)


def _prism(g, xy, z0, z1, m, side=None):
    # (x,s) 为左手系。底面为世界顺时针，盖面为逆时针。
    area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(xy, xy[1:] + xy[:1]))
    if abs(area) < 1e-6 or z1 <= z0:
        raise ValueError("绿材折面退化")
    if area < 0:
        xy = xy[::-1]
    low = [_world(*v, z0) for v in xy]
    high = [_world(*v, z1) for v in xy]
    g.face(low, m)
    g.face(high[::-1], m)
    for i in range(len(low)):
        g.face([low[i], low[i - 1], high[i - 1], high[i]], side or m)


class _Palette:
    def __init__(self):
        def mk(label, color, rough=0.50, metal=0.0):
            return mat(_P + label, color, rough, metal)

        self.white = mk("冷白折板", "e6e9e6", 0.46, 0.14)
        self.moon = mk("银白折板侧面", "ccd5d5", 0.47, 0.24)
        self.edge = mk("银灰铝框", "99aaab", 0.33, 0.48)
        self.frame = mk("中庭深色铝框", "486065", 0.35, 0.49)
        self.black = mk("窗间阴缝", "223338", 0.60, 0.12)
        self.silver = mk("雨棚不锈钢收边", "b3bfbb", 0.31, 0.56)
        self.steel = mk("廊下细钢梁", "385057", 0.39, 0.45)
        self.sea = mk("弧面玻璃端部", "326468", 0.27, 0.27)
        self.band = mk("层间背漆玻璃", "30464f", 0.36, 0.24)
        self.tint = [
            mk("幕墙" + name + "玻璃", code, 0.245, 0.32)
            for name, code in (
                ("灰青", "42676e"),
                ("蓝灰", "415d68"),
                ("天光", "54787e"),
                ("石青", "38575f"),
                ("淡青", "688a89"),
                ("映水", "4c7374"),
            )
        ]
        self.foyer = [
            mk("门厅" + name + "玻璃", code, 0.227, 0.31)
            for name, code in (("蓝绿", "326266"), ("深青", "284e55"), ("映树", "3a6268"), ("浅青", "477476"))
        ]


_TOWERS = (
    ("北楼", "北向", -44.5, -54.0, -1),
    ("北楼", "南向", -44.5, -32.2, 1),
    ("南楼", "南向", -60.5, 54.0, 1),
    ("南楼", "北向", -60.5, 32.2, -1),
)


class _Local:
    """只调本楼独占网格的局部顶点和材质槽，不修改共享材质。"""

    def __init__(self, scene, name):
        ob = scene.objects.get(name)
        if (
            ob is None
            or ob.type != "MESH"
            or ob.data.users != 1
            or ob.modifiers
            or ob.library
            or ob.data.library
            or ob.data.shape_keys
        ):
            raise ValueError("需要独占的 R11 绿材构件 " + name)
        me = self.me = ob.data
        self.matrix = np.array(ob.matrix_world, dtype=float)
        self.xyz = np.empty((len(me.vertices), 3), np.float32)
        me.vertices.foreach_get("co", self.xyz.ravel())
        self.p = (self.xyz @ self.matrix[:3, :3].T + self.matrix[:3, 3] - _ZERO) @ _AX.T
        self.dest = self.p.copy()
        self.f = np.empty((len(me.loop_triangles), 3), np.int32)
        me.loop_triangles.foreach_get("vertices", self.f.ravel())
        self.polys = np.empty(len(self.f), np.int32)
        me.loop_triangles.foreach_get("polygon_index", self.polys)
        self.ids = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", self.ids)
        self.tags = np.asarray([m.name if m else "" for m in me.materials])[self.ids[self.polys]]
        self.extra = []

    def verts(self, selected):
        v = np.zeros(len(self.xyz), dtype=bool)
        v[self.f[selected].ravel()] = True
        return v

    def paint(self, selected, m):
        if np.any(selected):
            if m not in self.extra:
                self.extra.append(m)
            self.ids[self.polys[selected]] = len(self.me.materials) + self.extra.index(m)

    def prepare(self):
        changed = np.any(self.dest != self.p, axis=1)
        if changed.any():
            M = self.matrix
            self.xyz[changed] = (self.dest[changed] @ _AX + _ZERO - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
            f = self.f[changed[self.f].any(axis=1)]

            def cross(t):
                return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])

            if not np.all((cross(self.dest[f]) * cross(self.p[f])).sum(axis=1) > 0):
                raise ValueError("绿材改形发生翻面 " + self.me.name)
        self.changed = changed.any()

    def apply(self):
        if self.changed:
            self.me.vertices.foreach_set("co", self.xyz.ravel())
        if self.extra:
            for m in self.extra:
                self.me.materials.append(m)
            self.me.polygons.foreach_set("material_index", self.ids)
        self.me.update()


def _tower_fit(scene, m, tower, side, start, base, sign):
    prefix = tower + " · " + side + "｜"
    fins = _Local(scene, prefix + "竖向白鳍片与顶层百叶")
    wall = _Local(scene, prefix + "窗框，幕墙，层间板")
    x, s, z = fins.p.T
    d = (s - base) * sign
    joint = start + 3 * np.rint((x - start) / 3)
    upright = fins.verts(np.isin(fins.tags, ("V2 冷白", "V2 瓷白", "V2 暖釉")))
    # 保留原三米开间、首层和端柱。竖肋收根放宽外缘，表现折面。
    take = upright & (abs(x - joint) < 0.318) & (z > 5.15)
    if take.sum() < 1200:
        raise ValueError("绿材竖肋基线不匹配")
    front = (d > 0.47) & take
    fins.dest[front, 1] += sign * 0.168
    fins.dest[front, 0] = joint[front] + (x[front] - joint[front]) * 1.116
    back = (d < 0.0) & take
    fins.dest[back, 0] = joint[back] + (x[back] - joint[back]) * 0.813
    # 用完整开间和楼层配色。原门玻璃和共享材质不动。
    x, _, z = wall.p[wall.f].mean(axis=1).T
    col_index = np.floor((x - start) / 3).astype(int)
    level = np.floor((z - 5.15) / 4.48).astype(int)
    glass = np.isin(wall.tags, ["V2 R" + str(i) for i in range(1, 15)]) & (z > 5.18)
    code = (col_index * 7 + col_index // 4 + level * 5 + level // 3 + (3 if sign == 1 else 0)) % 19
    style = np.take([1, 3, 2, 0, 1, 0, 2, 3, 5, 0, 3, 1, 0, 4, 2, 0, 1, 3, 5], code)
    if tower == "北楼" and sign < 0:
        style = np.where((col_index + level * 3) % 9 == 1, 4, style)
    for i, material in enumerate(m.tint):
        wall.paint(glass & (style == i), material)
    wall.paint((wall.tags == "V2 科技灰") & (z > 5.3), m.band)
    # 沿 4.48 m 层距加厚 225 mm 挑边的前口。
    face = wall.verts(wall.tags == "V2 铝板")
    _, t, height = wall.p.T
    ledge = 5.1425 + 4.48 * np.rint((height - 5.1425) / 4.48)
    front = face & (abs(height - ledge) < 0.115) & ((t - base) * sign > 0.4) & (height > 8.5)
    wall.dest[front, 2] = ledge[front] + 1.44 * (height[front] - ledge[front])
    wall.dest[front, 1] += sign * 0.062
    if glass.sum() < 2000 or front.sum() < 700:
        raise ValueError("绿材窗列不匹配")
    return fins, wall


def _towers(g, m):
    # 屋顶照片中白色外围框连续收口。顶层灰带退到肋后，临河一侧可见纵深。
    for tower, _, start, base, sign in _TOWERS:

        def ledge(a, b, d0, d1, low, high, finish, base=base, sign=sign):
            v, w = sorted((base + sign * d0, base + sign * d1))
            _box(g, a, b, v, w, low, high, finish)

        ledge(start - 0.536, start + 105.536, 0.524, 0.789, 47.866, 48.159, m.white)
        ledge(start - 0.519, start + 105.519, 0.747, 0.804, 48.150, 48.192, m.moon)
        for i in range(35):
            x = start + 3 * i
            a, b = x + (0.56 if i == 0 else 0.330), x + (2.44 if i == 34 else 2.67)
            ledge(a, b, 0.182, 0.529, 47.821, 47.886, m.frame)
            # 原顶层女儿墙挡在细格前面，保留后部设备，将可见深槽放在板带外缘。
            ledge(a + 0.008, b - 0.008, 0.188, 0.227, 45.604, 47.833, m.black)
            ledge(a + 0.003, b - 0.003, 0.206, 0.296, 45.547, 45.629, m.frame)
            # 在双塔长立面两端强调连续玻璃与暗色层间的交接。
            if i < 3 or i >= 32:
                for level in range(3 if tower == "南楼" and i >= 26 else 1, 10):
                    z = 5.15 + (level - 1) * 4.48
                    ledge(a + 0.008, b - 0.008, -0.051, 0.102, z + 0.089, z + 0.412, m.band)
                    ledge(a + 0.013, b - 0.013, 0.078, 0.143, z + 0.404, z + 0.459, m.frame)


def _ends(g, m):
    # 错层窄缝在距中轴 36.379 和 39.068 m 两列。保留原来玻璃，给开口实际侧深。
    for x, sign, south in ((61, 1, -1), (-45, -1, -1), (45, 1, 1), (-61, -1, 1)):

        def part(d0, d1, a, b, z0, z1, finish, x=x, sign=sign, south=south):
            lo, hi = sorted((x + sign * d0, x + sign * d1))
            v, w = sorted((south * a, south * b))
            _box(g, lo, hi, v, w, z0, z1, finish)

        first = 3 if x == 45 else 1
        for k in range(first, 10):
            z = 5.15 + 4.48 * (k - 1)
            center = 36.379 if k % 2 else 39.068
            for s in (center - 0.433, center + 0.433):
                part(0.069, 0.186, s - 0.042, s + 0.042, z + 0.448, z + 4.068, m.moon)
            part(0.075, 0.201, center - 0.481, center + 0.481, z + 0.39, z + 0.461, m.frame)
            part(0.073, 0.185, center - 0.477, center + 0.477, z + 4.061, z + 4.128, m.white)
            # 两片楼梯间玻璃端部与暖白大面形成折边。东部错层浅槽保持原位。
            part(0.005, 0.112, 45.089, 45.143, z + 0.019, z + 4.457, m.steel)
            part(0.003, 0.103, 43.802, 46.431, z + 2.818, z + 2.864, m.frame)
        for t in (43.745, 46.486):
            part(0.051, 0.166, t - 0.060, t + 0.060, 14.022 if x == 45 else 5.114, 45.477, m.white)
        # 收窄山墙暗缝两侧的转角压边，在西侧斜向也可辨出折返。
        for u in (31.817, 54.382):
            part(0.065, 0.141, u - 0.093, u + 0.093, 14.038 if x == 45 else 5.119, 48.080, m.moon)


def _arc(g, m):
    # 北转角实测两条不同的基准曲线。首层圆心 (57,-18)，上层圆心 (57,-21)。
    # 首层最前的三个小面被主墙遮住，外饰从首个外露切点起步。
    def pt(r, angle, y):
        return (57 + r * math.cos(angle), y + r * math.sin(angle))

    def panel(a, b, y, inner, outer, z, h, material, trim):
        _prism(
            g, [pt(inner, a, y), pt(outer, a, y), pt(outer, b, y), pt(inner, b, y)], z, z + h, material, trim
        )

    da = math.pi / 24
    for j in range(9):
        a, b = j * da, (j + 1) * da
        if j == 0:
            # 最前一片跨过原弧切点至直段，保留与原 9 等分直段的对齐。
            continue
        panel(
            a + 0.0024,
            b - 0.0024,
            -18,
            7.991,
            8.064,
            0.294,
            3.248,
            m.foyer[(1, 1, 0, 2, 3, 2, 0, 2, 1)[j]],
            m.sea,
        )
        panel(a + 0.0023, b - 0.0023, -18, 7.995, 8.055, 3.585, 1.148, m.foyer[(j + 1) % 3], m.frame)
        for low, h, depth, finish in (
            (0.158, 0.158, 0.173, m.steel),
            (3.525, 0.077, 0.130, m.edge),
            (4.716, 0.229, 0.140, m.band),
            (4.945, 0.171, 0.199, m.edge),
        ):
            panel(a + 0.00029, b - 0.00029, -18, 7.985, 8 + depth, low, h, finish, finish)
        # 3 m 的收台用实体扇段封住，与上层外弧接合。
        _prism(
            g,
            [
                pt(8.156, a + 0.00034, -18),
                pt(8.156, b - 0.00034, -18),
                pt(7.935, b - 0.00034, -21),
                pt(7.935, a + 0.00034, -21),
            ],
            5.087,
            5.207,
            m.moon,
            m.frame,
        )
    for j in range(1, 10):
        angle = da * j
        panel(angle - 0.0053, angle + 0.0053, -18, 7.982, 8.146, 0.275, 4.941 - 0.275, m.frame, m.frame)
        panel(angle - 0.0022, angle + 0.0022, -18, 8.142, 8.173, 0.305, 4.395, m.edge, m.edge)
    # 折回直段，旧外壳从 (64.932,-16.956) 收到 (65,-29)。
    y_end = -18 + 8 * math.sin(da)
    for i in range(4):
        a = -21.0 + i * (y_end + 21) / 4
        b = -21.0 + (i + 1) * (y_end + 21) / 4
        _box(g, 64.920, 65.074, a + 0.018, b - 0.018, 0.301, 3.547, m.foyer[(i + 2) % 4])
        _box(g, 64.922, 65.067, a + 0.019, b - 0.019, 3.582, 4.767, m.foyer[(i + 1) % 3])
        _box(g, 64.919, 65.147, a - 0.035, a + 0.035, 0.270, 4.956, m.frame)
    for z0, z1 in ((0.152, 0.316), (3.529, 3.596), (4.742, 4.960), (4.960, 5.124)):
        _box(g, 64.916, 65.163, -21.012, y_end - 0.006, z0, z1, m.edge if z0 > 3 else m.steel)
    # 主幕墙与弧面交线，弧顶端在二层白墙前折回。
    _prism(
        g, [(59.965, -10.633), (60.165, -10.580), (60.165, -10.012), (59.972, -10.012)], 0.203, 5.015, m.frame
    )
    _prism(
        g,
        [(57.991, -13.548), (60.078, -13.840), (60.127, -10.455), (57.997, -10.486)],
        5.082,
        5.203,
        m.moon,
        m.edge,
    )
    for i in range(12):
        a, b = i * da, (i + 1) * da
        panel(a + 0.0003, b - 0.0003, -21, 8.113, 8.207, 9.946, 0.303, m.white, m.white)
        panel(a - 0.003, a + 0.003, -21, 8.038, 8.149, 5.469, 4.323, m.edge, m.edge)
        panel(a + 0.001, b - 0.001, -21, 8.044, 8.121, 8.716, 0.062, m.frame, m.frame)
    # 南端 5 m 半径圆角上部，合拢原分片之间转折的银色压框。
    for i in range(10):
        a, b = (i + 0.001) * math.pi / 20, (i + 0.999) * math.pi / 20
        for z0, z1 in ((5.224, 5.333), (9.402, 9.516), (13.796, 13.917)):
            _prism(
                g,
                [
                    (53 + r * math.cos(t), 55 + r * math.sin(t))
                    for r, t in ((5.056, a), (5.202, a), (5.202, b), (5.056, b))
                ],
                z0,
                z1,
                m.edge,
            )


def _west(g, m):
    # 依 obj_35 的西向低层玻璃体，x=3.3，s=-16.75 .. 28.75。
    # 不在地图西翼多边形的空地上另建实体。
    for i in range(28):
        a = -16.75 + 1.625 * i
        b = a + 1.625
        _box(g, 3.211, 3.314, a + 0.026, b - 0.026, 0.276, 3.344, m.foyer[(i + i // 3) % 4])
        _box(g, 3.227, 3.308, a + 0.028, b - 0.028, 3.387, 4.166, m.band)
    for i in range(29):
        s = -16.75 + 1.625 * i
        _box(g, 3.132, 3.306, s - 0.033, s + 0.033, 0.19, 4.219, m.frame)
        if i % 4 == 0:
            _box(g, 3.017, 3.140, s - 0.022, s + 0.022, 0.207, 4.201, m.edge)
    for z0, z1 in ((0.169, 0.283), (3.338, 3.401), (4.148, 4.241)):
        _box(g, 3.101, 3.312, -16.785, 28.785, z0, z1, m.steel)
    # 西向裙房的第二、三排窗。3.10 m 开间有 57% 为实体，余下是退进窗。
    for i in range(20):
        a = -31 + i * 3.1 + 1.767
        b = a + 1.333
        for z in (5.16, 9.59):
            _box(g, 27.776, 27.939, a + 0.638, a + 0.699, z + 0.247, z + 4.181, m.frame)
            _box(g, 27.762, 27.943, a - 0.008, b + 0.008, z + 1.281, z + 1.347, m.edge)
            _box(g, 27.666, 27.928, a - 0.027, a + 0.036, z + 0.241, z + 4.184, m.moon)
            _box(g, 27.657, 27.937, a + 0.004, b - 0.003, z + 0.208, z + 0.264, m.edge)
    # 连廊两端在投影上各有 5 m 深的透光顶。沿真实端框包边。
    for s in (-30.9, 31.0):
        _box(g, -8.132, -7.949, s - 2.488, s + 2.488, 4.985, 5.188, m.edge)
        for x in (-7.98, -6.336, -4.669, -3.003, -1.336, 0.331, 1.998):
            _box(g, x - 0.043, x + 0.043, s - 0.149, s + 0.148, 0.197, 5.024, m.steel)


def _entry(g, m):
    # 门斗外面 x=60，内层门扇 x=58.45，开间 s=-2.55..6.15。
    # 对照东向航照延长视觉上过薄的挑棚前口。保留门扇、原牌及悬索。
    _box(g, 64.037, 64.157, -5.587, 9.187, 3.929, 4.066, m.frame)
    _box(g, 64.133, 64.171, -5.573, 9.173, 4.061, 4.098, m.silver)
    _box(g, 64.048, 64.165, -5.578, 9.178, 3.911, 3.934, m.black)
    for j in range(10):
        a = -5.525 + j * 1.465
        _box(g, 64.152, 64.184, a + 0.012, a + 1.453, 3.946, 4.051, m.sea)
        # 分段玻璃压梁，从内楣延伸到外包边。避开原门厅嵌灯。
        for x in (61.493, 62.847):
            _box(g, x - 0.042, x + 0.042, a + 0.018, a + 1.447, 3.965, 4.033, m.steel)
            _box(g, x - 0.016, x + 0.016, a + 0.019, a + 1.446, 3.952, 3.974, m.silver)
    for j in range(11):
        a = -5.525 + j * 1.465
        _box(g, 60.322, 64.068, a - 0.024, a + 0.024, 3.880, 3.924, m.frame)
        _box(g, 63.829, 64.076, a - 0.042, a + 0.042, 3.870, 3.933, m.edge)
    for side in (-1, 1):
        a = 1.8 + side * 7.354
        _box(g, 60.278, 64.108, a - 0.055, a + 0.055, 3.889, 4.095, m.moon)
        # 保持牌底、灯带外露，两侧压条落在原玻璃转角柱外缘。
        for delta in (-0.310, 0.310):
            y = 1.8 + side * 6.465 + delta
            _box(g, 60.427, 60.503, y - 0.021, y + 0.021, 0.278, 3.323, m.edge)
        outer = 1.8 + side * 6.684
        inner = 1.8 + side * 5.311
        for x in (58.837, 59.522):
            y = 1.8 + side * 6.741
            _box(g, x - 0.036, x + 0.036, y - 0.080, y + 0.080, 0.296, 3.288, m.edge)
        # 玻璃固定侧片及入口两端侧壁的收口，偏离原门扇至少 0.13 m。
        for y in (1.8 + side * 4.957, 1.8 + side * 5.866):
            _box(g, 58.359, 58.499, y - 0.036, y + 0.036, 0.279, 3.301, m.frame)
        lo, hi = sorted((outer, inner))
        _box(g, 58.362, 58.468, lo, hi, 0.323, 0.405, m.steel)
        _box(g, 58.356, 58.485, lo + 0.004, hi - 0.004, 2.944, 3.008, m.edge)
        # 深门洞的板底从门头后接到上亮，遮掉原侧边透缝。
        lo, hi = sorted((1.8 + side * 4.431, 1.8 + side * 6.76))
        _box(g, 58.379, 60.137, lo, hi, 3.313, 3.366, m.steel)
        for y in np.linspace(lo + 0.09, hi - 0.09, 4):
            _box(g, 58.488, 60.116, y - 0.017, y + 0.017, 3.285, 3.321, m.edge)
    # 上方两层为退台白色竖间，同一开间内补出折入深度和暗窗底边。
    for j in range(21):
        a = -11.0 + j * 66.0 / 21
        b = a + 0.43 * 66.0 / 21
        for k in (0, 1):
            z = 5.16 + 4.43 * k
            # 原框外沿 58.3275，窗面 58.09。受旧窗楣限制，折板在亮窗下口止住。
            for y, sign in ((a, 1), (b, -1)):
                y0 = y - sign * 0.019
                _prism(
                    g,
                    [(58.074, y0), (58.328, y0), (58.359, y + sign * 0.049), (58.083, y + sign * 0.076)],
                    z + 0.256,
                    z + 4.148,
                    m.moon,
                    m.moon,
                )
            _box(g, 58.061, 58.354, a + 0.014, b - 0.014, z + 0.218, z + 0.285, m.edge)
            _box(g, 58.192, 58.366, a + 0.028, b - 0.028, z + 0.253, z + 0.291, m.white)
            _box(g, 58.080, 58.299, a + 0.047, b - 0.047, z + 4.125, z + 4.171, m.frame)
            # 楼层间青灰腰板，邻上悬小扇保持原框和百叶。
            for l, r in ((a + 0.066, (a + b) / 2 - 0.029), ((a + b) / 2 + 0.029, b - 0.066)):
                _box(g, 58.078, 58.118, l, r, z + 0.296, z + 1.30, m.foyer[(j + 2 * k) % 4])
        # 折板前口在窗间墙一侧折返，端面沿原女儿墙收头。
        r = a + 66.0 / 21
        _box(g, 58.298, 58.363, b + 0.037, r - 0.038, 9.554, 9.614, m.edge)
        _box(g, 58.305, 58.374, b + 0.048, r - 0.049, 13.980, 14.047, m.moon)


def decorate(s):
    """在 R11 原场景运行一次。仅提交本楼改动。"""
    m = _Palette()
    edits = []
    for args in _TOWERS:
        edits.extend(_tower_fit(s, m, *args))
    for edit in edits:
        edit.prepare()
    batches = []
    for name, func, note in (
        ("双塔檐口与端跨", _towers, "双塔原轴网和顶层退进，保留屋面设备。"),
        ("东西山墙折窗", _ends, "沿原交错窄窗和竖向楼梯间玻璃收边。"),
        ("裙房双弧折面", _arc, "按两层各自的圆心重接弧面分片，保留转折。"),
        ("西侧低廊与中庭", _west, "定位于原西向低层玻璃体和中庭侧窗列。"),
        ("东门厅与竖向窗间", _entry, "延续主厅低挑檐，保留原八扇门及楼名。"),
    ):
        g = Craft()
        func(g, m)
        batches.append((g, _P + name, note))
    if sum(len(g.f) for g, _, _ in batches) > 35000:
        raise ValueError("绿材新增面数超额")
    c = col(s, _GROUP)
    for g, name, note in batches:
        g.save(c, name, note)
    for edit in edits:
        edit.apply()
