"""闵行西引桥南侧现存门卫房。只追加外装，保留 R11 合批和底图旧轮廓的隐藏状态。"""
from studio import *
from math import cos, sin, pi, radians


_PREFIX = 'R12·guardwest·'
_ANGLE = radians(-71)
# V3 西引桥 u=21，v=-59.6。图纸第二坐标已在此处反号，d 指向莲花南路。
_C, _S = cos(_ANGLE), sin(_ANGLE)
_X = -241.0 + 21*_C + 59.6*_S
_Y = -321.0 + 21*_S - 59.6*_C


def _p(x, d, z):
    return (_X + _C*x + _S*d, _Y + _S*x - _C*d, z)


class _Wall:
    """以各墙旧外皮为零，宽度向观察者右侧，进深向外，z 仍是世界高度。"""

    def __init__(self, g, side):
        self.g = g
        self.angle = _ANGLE - side*pi/2
        self.base = (_p(0, 3, 0), _p(-3.61, 0, 0), _p(0, -3, 0), _p(3.61, 0, 0))[side]

    def p(self, x, out, z):
        return pt(self.base, self.angle, x, -out, z)

    def box(self, x, out, z, w, depth, h, m):
        self.g.box(self.p(x, out, z), w, depth, h, self.angle, m)

    def solid(self, points, back, front, m, edge=None):
        # 闭合凸截面，按面向墙体时的 x,z 逆时针排列。
        if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(points, points[1:]+points[:1])) < 0:
            points = points[::-1]
        a = [self.p(x, back, z) for x,z in points]
        b = [self.p(x, front, z) for x,z in points]
        self.g.face(a[::-1], m)
        self.g.face(b, m)
        for j in range(len(points)):
            self.g.face([a[j-1], a[j], b[j], b[j-1]], edge or m)


def _arch(f, m):
    # 旧窗竖料最外端为 0.1225。门扇退入浅色券套，背面与原墙搭接。
    spring = 2.145
    r = .744
    pieces = 32

    def arc(rad, j):
        a = pi*j/pieces
        return rad*cos(a), spring+.726*rad*sin(a)

    def sweep(ri, ro, start, end, color, edge=None):
        # 相邻段共享截面，整条券只封首尾，避免在每条径线上叠面。
        previous = None
        for j in range(pieces+1):
            x,z = arc(ri, j)
            X,Z = arc(ro, j) if ro else (x, 2.862)
            ring = [f.p(x,start,z), f.p(x,end,z), f.p(X,end,Z), f.p(X,start,Z)]
            if previous is None:
                f.g.face(ring[::-1], edge or color)
            else:
                for i in range(4):
                    f.g.face([previous[i-1], previous[i], ring[i], ring[i-1]],
                             color if i == 2 else (edge or color))
            previous = ring
        f.g.face(previous, edge or color)

    # 拱肩填到旧檐底，拱内是一片弧形上亮。
    sweep(r, None, -.008, .158, m['brick'])
    f.solid([arc(r+.003, j) for j in range(pieces+1)], -.006, .147, m['sky'], m['dark'])
    sweep(.685, .746, .142, .183, m['dark'])
    sweep(.741, .895, .152, .237, m['stone'], m['shade'])
    sweep(.754, .784, .235, .249, m['edge'])
    sweep(.880, .913, .233, .244, m['pale'])
    # 弧形亮窗的扇形小格，细分格从同一圆心放样。
    for j in (5, 10, 16, 22, 27):
        x,z = arc(.693, j)
        f.g.beam(f.p(0,.159,spring), f.p(x,.159,z), .026, .024, m['mullion'])
    sweep(.262, .281, .144, .167, m['mullion'])

    f.box(0, .073, .218, 1.49, .160, spring-.217, m['dark'])
    for sign in (-1, 1):
        x = sign*.346
        # 两扇蓝灰玻璃门与竖框。拉手仅按开间推定，不加牌号。
        f.box(x, .157, .337, .626, .024, spring-.382, m['blue'] if sign < 0 else m['glass'])
        for shift in (-.309, .309):
            f.box(x+shift, .173, .298, .046, .053, spring-.315, m['dark'])
        for z,h in ((.277,.085), (spring-.093,.049)):
            f.box(x, .178, z, .596, .048, h, m['mullion'])
        for shift in (-.100, .100):
            f.box(x+shift, .172, .352, .014, .013, spring-.426, m['mullion'])
        f.box(sign*.702, .165, .244, .090, .061, spring-.239, m['dark'])
        f.box(sign*.818, .188, .214, .158, .102, spring-.21, m['stone'])
        f.box(sign*.769, .241, .252, .034, .019, spring-.248, m['edge'])
        f.box(sign*.896, .237, .248, .034, .018, spring-.245, m['pale'])
        for z in (.985, 1.285):
            f.g.tube(f.p(sign*.102,.167,z), f.p(sign*.102,.240,z), .013, m['metal'], 8)
        f.g.tube(f.p(sign*.102,.238,.944), f.p(sign*.102,.238,1.326), .016, m['metal'], 10)
    f.box(0, .170, spring-.050, 1.461, .066, .071, m['dark'])
    f.box(0, .172, .209, 1.492, .211, .068, m['shade'])
    f.box(0, .258, .272, 1.473, .049, .019, m['edge'])


