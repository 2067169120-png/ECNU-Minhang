"""闵行东田径场看台及两区运动设施。米制世界坐标，均为 R11 外挂构件。"""
from studio import *
from math import cos, sin, pi, radians

_PREFIX = 'R12·sports·'

# R11 15C C0/C1 的中圈坐标。原作者逐场取整至毫米，不能按早期总图平移。
_WEST = ((-405.736, 93.440), (-400.939, 57.962), (-386.511, 96.039),
         (-381.714, 60.562), (-367.286, 98.638), (-362.489, 63.161),
         (-348.061, 101.238), (-343.264, 65.760))
_EAST = ((231.457, 392.573), (231.400, 359.773), (231.343, 326.973),
         (250.357, 392.540), (250.300, 359.740), (250.243, 326.940),
         (269.257, 392.507), (269.200, 359.707), (269.143, 326.907))


def _finish():
    def paint(name, color, rough=.61, metal=.0):
        return mat(_PREFIX + name, color, rough=rough, metal=metal)
    return dict(
        enamel=paint('浅青烤漆', '65BDB0', .37, .24),
        pad=paint('孔雀青护套', '248E91', .63),
        edge=paint('护角深青', '22676C', .46, .15),
        line=paint('篮板白框', 'F1F3E8', .46),
        panel=paint('篮板迎光面', '92B3B9', .24, .31),
        cord=paint('白色编网', 'F4F3E8', .78),
        orange=paint('橘红承托', 'DF5D33', .39, .14),
        porcelain=paint('看台暖白', 'E3E1D8', .75),
        reveal=paint('檐下水泥', 'ADAFA9', .77),
        rail=paint('缎面钢栏', 'C1C6C8', .31, .63),
        frame=paint('窗框深铝', '495861', .38, .52),
        glass=paint('上层青灰窗', '526C80', .24, .40),
        shade=paint('背光灰蓝窗', '354E60', .30, .34),
        door=paint('入场门深灰', '284454', .39, .23),
        curtain=paint('侧帘暖灰', '9A978E', .74),
        joint=paint('罩棚接缝', '969C9E', .56, .22),
        ivory=paint('暖白膜面', 'F2E9D6', .69),
        shell=paint('看台浅灰蓝顶', 'C1CDD1', .55, .25),
        rose=paint('主席台粉座', 'E78096', .48),
        pale=paint('灰白座背', 'D0D7DF', .48),
        blue=paint('海蓝座背', '35709D', .48),
        sky=paint('湖蓝座背', '4295AF', .48),
        mast=paint('灯杆银灰', 'B1BCC0', .41, .57),
        bracket=paint('灯盘支架', '566469', .43, .46),
        lens=paint('投光灯乳白罩', 'E5E8E2', .24, .17),
    )


