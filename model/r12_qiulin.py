"""闵行 24 秋林阁。按 R11 世界坐标接合内院两翼和西南转角。

只重排本楼三个单用户网格中的独立窗、棚构件，保留原拓扑、门及门贴。
相片配准、保留项与重放检查见 qa/r12_qiulin/sources.md。
"""
import math
from itertools import pairwise

from studio import *

_PREFIX = 'R12·qiulin·'
_GROUP = _PREFIX + '秋林阁'
_FRONT = 'CH-A｜秋林阁临院实体幕墙与两道挑棚'
_RETURN = 'CH-B｜秋林阁临院实体幕墙与两道挑棚'
_DETAIL = 'CIV · 秋林阁 · 内院门斗与转角侧门'


class _Wall:
    """面向墙体向右为 u，沿外法线为 d，标高为世界 z。"""
    def __init__(self, a, b):
        self.angle = math.atan2(b[1]-a[1], b[0]-a[0])
        self.origin = np.array((*a, 0.))
        c, s = math.cos(self.angle), math.sin(self.angle)
        self.frame = np.array(((c, s, 0.), (s, -c, 0.), (0., 0., 1.)))

    def local(self, xyz):
        return (xyz-self.origin) @ self.frame

    def world(self, udz):
        return udz @ self.frame + self.origin

    def p(self, u, d, z):
        return (self.origin[0]+self.frame[0, 0]*u+self.frame[0, 1]*d,
                self.origin[1]+self.frame[1, 0]*u+self.frame[1, 1]*d, z)

    def box(self, g, l, r, back, front, low, high, m):
        if not (l < r and back < front and low < high):
            raise ValueError(('秋林阁构件尺寸', l, r, back, front, low, high))
        g.box(self.p((l+r)*.5, (back+front)*.5, low),
              r-l, front-back, high-low, self.angle, m)

    def tube(self, g, a, b, r, m, sides=6):
        g.tube(self.p(*a), self.p(*b), r, m, sides)


_A = _Wall((506.44, 409.80), (527.54, 414.26))
_B = _Wall((527.54, 414.26), (531.37, 405.34))
_S = _Wall((535.21, 371.63), (573.45, 380.92))
_W = _Wall((523.07, 402.80), (535.21, 371.63))


class _Fit:
    """先在内存中验证所有窗件。只回写被选中的原顶点，不改拓扑、材质或对象变换。"""
    def __init__(self, scene, name):
        o = scene.objects.get(name)
        if (o is None or o.type != 'MESH' or o.data.users != 1 or o.modifiers
                or o.library or o.data.library or o.data.shape_keys):
            raise ValueError('缺少秋林阁本楼独占的 R11 网格或已有修改器 ' + name)
        me = self.me = o.data
        self.matrix = np.array(o.matrix_world, dtype=float)
        self.xyz = np.empty((len(me.vertices), 3), np.float32)
        me.vertices.foreach_get('co', self.xyz.reshape(-1))
        self.world = self.xyz @ self.matrix[:3, :3].T + self.matrix[:3, 3]
        self.after = self.world.copy()
        self.changed = np.zeros(len(self.xyz), bool)
        tri = me.loop_triangles
        self.f = np.empty((len(tri), 3), np.int32)
        tri.foreach_get('vertices', self.f.reshape(-1))
        self.ids = np.empty(len(tri), np.int32)
        tri.foreach_get('material_index', self.ids)
        self.names = [m.name if m else '' for m in me.materials]

    def select(self, *suffixes):
        slots = [i for i, text in enumerate(self.names) if text.endswith(suffixes)]
        select = np.zeros(len(self.xyz), bool)
        select[self.f[np.isin(self.ids, slots)]] = True
        return select

    def place(self, wall, mask, q, expected=None):
        n = np.count_nonzero(mask)
        if not n or (expected is not None and n != expected) or self.changed[mask].any():
            raise ValueError(('秋林阁 R11 窗件不匹配', self.me.name, n, expected))
        self.after[mask] = wall.world(q)
        self.changed[mask] = True

    def prepare(self):
        # R11 的帧线及玻璃片均为独立小件，不允许拉伸相接的其他构件。
        count = self.changed[self.f].sum(axis=1)
        if np.any((count != 0) & (count != 3)):
            raise ValueError('秋林阁窗与未选几何共用顶点 ' + self.me.name)
        rot = self.matrix[:3, :3]
        self.xyz[self.changed] = (self.after[self.changed]-self.matrix[:3, 3]) @ np.linalg.inv(rot).T
        if not np.isfinite(self.xyz).all():
            raise ValueError(self.me.name)

    def apply(self):
        self.me.vertices.foreach_set('co', self.xyz.reshape(-1))
        self.me.update()


