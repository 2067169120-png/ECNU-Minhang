"""只处理闵行第四教学楼，接在 R11 teach.decorate 之后。尺寸为米。

以 21 号轮廓第 11 段南墙和 E8 为基准。证据、原网格测量和机位见
qa/r12_teach4。没有外部贴图、字体、布尔运算或临时数据依赖。
"""
from studio import *
from math import atan2, hypot, cos, sin, pi
from types import SimpleNamespace


_TAG = 'R12·teach4·'
_HALL = 'R11 · 教学 · 第四教学楼 · 南广场正门'
_BATCH = '南门折墙与金属门楣'
# campus_r11.build[21].p[0]，二维图的 y 已反号。11→10，10→9，9→8。
_ELBOW = (-224.75, -184.87)
_TIP = (-173.93, -185.18)
_STEP = (-173.93, -182.64)
_NEXT = (-166.89, -182.32)


class _Wall:
    """访客朝向墙面时的右方为 x，向室外为 d。z 为世界标高。"""
    def __init__(self, g, a=_ELBOW, b=_TIP, zero=32.):
        self.g = g
        self.L = hypot(b[0]-a[0], b[1]-a[1])
        self.u, self.v = (b[0]-a[0])/self.L, (b[1]-a[1])/self.L
        self.az = atan2(self.v, self.u)
        self.x, self.y = a[0]+zero*self.u, a[1]+zero*self.v

    def p(self, x, d, z):
        return (self.x+self.u*x+self.v*d, self.y+self.v*x-self.u*d, z)

    def block(self, l, r, near, far, low, high, m):
        if min(r-l, far-near, high-low) < .0005:
            raise ValueError(('四教构件尺寸', l, r, near, far, low, high))
        self.g.box(self.p((l+r)/2, (near+far)/2, low),
                   r-l, far-near, high-low, self.az, m)

    def section(self, l, r, profile, m):
        # 沿 x 挤出凸剖面，剖面按 (进深, 高度) 逆时针给出。
        a = [self.p(l, d, z) for d, z in profile]
        b = [self.p(r, d, z) for d, z in profile]
        self._prism(a, b, m)

    def plan(self, points, low, high, m):
        # 挤出凸平面。向外的 d 使平面坐标系左手化。
        pts = list(points)
        if sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(pts, pts[1:]+pts[:1])) < 0:
            pts.reverse()
        self._prism([self.p(x, d, low) for x, d in pts],
                    [self.p(x, d, high) for x, d in pts], m)

    def _prism(self, a, b, m):
        self.g.face(a, m)
        self.g.face(b[::-1], m)
        for i in range(len(a)):
            self.g.face([a[i-1], b[i-1], b[i], a[i]], m)

    def save(self, c, label, record):
        ob = self.g.save(c, _TAG+label, record)
        ob['建筑'] = '第四教学楼'
        return len(self.g.f)


def _materials():
    def surface(name, color, rough=.55, metal=0., grain=0., fill=0.):
        m = mat(_TAG+name, color, rough, metal, fill, grain)
        # 深凹大厅的补色仅对镜头可见。与 teach.py 相同，不给其他表面补光。
        if fill:
            m.cycles.emission_sampling = 'NONE'
            nt = m.node_tree
            ray = node(nt, 'ShaderNodeLightPath', -600, -430)
            gain = mathnode(nt, 'MULTIPLY', -270, -430,
                            ray.outputs['Is Camera Ray'], fill)
            nt.links.new(gain, shader(m).inputs['Emission Strength'])
        return m

    return SimpleNamespace(
        shell=surface('烤漆铝板', 'e7e5de', .39, .20),
        chalk=surface('象牙白折口', 'f2f0e9', .38, .15),
        under=surface('檐底银灰铝板', 'a9aba9', .28, .54),
        side=surface('侧墙浅板', 'e4e0d7', .46, .12, fill=.063),
        edge=surface('折板银边', '9ba4a6', .33, .54),
        gasket=surface('黑灰嵌条', '252b2e', .57, .08),
        alloy=surface('窄边铝合金窗框', '374248', .35, .53),
        steel=surface('玻璃压条', '788889', .29, .60),
        band=surface('防撞带细线', 'bd292e', .40, .14, fill=.16),
        porcelain=surface('缎白层间板', 'd4d8d5', .37, .26),
        clay=surface('细面陶红板', 'ac5949', .72, grain=4.1),
        clay_side=surface('陶板洞口侧壁', '934438', .71, grain=5.2),
        clay_rebate=surface('陶板暗槽', '783831', .72),
        ash=surface('浅木背墙', 'c39d72', .62, grain=6., fill=.52),
        flutes=surface('木饰面窄肋', 'd1ac7b', .56, fill=.49),
        cherry=surface('厅内绛红饰板', '893939', .52, fill=.40),
        frost=surface('厅内雾面浅板', 'd4d7ce', .43, fill=.47),
        foot=surface('厅内石材收脚', '625e55', .55, fill=.19),
        pewter=surface('室内金属包边', '9a968a', .37, .34, fill=.23),
    )


