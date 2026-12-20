"""光华门及西引桥。尺寸来自 R11 世界网格，细部按校方启用照推演。"""
from studio import *
import math


_PREFIX = 'R12·gatewest·'
_A = radians(-71)
_SIGNS = (-1, 1)


def _p(u, v, z):
    # u 沿门面由北向南，v 沿入校方向。已是世界平面，不再翻转图纸 y。
    return pt((-241, -321), _A, u, v, z)


def _box(g, u, v, z, w, d, h, m):
    g.box(_p(u, v, z), w, d, h, _A, m)


def _rect(u, v, z, x, y):
    return [_p(u + i*x, v + j*y, z) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]


def _join(g, a, b, m):
    for i in range(len(a)):
        g.face((a[i-1], a[i], b[i], b[i-1]), m)


def _loft(g, sections, colors):
    """沿前进方向放置截面，首尾封口。只对凸端面使用扇形剖分。"""
    g.face(sections[0][::-1], colors[0])
    for a, b, m in zip(sections, sections[1:], colors):
        _join(g, a, b, m)
    g.face(sections[-1], colors[-1])


def _stonework(c, pale, chalk, shade):
    g = Craft()
    # 门墩脚线绕到券洞端面，内缘退在原洞线后。层次为基座、斜收、腰身、承柱压顶。
    for side in _SIGNS:
        for left, right, base in ((3.161, 6.078, .273), (11.098, 12.787, .225)):
            u = side*(left+right)/2
            w = (right-left)/2
            courses = ((base, 1.088, 0), (.493, 1.088, 0), (.536, 1.067, .009),
                       (.601, 1.025, .024), (.627, 1.025, .024), (.662, .965, .035),
                       (1.322, .965, .035), (1.348, .989, .029), (1.387, .989, .029),
                       (1.476, 1.045, .018), (1.522, 1.045, .018),
                       (1.575, 1.099, .005), (1.646, 1.099, .005))
            _loft(g, [_rect(u, 0, z, w-cut, d) for z,d,cut in courses],
                  [pale, chalk, pale, chalk, pale, pale, shade, pale, pale, chalk, pale, chalk])
            for face in _SIGNS:
                # 浅凹腰板两端的石梃。外门墩只在券脚一侧出梃。
                for j in (_SIGNS if left < 5 else (-1,)):
                    _box(g, u+side*j*(w-.158), face*.976, .606, .228, .073, .807, chalk)

    # 券侧原灯罩与悬臂相隔约 72 mm。沿原灯轴加小披帽和贴墙座，不加光源。
    iron = mat(_PREFIX+'券边灯座乌铁', '323b3d', .44, .54)
    for side in _SIGNS:
        for face in _SIGNS:
            for axis in (4.1717, 11.7825):
                u = side*axis
                _box(g, u, face*.835, 3.483, .145, .238, .333, iron)
                cap = [_rect(u, face*1.292, z, radius, radius*.93)
                       for z,radius in ((3.608,.147), (3.633,.147), (3.704,.044))]
                _loft(g, cap, [iron, iron])

    # 原三孔白石券约每 4.7° 一块。保留原放射缝和高光石，补起券处的缺段及
    # 一道连续带倒棱的内线。每一半拱单独截在彩枋底，不穿过上面的纹样。
    for mid, r, spring, width, end, last in (
            (0., 3.1542, 4.4110, .8242, 7.348, 4.2594),
            (-8.5876, 2.5030, 3.4647, .7428, 6.463, 3.3131),
            (8.5876, 2.5030, 3.4647, .7428, 6.463, 3.3131)):
        for j in _SIGNS:
            x = mid+j*(r+width/2)
            _box(g, x, 0, last-.006, width-.007, 1.816, spring-last+.020, pale)
            for face in _SIGNS:
                # 横截面从里向外绕一周，其中窄斜面形成阴线。
                profile = ((.053,.877),(.053,.957),(.091,.989),
                           (.143,.989),(.183,.953),(.217,.924),(.217,.877))
                if j*face > 0:
                    profile = profile[::-1]
                def strip(t):
                    line = []
                    for offset, depth in profile:
                        radius = r+offset
                        angle = math.asin(min(1., (end-spring)/radius))*max(0., t)
                        u = mid+j*radius*cos(angle)
                        z = spring+radius*sin(angle) if t >= 0 else 1.629
                        line.append(_p(u, face*depth, z))
                    return line
                rings = [strip(-1)] + [strip(i/19) for i in range(20)]
                # 边券的两半在顶点相接，不能留下两张重合的封口面。
                g.face(rings[0][::-1], pale)
                for a, b in zip(rings, rings[1:]):
                    for k in range(len(a)):
                        dep = (profile[k-1][1]+profile[k][1])/2
                        m = chalk if dep > .965 else (shade if dep > .932 else pale)
                        g.face((a[k-1], a[k], b[k], b[k-1]), m)
                if mid == 0:
                    g.face(rings[-1], pale)
    g.save(c, _PREFIX+'三券内线与四墩叠涩石座', '按原三孔位置起券，线脚和墙脚层次参照西侧启用近照。')