# 依次为旧玻璃分格基线、步距、新左右框轴、六片或四片宽度比。
# A 中段首层钉住门洞两端，单独保留侧片，不挤动门斗及内门字贴。
_MAIN = (1, 2, 1, 1, 2, 1)
_SIDE = (1, 2, 2, 1)
_COURT = (
    (_A, 0, .5350, 1.08007, .687, 6.990, _MAIN),
    (_A, 1, 7.6754, 1.05423, 7.691, 13.985, _MAIN),
    (_A, 2, 14.6608, 1.07923, 14.677, 21.107, _MAIN),
    (_B, 0, .3350, 1.03094, .486, 4.442, _SIDE),
    (_B, 1, 5.1187, 1.02969, 5.136, 9.222, _SIDE),
)
# 旧上悬扇中心、落入的新窄格、向外张角。
_REHANG = (((5.3953, 0, 18.),),
           ((8.2025, 0, 29.), (12.4195, 2, 23.)),
           ((17.3589, 0, 21.), (19.5174, 2, 27.)))
_EXTRA = ((1, 5, 30.), (2, 3, 24.))


def _grid(bay):
    _, _, _, _, a, b, weights = bay
    return a + (b-a)*np.cumsum((0,)+weights)/sum(weights)


def _court_fit(wall, edit):
    p = wall.local(edit.world)
    u, d, z = p.T
    pane = edit.select('｜G0', '｜G1', '｜G2', '｜G3')
    post = edit.select('｜Silver')
    rail = edit.select('｜Satin')
    for bay in _COURT:
        w, k, start, step, _, _, widths = bay
        if w is not wall:
            continue
        grid = _grid(bay)
        old = start + step*np.arange(len(grid))
        part = (u > start) & (u < old[-1]) & (z < 8.35)
        # 保留原六片玻璃，在宽片上下补短梃。窄扇开启处原玻璃缩到下槛。
        glass = part & pane & (d < .38)
        sash = part & post & (z > 5.30) & (z < 6.18) & (d > .39)
        bars = part & post & ~sash
        horizontal = part & rail
        selection = glass | bars | horizontal
        q = p.copy()
        for target, before, after in ((glass, .010, .012), (horizontal, .009, .016)):
            for j in range(len(widths)):
                m = target & (u >= old[j]) & (u < old[j+1])
                src = [old[j]+before, old[j+1]-before]
                dst = [grid[j]+after, grid[j+1]-after]
                if wall is _A and k == 1:
                    for x in (9.229, 13.621):
                        if src[0] < x < src[-1]:
                            src.insert(1, x)
                            dst.insert(1, x)
                q[m, 0] = np.interp(u[m], src, dst)
        for j, x in enumerate(old):
            m = bars & (abs(u-x) < .046)
            q[m, 0] += grid[j]-x+(.023 if j == len(grid)-1 else -.023)
        # 窗头两排上亮和下方窄横档。原帧线的高度及截面保持完整。
        for a, b in ((.587, .561), (1.2674, 1.232), (2.8874, 2.805),
                     (3.6164, 3.620), (4.6826, 4.699), (5.4915, 5.285),
                     (7.4175, 7.213), (8.2842, 8.292)):
            q[horizontal & (abs(z-a) < .034), 2] += b-a
        if wall is _A:
            moved = np.zeros(len(p), bool)
            opened = []
            for center, j, degrees in _REHANG[k]:
                m = sash | (pane & (d > .4) & (z > 5.30) & (z < 6.18))
                m &= abs(u-center) < .51
                # 原来扇顶、底中心分别为 (.423,6.13)、(.626,5.37)。
                a = math.atan2(.203, .76)
                b = math.radians(degrees)
                length = ((d[m]-.423)*math.sin(a)+(6.13-z[m])*math.cos(a))
                length *= .845/math.hypot(.203, .76)
                depth = (d[m]-.423)*math.cos(a)+(z[m]-6.13)*math.sin(a)
                q[m, 0] = (grid[j]+grid[j+1])/2+(u[m]-center)*(grid[j+1]-grid[j]-.135)/.93
                q[m, 1] = .466+length*math.sin(b)+depth*math.cos(b)
                q[m, 2] = 6.184-length*math.cos(b)+depth*math.sin(b)
                moved |= m
                opened.append(j)
            opened += [j for i, j, _ in _EXTRA if i == k]
            for j in opened:
                m = glass & (u > old[j]) & (u < old[j+1]) & (z > 8.30)
                q[m, 2] = 5.281
            selection |= moved
        edit.place(wall, selection, q[selection])
    # 三层原窗在 d=-.160，墙缝在 +.087。向外调到楼板带以内，仍后退于二层。
    top = (pane | edit.select('｜Edge')) & (d < -.09) & (z > 9.08) & (z < 10.96)
    q = p[top].copy()
    q[:, 1] = np.interp(q[:, 1], [-.38, -.16, -.108], [.199, .230, .287])
    edit.place(wall, top, q)


