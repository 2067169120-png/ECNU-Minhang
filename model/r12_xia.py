"""闵行夏雨厅，build[64]。本楼合批增补，东南角仅适配原 R11 单用户楼壳。
校方实拍、实测基面及推演边界见 qa/r12_xia/sources.md。
"""
from studio import *
from math import atan2, cos, sin, hypot, ceil


_TAG = 'R12·xia·'
_ORIGIN = (278.8295, 127.2295)
_A = atan2(4.133, 8.365)


class _Frame:
    """正对高门时，u 向右，d 向室外。z 为世界标高，单位米。"""

    def __init__(self, g, origin=_ORIGIN, angle=_A):
        self.g = g
        self.x, self.y = origin[:2]
        self.a = angle
        self.c = cos(angle)
        self.s = sin(angle)

    def p(self, u, d, z):
        return self.x + u*self.c + d*self.s, self.y + u*self.s - d*self.c, z

    def edge(self, a, b):
        return _Frame(self.g, self.p(*a, 0), self.a - atan2(b[1]-a[1], b[0]-a[0]))

    def box(self, x0, x1, d0, d1, z0, z1, m):
        if not (x0 < x1 and d0 < d1 and z0 < z1):
            raise ValueError((x0, x1, d0, d1, z0, z1))
        self.g.box(self.p((x0+x1)*.5, (d0+d1)*.5, z0),
                   x1-x0, d1-d0, z1-z0, self.a, m)

    def beam(self, a, b, w, h, m):
        self.g.beam(self.p(*a), self.p(*b), w, h, m)

    def rod(self, a, b, r, m, n=8):
        self.g.tube(self.p(*a), self.p(*b), r, m, n)

    def band(self, section, d0, d1, m, top=None, under=None):
        """沿折线挤出封闭带。每一站为 (u, 下缘, 上缘)，折点没有双重端面。"""
        self.skin([(x, 0., lo, hi) for x,lo,hi in section], d0, d1, m, top, under)

    def skin(self, stations, d0, d1, m, top=None, under=None):
        # 每个节点为 (u, 外沿相对深度, 下缘, 上缘)，侧向转折处使用斜接。
        rings = []
        for x, d, lo, hi in stations:
            if not (lo < hi and d0 < d1):
                raise ValueError((x, lo, hi, d0, d1))
            rings.append([self.p(x, d+q, z)
                          for q, z in ((d0, lo), (d0, hi), (d1, hi), (d1, lo))])
        self.g.face(rings[0][::-1], m)
        for a, b in zip(rings, rings[1:]):
            for j, mm in enumerate((m, top or m, m, under or m)):
                k = (j+1) % 4
                self.g.face([a[j], a[k], b[k], b[j]], mm)
        self.g.face(rings[-1], m)


def _roof_fold(p, outline, m, thickness=.092):
    """按俯视逆时针顺序取四角。带厚度的屋面返折板，非平面时显式分三角。"""
    top = [p.p(x,d,z) for x,d,z in outline]
    bottom = [p.p(x,d,z-thickness) for x,d,z in outline]
    for a,b,c in ((0,1,2),(2,3,0)):
        p.g.face([top[a],top[b],top[c]],m.zinc)
        p.g.face([bottom[c],bottom[b],bottom[a]],m.shade)
    for i in range(4):
        p.g.face([top[i-1],bottom[i-1],bottom[i],top[i]],m.zinc)


class _Palette:
    def __init__(self):
        def make(label, colour, rough, metal=0, grain=0):
            return mat(_TAG+label, colour, rough, metal, grain=grain)

        self.render = make('灰黄颗粒饰面', 'd3c1a7', .78, grain=8.2)
        self.shade = make('侧壁暖灰砂浆', 'bcae9b', .79, grain=8.0)
        self.joint = make('砂浆分格阴缝', 'a59886', .84)
        self.stone = make('细凿灰石', 'aaa59c', .73, grain=14.6)
        self.granite = make('灰花岗岩压面', '888681', .72, grain=16.)
        self.fascia = make('仿清水混凝土栏板', '9b9b95', .75, grain=10.)
        self.white = make('挑梁浅灰涂层', 'e1ddd1', .64)
        self.shadow = make('深灰内衬', '373a39', .68)
        self.zinc = make('深灰屋面包边', '454947', .41, .49)
        self.steel = make('拉丝不锈钢扶手', 'c0c2bb', .26, .77)
        self.edge = make('灰银铝合金窗框', 'abaea9', .38, .54)
        self.dark = make('深青钢框', '34434a', .39, .51)
        self.glass = make('灰绿反射玻璃', '455859', .19, .39)
        self.light = make('浅灰反射玻璃', '63716f', .18, .35)
        self.warm = make('暖灰透光窗', '847e6e', .22, .31)
        self.copper = make('灰铜竖片', '6e6357', .365, .45)
        self.rim = make('褐灰折板', '86766a', .51, .29, 9.)
        self.iron = make('深铜钢管', '594f47', .39, .55)
        self.inset = make('灰褐内板', '75695d', .61, .15, 7.)
        self.recess = make('廊内背阴墙', '777165', .78, grain=7.6)


def _window(p, m, x0, x1, z0, z1, d, cols=1, cross=(), frame=None,
            pane=None, w=.052, depth=.076, reveal=0.):
    """窗框前沿 d，窗芯与型材分开。reveal 为框外至完成面的返边深度。"""
    frame = frame or m.dark
    pane = pane or m.glass
    step = (x1-x0-w)/cols
    p.box(x0+.006, x1-.006, d-depth-.042, d-depth+.006, z0+.006, z1-.006, m.shadow)
    for j in range(cols+1):
        x = x0+j*step
        p.box(x, x+w, d-depth, d, z0, z1, frame)
    for i in range(cols):
        a = x0+i*step+w
        b = x0+(i+1)*step
        for z in (z0, *cross, z1-w):
            p.box(a, b, d-depth+.003, d-.003, z, z+w, frame)
        for j, (lo, hi) in enumerate(zip((z0, *cross), (*cross, z1-w))):
            glass = pane[(i+2*j) % len(pane)] if isinstance(pane, (list, tuple)) else pane
            p.box(a-.004, b+.004, d-depth+.005, d-depth+.027,
                  lo+w-.004, hi+.004, glass)
    if reveal:
        for x in (x0, x1+.035):
            p.box(x-.035, x, d-depth-.015, d+reveal, z0-.035, z1+.035, m.shade)
        p.box(x0, x1, d-depth-.015, d+reveal, z1, z1+.035, m.shade)
        p.box(x0, x1, d-depth-.015, d+reveal+.018, z0-.035, z0, m.stone)


