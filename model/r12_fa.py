"""闵行法商楼 71。实拍、R11 基准与复核见 qa/r12_fa/sources.md。"""

import math

from studio import *

_PREFIX = "R12·fa·"


class _Wall:
    """从外侧看，u 向右、d 向外，z 为世界标高。"""

    def __init__(self, a, b):
        self.L = math.dist(a, b)
        self.x = (a[0] + b[0]) / 2
        self.y = (a[1] + b[1]) / 2
        self.c = (b[0] - a[0]) / self.L
        self.s = (b[1] - a[1]) / self.L
        self.angle = math.atan2(self.s, self.c)

    def at(self, u, d, z):
        return (self.x + self.c * u + self.s * d, self.y + self.s * u - self.c * d, z)

    def box(self, g, left, right, back, front, lo, hi, m):
        if min(right - left, front - back, hi - lo) < 0.0005:
            raise ValueError(("法商楼构件尺寸", left, right, back, front, lo, hi))
        g.box(
            self.at((left + right) * 0.5, (front + back) * 0.5, lo),
            right - left,
            front - back,
            hi - lo,
            self.angle,
            m,
        )

    def rod(self, g, a, b, r, m, n=8):
        g.tube(self.at(*a), self.at(*b), r, m, n)

    def beam(self, g, a, b, w, h, m):
        g.beam(self.at(*a), self.at(*b), w, h, m)


_N = _Wall((274.34, -332.35), (266.48, -313.22))
_D = _Wall((286.79, -380.31), (280.57, -361.18))
_E = _Wall((277.86, -360.91), (269.74, -333.97))
_W = _Wall((204.23, -354.98), (203.42, -374.65))
_S = _Wall((197.19, -400.24), (286.79, -380.31))
_B = _Wall((266.48, -313.22), (196.65, -336.66))


class _Palette:
    def __init__(self):
        def finish(name, color, rough=0.49, metal=0.0):
            return mat(_PREFIX + name, color, rough, metal)

        self.stone = finish("门厅暖灰石", "c8bcad", 0.78)
        self.pale = finish("门厅米白柱面", "ddd8cc", 0.67)
        self.soffit = finish("浅灰檐底", "b8b1a4", 0.66)
        self.dark = finish("框内暗槽", "29363c", 0.53, 0.15)
        self.black = finish("深灰铝合金", "3d494d", 0.36, 0.45)
        self.bronze = finish("南檐铜色折边", "78634f", 0.39, 0.48)
        self.frame = finish("茶色铝窗框", "635449", 0.36, 0.38)
        self.steel = finish("拉杆不锈钢", "b1bdbc", 0.32, 0.57)
        self.silver = finish("连廊浅色压框", "c1c6be", 0.32, 0.46)
        self.gray = finish("窗洞侧板", "93897c", 0.58, 0.13)
        self.green = finish("雨棚夹胶玻璃端面", "729397", 0.24, 0.26)
        self.blue = finish("连廊层间背漆玻璃", "435e67", 0.34, 0.25)
        self.glass = [
            finish("连廊" + n + "玻璃", c, 0.241, 0.30)
            for n, c in (("树影", "586e73"), ("天光", "8caaad"), ("灰蓝", "708f96"), ("透青", "647f82"))
        ]