def _front_inserts(edit):
    # 六块旧补片与右柱及原竖框错开。将其嵌回各自下亮，不再遮住整层框料。
    p = _A.local(edit.world)
    u, d, z = p.T
    mask = edit.select('玻璃 秋林 · 3', '玻璃 秋林 · 5')
    grid = _grid(_COURT[2])
    for j in range(6):
        c = 14.967 + j*1.047
        m = mask & (abs(u-c) < .48) & (abs(d-.456) < .017) & (abs(z-2.0935) < .704)
        q = p[m].copy()
        q[:, 0] = grid[j]+.022+(q[:, 0]-c+.4725)*(grid[j+1]-grid[j]-.044)/.945
        q[:, 1] = .369+(q[:, 1]-.44)*.58
        q[:, 2] = .586+(q[:, 2]-1.391)*(.618/1.405)
        edit.place(_A, m, q, 8)

# 逐跨窗实际层距为 3.83 米，附加框采用过 3.8767 米。两套构件在三层相差 93.4 毫米。
def _street():
    for wall, first, step, count in ((_S, 2.196, 3.496, 11), (_W, 2.258, 3.617, 9)):
        west = wall is _W
        for j in range(count):
            for level in range(0 if west or j >= 3 else 1, 3):
                swing = ((level == 1 and (j + int(west)) % 3 != 2)
                         or (not level and west and j in (6, 8)))
                yield wall, first+step*j, step, level, (1 if j%2 else -1) if swing else 0


def _street_fit(edit):
    # 沿街两段保留逐跨主框和每一片开窗。把穿过开扇的后加长竖梃收回上亮。
    metal = edit.select('秋林 · 粉末银框')
    old_sash = metal | edit.select('玻璃 秋林 · 5', '钢灰')
    coords = {w: w.local(edit.world) for w in (_W, _S)}
    for wall, x, step, k, hand in _street():
        p = coords[wall]
        u, d, z = p.T
        dz = k*3.8767
        inner = (abs(u-x) < step/2-.2) & (z > dz+.742) & (z < dz+3.185)
        # 每组原件 2 竖、2 横，前后缘和两层立面都校准到既有窗框。
        m = inner & metal & (d > .272) & (d < .358)
        m &= ((abs(z-dz-.771) < .001) | (abs(z-dz-3.168) < .001)
              | (abs(z-dz-1.3275) < .023) | (abs(z-dz-3.0625) < .023))
        q = p[m].copy()
        h = q[:, 2]-dz
        post = (h < .9) | (h > 3.12)
        q[post, 2] = np.where(h[post] < .9, 2.594, 3.268)
        q[post, 1] -= .058
        q[~post, 1] -= .052
        q[~post, 2] -= dz + np.where(h[~post] > 3., .112, 0.)
        q[:, 2] += k*3.83
        edit.place(wall, m, q, 32)
        if hand:
            center = x + (.74 if hand == 1 else -.773)
            m = (inner & old_sash & (abs(u-center) < .39) & (d > .305)
                 & (d < .843) & (z > dz+1.79) & (z < dz+2.53))
            q = p[m].copy()
            # 扇架、支臂、玻璃一同就位。首层扇底微抬 31 mm，水平投影收至原窗台外边以内。
            q[:, 0] = x + hand*step*.282 + (q[:, 0]-center)*1.038
            q[:, 1] = .299 + (q[:, 1]-.308)*(.64 if k else .385)
            q[:, 2] += k*3.83-dz+.031
            edit.place(wall, m, q, 64)


class _Finish:
    def __init__(self):
        def make(title, s, rough=.49, metal=0.):
            return mat(_PREFIX+title, s, rough, metal)
        self.rail = make('银灰铝合金压框', 'b9c1be', .342, .48)
        self.lip = make('窗扇浅银折边', 'd3d8ce', .316, .38)
        self.channel = make('铝框背槽', '657373', .426, .41)
        self.seal = make('玻璃压条胶缝', '344347', .647)
        self.gap = make('开启扇内侧阴影', '233338', .77)
        self.link = make('不锈钢窗撑', '8e9999', .32, .57)
        self.putty = make('挑檐下浅米窗楣', 'd4cfc4', .798)
        self.clay = make('院墙粉米抹面', 'd5b79e', .801)
        self.stone = make('窗下灰石基座', '928e84', .774)
        self.edge = make('棚边灰蓝钢板', '586467', .479, .36)
        self.smoke = make('夹胶玻璃深青端面', '476365', .284, .32)
        self.cool = make('高窗浅灰玻璃', '81969c', .272, .33)
        self.blue = make('檐下青灰玻璃', '5b7279', .253, .27)
        self.dim = make('回廊暗窗', '40555e', .241, .30)
        self.mirror = make('上悬扇反射玻璃', '6a8089', .239, .38)
        self.tint = make('侧翼淡蓝窗内帘', '859da7', .631, .04)