def _guard(p, m, x0, x1, d, z0, z1, h=.996, spacing=1.08):
    """平台与折返梯的细金属栏杆，扶手和栏芯顺同一坡度。"""
    n = max(1, ceil((x1-x0)/spacing))
    for off, r in ((h,.028), (.19,.014), (h-.143,.014)):
        p.rod((x0,d,z0+off), (x1,d,z1+off), r, m.iron)
    for i in range(n+1):
        x = x0+(x1-x0)*i/n
        z = z0+(z1-z0)*i/n
        p.box(x-.021,x+.021,d-.022,d+.022,z-.026,z+h-.011,m.iron)
    for i in range(n*5):
        if i % 5:
            f = i/(n*5)
            x = x0+(x1-x0)*f
            z = z0+(z1-z0)*f
            p.box(x-.009,x+.009,d-.01,d+.01,z+.186,z+h-.138,m.iron)


def _entrance(p, m):
    # 实拍为三开间，上下两层玻璃之间有一圈实心栏板。R11 梁底 8.538，
    # 悬挑前沿 2.907。把栏板留空于梁外，保留原灯和下方的进门路径。
    for a, b in ((-5.12,-4.874), (4.874,5.12)):
        p.box(a,b,-.935,.247,3.66,7.526,m.fascia)
        p.box(a+.034,b-.034,.24,.269,3.713,7.51,m.stone)
    for a,b in ((-5.113,-4.307),(4.287,5.113)):
        p.box(a,b,-.914,.352,3.625,3.859,m.stone)
    p.box(-4.312,4.291,-.962,-.578,3.626,3.852,m.fascia)
    # 正中八扇老门、门把和导向字不动。只在上亮位置补横梃和两道分跨墙垛。
    for x in (-1.172,1.172):
        p.box(x-.141,x+.141,.205,.329,6.193,7.523,m.fascia)
        p.box(x-.106,x+.106,.324,.339,6.207,7.51,m.stone)
    for a,b in ((-4.68,-1.314),(-1.03,1.03),(1.314,4.68)):
        p.box(a,b,.125,.215,6.676,6.724,m.white)
    p.box(-4.901,4.901,.152,.293,7.48,8.522,m.recess)
    p.box(-4.928,4.928,.286,.362,7.427,7.511,m.white)

    # 挑梁之间留出三格，下缘有连续回边，外侧为浅灰色面板，非新增灯具。
    for x in (-4.693,-1.557,1.557,4.693):
        p.box(x-.096,x+.096,.327,2.926,7.419,8.56,m.white)
    for a,b,x in ((-4.597,-1.653,-3.2),(-1.461,1.461,0.),(1.653,4.597,3.2)):
        p.box(a+.009,b-.009,.304,2.921,8.623,8.793,m.white)
        p.box(a+.021,b-.021,2.835,2.923,7.506,8.634,m.white)
        # 藏在挑梁之间的浅色吊顶，开口正对原三盏筒灯。
        p.box(a+.003,b-.003,.322,1.554,7.642,7.751,m.white)
        for left,right in ((a+.004,x-.527),(x+.527,b-.004)):
            p.box(left,right,1.554,2.831,7.642,7.751,m.white)
        p.box(x-.526,x+.526,2.592,2.831,7.647,7.755,m.white)
        pts = [(x-.528,1.55),(x+.528,1.55),(x+.528,2.597),(x-.528,2.597)]
        for j,(u,v) in enumerate(pts):
            r,t = pts[j-1]
            # 灯槽内壁落在梁格以内，留出原灯罩。
            e = p.edge((r,t),(u,v))
            length = hypot(u-r,v-t)
            e.box(.015,length-.015,-.037,.013,7.709,8.632,m.white)
    p.box(-5.132,5.132,2.911,3.096,7.492,8.855,m.fascia)
    p.box(-5.094,5.094,2.885,3.074,7.444,7.496,m.shadow)
    p.box(-5.126,5.126,2.913,3.103,7.414,7.448,m.edge)
    p.box(-5.15,5.15,2.883,3.114,8.85,8.897,m.edge)
    for a,b in ((-5.132,-4.909),(4.909,5.132)):
        p.box(a,b,.64,2.911,7.492,8.855,m.fascia)
        p.box(a+.013,b-.013,.636,2.892,7.414,7.495,m.edge)
        p.box(a-.015,b+.015,.625,2.883,8.85,8.897,m.edge)
        p.box(a,b,-.892,.64,7.516,8.604,m.fascia)
    # 让上窗靠前，避免人在阶下看到的只有一块实墙。沿两根内梁划三组四扇。
    for x in (-4.693,-1.557,1.557,4.693):
        p.box(x-.115,x+.115,2.167,2.493,8.814,9.754,m.stone)
    for a,b in ((-4.58,-1.67),(-1.444,1.444),(1.67,4.58)):
        _window(p,m,a,b,8.854,9.731,2.463,4,frame=m.edge,
                pane=(m.light,m.glass,m.warm,m.light),w=.048,depth=.125)
        p.box(a+.014,b-.014,2.182,2.927,8.809,8.874,m.stone)
        p.box(a+.009,b-.009,2.106,2.189,8.749,9.693,m.shadow)
    for x in (-4.728,4.728):
        p.box(x-.07,x+.07,-.827,2.191,8.87,9.695,m.fascia)
        p.box(x-.079,x+.079,.606,2.178,8.826,8.885,m.stone)
    p.box(-4.816,4.816,-.889,.119,8.914,9.829,m.shade)
    # 格构玻璃挑檐保留，把三个原拉杆的上端接回坡墙，收住原先外露的侧边。
    for x in (-5.01,-.57,3.87):
        y = -.887+.0398*x
        p.box(x-.094,x+.094,y-.033,y+.069,10.605,10.833,m.zinc)
        p.rod((x,y+.062,10.72),(x,-.628,10.72),.046,m.steel)
        p.rod((x,-.661,10.72),(x,-.61,10.72),.068,m.zinc)
    p.box(-4.901,4.901,2.988,3.076,9.67,9.858,m.dark)
    p.box(-4.942,4.942,2.967,3.101,9.853,9.879,m.edge)
    for x in (-4.87,4.87):
        p.beam((x,-.531,10.111),(x,3.029,9.754),.104,.144,m.zinc)
    # 高门右上原网口背后有外露长盒，收进墙垛，不改变网口。
    p.box(5.263,7.328,-.683,.294,9.317,9.768,m.render)
    p.box(5.259,7.344,.292,.346,9.287,9.356,m.edge)