def _street(c, m):
    g = Craft()
    f = _Wall(g, 0)
    # 只在已建南房的四片旧矩形窗前接出薄饰面，保留旧网格。
    for sign in (-1, 1):
        f.box(sign*2.178, .076, .211, 2.868, .164, 2.653, m['brick'])
        f.box(sign*2.259, .167, .209, 2.714, .069, .476, m['stone'])
        f.box(sign*2.266, .194, .667, 2.698, .047, .057, m['pale'])
        f.box(sign*2.267, .202, .218, 2.695, .042, .074, m['shade'])
        for j in range(1, 4):
            f.box(sign*(.924+.666*j), .201, .296, .008, .005, .368, m['joint'])
        # 灰砖横灰缝，仅到拱券两端。两角有三道浅色短线。
        for j in range(24):
            z = .718+j*.087
            stop = .894*(1-max(0., (z-2.145)/.662)**2)**.5
            f.box(sign*(stop+3.608)/2, .158, z, 3.608-stop, .004, .005, m['joint'])
            for k in range(11):
                x = .817 + (k + (j % 2)*.5)*.259
                if stop+.007 < x < 3.594 and abs(x-2.869) > .197:
                    f.box(sign*x, .158, z+.004, .005, .003, .080, m['joint'])
        for z in (1.108, 1.646, 2.184):
            f.box(sign*2.995, .170, z, 1.224, .033, .066, m['stone'])
        x = sign*2.869
        f.box(x, .173, .709, .371, .083, 2.140, m['shadow'])
        f.box(x, .226, .714, .302, .088, 2.104, m['red'])
        f.box(x, .239, .704, .361, .103, .069, m['lacquer'])
        f.box(x, .224, 2.676, .394, .109, .114, m['lacquer'])
    _arch(f, m)
    g.save(c, _PREFIX+'临街浅石券与双扇玻璃门',
           '校方启用航拍中右侧南房的中央拱口、灰砖墙、红褐竖带与浅色勒脚。保留原墙，门扇为关闭状态。')


def _returns(c, m):
    g = Craft()
    # 面向车道的一面参照对侧门房相向的窄分格，保留未确认的外侧和后墙。
    f = _Wall(g, 1)
    for j, x in enumerate((-.99, -.33, .33, .99)):
        f.box(x, .018, .548, .585, .055, 1.958, m['dark'])
        f.box(x, .047, .604, .489, .028, 1.481, m['glass'] if j % 2 else m['blue'])
        f.box(x, .046, 2.133, .489, .027, .304, m['sky'])
        f.box(x, .062, 2.078, .519, .033, .068, m['mullion'])
        f.box(x, .064, .531, .576, .053, .084, m['shade'])
        f.box(x, .066, 2.435, .581, .040, .057, m['mullion'])
        for side in (-1, 1):
            f.box(x+side*.258, .064, .608, .040, .039, 1.833, m['dark'])
        if j < 3:
            f.box(x+.33, .038, .546, .109, .092, 1.967, m['shade'])
    f.box(0, .034, .207, 2.712, .094, .347, m['stone'])
    for side in (-1, 1):
        f.box(side*2.169, .024, .212, 1.675, .072, 2.649, m['brick'])
        f.box(side*2.166, .061, .209, 1.683, .062, .485, m['stone'])
        f.box(side*2.165, .076, .68, 1.687, .056, .044, m['pale'])
        for j in range(24):
            z = .718+j*.087
            f.box(side*2.164, .060, z, 1.654, .004, .005, m['joint'])
            for k in range(6):
                x = 1.417+(k+(j % 2)*.5)*.259
                if abs(x-2.338) > .151:
                    f.box(side*x, .060, z+.004, .005, .003, .080, m['joint'])
        for z in (1.108, 1.646, 2.184):
            length = 1.292 if side > 0 else 1.126
            f.box(side*(1.875+length/2), .071, z, length, .035, .066, m['stone'])
        f.box(side*2.338, .086, .717, .273, .083, 2.056, m['red'])
        f.box(side*2.338, .091, 2.721, .337, .099, .075, m['lacquer'])
    f.box(0, .036, 2.487, 2.695, .082, .091, m['lacquer'])
    # 前墙附面在两个转角短返，盖住旧玻璃与新墙之间的收口。
    for sign in (-1, 1):
        g.box(_p(sign*3.609, 3.067, .212), .112, .231, .501, _ANGLE, m['stone'])
        g.box(_p(sign*3.609, 3.061, .707), .104, .194, 2.114, _ANGLE, m['brick'])
        for z in (1.108, 1.646, 2.184):
            g.box(_p(sign*3.642, 3.071, z+.002), .067, .214, .063, _ANGLE, m['stone'])
    # 不臆造朝水一侧的开口。只延续已有墙角线脚，至转角收止。
    for side, half in ((2,3.61), (3,3.0)):
        f = _Wall(g, side)
        f.box(0, .019, .210, 2*half-.004, .048, .48, m['stone'])
        f.box(0, .041, .677, 2*half-.006, .034, .047, m['pale'])
        for sign in (-1, 1):
            for z in (1.108, 1.646, 2.184):
                f.box(sign*(half-.294), .014, z, .586, .041, .066, m['stone'])
    g.save(c, _PREFIX+'车道侧窄窗与转角勒脚',
           '车道侧窄窗借相向北房斜照推演。只补南房的可见外装，不在背面另开门。')