def _balustrade(c, pale, chalk, shade):
    g = Craft()
    step = 1.417
    half = .555
    for side in _SIGNS:
        u = side*16.01
        # 原有 38 个望柱、压顶和每跨三根短梃。保留顶上通长扶手和三处梃心。
        # 导出件 48 末根望柱后另有一跨，317 未延至此处。在原栏轴上收头。
        tip = -56+38*step
        for z,w,d,h,m in ((.324,.361,.368,.093,pale),(.397,.312,.318,.962,pale),
                          (1.297,.341,.344,.060,chalk),(1.349,.39,.386,.102,pale),
                          (1.444,.315,.315,.036,chalk)):
            _box(g, u, tip, z, w, d, h, m)
        _box(g, u, tip-step/2, 1.205, .232, 1.12, .040, chalk)
        for i in range(38):
            v = -56+(i+.5)*step
            _box(g, u, v, .341, .298, 2*half, .116, pale)
            _box(g, u, v, .791, .292, 2*half, .046, chalk)
            # 正反两面共用同一块栏板，外框通长，内分成对凹面。退入量仍在
            # 原灰色矮槛外侧，避免旧面穿出。上下封边埋入压条，两端接望柱。
            for normal in _SIGNS:
                for j in _SIGNS:
                    def panel(width, height, depth):
                        return [_p(u+normal*depth, v+j*half/2+y*width, .624+z*height)
                                for y,z in ((-1,-1),(1,-1),(1,1),(-1,1))][::normal]
                    rim = panel(half/2, .178, .131)
                    opening = panel(.207, .118, .131)
                    field = panel(.181, .097, .108)
                    _join(g, rim, opening, pale)
                    _join(g, opening, field, shade)
                    g.face(field, pale)
            # 花托中部收腰，肩向两侧放出，梃间保留真正透空的孔。
            for dy in (-.292, 0, .292):
                rings = [_rect(u, v+dy, z, x, y) for z,x,y in (
                    (.825,.086,.087), (.875,.079,.068), (.946,.100,.105),
                    (1.013,.086,.071), (1.082,.094,.123))]
                for a, b, color in zip(rings, rings[1:], (pale, chalk, pale, chalk)):
                    _join(g, a, b, color)
    g.save(c, _PREFIX+'双面凹框石栏与透空花托', '按原两列各三十八跨逐格接入，三梃之间保持开口。花托简化为折面。')


def _crosspiece(g, stations, face, color):
    # 顺门面放样。截面依次给出横坐标、前后缘、底顶高程。
    sections = []
    for u, inner, outer, lo, hi in sorted(stations):
        sections.append([_p(u, face*d, z) for d,z in
                         ((inner,lo),(outer,lo),(outer,hi),(inner,hi))][::face])
    _loft(g, sections, [color]*(len(sections)-1))