def _stair(p, m):
    # 旧栏墙顶从 (d=.356,z=4.5) 下降到 (8.806,1.1)，旧细管高出约 6 cm。
    # 用带平段的实体包边保留狮座前后净空。外贴面与原侧墙错开，不动踏步。
    s = p.edge((0,0),(0,1))
    knots = ((.371,4.625),(.984,4.625),(3.479,3.408),(4.19,3.408),(8.536,1.371))
    for u in (-4.13,4.08):
        d = -u
        outside = 1 if u < 0 else -1
        s.band([(x,4.482-.40237*(x-.356),z-.094) for x,z in knots],
               d-.213,d+.213,m.stone)
        s.band([(x,z-.094,z-.068) for x,z in knots],d-.23,d+.23,m.shadow)
        s.band([(x,z-.068,z) for x,z in knots],d-.238,d+.238,m.steel)
        # 压顶的两侧下折和暗缝。
        for e in (-1,1):
            a = d+e*.232
            s.band([(x+(.012 if i==0 else -.012 if i==4 else 0),z-.119,z-.012)
                    for i,(x,z) in enumerate(knots)],a-.009,a+.009,m.edge)
        for j in range(10):
            a = .379+j*.815
            b = a+.8
            q = d+outside*.221
            x0,x1 = sorted((q-.003*outside,q+.024*outside))
            s.band([(x,.375,4.504-.40237*(x-.356)) for x in (a,b)],x0,x1,m.stone)
        # 仅填原台阶与内侧石墙之间的窄缝。保留踏灯的光面和所有踏面。
        edge = d-outside*.221
        a,b = sorted((edge+outside*.002,edge-outside*.041))
        for j in range(22):
            y = .716+j*.365
            z = 3.86-3.5*j/22
            s.box(y,min(y+.359,8.548),a,b,z-.163,z-.012,m.granite)
    # 门侧高台后座，斜下缘与地面之间保留照片中的阴影凹口。
    for a,b in ((-4.865,-4.343),(4.296,4.86)):
        p.box(a,b,-.906,.31,3.456,3.626,m.granite)
        p.box(a,b,-.901,-.245,.363,3.456,m.shade)
        p.box(a+.036,b-.036,-.253,-.193,.391,3.453,m.recess)