def _roof(c, m):
    g = Craft()
    # 檐边留住 R11 原瓦垄。用上下两道窄封边与暗红檐枋衔接。
    for side in range(4):
        f = _Wall(g, side)
        w = 7.22 if side % 2 == 0 else 6.
        over, lip = (.385, .55) if side % 2 == 0 else (.525, .64)
        length, span = (8.27, 8.5) if side % 2 == 0 else (6.77, 7.1)
        f.box(0, .071, 2.756, w+.124, .235, .116, m['lacquer'])
        f.box(0, .146, 2.809, w+.195, .136, .062, m['red'])
        f.box(0, over-.041, 2.832, length-.018, .116, .071, m['shadow'])
        f.box(0, (over+lip)/2, 2.921, span-.036, lip-over+.031, .117, m['fascia'])
        f.box(0, lip-.014, 3.012, span+.012, .099, .053, m['zinc'])
        f.box(0, over+.008, 2.902, length-.028, .068, .027, m['metal'])
        # 阴面压条分段，伸入旧暗梁。接缝数按底模可用跨度取整。
        for j in range(1, 10):
            f.box((j/10-.5)*length, lip+.015, 2.934, .019, .015, .080, m['shadow'])
    # 瓦坡从檐口到平顶的四条折角均沿旧模型原线放样。
    for i in (-1, 1):
        for j in (-1, 1):
            g.beam(_p(i*4.25,j*3.55,3.070), _p(i*2.57,j*1.46,4.069), .142, .091, m['fascia'])
            g.beam(_p(i*4.25,j*3.55,3.109), _p(i*2.57,j*1.46,4.108), .090, .049, m['zinc'])
    g.box(_p(0,0,4.103), 5.276, 3.103, .043, _ANGLE, m['fascia'])
    # 航拍里浅色顶盖只占屋宽约三成。原平板不动，深灰过渡收至中央亮盖。
    def ring(x, d, z):
        return [_p(x*i,d*j,z) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]

    low = ring(2.62, 1.536, 4.141)
    high = ring(1.32, .873, 4.313)
    g.face(low[::-1], m['fascia'])
    g.face(high, m['fascia'])
    for i in range(4):
        g.face([low[i-1], low[i], high[i], high[i-1]], m['fold'])
        g.beam(low[i], high[i], .067, .041, m['zinc'])
    g.box(_p(0,0,4.304), 2.708, 1.775, .041, _ANGLE, m['fascia'])
    g.box(_p(0,0,4.339), 2.731, 1.798, .034, _ANGLE, m['zinc'])
    g.save(c, _PREFIX+'四坡屋面斜脊与檐下收边',
           '根据俯视图补斜脊、浅灰平顶盖边与深檐。屋面坡向和主体尺度沿用原模型。')


def decorate(s):
    c = col(s, 'R12·guardwest·西门门卫室')

    def finish(name, rgb, rough=.65, metal=0., grain=0.):
        return mat(_PREFIX+name, rgb, rough, metal, grain=grain)

    m = {
        'brick': finish('灰褐面砖', '827872', .79, grain=18),
        'joint': finish('灰砖细缝', '968e84', .84),
        'stone': finish('浅石券套', 'dbd9cf', .72, grain=12),
        'edge': finish('浅石内缘', 'c4c1b8', .69),
        'pale': finish('白石窄边', 'ede9de', .71),
        'shade': finish('石材侧口', 'b2afa7', .76),
        'dark': finish('墨色门框', '253237', .34, .48),
        'mullion': finish('青灰窗框', '3a5055', .36, .44),
        'blue': finish('临街青玻璃', '52737f', .21, .32),
        'glass': finish('侧窗玻璃', '496774', .23, .30),
        'sky': finish('上亮玻璃', '7295a0', .23, .31),
        'metal': finish('金属收条', 'aaa9a1', .31, .64),
        'red': finish('红褐竖带', '753c34', .56),
        'lacquer': finish('檐枋暗红漆', '59322c', .54),
        'shadow': finish('檐下暗缝', '3b3030', .72),
        'fascia': finish('灰檐封板', '465057', .43, .29),
        'fold': finish('收顶灰板', '505b63', .45, .26),
        'zinc': finish('浅灰脊盖', '929fa5', .38, .44),
    }
    _street(c, m)
    _returns(c, m)
    _roof(c, m)