def _bracket(g, x, face, main, dark, red, end):
    # 栌斗、两道横栱、向外伸的昂头及承托小斗。沿原椽列布置，不替换屋面。
    base, back, scale, span = ((10.998, 1.934, 1., 1.) if main
                               else (8.797, 1.556, .814, .88))
    def block(dx, d, h, w, length, height, m):
        _box(g, x+dx*span, face*(back+d*scale), base+h, w*span, length*scale, height, m)

    def bearing(dx, depth, h, w, height):
        rings = [_rect(x+dx*span, face*(back+depth*scale), base+h+dz, span*w*f, scale*w*f)
                 for dz,f in ((0,.34),(height*.56,.5),(height,.5))]
        _loft(g, rings, [red, end])

    bearing(0, .117, 0, .344, .166)
    block(0, .194, .117, .171, .558, .127, dark)
    for h, reach, width in ((.205, .413, .457), (.434, .742, .646)):
        # 横栱底缘向两端上卷。前后两跳互相错开，让日照下能看见斗口。
        def section(t):
            lift = max(0., abs(t)-.43)**2*.302
            return (x+t*width*span, back+(reach-.23)*scale, back+reach*scale,
                    base+h-.044+lift, base+h+.113+lift*.54)
        _crosspiece(g, [section(t) for t in (-1,-.8,-.43,.43,.8,1)], face, red)
        for hand in _SIGNS:
            bearing(hand*width*.799, reach-.034, h+.128, .217, .158)
        block(0, reach-.122, h+.061, .171, .58, .124, dark)
        block(0, reach+.161, h+.079, .189, .084, .109, end)
    block(0, .675, .619, .337, .454, .103, dark)


def _knee(g, face, u, direction, top, gold, red, blue, ivory):
    """朱柱旁的小雀替。弧底和折边照相片简化，纹彩只取色块和菱心。"""
    def curve(t):
        return top-.372+.125*sin(pi*t)**2
    samples = (0., .16, .33, .5, .67, .84, 1.)
    _crosspiece(g, [(u+direction*t*1.072, .742, 1.132, curve(t), top)
                    for t in samples], face, gold)
    _crosspiece(g, [(u+direction*(.04+t*.952), 1.118, 1.146,
                     curve((.04+t*.952)/1.072)+.053, top-.049)
                    for t in samples], face, red)
    _box(g, u+.092*direction, face*.964, top-.572, .246, .391, .56, gold)
    _box(g, u+.092*direction, face*1.161, top-.514, .163, .019, .106, red)
    for dx, z, size, depth in ((.092, .198, .089, 1.168), (.356, .138, .070, 1.151),
                               (.625, .126, .065, 1.151), (.865, .154, .081, 1.151)):
        rings = []
        for d, r in ((depth-.013, size), (depth+.009, size), (depth+.020, size*.46)):
            rings.append([_p(u+direction*dx+i*r, face*d, top-z+j*r)
                          for i,j in ((1,0),(0,1),(-1,0),(0,-1))][::-face])
        _loft(g, rings, [blue, ivory])


def _woodwork(c):
    g = Craft()
    dark = mat(_PREFIX+'枣褐栱底', '64312a', .66, grain=8)
    red = mat(_PREFIX+'丹棕栱身', '934435', .59, grain=11)
    end = mat(_PREFIX+'赭红斗口', 'af5945', .57, grain=9)
    gold = mat(_PREFIX+'雀替贴金边', 'e4b567', .44, .25)
    blue = mat(_PREFIX+'群青边枋', '215497', .54)
    green = mat(_PREFIX+'石青枋心', '187262', .61)
    ivory = mat(_PREFIX+'月白细线', 'e3decc', .57)
    # 旧彩枋之间有通透细缝。暗背板藏在彩画后侧，只封上部木构缝隙。
    _box(g, 0, 0, 8.015, 10.707, 1.926, .806, dark)
    _box(g, 0, 0, 8.802, 10.625, 1.917, 2.112, dark)
    for side in _SIGNS:
        _box(g, side*9.116, 0, 7.159, 7.632, 1.688, .600, dark)
        _box(g, side*8.519, 0, 7.708, 6.556, 1.668, 1.106, dark)
    for f in _SIGNS:
        for j in range(-3, 4):
            _bracket(g, j*1.5915, f, True, dark, red, end)
        for side in _SIGNS:
            for j in range(-2, 3):
                _bracket(g, side*(8.608+j*1.577), f, False, dark, red, end)
            for u, direction, top in ((4.428,-1,7.352), (5.081,1,6.468), (11.956,-1,6.468)):
                _knee(g, f, side*u, side*direction, top, gold, red, blue, ivory)

        # 主匾字面最高 10.792 m。上枋另起，保留东西原题与原红底。
        _box(g, 0, f*2.015, 10.907, 6.49, .122, .224, blue)
        _box(g, 0, f*2.079, 10.925, 6.401, .018, .172, ivory)
        _box(g, 0, f*2.091, 10.946, 6.315, .014, .131, green)
        for x in (-2.928, -.229, .229, 2.928):
            _box(g, x, f*2.099, 10.927, .092, .022, .164, blue)
            _box(g, x, f*2.109, 10.929, .029, .012, .160, ivory)

        # 檐口内收在原滴水线之后，中楼和两翼按各自的举折接檐。
        for x, half, depth, z, lift in ((0,5.78,3.17,11.744,.463),
                                         (-8.608,4.26,2.656,9.606,.294),
                                         (8.608,4.26,2.656,9.606,.294)):
            stations = []
            for j in range(-12,13):
                t = j/12
                edge = z+lift*abs(t)**(5 if x == 0 else 6)
                stations.append((x+half*t, depth-.389, depth-.015, edge-.111, edge+.061))
            _crosspiece(g, stations, f, dark)
            _crosspiece(g, [(u,b-.034,b+.012,lo+.036,lo+.084) for u,a,b,lo,hi in stations], f, red)
    g.save(c, _PREFIX+'逐跳斗栱挑檐与金边雀替', '依据启用照可见的朱褐层栱和雀替，前后同构为推演。不动原题字与屋瓦。')