def _east_corner(v, f, ids, uv):
    """R11 东南角局部压低。原三角面按折点细分，保留每片及原材质、UV。"""
    # 输入为世界坐标和独立的逐角 UV。只细分与转折范围相交的三角面。
    # 返回值仍为世界坐标。轴线与 _Frame 一致，远端收回原屋面。
    c, s = cos(_A), sin(_A)
    axes = np.array(((c,s,0.),(s,-c,0.),(0.,0.,1.)))
    origin = np.array((*_ORIGIN,0.))
    local = (v-origin) @ axes
    lo = np.array([27.39,-15.07,7.74])
    selected = (local[f].max(axis=1) > lo).all(axis=1)
    cuts = ((0,27.39),(0,27.61),(1,-15.07),(1,-14.85),(2,7.74))
    # 只在与局部折角共边的邻面插入同一批交点，防止直边上出现 T 形接缝。
    seams = set()
    for tri in f[selected]:
        for a,b in zip(tri,(tri[1],tri[2],tri[0])):
            if any((local[a,j]-cut)*(local[b,j]-cut)<0 for j,cut in cuts):
                seams.add((min(a,b),max(a,b)))
    adjacent = []
    for i in np.flatnonzero(~selected):
        a,b,c0 = f[i]
        if any((min(x,y),max(x,y)) in seams for x,y in ((a,b),(b,c0),(c0,a))):
            adjacent.append(i)
    remain = ~selected
    remain[adjacent] = False
    faces = [f[remain]]
    slots = [ids[remain]]
    coords = [uv[remain]]
    index = {tuple(q):i for i,q in enumerate(v)}
    extra = []
    new_f, new_m, new_uv = [], [], []

    def vertex(q):
        x,d,z = q[:3]
        # 在 22 cm 宽的转角内下收，避免把整片屋顶拉成一个三角坡。
        weight = min(1.,max(0.,(x-27.39)/.22),max(0.,(d+15.07)/.22))
        dz = max(0.,z-7.74)*.88*weight
        if dz < 1.e-8:
            j = int(q[5])
            if j >= 0:
                return j
        pt = tuple(np.asarray((x,d,z-dz) @ axes+origin,dtype=np.float32))
        if pt not in index:
            index[pt] = len(v)+len(extra)
            extra.append(pt)
        return index[pt]

    def split(poly, axis, cut):
        if min(q[axis] for q in poly) >= cut-1.e-8 or max(q[axis] for q in poly) <= cut+1.e-8:
            yield poly
            return
        low, high = [], []
        a = poly[-1]
        for b in poly:
            da,db = a[axis]-cut,b[axis]-cut
            if (da < -1.e-8 and db > 1.e-8) or (db < -1.e-8 and da > 1.e-8):
                pt = a+(b-a)*(da/(da-db))
                pt[axis] = cut
                pt[5] = -1
                low.append(pt)
                high.append(pt)
            if db <= 1.e-8:
                low.append(b)
            if db >= -1.e-8:
                high.append(b)
            a = b
        yield low
        yield high

    for j in np.flatnonzero(selected):
        poly = np.column_stack((local[f[j]],uv[j],f[j]))
        pieces = [list(poly)]
        for axis,cut in cuts:
            pieces = [b for a in pieces for b in split(a,axis,cut)]
        for poly in pieces:
            indices = [vertex(q) for q in poly]
            for k in range(1,len(poly)-1):
                new_f.append((indices[0],indices[k],indices[k+1]))
                new_m.append(ids[j])
                new_uv.append([poly[i][3:5] for i in (0,k,k+1)])

    for j in adjacent:
        tri = np.column_stack((local[f[j]],uv[j],f[j]))
        edge = []
        for a,b in zip(tri,tri[[1,2,0]]):
            edge.append(a)
            key = tuple(sorted((int(a[5]),int(b[5]))))
            if key not in seams:
                continue
            fractions = sorted((cut-a[k])/(b[k]-a[k]) for k,cut in cuts
                               if (a[k]-cut)*(b[k]-cut)<0)
            for fraction in fractions:
                q = a+(b-a)*fraction
                q[5] = -1
                edge.append(q)
        center = tri.mean(axis=0)
        center[5] = -1
        for i,b in enumerate(edge):
            a = edge[i-1]
            new_f.append((vertex(a),vertex(b),vertex(center)))
            new_m.append(ids[j])
            new_uv.append([a[3:5],b[3:5],center[3:5]])
    if not extra or not new_f:
        return v,f,ids,uv
    pts = np.vstack((v,extra))
    mask = np.asarray(new_f)
    a,b,c0 = pts[mask].transpose(1,0,2)
    area = np.cross(b-a,c0-a)
    ok = (area*area).sum(axis=1)>1.e-15
    faces.append(mask[ok])
    slots.append(np.asarray(new_m)[ok])
    coords.append(np.asarray(new_uv)[ok])
    ff = np.vstack(faces)
    used, compact = np.unique(ff,return_inverse=True)
    return pts[used],compact.reshape(-1,3),np.concatenate(slots),np.vstack(coords)


def _refit_corner(s):
    # 只接受经 R11 civic 处理的原夏雨厅单用户网格。若换版或共享，走保守分支。
    name = '夏雨厅｜斜向坡顶和灰黄石材大立面'
    objects = getattr(s,'objects',None)
    ob = objects.get(name) if hasattr(objects,'get') else None
    if ob is None or ob.type!='MESH' or ob.modifiers:
        return False
    me = ob.data
    if me.name == _TAG+'东南角降檐':
        return True
    if (me.name!='CIV · 切口 '+name or me.users!=1 or me.shape_keys
            or me.library or ob.library or len(me.vertices)!=2558 or len(me.loop_triangles)!=4198
            or len(me.uv_layers)>1 or len(ob.users_collection)!=1
            or ob.users_collection[0].name!='R11 · 公共建筑 · 夏雨厅'):
        return False
    pos = np.empty((len(me.vertices),3),np.float32)
    me.vertices.foreach_get('co',pos.ravel())
    matrix = np.array(ob.matrix_world,dtype=np.float64)
    pos = pos @ matrix[:3,:3].T + matrix[:3,3]
    if (np.max(abs(pos.min(axis=0)-[227.061,124.553,.045]))>.006 or
            np.max(abs(pos.max(axis=0)-[314.826,177.672,16.747]))>.006):
        return False
    tris = me.loop_triangles
    f = np.empty((len(tris),3),np.int32)
    ids = np.empty(len(tris),np.int32)
    tris.foreach_get('vertices',f.ravel())
    tris.foreach_get('material_index',ids)
    uv = me.uv_layers.active
    tex = np.zeros((len(tris),3,2),np.float64)
    if uv:
        ii = np.empty_like(f)
        buf = np.empty((len(me.loops),2),np.float32)
        tris.foreach_get('loops',ii.ravel())
        uv.uv.foreach_get('vector',buf.ravel())
        tex = buf[ii]
    v,faces,styles,tc = _east_corner(pos,f,ids,tex)
    local = (v-matrix[:3,3]) @ np.linalg.inv(matrix[:3,:3]).T
    if not np.isfinite(local).all() or not len(f)<len(faces)<=len(f)+2600:
        return False
    new = mkmesh(_TAG+'东南角降檐',local,faces,styles,list(me.materials))
    if uv:
        target = new.uv_layers.new(name=uv.name,do_init=False)
        target.uv.foreach_set('vector',np.ascontiguousarray(tc,dtype=np.float32).ravel())
    ob.data = new
    return True