def _prepare_canopy(s, m):
    # R11 东口独占件。仅改挡住檐下的厚前板和原平板，不碰门、支柱、坡道或灯。
    ob = s.objects.get("R11H le · 法商共享连缀门厅")
    if (
        not ob
        or ob.type != "MESH"
        or ob.data.users != 1
        or ob.modifiers
        or ob.library
        or ob.data.library
        or ob.data.shape_keys
    ):
        raise ValueError("需要 R11 法商东连廊独占网格")
    me = ob.data
    v = np.empty((len(me.vertices), 3), np.float32)
    me.vertices.foreach_get("co", v.ravel())
    M = np.array(ob.matrix_world, dtype=float)
    axis = np.array(((_E.c, _E.s, 0.0), (_E.s, -_E.c, 0.0), (0.0, 0.0, 1.0)))
    origin = np.array(_E.at(0, 0, 0))
    local = (v @ M[:3, :3].T + M[:3, 3] - origin) @ axis.T
    u, d, z = local.T

    def near(p, a, b):
        return np.minimum(abs(p - a), abs(p - b)) < 0.0005

    lip = near(abs(u), 5.73, 5.73) & near(d, 3.252, 3.422) & near(z, 3.708, 4.148)
    cover = near(abs(u), 5.67, 5.67) & near(d, -0.317, 3.303) & near(z, 3.856, 4.029)
    tri = me.loop_triangles
    f = np.empty((len(tri), 3), np.int32)
    poly = np.empty(len(tri), np.int32)
    tri.foreach_get("vertices", f.ravel())
    tri.foreach_get("polygon_index", poly)
    ids = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", ids)
    for mask in (lip, cover):
        count = mask[f].sum(1)
        if mask.sum() != 8 or (count == 3).sum() != 12 or np.any((count != 0) & (count != 3)):
            raise ValueError("东连廊雨棚基准不匹配")
    # 竣工后活动合影可见窄金属前缘和成对拉杆。板厚收至 52 mm。
    z[cover] = np.where(z[cover] > 3.95, 3.937, 3.885)
    z[lip] = np.where(z[lip] > 3.95, 3.997, 3.806)
    d[lip] = np.where(d[lip] > 3.35, 3.399, 3.267)
    keep = lip | cover
    v[keep] = (local[keep] @ axis + origin - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
    ids[poly[cover[f].all(1)]] = len(me.materials)
    ids[poly[lip[f].all(1)]] = len(me.materials) + 1

    def apply():
        me.materials.append(m.green)
        me.materials.append(m.black)
        me.vertices.foreach_set("co", v.ravel())
        me.polygons.foreach_set("material_index", ids)
        me.update()

    return apply


def _east_entry(g, m):
    p = _E

    def box(*args):
        p.box(g, *args)

    # 不加字。端部接回原檐缘，钢杆上座落在上层现有竖梃。
    box(-5.747, 5.747, 3.377, 3.437, 3.793, 3.832, m.silver)
    box(-5.742, 5.742, 3.383, 3.428, 3.980, 4.016, m.steel)
    for j in range(12):
        a = -5.728 + j * 11.456 / 12
        box(a + 0.006, a + 0.948, 3.395, 3.441, 3.835, 3.978, m.green)
    for y in (0.721, 1.925, 3.202):
        box(-5.669, 5.669, y - 0.045, y + 0.045, 3.762, 3.869, m.black)
        box(-5.642, 5.642, y - 0.026, y + 0.026, 3.749, 3.765, m.steel)
    for j in range(12):
        x = (j - 5.5) * 0.931
        box(x - 0.023, x + 0.023, 0.288, 3.284, 3.933, 3.968, m.frame)
        box(x - 0.026, x + 0.026, 3.016, 3.324, 3.752, 3.799, m.black)
    for side in (-1, 1):
        x = side * 5.649
        box(x - 0.055, x + 0.055, 0.315, 3.334, 3.790, 3.981, m.steel)
        u = side * 2.5 * (_E.L - 0.442) / 21
        v = side * 4.326
        box(u - 0.087, u + 0.087, 0.561, 1.018, 5.845, 6.155, m.silver)
        box(u - 0.048, u + 0.048, 1.004, 1.115, 5.911, 6.086, m.black)
        box(v - 0.103, v + 0.103, 3.145, 3.392, 3.949, 4.050, m.steel)
        start = np.array((u, 1.080, 6.012))
        end = np.array((v, 3.271, 4.009))
        p.rod(g, start, end, 0.028, m.steel, 10)
        for a, b in ((0.004, 0.09), (0.90, 0.993)):
            p.rod(g, start + (end - start) * a, start + (end - start) * b, 0.047, m.black, 8)
        for x, y, z in (start, end):
            p.rod(g, (x - 0.083, y, z), (x + 0.083, y, z), 0.039, m.steel)
        # 浅色圆柱与石质梁取自厅内实拍。仅用贴向原侧墙的半露圆面，避开门净宽。
        x = side * 4.870
        p.rod(g, (x, 0.981, 0.322), (x, 0.981, 3.806), 0.264, m.pale, 20)
        for z, h, r, material in ((0.308, 0.163, 0.277, m.gray), (3.662, 0.136, 0.280, m.soffit)):
            p.rod(g, (x, 0.981, z), (x, 0.981, z + h), r, material, 20)
        # 玻璃门后的净空不变。檐下保留原两盏嵌灯。
        x = side * 4.871
        box(x - 0.164, x + 0.164, 2.395, 2.992, 3.622, 3.815, m.black)
        box(x - 0.178, x + 0.178, 2.376, 3.018, 3.791, 3.858, m.silver)
    # 上部浅亮窗位于挑棚上方，按原三格主梃排布。
    for j in range(6):
        x = (j - 2.5) * 1.3188
        box(x - 0.636, x + 0.636, 0.572, 0.626, 4.673, 5.386, m.glass[(j // 2 + 1) % 4])
        box(x - 0.627, x + 0.627, 0.623, 0.666, 4.665, 4.695, m.silver)


def _east_link(g, m):
    p = _E
    pitch = (p.L - 0.442) / 21
    major = (p.L - 0.315) / 7
    # 七跨各三片。原底模只在左边放竖框，补齐末端，同时把主梃与饰面间的缝闭合。
    for j in range(8):
        x = (j - 3.5) * major
        p.box(g, x - 0.064, x + 0.064, 0.455, 0.701, 4.334, 19.970, m.black)
        p.box(g, x - 0.030, x + 0.030, 0.933, 0.976, 4.464, 19.836, m.silver)
    for level in range(1, 5):
        z = level * 4.05
        x = 10.5 * pitch
        p.box(g, x - 0.025, x + 0.025, 0.553, 0.718, z + 0.473, z + 3.621, m.silver)
        for j in range(21):
            x = (j - 10) * pitch
            a, b = x - pitch / 2, x + pitch / 2
            # 禁止将一条长黑线当作整层窗。背漆板按单片归入窗槛与金属框内。
            if level > 1 or j not in range(7, 14):
                p.box(
                    g,
                    a + 0.027,
                    b - 0.027,
                    0.570,
                    0.607,
                    z + 0.614,
                    z + 1.362,
                    m.blue if (j // 3 + level) % 3 else m.glass[0],
                )
            p.box(g, a + 0.022, b - 0.022, 0.578, 0.681, z + 3.545, z + 3.615, m.black)
            if j % 3 == 1:
                # 中片的上亮收口，暗压条略在铝框之后。
                p.box(g, a + 0.020, b - 0.020, 0.567, 0.666, z + 2.949, z + 2.994, m.black)
                for u in (a + 0.048, b - 0.048):
                    p.box(g, u - 0.014, u + 0.014, 0.568, 0.638, z + 2.984, z + 3.555, m.frame)
        for j in range(7):
            a = (j - 3.5) * major
            b = a + major
            p.box(g, a + 0.048, b - 0.048, 0.939, 1.055, z + 0.311, z + 0.428, m.silver)
            p.box(g, a + 0.052, b - 0.052, 0.984, 1.060, z + 0.441, z + 0.497, m.black)
    for side in (-1, 1):
        x = side * 13.98
        p.box(g, x - 0.085, x + 0.085, 0.240, 0.615, 0.188, 4.177, m.stone)
        p.box(g, x - 0.052, x + 0.052, 0.607, 0.730, 0.648, 4.055, m.silver)
    # 串联左右首层固定侧窗，留出中间两组门。
    for sign in (-1, 1):
        end = p.L / 2 - 0.039
        x = sign * (end + 4.555) / 2
        w = end - 4.555 - 0.8
        for j in range(4):
            a = x + (j / 4 - 0.5) * w + 0.053
            b = x + ((j + 1) / 4 - 0.5) * w - 0.053
            p.box(g, a, b, 0.351, 0.429, 1.575, 1.629, m.black)
            p.box(g, a + 0.007, b - 0.007, 0.356, 0.382, 0.972, 1.581, m.blue)
        p.box(g, x - w / 2 - 0.081, x + w / 2 + 0.081, 0.199, 0.592, 3.454, 3.568, m.pale)
        p.box(g, x - w / 2 - 0.053, x + w / 2 + 0.053, 0.436, 0.606, 3.416, 3.458, m.gray)


def _long_windows(g, m):
    # 原 714、716 的窗片外表面为 .2195。南楼首层四个门跨已开洞，整跨跳过。
    for p, n, step, width in ((_S, 26, 3.49576, 2.5869), (_B, 21, 3.46472, 2.5638)):
        for j in range(n):
            x = (j - (n - 1) / 2) * step
            for level in range(5):
                if p is _S and level == 0 and abs(x) < 6.4:
                    continue
                z = 1.6126 + level * 4.05
                a, b = x - width / 2, x + width / 2
                # 立框向外折返，灰色内侧与深色压边分开。原双扇和高窗不挪位。
                for u in (a - 0.051, b + 0.051):
                    p.box(g, u - 0.038, u + 0.038, 0.071, 0.369, z - 0.027, z + 1.981, m.gray)
                p.box(g, a - 0.109, b + 0.109, 0.076, 0.398, z + 1.972, z + 2.055, m.stone)
                p.box(g, a - 0.094, b + 0.094, 0.283, 0.407, z + 1.928, z + 1.978, m.frame)
                p.box(g, a - 0.107, b + 0.107, 0.517, 0.552, z - 0.093, z - 0.046, m.bronze)
                if level == 0:
                    # 低位窗内扇边与上亮压条。深度避开原中心梃及窗槛。
                    for left, right in ((a + 0.021, x - 0.021), (x + 0.021, b - 0.021)):
                        p.box(g, left, right, 0.213, 0.275, z + 0.034, z + 0.076, m.frame)
                        p.box(g, left + 0.003, right - 0.003, 0.217, 0.271, z + 1.337, z + 1.377, m.frame)
                        for u in (left + 0.015, right - 0.015):
                            p.box(g, u - 0.014, u + 0.014, 0.215, 0.278, z + 0.071, z + 1.341, m.frame)


def _end_bays(g, m):
    # 北楼六跨，南楼五跨。避开南楼最外侧的三列铜翼，补框设在其后。
    for p, n in ((_N, 6), (_D, 5)):
        step = (p.L - 1.103) / n
        for j in range(n):
            x = (j - (n - 1) * 0.5) * step
            width = step - 0.434
            a, b = x - width * 0.5, x + width * 0.5
            for level in range(1 if p is _N else 0, 5):
                z = 0.975 + level * 4.05
                for u in (a - 0.028, b + 0.028):
                    p.box(g, u - 0.034, u + 0.034, 0.278, 0.556, z + 0.011, z + 2.659, m.gray)
                p.box(g, a - 0.07, b + 0.07, 0.281, 0.612, z + 2.617, z + 2.718, m.stone)
                p.box(g, a - 0.058, b + 0.058, 0.473, 0.584, z + 2.570, z + 2.626, m.frame)
                columns = 2 if p is _N else 3
                for k in range(columns):
                    l = a + k * width / columns + 0.035
                    r = a + (k + 1) * width / columns - 0.035
                    p.box(g, l, r, 0.428, 0.474, z + 0.028, z + 0.779, m.blue if k % 2 else m.glass[0])
                    p.box(g, l - 0.006, r + 0.006, 0.435, 0.516, z + 0.762, z + 0.819, m.frame)
                    p.box(
                        g,
                        l - 0.003,
                        r + 0.003,
                        0.429,
                        0.475,
                        z + 2.003,
                        z + 2.492,
                        m.glass[(k + j + level // 2) % 4],
                    )
        for j in range(n):
            l = (j - n * 0.5) * step
            r = l + step
            # 檐口分跨，下部贴近原翼墙而不越出端头。
            p.box(g, l + 0.168, r - 0.168, 0.289, 0.764, 19.951, 20.071, m.soffit)
            p.box(g, l + 0.169, r - 0.169, 0.751, 1.132, 20.007, 20.074, m.bronze)
            p.box(g, l + 0.141, r - 0.141, 1.164, 1.224, 20.088, 20.227, m.pale)


def _west_link(g, m):
    p = _W
    for j in range(5):
        x = (j - 2) * 3.751
        for f in range(1, 5):
            z = 4.05 * f + 0.824
            for u in (x - 1.423, x + 1.423):
                p.box(g, u - 0.053, u + 0.053, 0.260, 0.540, z + 0.009, z + 2.929, m.gray)
            p.box(g, x - 1.497, x + 1.497, 0.252, 0.634, z + 2.910, z + 3.017, m.pale)
            p.box(g, x - 1.461, x + 1.461, 0.419, 0.619, z + 2.858, z + 2.915, m.frame)
            for k in (-1, 0, 1):
                u = x + k * 0.929
                p.box(
                    g, u - 0.421, u + 0.421, 0.378, 0.413, z + 0.046, z + 0.713, m.glass[0] if k else m.blue
                )
                p.box(g, u - 0.435, u + 0.435, 0.383, 0.463, z + 0.705, z + 0.761, m.frame)
                p.box(g, u - 0.431, u + 0.431, 0.381, 0.416, z + 2.117, z + 2.768, m.glass[2 if k else 3])
    # 门廊内侧露出的不是新入口，檐下沿用原双柱和三道梁的位置。
    for s in (-1, 1):
        x = 3.35 * s
        p.box(g, x - 0.226, x + 0.226, 2.194, 2.732, 3.095, 3.383, m.stone)
        p.box(g, x - 0.249, x + 0.249, 2.175, 2.745, 3.313, 3.389, m.bronze)
        p.beam(g, (x, 2.455, 2.869), (x, 1.781, 3.412), 0.082, 0.103, m.frame)
    for y in (0.637, 1.951, 2.717):
        p.box(g, -3.573, 3.573, y - 0.049, y + 0.049, 3.289, 3.401, m.gray)
    for j in range(7):
        x = (j - 3) * 0.943
        p.box(g, x - 0.020, x + 0.020, 0.359, 2.802, 3.337, 3.391, m.soffit)


def _porticos(g, m):
    # 南楼檐下在 401 原七根顺梁间补六个分格的内衬与端部支座。
    for i in range(6):
        a = (i - 3) * 2.06467
        b = a + 2.06467
        for y0, y1 in ((0.435, 1.256), (1.282, 2.482)):
            # 绕开两盏既有嵌灯并保留原门楣的空间。
            if i in (1, 2, 3, 4) and y1 > 1.3:
                continue
            _S.box(g, a + 0.058, b - 0.058, y0, y1, 3.638, 3.681, m.soffit)
        _S.box(g, a + 0.051, b - 0.051, 1.239, 1.304, 3.564, 3.652, m.bronze)
    for s in (-1, 1):
        x = s * 5.269
        _S.box(g, x - 0.257, x + 0.257, 1.815, 2.425, 3.481, 3.597, m.gray)
        _S.box(g, x - 0.269, x + 0.269, 1.796, 2.448, 3.548, 3.678, m.bronze)
        for u in (x - 0.147, x + 0.147):
            _S.box(g, u - 0.017, u + 0.017, 2.312, 2.354, 0.558, 3.270, m.bronze)
        _S.beam(g, (x, 2.106, 3.163), (x, 1.489, 3.644), 0.085, 0.112, m.frame)
        a, b = sorted((s * 2.795, s * 6.274))
        _S.box(g, a, b, 2.739, 2.808, 3.676, 3.758, m.bronze)
        _S.box(g, a + 0.007, b - 0.007, 2.742, 2.816, 3.849, 3.912, m.pale)
        # 北楼深门两侧的双石墩接回檐底，外侧短窗沿原实测窗面收边。
        for j in (0, 1):
            u = s * (4.116 + j * 0.682)
            _N.box(g, u - 0.318, u + 0.318, 2.483, 2.812, 3.497, 3.653, m.stone)
            _N.box(g, u - 0.327, u + 0.327, 2.457, 2.836, 3.646, 3.774, m.gray)
        u = 7.416 * s
        _N.box(g, u - 1.457, u + 1.457, 0.229, 0.587, 3.674, 3.796, m.pale)
        _N.box(g, u - 1.424, u + 1.424, 0.338, 0.594, 3.633, 3.681, m.gray)
        for y in (0.634, 1.505, 2.770):
            l, r = sorted((s * 2.232, s * 4.104))
            _N.box(g, l, r, y - 0.032, y + 0.032, 3.774, 3.866, m.bronze)
    for j in range(8):
        u = (j - 3.5) * 0.875
        _N.box(g, u - 0.03, u + 0.03, 0.382, 2.738, 3.792, 3.863, m.soffit)


def decorate(s):
    """在 R11 上执行一次，所有新增实体按部位合批。"""
    m = _Palette()
    commit = _prepare_canopy(s, m)
    groups = (
        ("东廊拉杆与浅色柱", _east_entry, "活动照可见斜拉节点和高窗，按现有东门轴和台阶复原。"),
        ("东廊七跨幕墙", _east_link, "保留七跨结构和层高，补上亮、窗槛、端梃和侧窗。"),
        ("两翼东端深窗与折边", _end_bays, "沿北楼六跨和南楼五跨原窗，保留遮阳翼和屋顶构件。"),
        ("南北长翼窗扇", _long_windows, "按 714、716 既有窗格逐列定位，避开南门开口。"),
        ("西连廊石窗与檐下", _west_link, "贴合五跨石廊的三分窗及西门双柱。"),
        ("南北楼门廊收口", _porticos, "保留原标识、灯位、门扇与地坪。"),
    )
    built = []
    for name, func, note in groups:
        g = Craft()
        func(g, m)
        built.append((g, _PREFIX + name, note))
    if sum(len(g.f) for g, _, _ in built) > 35000:
        raise ValueError("法商楼新增三角形超额")
    c = col(s, "R12·fa·法商楼")
    for g, name, note in built:
        g.save(c, name, note)
    commit()