def _survey(s):
    """仅可在原有、单一用户、世界空间的 E8 网格上做局部校正。"""
    ob = s.objects.get(_HALL)
    if (ob is None or ob.type != 'MESH' or ob.get('建筑') != '第四教学楼'
            or ob.get('入口序号') != 8 or ob.data.users != 1
            or ob.library or ob.data.library or ob.data.shape_keys
            or len(ob.users_scene) != 1):
        raise ValueError('四教 E8 缺失、已链接或网格共用，未写入')
    me = ob.data
    p = _Wall(None)
    if (np.max(np.abs(np.asarray(ob.matrix_world)-np.eye(4))) > 1.e-6
            or np.linalg.norm(np.array(ob['门中心'])-p.p(0, -2.50, 2.167)) > .0005
            or abs(ob['开间']-7.48) > .0001 or abs(ob['门槛标高']-.927) > .0001
            or (len(me.vertices), len(me.loop_triangles)) != (8476, 14482)):
        raise ValueError('四教 E8 坐标或拓扑与 R11 校核版本不符，未写入')

    vs = np.empty((len(me.vertices), 3), np.float32)
    me.vertices.foreach_get('co', vs.ravel())
    idx = np.empty(len(me.loop_triangles), np.int32)
    me.loop_triangles.foreach_get('material_index', idx)
    tri = np.empty((len(idx), 3), np.int32)
    me.loop_triangles.foreach_get('vertices', tri.ravel())
    slots = {m.name.removeprefix('R11 · 教学 · '): i for i, m in enumerate(me.materials)}
    # 原 Craft 每个构件独占顶点。按材质和实际位置选取，不按顶点序号改形。
    basis = np.array(((p.u, p.v, 0.), (p.v, -p.u, 0.), (0., 0., 1.)))
    origin = np.array(p.p(0., 0., 0.))
    loc = (vs-origin) @ basis
    x, d, z = loc.T.copy()
    ax = np.abs(x)
    def mask(names, region, count):
        hit = np.isin(idx, [slots[n] for n in names.split('/')])
        used = np.zeros(len(vs), bool)
        used[tri[hit]] = True
        chosen = used & region
        if chosen.sum() != count or chosen[tri[~hit]].any():
            raise ValueError(('四教 E8 构件识别失败，未写入', names, int(chosen.sum()), count))
        return chosen

    # 原柱帽突出檐面，柱脚跨过第一道踏鼻。柱心在原轴线上向内退 0.251 m，
    # 下口落在原平台，顶口与吊顶相接。保持原坡道和玻璃边界。
    column = (x > 3.70) & (x < 4.58) & (d > 1.74) & (d < 2.61)
    for name, n, ground, crown, lo, hi in (
            ('台廊预制柱', 64, .077, 4.037, 1.043, 3.884),
            ('路缘花岗石', 64, .077, .988, .927, 1.043),
            ('深灰阳极铝', 56, 3.890, 3.957, 3.884, 3.941)):
        ends = (abs(z-ground) < .0001) | (abs(z-crown) < .0001)
        pick = mask(name, column & ends, n)
        loc[pick, 0] = 4.144 + (x[pick]-4.144)*.84
        loc[pick, 1] = 1.927 + (d[pick]-2.178)*.84
        loc[pick, 2] = np.where(abs(z[pick]-ground) < .0001, lo, hi)

    # 三对玻璃门原宽、门轴、底线、地弹簧和后退量不动。把宽亮窗压缩到
    # 吊顶背后，细门扇顶框与上横梁在檐底并成一道深色线。
    door = (ax < 3.77) & (d > -2.56) & (d < -2.36)
    lights = mask('固定扇茶青玻璃', door & (abs(z-3.420) < .0002), 6)
    panes = mask('入口通透玻璃', door & (abs(z-3.417) < .0002), 12)
    top = mask('门框深色金属', door & (z > 3.33) & (z < 3.50), 116)
    clips = mask('拉丝钢', door & (z > 3.33) & (z < 3.45), 24)
    loc[panes | lights | top | clips, 2] += .492

    # 小压夹收在铰侧上、下角。避开手柄，保留成对的 U 形金属拉手。
    patches = mask('拉手亮钢', (d > -2.455) & (d < -2.39)
                   & ((abs(z-1.37) < .09) | (abs(z-3.221) < .09)), 96)
    high = z > 2.9
    loc[patches, 2] = np.where(high[patches], 3.774, 1.110) + .51*(
        z[patches]-np.where(high[patches], 3.221, 1.370))
    pull = mask('门框深色金属/拉手亮钢', (ax < 2.21) & (d > -2.522)
                & (d < -2.285) & (z > 1.9) & (z < 2.44), 1848)
    loc[pull, 2] += np.where(z[pull] < 2.17, .114, .204)

    # 旧警示带浮出玻璃 59 mm。分别贴回活动扇和后退 12 mm 的固定扇。
    red = mask('门扇示警红', (d > -2.46) & (d < -2.43), 160)
    moving = ax < 2.97
    loc[red, 2] += .225
    loc[red, 1] = np.where(moving[red], -2.50, -2.512) + np.where(
        d[red] < np.where(moving[red], -2.437, -2.453), .0007, .0032)
    # 所有未选中顶点逐位保留，包括原门楣字牌、两组灯、通行面及扶手。
    touched = np.any((vs-origin) @ basis != loc, axis=1)
    vs[touched] = loc[touched] @ basis + origin
    return me, vs