def _wall(p, m, lowered):
    # obj_969 的长墙是直线，d=-1.05667+.03979u，旧屋缘管半径约 .129。
    # 高门段只做前缘的薄墙和折边。保留后方原坡面，不把效果图中的露台做成现状。
    front = lambda x: -.881+.039795*x
    ridge = ((-8.741,11.958),(-5.91,12.53),(-3.,13.107),(0.,13.618),
             (3.1,14.078),(6.,14.435),(9.,14.732),(13.,15.084),
             (18.2,15.544),(23.,15.954),(27.9,16.337),(33.,16.653),
             (36.6,16.822),(39.685,16.938))
    if lowered:
        ridge = ridge[:10]+((27.885,16.337),)
    p.skin([(x,front(x),.049,z-.095) for x,z in ridge],-.247,0,m.render)
    p.skin([(x,front(x),z-.095,z-.056) for x,z in ridge],-.274,.058,m.shadow)
    p.skin([(x,front(x),z-.056,z+.051) for x,z in ridge],-.304,.102,m.zinc,m.edge)
    p.skin([(x,front(x),z-.117,z-.095) for x,z in ridge],.036,.074,m.zinc)
    # 将新檐线折回原坡面。后排高程按 obj_969 三角面内插值下收 3 cm。
    rear = (10.046,10.449,10.858,11.28,11.713,12.103,12.506,
            13.044,13.743,14.388,15.047,15.733,16.171,16.547)
    for j, ((x,z),(u,h)) in enumerate(zip(ridge,ridge[1:])):
        _roof_fold(p,[(x,front(x)-.252,z-.071),(u,front(u)-.252,h-.071),
                      (u-.093*max(0,u-33)-(.021 if lowered and j==len(ridge)-2 else 0),
                       front(u)-4.,rear[j+1]),
                      (x-.093*max(0,x-33)+(.024 if j==0 else 0),front(x)-4.,rear[j])],m)
    # 依原墙分格错缝收边，格栅背后不堆叠无用网格。
    def height(x):
        for (a,h),(b,k) in zip(ridge,ridge[1:]):
            if a <= x <= b:
                return h+(k-h)*(x-a)/(b-a)
        raise ValueError(x)

    for a,b,base in ((-8.686,-5.139,.47),(-5.139,5.139,10.207),
                     (5.139,7.62,.46),(7.62,26.42,14.246),(26.42,ridge[-1][0]-.012,.39)):
        for j in range(1,17):
            z = .96+(j-1)*1.038
            if z < base or z > height(b)-.151:
                continue
            left = a
            for (x,h),(y,k) in zip(ridge,ridge[1:]):
                if h < z+.15 <= k:
                    left = max(a,x+(z+.15-h)*(y-x)/(k-h))
            if b-left > .027:
                p.skin([(u,front(u),z-.007,z+.007) for u in (left,b)],
                       -.004,.008,m.joint)
        for i in range(1,28):
            x = -8.51206+i*1.78507
            if a+.03 < x < b-.03 and height(x)-base>.18:
                p.skin([(q,front(q),base,height(q)-.135) for q in (x-.006,x+.006)],
                       -.005,.005,m.joint)

    if lowered:
        # 高墙端头向内折，盖住压低后的小段坡面。侧翼低屋面贴住旧墙上缘。
        wall = p.edge((27.885,front(27.885)),(27.885,-15.1))
        wall.band([(0,8.843,16.244),(4.,8.837,15.016),(15.29,8.813,15.205)],
                  -.522,.014,m.render)
        wall.band([(-.016,16.228,16.372),(4.,15.012,15.163),(15.33,15.184,15.306)],
                  -.514,.066,m.zinc,m.edge)
        for k in range(6):
            h = 9.264+k*1.038
            wall.box(.038,15.111,.009,.023,h-.007,h+.007,m.joint)
        _roof_fold(p,[(27.597,.282,9.004),(39.591,.779,9.004),
                      (37.98,-14.966,9.016),(27.581,-14.966,9.016)],m,.218)
        side = p.edge((39.656,.768),(37.959,-14.966))
        side.box(.007,15.764,-.181,.035,8.644,9.029,m.shade)
        side.box(.002,15.757,-.195,.081,9.022,9.124,m.zinc)
        # 将折回的旧屋面立边包入后挡墙，顶缘沿旧坡屋面交线向东上升。
        rear_stop = ((27.807,15.23),(28.764,15.349),(35.111,16.241),(37.936,16.631))
        p.band([(x,8.951,z) for x,z in rear_stop],-15.115,-14.749,m.shade)
        p.band([(x,z,z+.09) for x,z in rear_stop],-15.135,-14.717,m.zinc)
        for i in range(6):
            h = 9.264+1.038*i
            p.box(27.952,37.918,-14.751,-14.738,h-.007,h+.007,m.joint)
        for i in range(1,6):
            x = 27.885+1.661*i
            p.box(x-.007,x+.007,-14.754,-14.743,9.038,15.128+.223*i,m.joint)
    # 原西翼转角与主墙错开约 8.5 m，转折处的檐口沿原墙方向退至弧台。
    a, b = (-10.244,-9.741), (-8.741,front(-8.741))
    f = p.edge(a,b)
    w = hypot(b[0]-a[0],b[1]-a[1])
    f.band([(-.022,.06,10.966),(w,.06,11.863)],-.371,.012,m.render)
    f.band([(-.04,10.941,11.123),(w+.037,11.842,12.006)],-.379,.088,m.zinc,m.edge)
    for i in range(10):
        z = .96+1.038*i
        f.box(.02,w-.011,.008,.018,z-.006,z+.006,m.joint)
    for i in range(1,5):
        x = w*i/5
        f.box(x-.007,x+.007,.008,.016,.445,10.926+.89*i/5,m.joint)