def _frame(w, g, a, b, low, high, back, front, th, m):
    """横框通长，竖框端部退进，错开侧边与前后饰面。"""
    for z in (low, high-th):
        w.box(g, a, b, back, front, z, z+th, m)
    for x in (a, b-th):
        w.box(g, x+.001, x+th-.001, back+.001, front-.001, low+th-.001, high-th+.001, m)


def _incline(w, g, l, r, z, d, angle, y0, y1, thick, m):
    # 以水平铰轴为原点，y 向下沿斜面。厚度沿面法线，六面外法线统一向外。
    a = math.radians(angle)
    s, c = math.sin(a), math.cos(a)
    v = [w.p(x, d+y*s+n*c, z-y*c+n*s) for n in (-thick/2, thick/2)
         for x, y in ((l, y0), (l, y1), (r, y1), (r, y0))]
    for face in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                 (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        g.face([v[i] for i in face], m)


def _outward(w, g, a, b, deg, new, m):
    # 与旧扇共同使用的铰轴、外框、撑臂和洞内衬。保留已有的五扇，补齐图中的相邻扇。
    z, d = 6.184, .466
    s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
    w.box(g, a+.014, b-.014, .128, .186, 5.265, z+.028, m.gap)
    _frame(w, g, a+.020, b-.020, 5.292, z+.031, .176, .413, .026, m.channel)
    w.box(g, a+.036, b-.036, .335, .449, 5.305, 5.338, m.lip)
    # 涂层玻璃只在开启窗上建实际倾角。下方留透空暗缝。
    if new:
        for dy in (.0, .845):
            _incline(w, g, a+.052, b-.052, z, d, deg, dy-.021, dy+.021, .045, m.lip)
        for x in (a+.071, b-.071):
            _incline(w, g, x-.018, x+.018, z, d, deg, .020, .825, .042, m.rail)
        _incline(w, g, a+.089, b-.089, z, d, deg, .019, .826, .021, m.mirror)
    for x in (a+.070, b-.070):
        w.box(g, x-.032, x+.032, .392, .467, z-.011, z+.030, m.channel)
        w.tube(g, (x-.035, .461, z), (x+.035, .461, z), .021, m.link, 8)
        side = -.035 if x < (a+b)*.5 else .035
        w.tube(g, (x+side, .395, z-.532), (x, d+.633*s, z-.633*c), .010, m.link)
        w.tube(g, (x+side-.018, .395, z-.532), (x+side+.018, .395, z-.532), .014, m.link)


def _court_windows(g, m):
    for bay in _COURT:
        w, k, _, _, a, b, widths = bay
        grid = _grid(bay)
        if w is _A:
            original = {j:deg for _, j, deg in _REHANG[k]}
            extra = {j:deg for i, j, deg in _EXTRA if i == k}
        else:
            original, extra = {}, {}
        for floor, z0, z1, lo, hi, half in (
                (0, .561, 3.620, 1.232, 2.805, 3.210),
                (1, 4.699, 8.292, 5.285, 7.213, 7.755)):
            door = w is _A and k == 1 and floor == 0
            # 横向上亮为两排八格（短翼六格）。固定窗跨双格，仅在上、下亮里分开。
            w.box(g, a-.012, b+.012, .363, .417, half-.019, half+.019, m.rail)
            for j, wide in enumerate(widths):
                l, r = grid[j:j+2]
                cut = door and r > 9.229 and l < 13.621
                if wide == 2:
                    mid = (l+r)*.5
                    w.box(g, mid-.017, mid+.017, .364, .408, hi+.022, z1-.025, m.rail)
                    if not cut:
                        w.box(g, mid-.016, mid+.016, .365, .402, z0+.024, lo-.021, m.rail)
                if cut:
                    continue
                # 将玻璃平板的边缘藏入密封条，宽固定扇没有贯穿中梃。
                _frame(w, g, l+.015, r-.015, lo+.024, hi-.024, .365, .386, .015, m.seal)
                if wide == 2:
                    continue
                h = 6.184 if floor else 2.015
                w.box(g, l+.012, r-.012, .357, .431, h-.024, h+.025, m.rail)
                open_leaf = floor and j in (original | extra)
                for low, high in ((lo+.033, h-.024), (h+.024, hi-.033)):
                    if open_leaf and low < h:
                        continue
                    _frame(w, g, l+.030, r-.030, low, high, .377, .425, .030, m.lip)
                if open_leaf:
                    # 旧整片玻璃已缩至下槛。上亮和上半窄窗仍为实玻璃。
                    w.box(g, l+.014, r-.014, .315, .368, h+.018, 8.340, m.blue)
                    _outward(w, g, l, r, (original | extra)[j], j in extra, m)
                else:
                    # 固定框内的小扇保留略暗的压条，避免全窗读作一张平板。
                    w.box(g, l+.055, r-.055, .366, .379, lo+.059, h-.052,
                          m.dim if j in (0, 3) else m.blue)
            if not door:
                w.box(g, a-.018, b+.018, .270, .435, z0-.079, z0-.024, m.channel)
            for x in (a, b):
                w.box(g, x-.019, x+.019, .304, .421, z0-.029, z1+.040, m.rail)
        # 封住原窗扇与梁柱间 20 至 60 mm 的漏光缝，两处门的切口保持不动。
        for z0, z1, back, front in ((.397, .438, .292, .429), (3.657, 3.702, .290, .414),
                                    (4.462, 4.513, .294, .423), (8.333, 8.370, .284, .422)):
            if k == 1 and w is _A and z0 < .4:
                for l, r in ((a-.019, 9.22), (13.63, b+.019)):
                    w.box(g, l, r, back, front, z0, z1, m.channel)
            else:
                w.box(g, a-.024, b+.024, back, front, z0, z1, m.channel)
        for start, end in ((.422, 3.671), (4.488, 8.349)):
            for u, v in ((a-.052, a-.015), (b+.015, b+.059)):
                w.box(g, u, v, .206, .393, start, end, m.channel)

_TURN = math.dist((506.44, 409.80), (527.54, 414.26))
_MITRE = math.tan((_A.angle-_B.angle)/2)


def _end(w, u, d):
    # 外沿到凹角等距交线。末几跨随挑出量渐收，原墙端和玻璃厚度不变。
    if w is _A:
        portion = np.clip((u-16.347)/4.6492, 0., 1.)
        return u + portion*(_TURN-.079-d*_MITRE-20.9962)
    portion = np.clip((4.564-u)/3.714, 0., 1.)
    return u + portion*(d*_MITRE+.079-.850)


def _roof_fit(w, edit):
    p = w.local(edit.world)
    _, d, z = p.T
    sheet = edit.select('秋林 · 烟灰雨棚', '｜Film', '｜Edge') & (d > .38)
    q = p[sheet].copy()
    # 上层沿用 11 道横条，按照片中主次杆的疏密差，间隔收细。
    strip = (abs(z[sheet]-8.698) < .001) | (abs(z[sheet]-8.734) < .001)
    strip &= edit.select('秋林 · 烟灰雨棚')[sheet]
    strip &= (q[:, 1] > .535) & (q[:, 1] < 1.593)
    line = np.rint((q[strip, 1]-.56)/.101)
    center = .56 + line*.101
    q[strip, 1] = center + (q[strip, 1]-center)*np.where(line%2 == 0, .80, .36)
    # 旧格栅两端各短约 6 mm，每第四根悬臂的顶面低 24 mm。
    # 在收角以前，将各段下口嵌入侧梁，再沿两翼分界线作斜接。
    film = edit.select('｜Film')[sheet]
    pitch = 20.4562/22 if w is _A else 8.3575/9
    start = .540 if w is _A else .850
    for mask, extension, lower in ((strip, .016, 8.686), (film, .019, 3.998)):
        which = np.rint((q[mask, 0]-start)/pitch)
        toward = np.sign(start + pitch*which - q[mask, 0])
        q[mask, 0] += extension*toward
        bottom = mask & (q[:, 2] < lower+.023)
        q[bottom, 2] = lower
    q[film & (q[:, 1] > 1.80), 1] += .023
    q[:, 0] = _end(w, q[:, 0], q[:, 1])
    edit.place(w, sheet, q)


def _brackets(edit):
    # 两根门上斜撑原先直接钻入招牌。改落在相邻挑梁下，另一根窗上斜撑也归至窗楣。
    p = _S.local(edit.world)
    u, d, z = p.T
    metal = edit.select('秋林 · 深青烤漆')
    for src, target, foot in ((2.7258, 2.7258, 2.7258), (4.9256, 3.8257, 3.095),
                              (7.12535, 8.2252, 8.281)):
        mask = (metal & (abs(u-src) < .025) & (d > .20) & (d < 1.46)
                & (z > 3.) & (z < 3.73))
        q = p[mask].copy()
        base = q[:, 1] < 1.
        q[:, 0] += np.where(base, foot, target)-src
        q[base, 1] += .180
        q[base, 2] += .201
        edit.place(_S, mask, q, 8)


def _roof(g, m):
    for w, start, end, n in ((_A, .540, 20.9962, 22), (_B, .85, 9.2075, 9)):
        # 前口折边分段。内外两排压合，侧端扣住旧横梁，接缝均朝向臂端。
        for z, d in ((3.912, 1.985), (8.602, 1.695)):
            joint = (d+.032)*_MITRE + .017
            l, r = (start-.034, _TURN-joint) if w is _A else (joint, end+.034)
            w.box(g, l, r, d-.047, d+.015, z-.011, z+.009, m.edge)
            w.box(g, l+.002, r-.002, d-.007, d+.008, z+.005, z+.111, m.channel)
            w.box(g, l, r, d-.047, d+.021, z+.110, z+.126, m.link)
            for j in range(n):
                a = l if j == 0 else _end(w, start+(end-start)*j/n, d)
                b = r if j == n-1 else _end(w, start+(end-start)*(j+1)/n, d)
                w.box(g, a+.007, b-.007, d+.006, d+.024, z+.009, z+.104, m.edge)
                if z < 4.:
                    w.box(g, a+.028, b-.028, d+.022, d+.027, z+.083, z+.098, m.smoke)
                    w.tube(g, (a+.049, d+.023, z+.05), (a+.049, d+.034, z+.05),
                           .015, m.link, 8)
            # 旧悬臂只到墙线前端，补入腋板和墙端承托，避免立面侧看时有空隙。
            for x in np.linspace(start, end, n+1):
                u = _end(w, x, .426)
                w.box(g, u-.043, u+.043, .323, .446, z-.085, z+.089, m.edge)
                if (w is _A and x < end-.1) or (w is _B and x > start+.1):
                    w.box(g, u-.036, u+.036, .433, .735, z-.038, z+.018, m.channel)
            # 上方拉杆落在三层退进幕墙外的背板，补入原空缺的进深。
            for x in np.linspace(start, end, n+1)[::3]:
                u = _end(w, x, .405)
                top = 4.550 if z < 4. else 9.255
                w.box(g, u-.046, u+.046, .197 if z > 4. else .316, .401,
                      top-.066, top+.064, m.edge)
    # 凹角两翼分别收至斜缝，靠墙一端沿原檐内侧走。
    for z, d in ((3.978, 2.006), (8.668, 1.716)):
        a = _A.p(_TURN-.517*_MITRE, .517, z)
        b = _A.p(_TURN-d*_MITRE, d, z)
        g.beam(a, b, .082, .151, m.channel)


def _clerestory(g, m):
    # 旧三层幕墙四大分区仍在。A 为较高的细框带窗，B 为粉白窗楣下的短窗列。
    for w, spans in ((_A, ((.730, 6.9954), (7.7154, 13.9808), (14.7008, 20.9662))),
                     (_B, ((.530, 4.4387), (5.1587, 9.0675)))):
        main = w is _A
        top = 11.488
        for k, (a, b) in enumerate(spans):
            w.box(g, a-.027, b+.027, .057, .298, 9.045, 9.130, m.edge)
            w.box(g, a-.039, b+.039, .077, .335, 10.913, 10.981, m.rail)
            w.box(g, a-.042, b+.042, .052, .307, 10.973, top, m.putty)
            w.box(g, a-.035, b+.035, .304, .346, top-.048, top+.012, m.rail)
            split = 10.505 if main else 10.455
            for j in range(4):
                l, r = a+(b-a)*j*.25, a+(b-a)*(j+1)*.25
                w.box(g, l+.016, r-.016, .224, .287, split-.021, split+.021, m.rail)
                if main:
                    x = l+(r-l)*(.64 if j % 2 == 0 else .36)
                    w.box(g, x-.016, x+.016, .224, .274, 9.124, split-.018, m.edge)
                    # 切出窗中窄扇的深浅差，依据照片保留竖向长条和上横亮。
                    lo, hi = (l+.018, x-.015) if j%2 == 0 else (x+.015, r-.018)
                    w.box(g, lo, hi, .228, .244, 9.127, split-.019,
                          m.cool if (j+k)%3 else m.mirror)
                    if j == (k+1)%4:
                        lo, hi = (x+.015, r-.016) if j%2 == 0 else (l+.016, x-.015)
                        _frame(w, g, lo, hi, 9.135, split-.024, .228, .300, .030, m.channel)
                        w.box(g, lo+.029, hi-.029, .227, .249, 9.16, split-.056, m.dim)
                else:
                    w.box(g, l+.018, r-.018, .228, .243, split+.018, 10.917, m.cool)
                    if (k, j) in ((0, 0), (0, 3), (1, 1)):
                        w.box(g, l+.018, r-.018, .227, .243, 9.133, split-.018, m.mirror)
        # 竖向封边与横带在窗间连续，不借用全局材质。
        xs = [(a-.018, b+.018) for a, b in spans]
        start = .371 if main else .304
        end = 21.272 if main else 9.411
        for left, right in zip([start]+[b for a,b in xs], [a for a,b in xs]+[end]):
            w.box(g, left-.003, right+.003, .055, .345, 9.055, top+.004, m.clay if main else m.putty)
            w.box(g, left+.004, left+.029, .333, .364, 9.061, top-.028, m.channel)

def _street_windows(g, m):
    for w, x, step, k, hand in _street():
        # 中间保留大固定窗，两侧竖梃沿 R11 原玻璃中心校正。宽度另量自两段外墙。
        east = w is _S
        pitch = 3.495662 if east else 3.616743
        center = (2.19782 if east else 2.25837) + round((x-2.)/step)*pitch
        outside = 1.4816 if east else 1.5331
        ctr = .4786 if east else .49495
        z = 3.830*k
        # 不使新银边盖住旧窗台上表面。下口折边沿实体窗台向内翻。
        w.box(g, center-outside-.053, center+outside+.053, .523, .542,
              z+.637, z+.683, m.channel)
        w.box(g, center-outside-.061, center+outside+.061, .512, .550,
              z+.680, z+.696, m.lip)
        for side in (-1, 1):
            # R11 第二根立梃比对称位置右移约 17 mm。
            inner = center + side*ctr + (.017 if side > 0 else 0.)
            outer = center + side*outside
            l, r = min(inner, outer), max(inner, outer)
            l += .029 if side == 1 else .005
            r -= .006 if side == 1 else .036
            u = x + side*step*.282
            w.box(g, u-.018, u+.018, .217, .279, z+.777, z+1.311, m.rail)
            low = z+1.347
            high = z+2.560
            mid = z+1.824
            # 固定扇压框围合两块窄窗，开扇处保留内侧暗槽和上悬转轴。
            _frame(w, g, l, r, low, high, .216, .269, .035, m.rail)
            w.box(g, l+.032, r-.032, .220, .282, mid-.023, mid+.022, m.lip)
            if hand == side:
                w.box(g, l+.038, r-.038, .218, .237, mid+.026, high-.034, m.gap)
                w.box(g, l+.035, r-.035, .233, .300, mid+.021, mid+.039, m.channel)
                for sign in (-1, 1):
                    anchor = u+sign*.378
                    w.box(g, anchor-.033, anchor+.033, .229, .312,
                          z+1.965, z+2.068, m.channel)
                    w.box(g, anchor-.046, anchor+.046, .243, .354,
                          z+2.468, z+2.545, m.link)
            else:
                w.box(g, l+.031, r-.031, .216, .260, mid+.023, mid+.041, m.seal)
                w.box(g, l+.033, r-.033, .215, .230, mid+.038, high-.033,
                      m.blue if (k == 0 or side > 0) else m.mirror)
        # 内院高窗的下沿阴影在沿街开间中用一条压槽延续。
        w.box(g, center-ctr+.028, center+ctr-.002, .216, .239,
              z+2.532, z+2.561, m.seal)


def _vestibules(g, m):
    w = _A
    # 门斗不加横穿原门扇的框。将上下错开的短边接回原盒形门楣和玻璃侧片。
    for u, side in ((9.335, -1), (13.515, 1)):
        def post(y0, y1, z0, z1, width, material, u=u, side=side):
            l, r = sorted((u-(.004+width*.11)*side, u+side*width))
            w.box(g, l, r, y0, y1, z0, z1, material)
        post(1.256, 1.322, .503, 2.826, .042, m.rail)
        post(1.310, 1.331, .514, 2.812, .019, m.lip)
        # 后托条在绿色腰贴上下断开，门贴仍使用原几何。
        for z0, z1 in ((.512, 1.440), (1.524, 2.754)):
            post(.439, .502, z0, z1, .036, m.channel)
        post(.395, 1.279, 2.748, 2.810, .048, m.rail)
        post(.392, 1.281, .438, .492, .052, m.channel)
        l, r = sorted((u-.025*side, u+side*.086))
        w.box(g, l, r, .397, 1.411, 2.814, 2.851, m.channel)
        w.box(g, l+.002, r-.002, .394, 1.405, 2.919, 2.950, m.lip)
    w.box(g, 9.266, 13.584, 1.433, 1.477, 2.845, 2.929, m.rail)
    w.box(g, 9.255, 13.595, 1.393, 1.485, 2.925, 2.951, m.lip)
    w.box(g, 9.288, 13.562, 1.439, 1.464, 2.829, 2.848, m.channel)
    # 原门斗开口上方仍保留内层贴字。只在外侧双扇固定上亮的内边压缝。
    for j in range(4):
        a = 9.404 + j*1.0105
        _frame(w, g, a+.021, a+.990, 2.616, 2.792, 1.238, 1.266, .017, m.channel)

    w = _S
    # 侧门左窗下原有 约 0.47 m 宽无墙区。只在窗台下面落石材勒脚，不扩铺地。
    w.box(g, 2.439, 2.925, .072, .364, .101, .224, m.stone)
    for a, b in ((2.445, 2.496), (8.888, 8.945)):
        w.box(g, a, b, -.021, .291, .212, 3.171, m.clay)
        w.box(g, a+.005, b-.005, .286, .362, .302, 3.173, m.channel)
    for x in (3.080, 8.304):
        # 窄侧窗的上下小扇与门斗上亮同色，做成有深度的内外双框。
        for side in (-1, 1):
            a, b = sorted((x+side*.023, x+side*.545))
            for z0, z1 in ((1.180, 2.516), (2.564, 3.139)):
                _frame(w, g, a, b, z0, z1, .278, .320, .026, m.rail)
            w.box(g, a+.025, b-.025, .277, .331, 1.836, 1.874, m.lip)
        w.box(g, x-.585, x+.585, .416, .446, .231, .288, m.channel)
        # 侧向压条锁在原门套两旁，横向退至墙后，门扇所在的 d=-.61 不受影响。
        j = 3.720 if x < 5. else 7.664
        w.box(g, j-.085, j+.085, .444, .465, .308, 1.923, m.channel)
        w.box(g, j-.085, j+.085, .444, .465, 2.376, 3.212, m.channel)
    for a, b in ((2.664, 2.790), (3.024, 3.166), (8.210, 8.352)):
        w.box(g, a, b, .342, .447, 3.165, 3.309, m.edge)
    # 挑棚梁下留一道退进的框口，顶面及两侧依附现有雨棚和门套。
    for x in (3.787, 7.597):
        w.box(g, x-.039, x+.039, -.561, .376, 3.136, 3.169, m.channel)
    w.box(g, 3.824, 7.560, .426, .492, 3.180, 3.210, m.rail)


def _side_shades(g, m):
    # 照片右侧有淡蓝卷帘，只沿短折面首层处理。帘底错开，避开窗梃和横撑。
    w = _B
    for bay, heights in zip(_COURT[3:], ((1.921, 2.027, 2.031, 1.973),
                                         (2.038, 1.900, 1.901, 2.043))):
        grid = _grid(bay)
        for i, (a, b) in enumerate(pairwise(grid)):
            narrow = bay[-1][i] == 1
            inset = .066 if narrow else .034
            z = max(heights[i], 2.074) if narrow else heights[i]
            top = 2.750 if narrow else 2.765
            # 内帘以薄哑光夹片表达，留出压框间隙，不复制任何照片纹理。
            w.box(g, a+inset, b-inset, .365, .374, z, top, m.tint)
            w.box(g, a+inset-.001, b-inset+.001, .370, .383, z-.016, z+.010, m.rail)


def decorate(s):
    """在已更正楼名的 R11 场景上运行一次。"""
    a, b, r = [_Fit(s, name) for name in (_FRONT, _RETURN, _DETAIL)]
    for wall, fit in ((_A, a), (_B, b)):
        _court_fit(wall, fit)
        _roof_fit(wall, fit)
    _front_inserts(r)
    _street_fit(r)
    _brackets(r)
    for fit in (a, b, r):
        fit.prepare()

    c = col(s, _GROUP)
    m = _Finish()
    batches = (
        ('内院分格和上悬扇', (_court_windows, _side_shades),
         '主跨宽固定窗、窄悬扇及两排上亮。短折面首层保留淡蓝帘的局部遮挡。'),
        ('内院两层挑棚收口', (_roof,),
         '沿原出挑和两翼角平分线布置檐口、悬臂墙座及转折梁。'),
        ('内院退进高窗', (_clerestory,),
         '沿原三层窗带补窗楣和竖向窄格，不改变层数或屋面轮廓。'),
        ('西南转角沿街窗', (_street_windows,),
         '按本楼内院分格推演街面，恢复完整大窗和两侧窄扇。'),
        ('双门侧窗与门楣收边', (_vestibules,),
         '门位、玻璃门扇和字贴均保留。补门斗侧框、挑檐支座和侧窗勒脚。'),
    )
    built = []
    for name, funcs, note in batches:
        g = Craft()
        for build in funcs:
            build(g, m)
        built.append((g, _PREFIX+name, note))
    if sum(len(g.f) for g, _, _ in built) > 35000:
        raise ValueError('秋林阁新增三角形超过限额')
    for g, name, note in built:
        g.save(c, name, note)
    for fit in (a, b, r):
        fit.apply()
