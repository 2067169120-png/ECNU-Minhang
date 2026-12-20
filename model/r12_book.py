"""闵行图书馆。R11 原网格只作定位基准，不访问场景中已有的数据块。
U 向馆前所见的右方，V 由台阶指向弧廊，Z 为世界标高，单位米。
详见 qa/r12_book/sources.md。三处原轮廓序号分别为 62、82 和 83。
"""
from studio import *
import math

_TAG = 'R12·book·'
_A = .315
_C = (-41.10867, -.2775)
_DA = tau / 108
_SEAM = -.435 * pi


def _p(u, v, z):
    return pt((6., -220.), _A, u, v, z)


def _mix(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def _at(a, b, x, out):
    """沿原立面走 x，向右手侧（室外）走 out。"""
    L = math.dist(a, b)
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return a[0] + dx*x + dy*out, a[1] + dy*x - dx*out


def _frame(g, a, b):
    angle = _A + math.atan2(b[1] - a[1], b[0] - a[0])

    def p(x, o, z):
        return _p(*_at(a, b, x, o), z)

    def box(x, o, z, l, d, h, finish):
        g.box(p(x, o, z), l, d, h, angle, finish)

    def skin(x0, x1, z0, z1, o, finish):
        g.face([p(x0, o, z0), p(x1, o, z0), p(x1, o, z1), p(x0, o, z1)], finish)

    return p, box, skin


def _palette():
    def m(name, color, rough=.4, metal=.0, grain=0.):
        return mat(_TAG + name, color, rough, metal, grain=grain)

    def lite(name, color, amount):
        # 单层幕墙截面。用直透与镜面混合，避免厚玻璃折射把内环遮掉。
        glass = m(name, color, .155, .39)
        tree = glass.node_tree
        bs = shader(glass)
        output = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL')
        clear = node(tree, 'ShaderNodeBsdfTransparent', 134, -225)
        blend = node(tree, 'ShaderNodeMixShader', 416, 85)
        output.location.x = 666
        blend.inputs[0].default_value = amount
        tree.links.new(clear.outputs[0], blend.inputs[1])
        tree.links.new(bs.outputs[0], blend.inputs[2])
        tree.links.new(blend.outputs[0], output.inputs['Surface'])
        return glass

    return dict(
        copper=m('氧化铜压盖', '935f49', .32, .46),
        copper_hi=m('浅铜折边', 'bf8970', .29, .51),
        shadow=m('幕墙框槽', '263744', .42, .24),
        sash=m('暗青窗框', '344b59', .31, .39),
        nickel=m('银灰铝板', '9faeb8', .34, .44),
        trim=m('浅银收边', 'd3dadd', .30, .51),
        soffit=m('挑檐底板', '697a87', .48, .18),
        cap=m('塔冠弧梁', '657781', .36, .47),
        crown=lite('塔冠清玻璃', '87acbe', .245),
        fin=lite('雨棚玻璃肋', '7fb5bb', .46),
        ice=[m('书塔浅色幕墙' + k, c, .19, .36) for k, c in
             zip('甲乙丙丁', ('92aeb6', 'afc3c5', '9fb8bd', '88a7b2'))],
        sky=[m('书塔蓝灰玻璃' + k, c, .15, .48) for k, c in
             zip('甲乙丙丁', ('547186', '607f92', '547888', '7793a2'))],
        panes=[m('共享厅青玻璃' + k, c, .105, .52) for k, c in
               zip('甲乙丙丁', ('285564', '316673', '3b6b75', '407881'))],
        mortar=m('砂岩板缝', '957c64', .77),
        stone=[m('东翼砂岩' + k, c, .70, grain=6.8) for k, c in
               zip('甲乙丙丁戊', ('d9bf9d', 'e1c9a6', 'd6bc99', 'ddc3a0', 'dec6a4'))],
        jamb=m('砂岩洞口侧面', 'b79e80', .72, grain=7.1),
        bronze=m('门廊深铜板', '74493c', .35, .42),
        seal=m('深色硅胶缝', '1b2d34', .47, .18),
        steel=m('拉丝不锈钢', 'b7c1c2', .245, .67),
    )


def _tower(c, m):
    # 419 号原模以 i=0 为断口低端，i=108 为同方位高端。
    def T(i, r, z):
        t = _SEAM + _DA*i
        return _p(_C[0]+r*cos(t), _C[1]+r*sin(t), z)

    def high(i):
        return 50.35 + 3.62*i/108

    g = Craft()
    for i in range(108):
        j = i + 1
        lo, hi = high(i), high(j)
        # 原最上层实体裙板止于 48.37，清玻距压顶内缘略收。
        g.face([T(i, 15.927, 48.353), T(j, 15.927, 48.353),
                T(j, 15.927, hi-.043), T(i, 15.927, lo-.043)], m['crown'])
        # 同一折线上的错台封边。内翻边及外压帽分色，不重贴原顶面。
        g.face([T(i, 15.856, lo+.079), T(i, 15.856, lo-.093),
                T(j, 15.856, hi-.093), T(j, 15.856, hi+.079)], m['cap'])
        g.face([T(i, 16.11, lo+.082), T(j, 16.11, hi+.082),
                T(j, 15.856, hi+.079), T(i, 15.856, lo+.079)], m['nickel'])
        g.face([T(i, 16.11, lo-.044), T(j, 16.11, hi-.044),
                T(j, 16.11, hi+.082), T(i, 16.11, lo+.082)], m['sash'])
        if i % 2 == 0:
            g.beam(T(i, 15.9, 48.117), T(i, 15.9, lo-.055), .070, .132, m['sash'])
    # 旧接缝从 0 轴到 1 轴各有一根通顶梃。多出的这一格由高端返回，
    # 低端的原压盖保留为横档，避免一根梃独自高出冠口。
    g.face([T(0, 15.927, high(0)+.088), T(1, 15.927, high(1)+.088),
            T(1, 15.927, 53.846), T(0, 15.927, high(108)-.055)], m['crown'])
    g.beam(T(0, 16., high(108)), T(1, 16., 53.906), .212, .153, m['sash'])
    for h in (51.19, 52.43, 53.58):
        g.beam(T(0, 16.009, h), T(1, 16.009, h), .093, .058, m['copper'])
    # 按正面航拍可见的内侧抬升梁回转一段。内圈留空，可从两侧透看。
    for i in range(48, 108, 2):
        h, k = high(i)-1.49, high(i+2)-1.49
        g.beam(T(i, 11.76, h), T(i+2, 11.76, k), .44, .395, m['cap'])
        g.beam(T(i, 11.76, h+.224), T(i+2, 11.76, k+.224), .495, .064, m['trim'])
    for i in range(48, 109, 6):
        h = high(i)-1.49
        g.beam(T(i, 11.76, 48.242), T(i, 11.76, h-.174), .205, .248, m['cap'])
        g.beam(T(i, 11.83, h-.1), T(i, 15.932, high(i)-.692), .142, .174, m['nickel'])
    g.beam(T(108, 15.841, 48.112), T(108, 15.841, high(108)-.016), .174, .175, m['cap'])
    g.save(c, _TAG+'书塔·透空冠部与内弧梁',
           '沿原 108 折玻璃圆筒和渐升檐线补清玻、压边和内弧梁。内环截面及背面延伸为推算。')

    g = Craft()
    # 东段每层可见四道横向压盖，西段则能连续读到竖向铜梃。
    # 每道盖板采用共端截面的折面，内口搭在旧框上，背面与玻璃均不重复封片。
    for i in range(24):
        for j in range(12):
            z = .56 + j*3.944
            if j < 3 and i >= 20:
                continue  # 与原雨廊、平台交接的扇区
            for k, dz in enumerate((.879, 1.858, 3.006, 3.932)):
                h = z + dz
                if h >= 47.87:
                    continue
                r = 16.232 if k == 3 else 16.194
                w = .046 if k == 3 else .032
                o = (15.956 if k == 2 else 16.004) if k != 3 else 16.045
                if k == 1:
                    # 开启扇的下框下口为层基准+1.9075。
                    o = 15.951
                lo, hi = h-w, h+w
                g.face([T(i, r, lo), T(i+1, r, lo), T(i+1, r, hi), T(i, r, hi)],
                       m['copper_hi'] if k == 3 else m['copper'])
                g.face([T(i, r, hi), T(i+1, r, hi), T(i+1, o, hi), T(i, o, hi)], m['nickel'])
                g.face([T(i, o, lo), T(i+1, o, lo), T(i+1, r, lo), T(i, r, lo)], m['shadow'])
                if i == 23 or (i == 19 and j < 3):
                    g.face([T(i+1, r, lo), T(i+1, o, lo), T(i+1, o, hi), T(i+1, r, hi)], m['copper'])
    for i in range(78, 107, 3):
        # 竖向主梃落在原铜框上，边缘仍可看见细框。
        g.beam(T(i, 16.145, .567), T(i, 16.145, high(i)-.035), .113, .113, m['copper'])
    # 断口原模有三根深色立柱。中间保留阴缝，横盖端头在其上逐层收头。
    for j in range(12):
        z = .56 + j*3.944
        g.face([T(-.919, 16.105, z+.037), T(-.074, 16.105, z+.037),
                T(-.074, 16.105, z+3.888), T(-.919, 16.105, z+3.888)], m['sash'])
        for dz in (.879, 1.858, 3.006, 3.932):
            g.beam(T(-.945, 16.202, z+dz), T(-.054, 16.202, z+dz), .175, .072, m['nickel'])
    # 已开启的扇及其端框保持在 R11 位置。只在关闭的格内表现实拍所见成组小扇。
    # 键为由下至上的零基层号，值为从断口逆时针数的原开启格。
    awning = {1:(1,7,18), 2:(1,15,94,103), 3:(87,88,105), 4:(7,11,101,105),
              5:(15,17,94), 6:(1,4,8,9,10,100), 7:(87,90,92),
              8:(11,96,104), 9:(12,19), 10:(3,17,18,99,103)}
    for i in list(range(89, 107)) + list(range(1, 19)):
        for j in range(1, 12):
            z = .56 + j*3.944
            pale = 6 <= j <= 8 and (i >= 94 or i < 11)
            if not pale and not (i < 19 or (i >= 94 and j > 8)):
                continue
            if pale:
                # 上部浅色区连续跨过层间板，原银色及铜色框仍在外侧。
                g.face([T(i, 16.002, z+.066), T(i+1, 16.002, z+.066),
                        T(i+1, 16.002, z+.828), T(i, 16.002, z+.828)], m['ice'][(i//2+j)%4])
            for k, (lo, hi) in enumerate(((.925, 1.904), (1.99, 2.951), (3.035, 3.887))):
                if k == 1 and i in awning.get(j, ()):
                    continue
                if not pale and k != 1 and (i+2*j) % 7 > 3:
                    continue
                finish = m['ice'] if pale else m['sky']
                tone = (i//2 + (j//2 if k else j)) % 4
                g.face([T(i, 15.987, z+lo), T(i+1, 15.987, z+lo),
                        T(i+1, 15.987, z+hi), T(i, 15.987, z+hi)], finish[tone])
                if k == 1 and i % 4 in (1, 2) and j < 11:
                    for u in (i+.045, i+.955):
                        g.beam(T(u, 16.014, z+lo), T(u, 16.014, z+hi), .044, .064, m['shadow'])
                    for dz in (lo+.024, hi-.024):
                        g.beam(T(i+.066, 16.014, z+dz), T(i+.934, 16.014, z+dz), .063, .046, m['shadow'])
    g.save(c, _TAG+'书塔·横向压盖与竖梃分区',
           '按两届典礼实拍区分断口两侧的压盖方向。用原层高和扇格定位浅色区，保留外翻窗与圆饰。')


def _east(c, m):
    # 423 的原基面，+o 指向馆前。424 的凸窗占据 x=-1.22..6.73，
    # 不能拿整幅 35.52 米墙长作为照片中外露石墙的宽度。
    g = Craft()
    a, b = (26.238, 8.298), (55.76, -11.448)
    p, box, skin = _frame(g, a, b)
    S, E = 6.722, math.dist(a, b) + .071
    floor, top = 6.238, 25.637
    back, front = 1.688, 1.702
    # 每项为左右、下上边和分格数。正数横排，负数竖排。
    slots = [(11.75, 12.81, 6.282, 23.065, -17),
             (15.82, 24.98, 22.695, 23.089, 6),
             (15.82, 17.67, 18.638, 19.062, 1),
             (21.05, 24.98, 18.638, 19.062, 3),
             (15.82, 19.70, 14.617, 15.051, 3),
             (23.58, 24.98, 10.218, 15.48, -5),
             (15.82, 19.70, 10.554, 10.988, 3),
             (15.82, 17.64, 6.562, 6.972, 1),
             (21.05, 30.27, 6.553, 7.593, 6)]
    # 三幅原题字的石底不动，向原石面内斜收。保持字面从三个机位均无遮挡。
    sx = math.dist(a, b)*.831
    signs = [(sx-1.082, sx+1.082, z-.993, z+.993) for z in (22.86, 18.03, 13.20)]
    holes = [q[:4] for q in slots] + signs

    def cut(rect):
        parts = [rect]
        for x, y, h, k in holes:
            rest = []
            for l, r, z, t in parts:
                if r <= x or y <= l or t <= h or k <= z:
                    rest.append((l, r, z, t))
                    continue
                if l < x:
                    rest.append((l, x, z, t))
                if y < r:
                    rest.append((y, r, z, t))
                if z < h:
                    rest.append((max(l, x), min(r, y), z, h))
                if k < t:
                    rest.append((max(l, x), min(r, y), k, t))
            parts = rest
        return parts

    def reveal(l, r, z, t, near, far, color, bevel=0.):
        # 洞内顺序从左下角起，法线向洞内。题字周边收进原浅石底。
        edge = [(l, z), (r, z), (r, t), (l, t)]
        inner = [(l+bevel, z+bevel), (r-bevel, z+bevel),
                 (r-bevel, t-bevel), (l+bevel, t-bevel)]
        for j in range(4):
            u, v = edge[j-1], edge[j]
            w, q = inner[j], inner[j-1]
            g.face([p(u[0], near, u[1]), p(v[0], near, v[1]),
                    p(w[0], far, w[1]), p(q[0], far, q[1])], color)

    # 旧窗台最外沿 1.554，最靠内的新增窗背 1.568。分格按外露墙校准。
    # 不给旧网格换材质，不动题字和平台下的窗、石面及坡道。
    for l, r, z, t in cut((S, E, floor, top)):
        skin(l, r, z, t, back, m['mortar'])
    for j in range(32):
        z = floor+(top-floor)*j/32
        t = floor+(top-floor)*(j+1)/32
        for i in range(20):
            l = S+(E-S)*i/20
            r = S+(E-S)*(i+1)/20
            idx = (i*37 + j*13 + i*j*17 + (i*i+7*j*j)//3) % 19
            finish = m['stone'][[0, 3, 4, 3, 1, 4, 0, 3, 1, 4, 0, 2, 3, 0, 4, 3, 1, 4, 3][idx]]
            for x, y, h, k in cut((l+.009, r-.009, z+.008, t-.008)):
                # 细小边片交给背缝，避免石材边缘退化。
                if y-x > .003 and k-h > .003:
                    skin(x, y, h, k, front, finish)
    # 四周包回底墙。插入原实墙的背缘不另作外露面。
    reveal(S, E, floor, top, 1.19, front, m['jamb'])
    for l, r, z, t in signs:
        reveal(l, r, z, t, front, 1.279, m['stone'][1], .108)
    for l, r, z, t, n in slots:
        reveal(l, r, z, t, front, 1.566, m['jamb'])
        skin(l, r, z, t, 1.568, m['shadow'])
        for j in range(abs(n)):
            x, y, h, k = l, r, z, t
            if n > 0:
                x, y = l+(r-l)*j/n, l+(r-l)*(j+1)/n
            else:
                h, k = z+(t-z)*j/(-n), z+(t-z)*(j+1)/(-n)
            skin(x+.03, y-.03, h+.03, k-.03, 1.584, m['sky'][(j+2) % 4])
            if j:
                if n < 0:
                    box((l+r)/2, 1.597, h-.023, r-l-.011, .058, .046, m['sash'])
                else:
                    box(x, 1.596, z+.006, .045, .056, t-z-.012, m['nickel'])
        # 小横窗及部分窄竖窗在实拍中有一条外翻的亮下沿。
        if t-z < .6 and t < 21.:
            box((l+r)/2, 1.650, z+.052, r-l-.068, .124, .047, m['trim'])
            for x in (l+.041, r-.041):
                g.beam(p(x, 1.691, z+.081), p(x, 1.592, t-.021), .047, .041, m['nickel'])
        box((l+r)/2, 1.641, z+.003, r-l-.006, .132, .038, m['sash'])
        box((l+r)/2, 1.623, t-.036, r-l-.006, .09, .034, m['shadow'])

    # 檐下压缝与拐角折边。沿玻璃凸翼下行避开 424 原侧门。
    box((S+E)/2, 1.884, 25.549, E-S+.061, .405, .083, m['soffit'])
    box((S+E)/2, 2.342, 25.872, E-S+.746, .127, .097, m['sash'])
    box((S+E)/2, 2.366, 26.476, E-S+.746, .128, .07, m['trim'])
    box(S+.038, 1.721, floor, .066, .088, 25.539-floor, m['jamb'])
    g.save(c, _TAG+'东翼·分板石屏和深窗洞',
           '在原题字及前突玻璃翼之间，依正面照片校准高窄窗、短横窗和石板缝。洞口绕开原题字；未更改旧网格。')
    g = Craft()
    # 凸翼在主厅玻璃与石屏之间，露出的三组深框扇、层间板和门上小挑檐
    # 以 424 号的七等分轴网为准。第一排上方才有完整的开启带。
    a, b = (23.61, 6.57), (30.23, 2.17)
    p, box, skin = _frame(g, a, b)
    L = math.dist(a, b)
    pitch = L/7
    for j in (2, 3, 4):
        z = .159+j*5.064
        # 三道深色翻边，中间可开扇的两头留固定玻璃。
        for k in (1, 2, 3, 4, 5):
            l, r = k*pitch, (k+1)*pitch
            skin(l+.038, r-.038, z+1.964, z+2.981, .583, m['sky'][(j+k//2) % 4])
        for k in range(1, 7):
            box(k*pitch, .59, z+1.933, .071, .116, 1.082, m['shadow'])
        for h in (1.906, 2.99):
            box(L/2, .601, z+h, L-.037, .139, .062, m['sash'])
        for k in range(7):
            skin(k*pitch+.041, (k+1)*pitch-.041, z+3.113, z+3.74,
                 .533, m['ice'][(j+k//3) % 4])
        box(L/2, .529, z+3.771, L-.021, .188, .052, m['nickel'])
        box(L/2, .548, z+3.084, L-.021, .19, .047, m['trim'])
    # 侧门小挑檐下的短梁落在板底，不下接平台。
    mid = L*.55
    for j in range(5):
        x = mid + (j-2)*1.316
        box(x, 1.889, 8.783, .089, 1.653, .068, m['copper'])
        box(x, 2.727, 8.785, .115, .075, .247, m['bronze'])
    box(mid, 2.729, 9.023, 5.693, .087, .085, m['nickel'])
    box(mid, 2.746, 8.837, 5.673, .096, .053, m['sash'])
    g.save(c, _TAG+'东翼·凸窗分带和侧门挑檐收边',
           '七分格沿用原凸翼，主窗深框与浅板带按实拍分层，侧门门位、门扇和门前净空不变。')


_ARC = [(-41.95,44.66), (-30.08,48.66), (-24.42,49.81), (-18.38,50.79),
        (-12.75,51.33), (-6.72,51.72), (.21,52.09), (6.15,51.70),
        (10.29,49.86), (13.29,46.80), (17.70,42.19), (21.58,36.14),
        (23.68,30.53), (24.82,26.04), (25.26,20.78), (24.27,14.97), (25.19,6.59)]


def _eave(c, m):
    g = Craft()
    # 屋檐外线按原 16 条檐板前缘外包，转弯处用相切二次曲线。
    # 东端在包角前合并到原凸窗的挑檐，两端保留侧封。
    path = [(-41.64, 41.02), (-29.02, 45.14), (-23.83, 46.24),
            (-17.98, 47.19), (-12.41, 47.77), (-6.51, 48.19),
            (.19, 48.49), (5.12, 48.25), (8.36, 46.71), (10.87, 44.15),
            (14.81, 40.03), (18.38, 34.54), (20.26, 29.44), (21.33, 25.13),
            (21.62, 20.64), (20.63, 15.19), (21.61, 6.06), (21.94, 4.71)]
    curve = [path[0]]
    for i in range(1, len(path)-1):
        a, b, d = path[i-1:i+2]
        start = a if i == 1 else _mix(a, b, .5)
        stop = d if i == len(path)-2 else _mix(b, d, .5)
        steps = max(3, round(math.dist(start, stop)/1.27))
        for j in range(1, steps+1):
            u = j/steps
            curve.append(_mix(_mix(start, b, u), _mix(b, stop, u), u))

    # 檐口截面自内侧底部走向外缘再翻回屋面，避免原有方板相交时的黑三角。
    profile = [(-2.95, 25.402), (-.17, 25.402), (0., 25.558),
               (0., 26.244), (.058, 26.283), (.058, 26.64),
               (.109, 26.684), (.109, 26.782), (-1.63, 26.782),
               (-1.63, 25.812)]
    finishes = ('soffit', 'sash', 'nickel', 'shadow', 'nickel', 'soffit',
                'trim', 'nickel', 'soffit')
    rings = []
    for i, xy in enumerate(curve):
        a, b = curve[max(0, i-1)], curve[min(len(curve)-1, i+1)]
        d = math.dist(a, b)
        u, v = (b[1]-a[1])/d, (a[0]-b[0])/d
        rings.append([_p(xy[0] + x*u, xy[1] + x*v, z) for x, z in profile])
    for i, (ra, rb) in enumerate(zip(rings, rings[1:])):
        for j, key in enumerate(finishes):
            g.face([ra[j], rb[j], rb[j+1], ra[j+1]], m[key])
        if i % 2 == 1:
            g.beam(ra[2], ra[3], .023, .029, m['soffit'])
            g.beam(ra[4], ra[5], .024, .026, m['soffit'])
    for end, turn in [(rings[0], True), (rings[-1], False)]:
        for r in ([0,1,2,3,9], [3,4,5,6,7,8,9]):
            g.face([end[k] for k in (r if turn else r[::-1])], m['nickel'])

    # 折向石翼的顶端加宽一块，包住原单独的矩形凸窗压顶。
    a, b = (23.61, 6.57), (30.23, 2.17)
    p, box, skin = _frame(g, a, b)
    L = math.dist(a, b)
    box(L/2, 2.312, 25.664, L+.817, .216, 1.022, m['nickel'])
    box(L/2, 2.360, 26.231, L+.841, .193, .372, m['nickel'])
    box(L/2, 2.394, 26.178, L+.846, .12, .055, m['sash'])
    box(L/2, 2.407, 26.611, L+.862, .273, .112, m['trim'])
    box(L/2, 1.045, 26.683, L+.816, 2.753, .083, m['nickel'])
    # 两条檐线的上、下盖板形成平顺折返。
    for z, finish, order in [(26.769, 'nickel', 1), (25.657, 'soffit', -1)]:
        cap = [_p(21.82, 4.81, z), p(1.318, 2.373, z), p(1.318, -.243, z),
               _p(23.52, 6.43, z), _p(21.76, 6.32, z)]
        g.face(cap[::order], m[finish])
    g.save(c, _TAG+'弧廊·连续挑檐与折返压顶',
           '以原挑檐折线为基准，转角放样内凹的银灰色檐口、暗缝和连续檐底。')

    g = Craft()
    for i, (a, b) in enumerate(zip(_ARC, _ARC[1:])):
        if i == 0:
            continue
        p, box, skin = _frame(g, a, b)
        L = math.dist(a, b)
        n = max(1, round(L/3.15))
        width = L/n
        # 共享厅顶以下被遮挡的窗不作重复饰面。
        base = 14.702 if i < 10 else 5.919
        for j in range(n):
            left, right = width*j, width*(j+1)
            center = (left+right)*.5
            # 原柱前端为 .514 米。窄折边在向外的两角形成两条高光。
            box(left, .545, base, .236, .152, 25.408-base, m['nickel'])
            for s in (-1, 1):
                box(left+s*.092, .628, base, .032, .04, 25.404-base, m['trim'])
            for floor in range(1 if i >= 10 else 3, 5):
                z = .124+floor*5.039
                if z+1.192 < base:
                    continue
                lo, hi = z+1.285, z+2.525
                # 一组可开窗宽度约为一跨的七成。收窄两边的实黑框，做深色回边。
                for side in (-1, 1):
                    box(center+side*(width-.597)*.5, .308, lo-.047,
                        .052, .161, hi-lo+.108, m['sash'])
                for k in range(3):
                    xx = left+.305 + (width-.61)*k/3
                    skin(xx+.049, xx+(width-.61)/3-.049, lo+.019, hi-.024,
                         .287, m['sky'][(j+i+k+floor) % 4])
                box(center, .309, lo-.054, width-.55, .183, .059, m['sash'])
                box(center, .329, hi+.004, width-.55, .186, .052, m['shadow'])
                if floor != 4:
                    # 以窗框的竖向接缝继续分割上部通长大玻璃。
                    box(center, .149, z+2.738, .033, .084, 1.002, m['sash'])
                    skin(left+.103, right-.103, z+3.862, z+4.964, .129,
                         m['sky'][(floor+i//2) % 4])
    g.save(c, _TAG+'弧廊·银色柱翼和三联窗进深',
           '沿原 424 号弧廊分跨，在共享厅上缘和右侧可见段补折边银柱与外窗回框。')


def _hall(c, m):
    g = Craft()
    a, b = (-28.42, -2.86), (9.11, 10.92)
    length = math.dist(a, b)
    p, box, skin = _frame(g, a, b)
    # 雨棚横肋与原有细杆同轴，玻璃腹板截到共享厅两片折面的室外侧。
    # 落在 3..20 轴，越过西端书塔和东端橙墙处不再加片。
    hx = [(-37.15, 12.56), (-7.19, 6.56), (10.27, 14.18)]

    def depth(x):
        q = _at(a, b, x, 0)
        r = _at(a, b, x, -1)
        values = []
        for A, B in zip(hx, hx[1:]):
            dx, dy = B[0]-A[0], B[1]-A[1]
            offset = (q[0]-A[0])*dy - (q[1]-A[1])*dx
            slope = (q[0]-r[0])*dy - (q[1]-r[1])*dx
            values.append((offset-.118*math.dist(A, B))/slope)
        return min(4.422, max(values))

    for i in range(3, 21):
        x = length*i/22
        end = depth(x)
        z0 = 9.842
        z1 = 9.814+.742*(end+.157)/4.614
        # 前尖从横肋盖板顶面起步，玻璃压住原索下缘，保留钢拉杆轮廓。
        fin = [p(x, -.059, z0), p(x, -end, z0), p(x, -end, z1-.018)]
        g.face(fin, m['fin'])
        g.beam(p(x, -.065, z0+.012), p(x, -end, z1), .082, .042, m['sash'])
        g.beam(p(x, -end, z0-.035), p(x, -end, z1), .073, .055, m['nickel'])
        g.beam(p(x, -.032, z0-.005), p(x, -end, z0-.005), .105, .037, m['sash'])
        # 托臂与横向工字梁下翼缘。让门前原柱间距和头顶净空不变。
        g.beam(p(x, .127, 9.515), p(x, -end, 9.515), .205, .046, m['bronze'])
        if i % 2 == 0:
            g.beam(p(x, .0, 9.153), p(x, -.633, 9.515), .138, .119, m['copper'])
            box(x, .112, 9.398, .186, .149, .291, m['bronze'])
    start = 4.067
    stop = 37.869
    box((start+stop)/2, .091, 9.396, stop-start, .091, .194, m['bronze'])
    box((start+stop)/2, .106, 9.569, stop-start, .104, .043, m['copper_hi'])
    box((start+stop)/2, .135, 9.744, stop-start, .089, .057, m['steel'])
    g.save(c, _TAG+'共享厅·斜廊夹胶玻璃肋和铜梁托臂',
           '2025 仰视、2026 正面均见连续三角肋，按原杆件轴线逐跨截到厅的外折面。')

    g = Craft()
    # 上部沿原格缝微折，每格四片反光面共边，主角压条单独收边。
    # 原圆饰最内为 o=.119，本次玻璃最外不超过 .081。
    for i, (a, b) in enumerate(zip(hx, hx[1:])):
        p, box, skin = _frame(g, a, b)
        L = math.dist(a, b)
        n = round(L/1.895)
        dx = L/n
        dz = (14.62-5.927)/8
        for j in range(5 if i == 0 else 0, n):
            x, y = j*dx+.029, (j+1)*dx-.029
            for k in range(4, 8):
                h = 5.927+k*dz+.042
                t = 5.927+(k+1)*dz-.027
                if k == 4:
                    h = 10.641
                if k == 7:
                    t = 14.492
                if i == 1 and j >= 7:
                    h = max(h, 10.773)
                tone = (j//3+k//2+2*i) % 4
                ring = [p(x, .059, h), p(y, .059, h), p(y, .059, t), p(x, .059, t)]
                mid = p((x+y)/2, .067+.003*((k+2*j) % 4), (h+t)/2)
                for index in range(4):
                    g.face([ring[index-1], ring[index], mid], m['panes'][tone])
        start = 5*dx if i == 0 else 0.
        box((start+L)/2, .145, 14.438, L-start, .177, .087, m['seal'])
        box((start+L)/2, .179, 14.539, L-start, .118, .088, m['steel'])
    p, box, skin = _frame(g, hx[1], hx[2])
    box(.016, .099, 10.375, .072, .096, 4.113, m['sash'])
    # 原主门玻璃边 x=3.516..12.204，原立框外缘 3.378..12.342。
    # 外框沿门垫两端包向墙面，不在门扇、把手或立柱之间增加物体。
    for side in (-1, 1):
        x = 7.86+side*4.636
        box(x, .339, 5.939, .232, .596, 3.355, m['seal'])
        box(x, .674, 5.967, .223, .114, 3.278, m['bronze'])
        box(x-side*.085, .741, 5.986, .043, .049, 3.25, m['steel'])
        # 侧亮与双层门套回折。左、右均落在原透明分格前方。
        l, r = ((1.951, 3.084) if side < 0 else (12.636, 13.302))
        skin(l, r, 5.984, 9.246, .093, m['panes'][0])
        for h in (6.031, 8.815):
            box((l+r)/2, .112, h, r-l, .052, .057, m['sash'])
    box(7.86, .719, 9.212, 9.548, .191, .112, m['bronze'])
    box(7.86, .79, 9.177, 9.553, .105, .047, m['steel'])
    box(7.86, .716, 9.337, 9.512, .13, .055, m['shadow'])
    # 原门上方的深色横额分四组，避让原闭门器；不加活动标识和文字。
    for i in range(4):
        x = 7.86 + (i-1.5)*2.172
        skin(x-1.057, x+1.057, 9.04, 9.172, .525, m['panes'][0])
    # 右侧橙墙的原包边保留，加内凹阴缝和有厚度的上折板。
    p, box, skin = _frame(g, (7.351, 9.698), (13.079, 9.698))
    box(2.864, .026, 10.493, 5.73, .098, .064, m['bronze'])
    box(2.864, .043, 10.604, 5.762, .126, .05, m['copper_hi'])
    g.save(c, _TAG+'共享厅·折面反光玻璃与正门回框',
           '原四组双开门、铭饰和挑檐保留。补折角玻璃回光、门外侧亮、侧框和门楣，不添加新字。')


def decorate(s):
    c = col(s, 'R12·book·闵行图书馆（书塔、主楼与共享厅）')
    m = _palette()
    _tower(c, m)
    _east(c, m)
    _eave(c, m)
    _hall(c, m)