def _low(p, m):
    # R11 低门的双组四扇、侧亮、地垫与弧台均保持原位。新窗的进深从
    # d=-9.741 的面层向里量，罩住旧模型同一位置的两套竖窗分格。
    x0, x1, x2 = -26.31,-20.34,-10.244
    y = -9.741
    roof = lambda x: 7.201+(x-x0)*3.865/(x2-x0)
    low = (-25.417,-24.296,-22.739,-21.618)
    high = (-18.913,-17.462,-13.884,-12.433)

    def slots(l, r, centers, half, z, h):
        lo = l
        for i, x in enumerate(centers):
            a,b = x-half,x+half
            p.box(lo,a,-10.307,y,z,h,m.render)
            _window(p,m,a+.035,b-.035,z+.035,h-.035,y-.122,
                    pane=(m.light if i in (1,3) else m.glass),w=.033,
                    depth=.046,reveal=.122)
            lo = b
        p.box(lo,r,-10.307,y,z,h,m.render)

    p.box(x0,x1,-10.417,y,.083,.614,m.shade)
    slots(x0,x1,low,.298,.614,3.796)
    p.box(x0,x1,-10.307,y,3.796,6.558,m.render)
    # 门头留出原玻璃挑檐在 3.533 m 处的穿墙槽及不锈钢龙骨。
    p.box(x1,x2,-10.276,y,3.31,3.482,m.render)
    p.box(x1,x2,-10.299,y,3.582,3.671,m.render)
    slots(x1,x2,high,.352,3.671,6.448)
    p.box(x1,x2,-10.305,y,6.448,6.558,m.render)
    p.box(-10.793,x2,-11.375,y,.076,3.307,m.render)
    p.box(x1,-20.091,-10.141,-9.921,.597,3.31,m.shade)
    # 旧弧台后沿 d=-10.731。窄窗段的返面不伸到原西侧步道上。
    p.box(x0+.002,x0+.191,-10.612,-10.279,.084,7.085,m.shade)
    p.band([(x,.088,roof(x)-.085) for x in (x0+.175,-20.397)],
           -10.606,-10.293,m.shade)
    p.band([(x,6.558,roof(x)-.073) for x in (x0,x2)],-10.354,y,m.render)
    p.band([(x,roof(x)-.096,roof(x)+.046) for x in (x0-.035,x2+.045)],
           -10.631,y+.082,m.zinc,m.edge,m.shadow)
    # 后侧旧平台小屋和低门上方分别接回原屋面，屋面板有底面与封边。
    _roof_fold(p,[(-22.766,-10.55,roof(-22.766)-.088),(-20.254,-10.55,roof(-20.254)-.088),
                  (-20.24,-11.938,8.197),(-22.771,-11.938,6.669)],m)
    _roof_fold(p,[(-20.254,-10.55,roof(-20.254)-.088),(-10.252,-10.55,roof(-10.252)-.088),
                  (-10.225,-12.437,9.828),(-20.24,-11.938,8.197)],m)
    p.band([(-22.76,6.66,6.691),(-20.257,6.66,8.155)],-11.934,-11.798,m.shade)
    p.band([(-22.76,6.621,roof(-22.76)-.087),(-20.28,6.621,roof(-20.28)-.087)],
           -10.712,-10.598,m.shade)
    end = p.edge((-22.71,-11.925),(-22.71,-10.556))
    end.band([(0,6.578,6.657),(1.369,6.578,roof(-22.766)-.136)],-.069,.065,m.shade)
    p.band([(-20.244,6.605,roof(-20.244)-.087),(x2-.023,6.605,roof(x2)-.087)],
           -10.609,-10.305,m.render)
    for x in (-24.874,-23.507,-22.181,-20.86,-18.184,-15.724,-13.16,-11.271):
        base = .627 if x < x1 else 3.604
        p.box(x-.006,x+.006,y-.005,y+.004,base,roof(x)-.106,m.joint)
    for k in range(1,14):
        z = .614+k*.773
        left = max(x0+.018,x0+(z+.129-7.201)*(x2-x0)/3.865)
        if z <= 3.796:
            spans = [(x0+.016,low[0]-.297),
                     *((a+.297,b-.297) for a,b in zip(low,low[1:])),
                     (low[-1]+.297,x1-.015)]
        elif z < 6.448:
            spans = [(left,high[0]-.351),
                     *((a+.351,b-.351) for a,b in zip(high,high[1:])),
                     (high[-1]+.351,x2-.021)]
        else:
            spans = [(left,x2-.021)]
        for a,b in spans:
            if b-a>.04:
                p.box(a,b,y-.004,y+.007,z-.006,z+.006,m.joint)
    # 旧拉杆在原上窗内终止，外露部分按原轴线接到新面层的钢耳板。
    for x in (-20.461,-16.951,-14.361,-11.651):
        z = 4.81-1.27*(y+10.385)/1.843
        p.box(x-.08,x+.08,y-.026,y+.054,z-.101,z+.097,m.dark)
        p.rod((x-.092,y+.042,z-.029),(x+.092,y+.042,z-.029),.026,m.steel)
        p.rod((x,-8.547,3.568),(x,-8.547,3.672),.031,m.edge)
        p.rod((x,-8.547,3.525),(x,-8.547,3.561),.071,m.steel)
    # 照片中玻璃边缘高于深青檐板。沿旧板前缘和两侧补玻璃夹层及细包边。
    p.box(-20.868,-10.319,-8.486,-8.38,3.553,3.591,m.glass)
    for x in (-20.824,-10.349):
        p.box(x-.034,x+.034,y-.042,-8.484,3.52,3.584,m.glass)
    p.box(-20.82,-10.338,-8.394,-8.371,3.541,3.561,m.edge)