def _porch(c, m):
    a = _Wall(Craft())
    b = a.block
    # 檐侧折回至外墙，前端封住原底板与前楣背面之间 45.5 mm 的通缝。
    for sign in (-1, 1):
        def flank(x0, x1, d0, d1, z0, z1, material):
            b(*sorted((sign*x0, sign*x1)), d0, d1, z0, z1, material)
        flank(4.99, 5.028, .291, 2.357, 3.892, 4.387, m.shell)
        flank(4.99, 5.028, .627, 2.357, 4.387, 4.444, m.shell)
        flank(4.895, 4.996, .295, 2.277, 3.878, 3.942, m.under)
        flank(5.023, 5.042, .294, 2.490, 3.866, 3.893, m.edge)
        flank(4.982, 5.053, .629, 2.361, 4.442, 4.501, m.chalk)
    b(-4.989, 4.989, 2.312, 2.359, 3.940, 4.035, m.under)
    b(-4.991, 4.991, 2.277, 2.359, 3.870, 3.940, m.edge)
    a.section(-5.046, 5.046, [(2.342, 3.844), (2.510, 3.844),
              (2.537, 3.858), (2.537, 3.869), (2.342, 3.869)], m.chalk)
    b(-5.045, 5.045, 2.369, 2.395, 3.836, 3.844, m.gasket)

    # 字、字牌及原四角紧固件不动，中央暗缝与两翼的折边板止于牌外。
    for left, right, seams in ((-5.023, -2.087, (-3.741, -2.494)),
                               (1.665, 5.023, (2.494, 3.741))):
        b(left, right, 2.501, 2.519, 3.872, 4.437, m.gasket)
        lines = (left, *seams, right)
        for i, j in zip(lines, lines[1:]):
            b(i+.010, j-.010, 2.518, 2.550, 3.875, 4.433, m.shell)
            b(i+.012, j-.012, 2.549, 2.556, 4.417, 4.431, m.chalk)
    for l, r in ((-2.087, -2.068), (1.646, 1.665)):
        b(l, r, 2.500, 2.557, 3.874, 4.435, m.edge)
    a.section(-5.065, 5.065, [(2.543, 4.439), (2.581, 4.439),
              (2.581, 4.484), (2.543, 4.508)], m.chalk)
    # 先封真空段，再加后退的黑铝顶槽，玻璃顶线落在槽内。
    b(-3.72, 3.72, -2.405, -2.366, 3.943, 4.059, m.gasket)
    b(-3.673, 3.673, -2.368, -2.335, 3.890, 3.942, m.alloy)
    b(-3.668, 3.668, -2.336, -2.322, 3.917, 3.940, m.gasket)

    # 实拍左侧有短折角和阴缝。按原墙分为门内侧、短肩、前柱三段。
    # 只覆竖面，退台地面和右侧折返坡不变。
    courses = (1.079, 1.756, 2.449, 3.142, 3.835)
    b(-4.021, -3.953, .209, 2.216, 1.057, 3.925, m.gasket)
    b(-3.735, -3.714, -2.414, .182, 1.078, 3.918, m.gasket)
    b(-4.014, -3.713, .182, .209, 1.077, 3.915, m.gasket)
    b(-3.953, -3.858, .209, .768, 1.076, 3.917, m.gasket)
    b(-4.746, -4.010, 2.213, 2.223, .937, 3.921, m.gasket)
    # 扶手底座最东侧 x=-4.766。仅在收头上方恢复整宽包边。
    b(-4.893, -4.746, 2.213, 2.223, 1.865, 3.918, m.gasket)
    for z, h in zip(courses, courses[1:]):
        lo, hi = z+.009, h-.009
        for d, f in ((-2.401, -1.137), (-1.122, .203)):
            b(-3.716, -3.690, d, f, lo, hi, m.side)
        b(-3.896, -3.690, .207, .241, lo, hi, m.side)
        b(-3.861, -3.835, .241, .786, lo, hi, m.side)
        b(-3.957, -3.835, .786, .818, lo, hi, m.side)
        b(-3.955, -3.928, .818, 2.222, lo, hi, m.side)
        b(-4.748, -3.928, 2.222, 2.260, lo, hi, m.shell)
        if hi > 1.866:
            b(-4.896, -4.748, 2.222, 2.260, max(lo, 1.866), hi, m.shell)
    b(-4.748, -3.924, 2.222, 2.264, .938, 1.069, m.edge)
    b(-4.019, -3.924, .811, 2.221, .935, 1.069, m.edge)
    b(-3.929, -3.829, .243, .811, .936, 1.069, m.edge)
    b(-4.014, -3.689, .185, .243, .939, 1.068, m.edge)
    b(-4.897, -3.926, 2.223, 2.262, 3.842, 3.932, m.side)
    b(-3.960, -3.928, .792, 2.222, 3.842, 3.924, m.side)
    b(-3.882, -3.834, .243, .790, 3.842, 3.924, m.side)
    b(-3.890, -3.688, .208, .243, 3.842, 3.924, m.side)
    b(-3.737, -3.689, -2.401, .203, 3.842, 3.928, m.side)
    b(-4.518, -4.368, 2.256, 2.273, 2.482, 2.914, m.edge)
    # 右侧分格止于原墙前沿，坡道开口留空。
    b(3.693, 3.734, -2.414, .183, 1.082, 3.921, m.gasket)
    for z, h in zip(courses, courses[1:]):
        b(3.675, 3.698, -2.407, .182, z+.009, h-.009, m.side)
    b(3.675, 3.698, -2.407, .182, 3.845, 3.917, m.side)
    b(3.672, 3.737, .183, .207, 1.080, 3.918, m.edge)
    # 与原柱共轴的细金属底圈和柱顶阴缝。使用环壁，内部不叠第二根柱。
    for z, h, ri, ro, ma in ((1.026, 1.048, .331, .351, m.edge),
                              (3.864, 3.889, .331, .342, m.gasket)):
        _ring(a, 4.144, 1.927, z, h, ri, ro, ma, 48)
    return a.save(c, _BATCH, 'E8 原轴、开间、门牌及通道不动。折墙及收边据四教研考实拍推演。')