def _letter_wall(c, pale):
    g = Craft()
    warm = mat(_PREFIX+'浅暖石压顶', 'dfd1b8', .68, grain=10)
    seam = mat(_PREFIX+'暖石阴缝', 'ab9f8d', .78)
    # 与原来 46 段弧墙共用抛物线。不在金字投影区内补腰线或踢脚。
    def front(x):
        return -62.25+.65*(x/7.71)**2
    stations = []
    for i in range(-23,24):
        x = i*7.71/23
        y = front(x)
        stations.append([_p(x,y+d,z) for d,z in
                         ((-.039,1.822),(.529,1.822),(.529,1.869),(.511,1.89),
                          (-.021,1.89),(-.039,1.869))])
    _loft(g, stations, [warm]*46)
    for side in _SIGNS:
        for j in (15,19,22):
            x = side*j*7.71/23
            _box(g, x, front(x)-.002, .447, .016, .012, 1.377, seam)
        a = []
        for i in range(15,24):
            x = side*i*7.71/23
            a.append((x, -front(x)-.028, -front(x)+.037, .439, .563))
        _crosspiece(g, a, -1, warm)
    # 原椭圆池水在 0.552，高于原石岸 0.54。仅取临街半圈和两侧回头，
    # 不沿靠字的后半圈加高。弧顶窄斜角向水面回收。
    def bank(angle):
        return [_p(rx*cos(angle), -63.8+ry*sin(angle), z)
                for rx,ry,z in ((5.266,1.530,.534),(5.266,1.530,.583),
                                (5.288,1.552,.606),(5.534,1.805,.606),
                                (5.560,1.831,.582),(5.560,1.831,.503))]
    for j in range(-2,20):
        a = pi+j*pi/18
        _loft(g, [bank(a+.0017),bank(a+pi/36),bank(a+pi/18-.0017)],
              [pale if j%3 else warm, pale if j%3 else warm])
    g.save(c, _PREFIX+'校名墙弧顶与景观池临街石沿', '原金字保留。按原墙曲率、椭圆池口推演收边，仅在墙两端加竖缝。')


def decorate(s):
    c = col(s, 'R12·gatewest·光华门、引桥、门前题字墙')
    pale = mat(_PREFIX+'浅灰白石', 'd8d6d0', .69, grain=8.5)
    chalk = mat(_PREFIX+'磨白石棱', 'e7e4db', .59, grain=11)
    shade = mat(_PREFIX+'白石凹槽', 'bab9b5', .74, grain=7)
    _woodwork(c)
    _stonework(c, pale, chalk, shade)
    _balustrade(c, pale, chalk, shade)
    _letter_wall(c, pale)