def _gallery(p, m):
    # R11 字牌的最内面 d=2.298，z=10.189。其前、后均不另加字或移牌。
    # 原竖片宽 .048，进深 .152。只续接西端及照片中沿东边贯通的窄列。
    for j in range(27):
        x = 7.787+j*.1773
        for lo,hi in ((.663,4.866),(9.987,14.271)):
            p.box(x-.024,x+.024,2.083,2.235,lo,hi,m.copper)
    for j in range(12):
        x = 24.149+j*.177
        p.box(x-.024,x+.024,2.081,2.234,4.853,9.946,m.copper)
    for z in (.511,4.841,9.922,14.111):
        p.box(7.583,12.526,1.749,2.118,z,z+.166,m.copper)
    p.box(7.582,7.69,1.89,2.247,.361,14.267,m.copper)
    # 实拍中腰板有四块侧护板、内缩灰褐面与一圈细边。跨过旧挂板，但
    # 与楼名留足高度；两侧明暗缝仅表达构件交接，不画广告或图文。
    p.box(7.587,24.008,1.819,2.319,4.933,9.981,m.iron)
    p.box(7.603,12.712,1.34,1.827,5.017,9.92,m.recess)
    p.box(12.745,24.024,1.633,1.826,6.01,9.875,m.iron)
    p.box(8.649,22.886,2.314,2.348,5.088,9.798,m.inset)
    for lo,hi in ((7.572,8.626),(22.909,24.023)):
        for i in range(4):
            z = 4.918+i*1.268
            p.box(lo,hi,2.305,2.446,z,z+1.253,m.rim)
        p.box(lo+.019,hi-.016,2.44,2.463,9.971,10.002,m.copper)
    for z in (4.923,9.814):
        p.box(8.625,22.912,2.307,2.41,z,z+.153,m.rim)
    for x in (8.653,22.879):
        p.box(x-.015,x+.015,2.336,2.369,5.086,9.807,m.iron)
    # 腰板之后是真实进深的上下层楼板、柱脚和平台，旧玻璃背衬仍在原处。
    p.box(7.734,26.352,-.054,1.747,.363,.698,m.stone)
    # 留出梯段上行的净空。平台在西段、后边梁和东段落脚处连成折线。
    p.box(7.774,16.34,.179,1.73,4.739,4.957,m.fascia)
    p.box(16.34,24.516,.18,1.047,4.738,4.952,m.fascia)
    p.box(24.516,26.15,.179,1.73,4.739,4.957,m.fascia)
    p.box(7.705,26.445,.105,1.738,9.764,10.007,m.fascia)
    p.box(7.634,26.532,-.199,1.865,13.697,13.971,m.fascia)
    for x in (7.821,15.34,24.98):
        p.box(x-.128,x+.128,1.144,1.446,.689,4.744,m.recess)
        p.box(x-.124,x+.124,1.19,1.469,4.949,9.775,m.recess)
        p.box(x-.133,x+.133,1.179,1.463,10.003,13.715,m.recess)
    for a,b in ((8.031,12.564),(12.706,15.341),(15.482,24.802),(25.124,26.157)):
        p.box(a,b,.28,1.038,.686,4.679,m.shade)
        p.box(a,b,.431,1.171,10.006,13.722,m.recess)
    p.box(7.725,12.69,-.603,.311,.688,4.743,m.shade)
    p.box(7.724,12.69,-.603,.441,10.004,13.751,m.shade)
    # 透过下层竖片可见斜梯与平台栏杆。踏距和级数由现有层间净高拟合。
    # 梯段在原背衬与格栅间，最前一排扶手 d≈1.71，不进前场。
    z0,z1 = .698,4.945
    x0,x1 = 16.489,24.522
    count = 26
    step = (x1-x0)/count
    rise = (z1-z0)/count
    p.band([(x0,z0-.171,z0),(x1,z1-.171,z1)],1.055,1.736,m.granite)
    for i in range(count):
        a = x0+i*step
        z = z0+i*rise
        p.box(a,a+step-.002,1.069,1.712,z,z+rise,m.stone)
    # 上端扶手收进原腰板后方，止在被遮住的最后一跨，避免穿出腰板。
    _guard(p,m,x0,x0+19*step,1.681,z0+.085,z0+19*rise+.085,.961)
    _guard(p,m,7.835,16.437,1.681,z0,z0)
    _guard(p,m,7.834,26.114,1.715,10.007,10.007)
    # 楼梯西口与大阶侧墙之间有三道短阶。仅在建筑内侧空带落位，
    # 将最高一级接到格栅下的平台。前沿距盆栽和既有步道均留空。
    p.box(4.849,7.734,-.649,1.987,.358,.698,m.stone)
    for i in range(3):
        d = 1.987+i*.339
        h = .698-i*(.698-.366)/3.
        p.box(4.861,7.578,d,d+.339,.36,h-.024,m.granite)
        p.box(4.856,7.58,d+.004,d+.36,h-.024,h,m.stone)
    p.box(4.853,7.713,-.69,-.118,.677,3.494,m.recess)
    p.box(4.857,7.712,-.127,-.043,3.426,3.622,m.granite)
    p.box(4.852,7.746,-.681,.376,3.619,3.858,m.stone)
    p.box(5.116,7.575,-.596,.341,3.843,9.342,m.render)
    for i in range(5):
        z = 4.07+i*1.038
        p.box(5.121,7.565,.337,.35,z-.007,z+.007,m.joint)
    # 石墙边的斜板底从右侧廊口返向大阶高平台，压到侧墙外，不进入踏步。
    side = p.edge((0,0),(0,1))
    side.band([(.334,3.511,3.859),(2.247,2.776,3.125)],-4.881,-4.319,m.fascia)
    side.band([(.322,3.463,3.511),(2.247,2.727,2.776)],-4.867,-4.324,m.granite)
    side.band([(.348,.376,3.459),(2.199,.376,2.764)],-4.408,-4.281,m.recess)
    # 竖片西端之内的侧向平台，墙端挡板接住后墙和格栅的转折。
    p.box(7.706,7.839,-.568,1.716,10.105,13.69,m.shade)
    p.box(7.706,7.839,-.565,1.704,.697,4.729,m.shade)
    # 东端照片可辨两段向内折返的平台端部及栏杆。
    east = p.edge((26.501,1.767),(26.501,0))
    for z in (4.926,9.997):
        east.box(-.014,1.591,-.485,.086,z-.213,z,m.granite)
        _guard(east,m,.083,1.49,.015,z,z,h=.971,spacing=.742)
    east.box(-.067,1.747,-.111,.043,13.704,13.966,m.fascia)