def _ring(a, x, d, z, h, ri, ro, m, count):
    def chord(j):
        t = j*2*pi/count
        return [a.p(x+r*cos(t), d+r*sin(t), height)
                for r, height in ((ri,z), (ro,z), (ro,h), (ri,h))]
    last = chord(0)
    for j in range(1, count+1):
        nxt = chord(j % count)
        for i in range(4):
            a.g.face([last[i-1], last[i], nxt[i], nxt[i-1]], m)
        last = nxt


def _interior(c, m):
    a = _Wall(Craft())
    b = a.block
    # 时钟所在浅色墙在右，左端绛红，竖纹木面贯穿中央。原室内字牌背面
    # d=-7.171，板面压在其后。用平面色块表示原展面，不复刻图案和校徽。
    b(-3.74, -2.855, -7.129, -7.111, 1.083, 3.973, m.cherry)
    b(-2.822, -1.006, -7.32, -7.196, 1.117, 3.970, m.ash)
    b(-2.816, 2.70, -7.200, -7.187, 1.226, 3.975, m.ash)
    for j in range(89):
        x = -2.797 + .062*j
        if -.469 < x < 2.056:
            ends = ((1.246, 1.541), (2.780, 3.965))
        else:
            ends = ((1.246, 3.965),)
        for z, high in ends:
            b(x, x+.021, -7.188, -7.172, z, high, m.flutes)
    b(-2.856, -2.816, -7.202, -7.105, 1.088, 3.971, m.pewter)
    b(-3.711, 2.82, -7.160, -7.094, .924, 1.092, m.foot)
    b(-2.817, 2.796, -7.167, -7.140, 1.090, 1.238, m.ash)
    # 实拍中长横展面位于内墙楼名下方。只表达板块、压边和颜色。
    b(-2.716, 2.415, -7.133, -7.112, 1.622, 2.981, m.frost)
    b(-2.699, 2.400, -7.114, -7.099, 1.677, 1.813, m.cherry)
    b(-2.699, 2.400, -7.117, -7.092, 2.968, 2.997, m.pewter)
    b(-2.699, 2.400, -7.117, -7.092, 1.610, 1.647, m.pewter)
    for x in (-2.712, -1.426, -.148, 1.122, 2.394):
        b(x, x+.020, -7.113, -7.097, 1.815, 2.964, m.pewter)
    for x in (-2.63, -.50, 2.286):
        b(x, x+.058, -7.193, -7.132, 1.698, 2.952, m.pewter)
    # 给既有内牌、钟盒和指针补支承，不挪动文字。表盘原中心为
    # (.412*7.48, -7.291, .927+2.11)。刻度的数量和宽度仅为近看推演。
    b(-.154, 2.362, -7.187, -7.170, 3.135, 3.380, m.ash)
    cx, cz = .412*7.48, 3.037
    a.g.tube(a.p(cx, -7.422, cz), a.p(cx, -7.385, cz), .157, m.foot, 28)
    a.g.tube(a.p(cx, -7.293, cz), a.p(cx, -7.263, cz), .017, m.alloy, 14)
    for j in range(12):
        phi = pi*j/6
        lo = .126 if j%3 == 0 else .143
        pts = [a.p(cx+sin(phi)*r, -7.289, cz+cos(phi)*r) for r in (lo, .163)]
        a.g.beam(*pts, .005, .010 if j%3 == 0 else .006, m.gasket)
    # 窄格天花和后墙顶边。保留两盏原室内吸顶灯，不新增光源。
    for i in range(-5, 6):
        x = i*.644
        b(x-.007, x+.007, -6.739, -2.531, 4.077, 4.088, m.pewter)
    for i in range(1, 7):
        d = -2.53 - i*.604
        b(-3.781, 3.781, d-.008, d+.008, 4.074, 4.080, m.pewter)
    # 原门扇下压条、U 形拉手保留。固定扇两道细线与门扇同高。
    for sgn in (-1, 1):
        for z in (2.165, 2.296):
            b(*sorted((sgn*3.026, sgn*3.675)), -2.5113, -2.5086,
              z, z+.009, m.band)
        # 两侧固定扇细短边与内侧挡口，保持玻璃通透。
        for x in (sgn*3.034, sgn*3.665):
            b(x-.009, x+.009, -2.521, -2.501, 1.095, 3.944, m.alloy)
        b(*sorted((sgn*3.023, sgn*3.676)), -2.512, -2.409,
          3.853, 3.897, m.alloy)
    return a.save(c, '透玻门厅与浅木背墙',
                  '研考实拍中可见木饰面、红白展面、圆钟和内墙全称。展面留白，原有网格字和门位不动。')