def _rect(g, p, x0, x1, y0, y1, z0, z1, m, omit=()):
    """省去与旧结构贴合的端面。p 是本构件的右手坐标变换。"""
    v = [p(x, y, z) for z in (z0, z1) for x, y in
         ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for side, idx in (('b', (3, 2, 1, 0)), ('t', (4, 5, 6, 7)),
                      ('s', (0, 1, 5, 4)), ('e', (1, 2, 6, 5)),
                      ('n', (2, 3, 7, 6)), ('w', (3, 0, 4, 7))):
        if side not in omit:
            g.face([v[i] for i in idx], m)


def _hoop(g, p, a):
    # 局部 +Y 指向篮圈；旧柱 160 方，原板后面 1.331、前面 1.409。
    def part(x, w, y0, y1, z0, z1, k, skip=''):
        _rect(g, p, x-w/2, x+w/2, y0, y1, z0, z1, a[k], skip)

    # 开口套接，脚板中央、护套顶均给原柱留孔。
    for low, high, r, k in ((.114, .169, .19, 'edge'), (.169, 2.04, .122, 'pad'),
                            (2.04, 3.81, .096, 'enamel')):
        part(0, 2*r, -r, r, low, high, k, 'bt')
    for z, outer, inner, k in ((.169, .19, .122, 'pad'), (2.04, .122, .096, 'edge')):
        for j in range(4):
            def corner(r, i):
                return p(r*(1, -1, -1, 1)[i % 4], r*(1, 1, -1, -1)[i % 4], z)
            g.face([corner(outer, j), corner(outer, j+1),
                    corner(inner, j+1), corner(inner, j)], a[k])
    part(0, .192, -.096, .096, 3.81, 3.842, 'edge', 'b')
    part(0, .172, .096, 1.331, 2.98, 3.114, 'enamel', 'sn')
    # 成对交叉扁钢分开落在主臂上，端头按柱、主臂及板背斜切。
    def diagonal(x, profile):
        left, right = [[p(x+dx, y, z) for y, z in profile] for dx in (-.016, .016)]
        for q in (left[::-1], right):
            g.face(q, a['enamel'])
        for i in (0, 2):
            g.face([left[i], left[i+1], right[i+1], right[i]], a['enamel'])
    for sign in (-1, 1):
        diagonal(sign*.025, ((.096, 3.734), (.808, 3.114), (.891, 3.114), (.096, 3.803)))
        diagonal(sign*.066, ((.339, 3.114), (1.331, 3.773), (1.331, 3.836), (.245, 3.114)))
    # 薄板装在旧板正面，保留旧板轮廓。蓝灰面近似户外反光。
    part(0, 1.744, 1.409, 1.418, 2.964, 3.906, 'panel', 's')
    for x in (-.849, .849):
        part(x, .046, 1.418, 1.430, 2.964, 3.906, 'line', 's')
    part(0, 1.652, 1.418, 1.430, 3.86, 3.906, 'line', 'sew')
    part(0, 1.652, 1.418, 1.430, 2.964, 3.01, 'pad', 'sew')
    for x in (-.277, .277):
        part(x, .04, 1.418, 1.427, 3.080, 3.485, 'line', 's')
    for z in (3.08, 3.445):
        part(0, .514, 1.418, 1.427, z, z+.04, 'line', 'sew')
    part(0, .178, 1.418, 1.494, 3.0105, 3.05, 'orange', 'st')
    # 原篮圈只有顶面，补外沿的红色厚度，板托处断开。
    for i in range(-4, 14):
        def lip(j, z):
            t = j*pi/10
            return p(.246*cos(t), 1.74+.246*sin(t), z)
        g.face([lip(i, 3.029), lip(i+1, 3.029), lip(i+1, 3.05), lip(i, 3.05)], a['orange'])
    # R11 篮圈是 z=3.05 的水平带；仅在下侧连接网结，保留中孔。
    levels = ((.234, 3.05), (.176, 2.895), (.132, 2.773), (.119, 2.678))
    def knot(j, i, sign):
        r, z = levels[j]
        t = (i + .5*(j % 2))*pi/5 + sign*.010/r
        return p(r*cos(t), 1.74+r*sin(t), z)
    for j in range(3):
        for i in range(10):
            for k in (i, i+2*(j % 2)-1):
                side = 1 if k + .5*((j+1) % 2) > i + .5*(j % 2) else -1
                g.face([knot(j, i, max(side, 0)), knot(j, i, min(side, 0)),
                        knot(j+1, k, min(-side, 0)), knot(j+1, k, max(-side, 0))], a['cord'])


def _courts(c, a):
    for name, courts, turn in (('西场', _WEST, 7.7), ('东场', _EAST, -.1)):
        g = Craft()
        for court in courts:
            for ang in (radians(turn), radians(turn)+pi):
                origin = pt(court, ang, 0, -14.42)
                _hoop(g, lambda x, y, z: pt(origin, ang, x, y, z), a)
        g.save(c, _PREFIX + name + '·双臂篮架与编网',
               '依闵行两区实拍，逐副接原柱、原板与篮圈。未替换旧场地。')


def _xyz(x, y, z):
    return x, y, z


def _stand(c, a):
    g = Craft()
    def box(x0, x1, y0, y1, z0, z1, color, skip=''):
        _rect(g, _xyz, x0, x1, y0, y1, z0, z1, a[color], skip)

    # 主席台跨过旧座带，由三排短墩承托；前廊不向跑道落柱。
    lo, hi = 329.25, 351.55
    for y in (329.65, 333.8, 338.05, 342.75, 347., 351.15):
        for x, z in ((310.2, 2.94), (312.12, 2.06), (314.04, 1.18)):
            box(x-.10, x+.27, y-.125, y+.125, z, 3.48, 'reveal', 'bt')
    box(309.58, 315.81, lo, hi, 3.48, 3.68, 'porcelain', 'e')
    box(315.81, 316.105, lo, hi, 2.26, 3.68, 'porcelain')
    box(315.787, 316.06, lo+.13, hi-.13, 2.183, 2.26, 'reveal', 't')
    # 台沿下的高窗接至侧边短墙，不在原跑道上设地脚。
    for j in range(6):
        y = lo+.25+3.64*j
        box(315.88, 315.97, y, y+3.56, 1.532, 2.183, 'frame', 't')
        for i in range(3):
            u = y+.045+1.17*i
            box(315.97, 315.99, u, u+1.121, 1.59, 2.131, 'shade' if (i+j)%2 else 'glass', 'w')
    # 两道前缘栏杆。立柱在横杆内侧相切。
    def rails(x, y0, y1, z, n):
        for j in range(n+1):
            y = y0 + (y1-y0)*j/n
            box(x-.046, x, y-.022, y+.022, z, z+.931, 'rail', 'b')
        for v in (.248, .558, .902):
            w = .052 if v == .902 else .036
            box(x, x+w, y0-.04, y1+.04, z+v-w/2, z+v+w/2, 'rail', 'w')
    rails(315.976, lo+.12, hi-.12, 3.68, 20)
    box(309.59, 310.03, 330.81, 349.99, 3.68, 5.59, 'porcelain', 'bt')
    box(307.1, 311.64, 330.33, 350.47, 5.59, 5.865, 'porcelain')
    for y in (331.1, 336.4, 344.4, 349.7):
        box(307.31, 307.55, y-.115, y+.115, 4.26, 5.59, 'reveal', 'bt')
    rails(311.52, 330.77, 350.03, 5.865, 17)
    box(307.49, 307.83, 330.69, 350.11, 5.865, 7.64, 'porcelain', 'bt')
    box(307.39, 311.89, 330.29, 350.51, 7.64, 7.777, 'porcelain')
    for y in (330.48, 350.32):
        box(307.54, 311.58, y-.15, y+.15, 5.865, 7.64, 'porcelain', 'bt')
    # 玻璃分三跨，按合影里的三、四、三扇主分格及横向上亮布置。
    for row, (x, z0, z1) in enumerate(((310.03, 3.72, 5.52), (307.83, 5.925, 7.57))):
        for y0, y1, n in ((331.11, 336.16, 3), (336.52, 344.28, 4), (344.64, 349.69, 3)):
            box(x, x+.056, y0, y1, z0, z1, 'frame', 'w')
            for j in range(n):
                l = y0+.036+(y1-y0)*j/n
                r = y0-.036+(y1-y0)*(j+1)/n
                low = z0+.044
                for h, key in ((z1-.435, 'glass' if (row+j)%3 else 'shade'),
                               (z1-.046, 'glass')):
                    box(x+.056, x+.069, l, r, low, h, key, 'w')
                    low = h+.049
                if row and (j == 0 or j == n-1):
                    u = l if j == 0 else r-.218
                    box(x+.069, x+.077, u, u+.218, z0+.05, z1-.45, 'curtain', 'w')
    # 上层侧边收口，下层两侧留出与翼区步口相接的空档。
    for y in (330.798, 350.002):
        for x in (311.36, 310.25, 309.14, 308.03):
            box(x-.021, x+.021, y-.021, y+.021, 5.865, 6.797, 'rail', 'b')
        for z in (6.113, 6.423, 6.767):
            box(307.977, 311.466, y-.061, y-.021, z-.019, z+.019, 'rail', 'n')
    # 两排粉色翻椅；保留两侧出入通道和前平台。
    for x, z in ((310.86, 3.93), (311.64, 3.68)):
        if z > 3.68:
            box(x-.35, x+.35, 333.12, 347.68, 3.68, z, 'reveal', 'b')
        for j in range(25):
            y = 333.44+j*.58
            box(x-.064, x+.064, y-.125, y+.125, z, z+.38, 'rail', 'bt')
            box(x-.21, x+.25, y-.25, y+.25, z+.38, z+.443, 'rose')
            box(x-.21, x-.128, y-.249, y+.249, z+.443, z+.836, 'rose', 'b')
    g.save(c, _PREFIX+'东场·主席台与双层横栏',
           '依据运动会正面合影的三段上窗、双层横栏与粉色席位压缩适配既有层高。')

    g = Craft()
    # R11 的看台混凝土与座带偏转不同，取靠东的步口作为半步定位线。
    for y in (305.6, 317.2, 328.8, 352., 363.6, 375.2):
        x0 = 315.49 - (y-340)*.005
        for j in range(8):
            x = x0-.96*j
            z = .44*(j+1)
            box(x-.935, x-.47, y-.345, y+.345, z, z+.22, 'porcelain', 'b')
        sign = 1 if y < 340 else -1
        v = y+sign*.304
        for j in range(0, 9, 2):
            x = x0-.96*j-.218
            z = .44*(j+1)
            box(x-.024, x+.024, v-.023, v+.023, z, z+.942, 'rail', 'b')
        for h in (.46, .878):
            # 折返口只占过道的一边，栏杆与立杆沿侧面相接。
            g.beam((x0-.117, v+.0465, .44+h-.101*11/24),
                   (x0-8.02, v+.0465, .44+h+7.802*11/24), .044, .05, a['rail'])
    # 分体薄壳在原座面之上，翼区使用青蓝、灰白色，中央保留独立平台。
    for b, key in ((0, 'sky'), (1, 'pale'), (2, 'blue'), (5, 'pale'), (6, 'sky'), (7, 'pale')):
        for row in range(9):
            x, z = 315.-.96*row, .74+.44*row
            for j in range(20):
                y = 294.4+11.6*b+(j+.5)*.54
                # 座前卷边、椅面、后仰靠背和收折上沿。
                profile = ((.329, .0), (.312, .048), (-.103, .072), (-.173, .382), (-.215, .402))
                for n, ((u, h), (w, k)) in enumerate(zip(profile, profile[1:])):
                    r = .246 if n != 3 else .227
                    g.face([(x+u, y-r, z+h), (x+u, y+r, z+h),
                            (x+w, y+r, z+k), (x+w, y-r, z+k)], a[key])
    g.save(c, _PREFIX+'东场·分座与登台踏步', '蓝白翼席与灰白梯口依实拍，按原座带分距布置。')


def _canopy(c, a):
    g = Craft()
    # 正面合影三跨，中央略宽。旧平顶不动，弧面仅覆主席台，边谷落在平顶。
    for left, right, rise in ((328.4, 335.7, 1.16), (335.7, 345.1, 1.46),
                              (345.1, 352.4, 1.16)):
        def top(k):
            t = k/12
            return left+(right-left)*t, 8.75+4*rise*t*(1.-t)
        for k in range(12):
            y, z = top(k)
            yy, zz = top(k+1)
            g.face([(296.2, y, z), (318., y, z), (318., yy, zz), (296.2, yy, zz)], a['ivory'])
            for x, direction in ((318., 1), (296.2, -1)):
                edge = [(x, y, z-.03), (x, yy, zz-.03), (x, yy, zz), (x, y, z)]
                g.face(edge[::direction], a['porcelain'])
                if k not in (0, 11):
                    g.face([(x, y, 8.72), (x, yy, 8.72), (x, yy, zz-.03), (x, y, z-.03)][::direction],
                           a['reveal'])
                else:
                    g.face([(x, y, 8.72), (x, yy, 8.72),
                            (x, yy, zz-.03) if k == 0 else (x, y, z-.03)][::direction], a['reveal'])
            for x in (296.21, 303.36, 310.55, 317.93):
                g.face([(x, y, z), (x, yy, zz), (x, yy, zz+.052), (x, y, z+.052)], a['joint'])
                g.face([(x, y, z+.052), (x+.058, y, z+.052),
                        (x+.058, yy, zz+.052), (x, yy, zz+.052)], a['porcelain'])
        # 跨内细压缝沿挑出方向布置，独立于中性面。
        for j in range(2, 12, 2):
            y, z = top(j)
            g.face([(296.2, y, z), (318., y, z), (318., y, z+.025), (296.2, y, z+.025)], a['joint'])
    for y in (328.4, 335.7, 345.1, 352.4):
        g.face([(296.2, y, 8.72), (318., y, 8.72), (318., y, 8.75), (296.2, y, 8.75)], a['rail'])
    # 两翼在旧屋面上加收边和纵向折肋，沿用原屋面宽度。
    for lo, hi in ((283.12, 328.28), (352.52, 396.88)):
        _rect(g, _xyz, 296.11, 317.95, lo, hi, 8.72, 8.784, a['shell'], 'b')
        for j in range(1, 31):
            y = lo + (hi-lo)*j/31
            _rect(g, _xyz, 296.16, 317.89, y-.029, y+.029, 8.784, 8.841, a['joint'], 'b')
        _rect(g, _xyz, 318., 318.133, lo, hi, 8.254, 8.733, a['porcelain'], 'w')
        _rect(g, _xyz, 318.133, 318.179, lo, hi, 8.294, 8.368, a['joint'], 'w')
    g.save(c, _PREFIX+'东场·三跨弧顶与翼檐', '中央三跨弧线依合影，拱高和翼部折肋为适配旧平顶的推演。')


def _court_side(c, a):
    # 靠东篮球场一面。第一层由既有台基承托，避开 116 号屋缘。
    g = Craft()
    def west(x, y, z):
        return (285.28 + (y-283.05)*.37/113.30 + x, y, z)
    def bay(x0, x1, y0, y1, z0, z1, color, omit=''):
        _rect(g, west, x0, x1, y0, y1, z0, z1, a[color], omit)
    bay(-.965, 0., 285.1, 394.9, 3.904, 4.245, 'porcelain', 'e')
    bay(-.538, 0., 285.1, 394.9, 7.382, 7.73, 'porcelain', 'e')
    for j in range(17):
        y = 285.6+6.8*j
        bay(-.655, 0., y-.185, y+.185, .75, 3.904, 'porcelain', 'bet')
        bay(-.318, 0., y-.172, y+.172, 4.245, 7.382, 'porcelain', 'bet')
        if j == 16:
            break
        door = j in (1, 7, 8, 14)
        for level, z0, z1 in ((0, .78 if door else 1.34, 3.723), (1, 4.604, 7.108)):
            y0 = y+.49
            bay(-.105, 0., y0, y0+5.82, z0, z1, 'frame', 'e')
            for i in range(4):
                l = y0+.056+i*1.449
                key = 'door' if not level and door and i in (1, 2) else ('shade' if (i+j)%3 else 'glass')
                bay(-.12, -.105, l, l+1.37, z0+.066, z1-.604, key, 'e')
                bay(-.12, -.105, l, l+1.37, z1-.55, z1-.052, 'glass', 'e')
                if key == 'door':
                    u = l+(.10 if i == 2 else 1.27)
                    bay(-.185, -.12, u-.022, u+.022, 1.58, 2.13, 'rail', 'e')
        if door:
            # 原台基向外 0.23 米；踏面后缘按原斜率逐点接到基脚。
            l, r = y+1.54, y+5.26
            def edge(t):
                return 285.0492554 + (t-282.8206482)*.3714904/113.7599792 - west(0, t, 0)[0]
            for n in range(5):
                z = .15*(n+1)
                xa = -2.43+.34*n
                xb = edge if n == 4 else lambda t: xa+.34
                g.face([west(xa,l,z), west(xb(l),l,z), west(xb(r),r,z), west(xa,r,z)], a['porcelain'])
                g.face([west(xa,l,z-.15), west(xa,l,z), west(xa,r,z), west(xa,r,z-.15)], a['reveal'])
                for t, order in ((l, 1), (r, -1)):
                    g.face([west(xa,t,0), west(xb(t),t,0), west(xb(t),t,z), west(xa,t,z)][::order], a['porcelain'])
        # 从明亮立柱向两侧挑起的斜撑。
        for sign in (-1, 1):
            y1 = y+3.4+sign*3.215
            y2 = y1-sign*1.39
            v = [(y1, 2.417), (y2, 3.904), (y2+.149*sign, 3.904), (y1, 2.57)]
            for x, order in ((-.622, sign), (-.515, -sign)):
                g.face([west(x, u, h) for u, h in v][::order], a['reveal'])
            for k in (0, 2):
                g.face([west(x, *v[i]) for x, i in ((-.622, k), (-.515, k),
                        (-.515, k+1), (-.622, k+1))][::sign], a['reveal'])
    g.save(c, _PREFIX+'东场·球场侧入场柱廊', '取篮球场同框实拍的浅柱、斜托及灰窗。门扇、轴网为推演，不改变旧墙及通道。')


def _lights(c, a):
    # 灯具为被动几何，不改灯光、世界或曝光。+X 指向场地内侧。
    def pole(g, origin, angle, rows):
        def p(x, y, z):
            return pt(origin, angle, x, y, z)
        def part(x0, x1, y0, y1, z0, z1, key, skip):
            _rect(g, p, x0, x1, y0, y1, z0, z1, a[key], skip)
        part(-.49, .49, -.49, .49, 0., .36, 'reveal', 'b')
        part(-.36, .36, -.36, .36, .36, .51, 'bracket', 'b')
        def skin(j, z):
            r = (.282-(.282-.137)*(z-.51)/(17.9-.51))/cos(pi/12)
            t = (j+.5)*pi/6
            return p(r*cos(t), r*sin(t), z)
        for j in range(12):
            g.face([skin(j, .51), skin(j+1, .51), skin(j+1, 17.9), skin(j, 17.9)], a['mast'])
        part(-.135, .135, -.135, .135, 17.9, 18.16+.72*rows, 'mast', '')
        # 检修挑台与两道侧梁，留空灯背。
        part(.135, .239, -.109, .109, 18.03, 18.13, 'bracket', 'we')
        part(.239, 1.10, -1.84, 1.84, 18.03, 18.13, 'bracket', '')
        for y in (-1.775, 1.775):
            part(.27, 1.05, y-.03, y+.03, 18.13, 18.224, 'mast', 'b')
        for j in range(rows):
            z = 18.77+j*.72
            part(.135, .191, -.109, .109, z-.063, z+.063, 'bracket', 'we')
            part(.191, .29, -1.95, 1.95, z-.063, z+.063, 'bracket', '')
            for k in range(-3, 4):
                y = k*.56
                part(.29, .498, y-.238, y+.238, z-.221, z+.197, 'bracket', 'w')
                # 灯罩俯倾，背边压在灯壳上。
                g.face([p(.498, y-.205, z-.183), p(.498, y+.205, z-.183),
                        p(.558, y+.205, z+.155), p(.558, y-.205, z+.155)], a['lens'])
        for j in range(12):
            z = 13.54 + .35*j
            # 单侧爬钉接圆杆外缘。
            r = .282-(.282-.137)*(z-.51)/(17.9-.51)
            pin = [(p(-r-.245, y, z+h), p(-r+h*(.282-.137)/(17.9-.51), y, z+h))
                   for y, h in ((-.02, 0), (0., -.02), (.02, 0.), (0., .02))]
            for j, (u, v) in enumerate(pin):
                g.face([u, pin[(j+1) % 4][0], pin[(j+1) % 4][1], v], a['mast'])

    for name, origin, turn, rows in (('西场', (-406.60, 204.75), 7.7, 3),
                                     ('东场', (360., 340.), -.7, 4)):
        g = Craft()
        angle = radians(turn)
        for side in (-1, 1):
            for end in (-1, 1):
                # 东场西边为看台，避开檐口、尽端台阶和原休息席。
                u, v = (44., 64.) if name == '东场' and side == -1 else (48.5, 44.)
                base = pt(origin, angle, side*u, end*v)
                pole(g, base, angle+(pi if side > 0 else 0)+side*end*.29, rows)
        # 球场分隔带上的双头场灯。沿旧 0.102 m 场边板放置，留开底线及车位。
        if name == '东场':
            center, turn2, xs, ys = (250.3, 359.74), -.1, (-9.45, 9.45), (-32.8, 0., 32.8)
        else:
            center, turn2, xs, ys = (-374.5, 79.6), 7.7, (-19.4, 0., 19.4), (-17.9, 17.9)
        for u in xs:
            for v in ys:
                angle = radians(turn2)
                b = pt(center, angle, u, v)
                def p(x, y, z):
                    return pt(b, angle, x, y, z)
                def slab(x0, x1, y0, y1, z0, z1, key, skip):
                    _rect(g, p, x0, x1, y0, y1, z0, z1, a[key], skip)
                slab(-.178, .178, -.178, .178, .102, .206, 'bracket', 'b')
                g.tube(p(0., 0., .206), p(0., 0., 6.8), .093, a['edge'], n=8, r2=.062, cap=False)
                slab(-.546, .546, -.055, .055, 6.8, 6.895, 'edge', '')
                for x in (-.394, .394):
                    slab(x-.145, x+.145, -.217, .217, 6.895, 7.208, 'bracket', 'b')
                    side = .145 if x > 0 else -.145
                    u1, u2 = sorted((x+side, x+side*1.14))
                    slab(u1, u2, -.184, .184, 6.924, 7.171, 'lens', 'w' if x > 0 else 'e')
        g.save(c, _PREFIX+name+'·跑道投光塔及球场双头灯', '灯型取自闵行校方实景，数量、位置、灯高推演。不发光。')


def decorate(s):
    c = col(s, 'R12·sports·东西操场及看台')
    if len(c.objects):
        return c
    a = _finish()
    _courts(c, a)
    _stand(c, a)
    _canopy(c, a)
    _court_side(c, a)
    _lights(c, a)
    return c