def _wing(p, m):
    # 校方白天远景可见格栅右边有较低的两层浅黄附翼和三处窗洞。
    # 沿原有墙面轴线作浅进深的窗间墙与翼檐，右端不另设出入口。
    f = p.edge((26.624,.178),(39.622,.695))
    w = hypot(12.998,.517)
    f.box(0,w,-.177,.238,.061,.547,m.granite)
    f.box(0,w,-.175,.211,.547,1.425,m.render)
    for z,h,openings in ((1.425,2.793,((1.143,2.631),)),
                         (5.513,6.926,((1.143,2.631),(3.525,4.567)))):
        left = 0
        for a,b in openings:
            f.box(left,a,-.173,.211,z,h,m.render)
            _window(f,m,a+.035,b-.035,z+.035,h-.035,.086,2,
                    (z+.89,),m.edge,(m.glass,m.light),w=.039,depth=.073,reveal=.125)
            left = b
        f.box(left,w,-.172,.211,z,h,m.render)
    f.box(0,w,-.174,.211,2.793,5.513,m.render)
    f.box(0,w,-.175,.211,6.926,8.938,m.render)
    f.box(-.017,w+.013,-.119,.416,8.922,9.082,m.shade)
    f.box(-.038,w+.033,-.129,.463,9.076,9.16,m.zinc)
    for i in range(8):
        z = .96+i*1.038
        if 1.425<z<2.793 or 5.513<z<6.926:
            continue
        f.box(.036,w-.015,.207,.218,z-.006,z+.006,m.joint)
    for i in range(1,8):
        x = w*i/8
        if 1.143<x<2.631 or 3.525<x<4.567:
            continue
        f.box(x-.006,x+.006,.204,.215,.552,8.92,m.joint)



def _river(p, m):
    # 河畔坐席实拍能看到白框、上下横档、窄通风扇和层间实体带。
    # 世界坐标沿 build[64] 的 10、11、13、14、16、17 边反向取点。
    # 特意留出侧墙、折角和贴近树干的短边。窗洞没有切入老壳。
    runs = (
        ((235.02,165.68),(227.19,162.13),(.72,3.55),6),
        ((243.70,167.71),(235.02,165.68),(.72,3.55,4.69,7.49),6),
        ((256.80,174.15),(245.75,173.29),(.72,3.55,4.69,7.59),8),
        ((268.20,172.80),(256.80,174.15),(.72,3.55,4.69,7.59),8),
        ((284.02,174.48),(271.77,177.53),(.72,3.55,4.69,7.59,8.87,11.64),10),
        ((297.12,168.05),(284.02,174.48),(.72,3.55,4.69,7.59,8.87,11.64),10),
    )
    for j,(a,b,levels,n) in enumerate(runs):
        w = hypot(b[0]-a[0],b[1]-a[1])
        f = _Frame(p.g,a,atan2(b[1]-a[1],b[0]-a[0]))
        x0 = (.616,.391,.683,.317,.844,.423)[j]
        x1 = w-(.657,.62,.334,.68,.417,1.355)[j]
        f.box(x0-.138,x1+.141,-.018,.164,.145,.618,m.stone)
        f.box(x0-.142,x1+.145,-.014,.232,.616,.724,m.granite)
        # 宽度随原折面变化。窗芯按玻璃与金属框的两级深度布置。
        for k,(bottom,top) in enumerate(zip(levels[::2],levels[1::2])):
            if k:
                f.box(x0-.13,x1+.133,-.017,.167,levels[2*k-1]+.038,bottom-.097,m.fascia)
                f.box(x0-.148,x1+.15,-.019,.238,bottom-.098,bottom+.004,m.white)
            for x in (x0-.065,x1+.065):
                f.box(x-.066,x+.066,-.021,.191,bottom+.001,top+.058,m.white)
            f.box(x0-.141,x1+.141,-.018,.211,top-.009,top+.073,m.edge)
            if k == 0:
                panes = (m.glass,m.glass,m.light,m.glass,m.glass,m.light)
            else:
                panes = (m.light,m.glass,m.light,m.light,m.glass)
            # 两侧有效开间保留通长明玻，局部双竖梃围合上悬扇。
            _window(f,m,x0,x1,bottom,top,.139,n,(bottom+.579,top-.574),
                    m.edge,panes,w=.054,depth=.104)
            step = (x1-x0-.054)/n
            for i in range(1,n,3):
                x = x0+.054+step*i
                r = x+step-.054
                f.box(x+.012,r-.012,.109,.155,top-.504,top-.474,m.white)
                f.box(x+.012,r-.012,.108,.152,top-.096,top-.068,m.white)
                for u in (x+.026,r-.026):
                    f.box(u-.014,u+.014,.058,.153,top-.474,top-.096,m.white)
            # 窗下滴水口压住石质窗台外沿。
            f.box(x0-.14,x1+.14,.22,.245,bottom-.055,bottom-.017,m.edge)
        # 上缘小挑口沿既有建筑折线分别收头，不越过转折点。
        f.box(x0-.15,x1+.15,-.022,.278,levels[-1]+.071,levels[-1]+.193,m.white)
        f.box(x0-.155,x1+.156,.247,.291,levels[-1]+.188,levels[-1]+.226,m.zinc)



def decorate(s):
    label = _TAG+'夏雨厅双层门廊、折阶石栏与河侧窄窗'
    objects = getattr(s,'objects',None)
    if hasattr(objects,'get') and objects.get(label) is not None:
        return
    c = col(s,'R12·xia·夏雨厅')
    m = _Palette()
    g = Craft()
    p = _Frame(g)
    lowered = _refit_corner(s)
    _wall(p,m,lowered)
    _entrance(p,m)
    _stair(p,m)
    _low(p,m)
    _gallery(p,m)
    _wing(p,m)
    _river(p,m)
    corner = '东南角按实拍降檐。' if lowered else '未匹配可独立修改的楼壳，东南角保留原檐。'
    g.save(c,label,'闵行校区夏雨厅。依据校方实拍和原有门槛拟合。'+corner+
           '详见 qa/r12_xia/sources.md。')