def _ribbons(c, m):
    """R11 南翼七跨。白带、窗下板和挑出的竖壁做成完整套口。"""
    a = _Wall(Craft())
    b = a.block
    left, right = -30.992, 7.668
    width = (right-left)/7
    # 真实基准面 d 为 .183 的旧窗，.2875 的梃和 .6625 的孤立横挑边。
    # 将挑边接回到墙上，整片玻璃与可开启上扇仍由原窗提供。
    for level in range(3):
        z = 5.307 + level*(13.43/3.)
        top = z + 13.43/3. - 1.167
        for j in range(7):
            x = left+width*j
            l, r = x+.351, x+width-.351
            b(l, r, .351, .455, z-.103, z-.025, m.shell)
            b(l, r, .350, .643, z-.149, z-.103, m.under)
            # 白色下裙在深梃之后，分块与原玻璃四分格对齐。
            for k in range(4):
                lo = x+width*k/4 + (.355 if k == 0 else .029)
                hi = x+width*(k+1)/4 - (.355 if k == 3 else .029)
                b(lo, hi, .182, .246, z+.053, z+.475, m.porcelain)
                b(lo+.002, hi-.002, .245, .264, z+.448, z+.473, m.chalk)
                b(lo+.001, hi-.001, .224, .287, z+.474, z+.523, m.alloy)
            b(l, r, .287, .312, z+.478, z+.524, m.alloy)
            b(l, r, .312, .345, z+.481, z+.497, m.steel)
            # 深口上眉避开原上悬扇下沿。上口回到底板，底面带斜折。
            a.section(l, r, [(.284, top-.032), (.539, top-.032),
                       (.674, top+.014), (.674, top+.089), (.284, top+.089)], m.shell)
            b(l, r, .542, .677, top+.089, top+.108, m.chalk)
            for k in (1, 2, 3):
                cx = x+k*width/4.
                # 原窗金属梃后缘比玻璃退空 11.5 mm。沿竖梃补接玻璃压条。
                b(cx-.019, cx+.019, .182, .198, z+.077, top-.081, m.gasket)
        for j in range(8):
            x = left+j*width
            # 连续的斜揭口与旧竖肋连接，保留实拍中的深窗间白墙。
            for side in (-1, 1):
                profile = [(x+side*u, d) for u,d in
                           ((.225,.278), (.273,.266), (.351,.648), (.225,.648))]
                a.plan(profile, z-.015, top+.013, m.shell)
                b(*sorted((x+side*.261, x+side*.278)), .182, .271,
                  z+.079, top-.056, m.gasket)
            b(x-.331, x+.331, .648, .700, z-.004, top+.006, m.chalk)
            # 前面板下口覆盖原细柱，上下挑边间薄层作明暗分隔。
            b(x-.303, x+.303, .527, .645, top+.013, top+(.163 if level == 2 else .242), m.shell)
            b(x-.313, x+.313, .644, .674, top+.014, top+.045, m.edge)
            b(x-.343, x+.343, .525, .661, z-.259, z-.109, m.shell)
            b(x-.337, x+.337, .646, .690, z-.218, z-.175, m.under)
    # 首层红墙窗台下口与原整条窗之间不再悬空。
    for l, r, count in ((-30.463, -6.047, 6), (5.09, 7.493, 1)):
        b(l+.002, r-.002, .024, .125, 1.337, 1.354, m.gasket)
        b(l, r, .102, .249, 1.156, 1.233, m.clay_side)
        b(l+.002, r-.002, .177, .289, 3.737, 3.740, m.under)
        for j in range(count+1):
            x = l+(r-l)*j/count
            if j and j != count:
                b(x-.041, x+.041, .224, .352, 1.341, 3.738, m.alloy)
                b(x-.011, x+.011, .351, .363, 1.349, 3.736, m.steel)
            else:
                sign = -1 if j == 0 else 1
                b(*sorted((x+sign*.095, x+sign*.127)), .018, .314,
                  1.222, 3.843, m.clay_side)
    return a.save(c, '南翼白带与深窗侧壁',
                  '校方光华门斜航拍后排的窄竖格、白色窗间墙和浅色下裙。沿用本楼原玻璃及开间。')


def _recesses(c, m):
    """原南墙东段的三樘独立方窗。把凸窗的前后关系校成实墙深洞口。"""
    a = _Wall(Craft())
    b = a.block
    # 左侧白格肋最右 x=8.019，右侧楼梯间水平带起于 11.809。
    # 让出窗框和挑边，只砌窗洞四周。连续板面在 .43，原窗在 .18。
    edges = (8.045, 9.658, 11.178, 11.782)
    cuts = (5.880, 10.390, 14.900)
    wall = (4.412, 6.703, 8.881, 11.202, 13.367, 15.712, 18.102)
    for left, right in ((edges[0],edges[1]), (edges[2],edges[3])):
        b(left, right, .134, .388, 4.410, 18.112, m.clay_rebate)
        for lo, hi in zip(wall, wall[1:]):
            b(left+.004, right-.004, .386, .435, lo+.005, hi-.005, m.clay)
    l, r = edges[1], edges[2]
    last = 4.411
    for h in cuts:
        z0, z1 = h-.089, h+1.721
        b(l, r, .133, .386, last, z0, m.clay_rebate)
        b(l+.004, r-.004, .385, .435, last+.005, z0-.004, m.clay)
        for side in (-1, 1):
            x = l if side < 0 else r
            a.plan([(x, .178), (x-side*.079, .178),
                    (x-side*.014, .435), (x, .435)], z0+.062, z1-.057, m.clay_side)
        a.section(l+.011, r-.011, [(.172, z1-.055), (.433, z1-.055),
                  (.433, z1), (.172, z1)], m.clay_side)
        a.section(l+.014, r-.014, [(.359, z0), (.477, z0),
                  (.477, z0+.042), (.359, z0+.063)], m.edge)
        b(l+.014, r-.014, .453, .475, z0-.026, z0, m.clay_side)
        last = z1
    b(l, r, .134, .386, last, 18.110, m.clay_rebate)
    b(l+.005, r-.005, .385, .435, last+.006, 18.097, m.clay)
    # 转折处由实体红墙接到窗带，入口右坡通行面上方不加落地件。
    b(edges[0]-.002, edges[3]+.002, .137, .432, 4.339, 4.410, m.clay_side)
    b(edges[0]-.002, edges[3]+.002, .137, .451, 18.110, 18.195, m.clay)
    b(8.013, 8.045, .136, .390, 4.457, 18.088, m.clay_rebate)
    b(11.782, 11.819, .134, .364, 4.456, 18.093, m.clay_rebate)
    return a.save(c, '东段陶红深洞口',
                  '航拍后排红色实墙上可辨独立小窗。采用原三窗标高与窗框，陶红面层向外包出。')


def _turn(c, m):
    """用一根折返、带圆角的层间带连接 11、10、9、8、7 号立面。"""
    a = _Wall(Craft())
    b = a.block
    end = a.L-32.
    # 沿轮廓向北折入 2.54 m，随 9 号边偏转，再沿 8 号边向北退。
    # 内外轮廓成对给出，内轮廓贴原墙，外轮廓有小圆角和滴水边。
    stations = []
    def arc(cx, cd, r, R):
        for j in range(9):
            phi = j*pi/16
            stations.append(((cx+r*sin(phi), cd+r*cos(phi)),
                             (cx+R*sin(phi), cd+R*cos(phi))))
    arc(end-.0465, .012, .103, .762)
    stations += [((18.934, -2.254), (19.536, -1.881)),
                 ((20.141, -2.330), (20.141, -1.912)),
                 ((22.325, -2.444), (22.325, -2.023)),
                 ((24.513, -2.557), (24.513, -2.136))]
    arc(25.762, -2.905, .247, .704)
    stations += [((26.116, -4.559), (26.558, -4.559)),
                 ((26.191, -5.881), (26.633, -5.881)),
                 ((26.326, -8.060), (26.738, -7.622)),
                 ((28.010, -8.068), (28.010, -7.631)),
                 ((30.358, -8.081), (30.358, -7.646))]
    def band(path, z0, z1, reach, material):
        # 面板沿转角一次封闭成型，无逐段叠放的端盖。
        def emit(s):
            (x, d), (u, v) = s
            f, g = x+(u-x)*reach, d+(v-d)*reach
            return [a.p(x,d,z0), a.p(f,g,z0), a.p(f,g,z1), a.p(x,d,z1)]
        prev = emit(path[0])
        a.g.face(prev, material)
        for station in path[1:]:
            curr = emit(station)
            for i in range(4):
                a.g.face([prev[i-1], curr[i-1], curr[i], prev[i]], material)
            prev = curr
        a.g.face(prev[::-1], material)
    for i, z in enumerate((4.605, 9.123, 13.656, 18.181)):
        # 下口接原悬挑板，上部白裙仅覆到原竖框最外皮。
        band(stations, z+.002, z+.304, 1., m.shell)
        band(stations, z-.041, z+.002, .934, m.under)
        band(stations, z+.304, z+.372, 1.025, m.chalk)
        top = z + (.786 if i != 3 else .707)
        band(stations, z+.372, top, .686, m.porcelain)
        band(stations, top, top+.049, .742, m.edge)
        b(11.837, end-.051, .523, .650, z+.305, top, m.porcelain)
        b(11.837, end-.051, .535, .691, top, top+.049, m.edge)
        b(11.831, end-.051, .594, .744, z-.041, z+.001, m.under)
        for k in range(6):
            x = 12.492 + k*(18.374945485-12.492)/5
            b(x-.009, x+.009, .647, .659, z+.307, top-.005, m.edge)
        # 原 10 号短红墙保留。只在转角最外窄口用深色和银边回折。
        z0 = (1.024, 5.448, 9.966, 14.499)[i]
        arcpath = stations[:9]
        band(arcpath, z0, z-.043, .584, m.alloy)
        x = end-.050
        b(18.56, x, .143, .475, z0, z-.044, m.alloy)
        b(18.595, 18.642, .474, .520, z0+.002, z-.045, m.edge)
        # 修补玻璃带横向空隙。立面原有 .370 玻璃、.509 竖梃均保留。
        for k in range(5):
            l = 12.492+k*(18.374945485-12.492)/5
            r = 12.492+(k+1)*(18.374945485-12.492)/5
            b(l+.034, r-.034, .369, .464, z-.151, z-.033, m.gasket)
        b(11.84, 12.263, .143, .484, z0, z-.045, m.clay_side)
        b(12.217, 12.258, .483, .540, z0+.003, z-.047, m.alloy)
    # 整条折带由原墙和窗格承托，转角底部独立封边，柱脚以下没有新增体量。
    band(stations[:9], .867, 1.024, .625, m.edge)
    b(18.565, 18.774, .133, .481, .871, 1.022, m.edge)
    b(11.845, 18.563, .128, .536, .829, .918, m.edge)
    return a.save(c, '东端退角与连续白色层间带',
                  '沿第11至7号实际轮廓收回层间白带。原东端弧梯、通道和外侧车排保留。')


def decorate(s):
    """可在同一已完成场景上再次调用。仅处理四教。"""
    if s.objects.get(_TAG+_BATCH) is not None:
        return
    me, vertices = _survey(s)
    c = col(s, _TAG+'第四教学楼')
    m = _materials()
    total = sum(f(c, m) for f in (_porch, _interior, _ribbons, _recesses, _turn))
    if total > 35000:
        raise ValueError(('四教新增三角形超出预算', total))
    me.vertices.foreach_set('co', vertices.ravel())
    me.update()
    say(_TAG+'第四教学楼', total, '新增三角形')
