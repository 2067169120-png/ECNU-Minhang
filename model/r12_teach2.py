"""闵行二教 · 西山墙、南向教室与圆场门廊。米制，保留 R11 的门、字、栏杆及遮阳。"""
from studio import *
from types import SimpleNamespace

_PREFIX = 'R12·teach2·'
_GROUP = _PREFIX + '第二教学楼'
# build[29] 的三段外墙。坐标已做 y -> -y；站在室外看楼，u 向右，d 朝室外。
_WEST = ((82.73, -63.40), (95.52, -79.62))
_SOUTH = (_WEST[1], (160.10, -36.36))
_TURN = (_SOUTH[1], (181.52, -29.36))
_PITCH = 3.1829304
_FIRST = .700562
_WIDTH = 3.121803
_STEP = 4.08


class _Wall:
    def __init__(self, g, edge):
        self.g = g
        self.x, self.y = edge[0][:2]
        dx, dy = edge[1][0] - self.x, edge[1][1] - self.y
        self.length = hypot(dx, dy)
        self.cs, self.sn = dx / self.length, dy / self.length
        self.angle = atan2(dy, dx)

    def pt(self, u, d, z):
        return (self.x + u*self.cs + d*self.sn,
                self.y + u*self.sn - d*self.cs, z)

    def block(self, l, r, a, d, b, t, m):
        self.g.box(self.pt((l+r)/2, (a+d)/2, b), r-l, d-a, t-b, self.angle, m)

    def face(self, pts, m):
        self.g.face([self.pt(*p) for p in pts], m)

    def beam(self, p, q, w, h, m):
        self.g.beam(self.pt(*p), self.pt(*q), w, h, m)


def _palette():
    def make(label, color, rough=.6, metal=0., grain=0.):
        return mat(_PREFIX+label, color, rough, metal, grain=grain)
    return SimpleNamespace(
        clay=tuple(make(t, c, .72, grain=14.) for t, c in
                   (('陶红面砖', 'ae5544'), ('绛红面砖', 'a75142'), ('暖红面砖', 'b45c49'))),
        grout=make('陶红凹缝', '784039', .82),
        return_red=make('陶板深色侧口', '8d473b', .73, grain=12.),
        white=make('暖白折板', 'e7e6de', .41, .18),
        edge=make('浅灰折边', 'aeb7b6', .38, .40),
        reveal=make('门套灰白石材', 'd5d2c9', .59, grain=20.),
        dark=make('窗框石墨灰', '384649', .35, .55),
        metal=make('灰铝合金压盖', '798788', .31, .62),
        seal=make('窗框胶槽', '202c2e', .61, .14),
        vent=make('开启扇玻璃', '4b696f', .15, .43),
        glass=tuple(make('西窗玻璃'+t, c, .152, .47) for t, c in
                    (('深青', '314d54'), ('青灰', '3e5b64'), ('湖青', '496771'),
                     ('天青', '57747e'), ('浅青', '65838e'))),
        apron=make('西窗层间背板', '334b54', .30, .34),
        base=make('深灰石材托边', '726f69', .68, grain=18.))


def _tiles(w, m, l, r, a, d, b, t, nx, ny, phase=0):
    """实体衬板 + 内收倒边。砖面四边落在衬板上，缝里透出衬板本色。"""
    bed = d-.013
    w.block(l, r, a, bed, b, t, m.grout)
    dx, dz = (r-l)/nx, (t-b)/ny
    for row in range(ny):
        for j in range(nx):
            x, z = l+dx*j, b+dz*row
            def ring(v, gap):
                return ((x+gap, v, z+gap), (x+dx-gap, v, z+gap),
                        (x+dx-gap, v, z+dz-gap), (x+gap, v, z+dz-gap))
            outer = ring(bed, .005)
            front = ring(d, .009)
            k = (j*7+row*11+phase*3+j*row) % 13
            tile = m.clay[1 if k in (2, 6) else 2 if k in (1, 9) else 0]
            w.face(front, tile)
            for h in range(4):
                w.face((outer[h-1], outer[h], front[h], front[h-1]), tile)


def _west_end(g, m):
    # 隔河与俯瞰两图均见偏南的大玻璃面。原窄窗最外点 d=.444。
    # 旧面全部保留作暗衬；下托、上托和两侧封口从原墙接到新框。
    w = _Wall(g, _WEST)
    L = w.length
    w.block(-.030, L+.030, .459, .505, .518, 20.481, m.seal)
    w.block(.002, L-.002, .130, .479, .522, .645, m.base)
    w.block(.004, L-.004, .241, .480, 20.314, 20.481, m.return_red)
    w.block(.004, L-.004, .163, .242, 20.315, 20.406, m.return_red)
    for x in (0., L):
        w.block(x-.028, x+.028, .102, .474, .526, 20.404, m.return_red)
        w.block(x-.028, x+.028, .242, .474, 20.404, 20.481, m.return_red)
    w.block(-.024, L+.024, .499, .920, .523, .770, m.base)
    w.block(-.042, L+.042, .242, .952, 20.481, 20.536, m.edge)
    # 外框两边不对称。将通长顶带与竖边的水平砖缝对齐。
    left, right, top = 5.47, 18.36, 18.36
    _tiles(w, m, -.023, left, .503, .925, .770, top, 5, 25)
    _tiles(w, m, right, L+.023, .503, .925, .770, top, 2, 25, 2)
    _tiles(w, m, -.023, L+.023, .503, .925, top, 20.481, 19, 3, 3)
    # 南侧亮边折入窗洞，北边暗口。窗面内退 38 厘米。
    u, v, low, high = left+.090, right-.221, .866, top-.247
    w.block(left, u, .500, .873, .770, high, m.return_red)
    w.block(v, right, .496, .961, .770, high, m.white)
    w.block(left, right, .496, .961, high, top, m.white)
    w.block(left, right, .914, .980, high, high+.052, m.edge)
    w.block(u, v, .499, .816, .770, low, m.edge)
    w.block(u, v, .501, .539, low, high, m.seal)
    # 以原楼层线分组，玻璃倒影交给真实环境，不把照片上的斜纹画成构件。
    cols = 11
    pitch = (v-u)/cols
    heights = [low]
    for j in range(1, 5):
        mid = _STEP*j
        bottom = heights[-1]
        heights += [bottom+(mid-.20-bottom)*k/3 for k in (1, 2, 3)]
        heights.append(mid+.20)
    heights += [(heights[-1]+high)/2, high]
    for i in range(cols):
        a, b = u+i*pitch, u+(i+1)*pitch
        for j, (z0, z1) in enumerate(zip(heights, heights[1:])):
            shade = min(4, max(0, (j+1)//4 + (1 if i in (3, 4, 8) else 0)
                               - (1 if i in (0, 10) else 0)))
            ma = m.apron if j%4 == 3 else m.glass[shade]
            w.face(((a,.545,z0), (b,.545,z0), (b,.545,z1), (a,.545,z1)), ma)
    for i in range(cols+1):
        x = u+i*pitch
        a, b = max(u,x-.038), min(v,x+.038)
        w.block(a,b,.536,.659,low,high,m.dark)
        w.block(a+.007,b-.007,.656,.679,low+.004,high-.004,m.metal)
    for j, z in enumerate(heights):
        a,b = max(low,z-.032), min(high,z+.032)
        w.block(u,v,.534,.608,a,b,m.dark)
        if j and j%4==0:
            w.block(u+.002,v-.002,.606,.627,a+.004,b-.004,m.metal)

def _sash(w, m, l, r, z, h, hand, travel, hinge=.221):
    # 薄框侧悬窗。铰接边靠原竖梃，扇下撑杆收回原框，不碰上亮窗。
    x0, x1 = (l,r) if hand>0 else (r,l)
    d0, d1 = hinge, hinge+travel
    x1 = x0 + hand*sqrt((x1-x0)**2-travel**2)
    corners = sorted(((x0,d0),(x1,d1)))
    left, right = corners[0], corners[1]
    span = hypot(x1-x0,d1-d0)
    c = _Wall(w.g, (w.pt(*left,0), w.pt(*right,0)))
    c.block(.023,span-.023,-.013,.010,z+.051,z+h-.051,m.vent)
    for x in (0.,span):
        c.block(x-.024,x+.024,-.031,.039,z,z+h,m.metal)
    for zz in (z,z+h-.054):
        c.block(.024,span-.024,-.031,.039,zz,zz+.054,m.metal)
    for zz in (z+.082,z+h-.164):
        w.block(x0-.018,x0+.018,.151,d0-.012,zz,zz+.082,m.dark)
    for zz in (z+.034,z+h-.034):
        w.beam((x0,.154,zz),
               (x0+.68*(x1-x0),d0+.68*travel-.023,zz),.016,.020,m.dark)


def _south(g, m):
    w = _Wall(g, _SOUTH)
    # 连续段止于旧楼梯厅、门上竖框及右端白肋。底层去掉门洞四跨。
    groups = ((.664,32.329,30), (39.039,45.109,6),
              (45.397,48.399,3), (48.580,51.580,3),
              (51.763,54.763,3), (54.946,57.841,3), (58.084,76.574,18))
    for k in range(5):
        z = k*_STEP
        for index, (l,r,n) in enumerate(groups):
            above = 2<=index<=5
            if above and not k:
                continue
            # 首两层以陶红实墙承接短挑台，上三层露出原白裙板。
            # 跨雨篷的一小段退出钢索锚座，不包覆檐口。
            b = (.518 if not k else z-.365)
            t = z+(1.446 if k<2 else .926)
            if k==1 and above:
                b,t = 4.313,5.008
            if k==1 and index in (1,6):
                # 玻璃雨篷比四跨门洞更宽，端梁分别到 u=44.942 和 58.259。
                x = r-(r-l)/n if index==1 else l+(r-l)/n
                a,c = (x,r) if index==1 else (l,x)
                _tiles(w,m,a,c,.368,.402,4.240,t,1,2,index)
                w.block(a+.002,c-.002,.168,.373,4.243,4.267,m.return_red)
                w.block(a+.004,c-.004,.331,.374,t-.028,t-.006,m.return_red)
                w.block(a+.002,c-.002,.364,.416,t-.004,t+.012,m.edge)
                l,r = (l,x) if index==1 else (x,r)
                n -= 1
            # 挂板避开旧嵌缝与层中白线，背面只在上下两道窄托边处回接。
            over_entry = k==1 and above
            back = .275 if over_entry else .368
            _tiles(w,m,l,r,back,.402,b,t,n,1 if not k or over_entry else 2,index+k)
            w.block(l+.002,r-.002,.240 if k and not over_entry else .168,back+.005,
                    b+.002,b+.024,m.return_red)
            tail = .331 if k<2 and not over_entry else .168
            w.block(l+.004,r-.004,tail,back+.006,t-.028,t-.006,m.return_red)
            if not over_entry:
                w.block(l+.002,r-.002,.364,.416,t-.004,t+.012,m.edge if k<2 else m.white)
        # 窗间红条收进同宽铝合金拼框。保留 10/11 跨的竖窗和门上浅色格。
        for idx in (*range(1,10),13,*range(19,24)):
            x = _FIRST + idx*_PITCH - (_PITCH-_WIDTH)*.5
            w.block(x-.135,x+.135,.209,.269,z+1.647,z+3.409,m.dark)
            w.block(x-.046,x+.046,.267,.306,z+1.661,z+3.402,m.metal)
        # 贯通上下口，避免每一小跨像单独窗盒，端部在突出构件前收口。
        for i,(l,r,n) in enumerate(groups):
            if 2<=i<=5 and not k:
                continue
            if i==0:
                l = 1.465
            runs = ((l,72.06),(72.34,r)) if i==6 else ((l,r),)
            for a,b in runs:
                w.block(a,b,.169,.274,z+1.644,z+1.699,m.metal)
                w.block(a,b,.183,.271,z+3.357,z+3.413,m.dark)
                if k in (0,4):
                    w.block(a,b,.282,.442,z+3.440,z+3.543,m.white)
        # 玻璃竖带两幅之间存在一道裸露红墙隙。以竖梃和层间背板封住。
        x = _FIRST + 11*_PITCH - (_PITCH-_WIDTH)*.5
        w.block(x-.032,x+.032,.017,.285,.521+z if not k else z+.036,
                z+4.066,m.dark)
        w.block(x-.025,x+.025,.283,.361,.524+z if not k else z+.039,
                z+4.063,m.metal)
        w.block(32.677,38.684,.346,.393,z+3.974,z+4.076,m.apron)
    # 仅选未被原上悬窗和落水管占据的跨。中扇开启，仍使用原玻璃作暗衬。
    for k, bays in enumerate(((4,8,12,19,21),(2,5,13,16,20),
                              (3,7,8,15,19),(4,9,14,18,20),(6,12,17,20))):
        for j in bays:
            mid = _FIRST+j*_PITCH+_WIDTH*.5
            _sash(w,m,mid-.506,mid+.506,k*_STEP+1.716,1.231,
                  1 if (k+j)%2 else -1,(.224,.344,.283)[(j+2*k)%3])
    # 原纵向白肋之后的窄段一直收到折翼；旧端头线脚保留在背面。
    other = _Wall(g, _TURN)
    inset = _fold(w,other)
    _tiles(w,m,77.218,w.length-inset-.005,.130,.360,.522,20.130,1,28,2)


def _fold(a, b):
    return .360*(a.sn*b.cs-a.cs*b.sn)/(1+a.sn*b.sn+a.cs*b.cs)


def _east_turn(g, m):
    w = _Wall(g, _TURN)
    # 相邻立面并非正交。折角内侧的两面相交，按等距角平分线对缝。
    a = _Wall(g, _SOUTH)
    offset = _fold(a,w)
    for i in range(5):
        z = i*_STEP
        b = .523 if i==0 else z-.334
        t = z+(1.228 if i<2 else .766)
        _tiles(w,m,1.407,20.877,.310,.347,b,t,18,1 if i==0 else 2,i)
        w.block(1.447,20.855,.018,.314,b+.004,b+.026,m.return_red)
        w.block(1.510,20.787,.304 if i<2 else .018,.314,t-.024,t-.003,m.return_red)
        w.block(1.433,20.864,.400,.534,z+3.620,z+3.752,m.white)
        w.block(1.434,20.863,.524,.564,z+3.606,z+3.666,m.edge)
        w.block(1.520,20.780,.134,.215,z+3.476,z+3.524,m.metal)
    _tiles(w,m,offset+.006,1.405,.127,.360,.522,20.130,1,28,1)
    _tiles(w,m,20.884,w.length-.205,.130,.301,.522,20.130,2,28,3)
    for k,j in ((0,3),(0,12),(1,9),(2,6),(3,15),(4,4)):
        step = (w.length-1.745-1.508)/18
        l = 1.508+step*j
        _sash(w,m,l,l+step,k*_STEP+1.482,1.585,1 if j%2 else -1,.303,.273)

def _porch(g, m):
    w = _Wall(g, _SOUTH)
    # 门内退 d=-2.35；天花下皮 3.971。封住原上部墙片穿过吊顶后
    # 在门上露出的底边。门侧保持 7.46 米玻璃宽度，原壁灯完整外露。
    w.block(47.863,55.337,-.106,.242,3.685,3.737,m.reveal)
    w.block(47.866,55.334,.202,.249,3.737,3.957,m.reveal)
    w.block(47.869,55.331,-.106,-.042,3.737,3.966,m.reveal)
    w.block(47.867,55.333,.240,.264,3.700,3.745,m.edge)
    w.block(47.867,55.333,.178,.218,3.952,3.973,m.dark)
    for side in (-1,1):
        # 墙面分格止于门侧和两座原雨篷支承，不向通道落柱。
        x = 51.6 + side*4.22
        w.block(x-.134,x+.134,.184,.240,2.258,2.790,m.dark)
        a,b = (47.048,47.863) if side==-1 else (55.337,56.152)
        for level, (z0,z1) in enumerate(((.748,1.581),(1.601,2.443),
                                         (2.470,3.307),(3.339,3.951))):
            if level==1:
                z1=2.248
            if level==2:
                z0=2.800
            w.block(a,b,.178,.222,z0,z1,m.reveal)
        for start,end in ((a,x-.137),(x+.137,b)):
            w.block(start,end,.176,.222,2.248,2.800,m.reveal)
        # 两侧立柱退距不同，左侧保留无障碍通道净高和净宽。
        center = 51.6+side*5.074
        front = 2.374 if side<0 else 1.795
        u,v = center-.455,center+.455
        _tiles(w,m,u,v,front+.005,front+.084,.802,3.801,2,5,side)
        # 灰色压脚咬住旧柱肋，外缘同新陶板齐平，坡道侧退在扶手之外。
        w.block(u+.004,v-.004,front-.047,front+.090,.733,.802,m.base)
        w.block(u-.010,v+.010,front-.023,front+.080,3.801,3.825,m.edge)
        for lo,hi in ((u-.021,u),(v,v+.021)):
            w.block(lo,hi,front-.233,front+.082,.787,3.801,m.return_red)
        # 原柱面银灰肋的顶端与下部横向托件。
        for z in (.821,3.740):
            w.block(u+.004,v-.004,front-.061,front+.011,z,z+.044,m.dark)
        if side>0:
            # 右侧整块黑色柱侧面做陶红回折，左侧为原坡道开口。
            for a,b in ((u-.057,u+.010),(v-.010,v+.057)):
                for j in range(5):
                    z=.732+.614*j
                    w.block(a,b,.218,front-.232,z+.005,z+.610,m.clay[j%3])
        # 柱帽接向雨篷边梁，止于既有字牌背面，玻璃仍可从上面观察。
        w.block(center-.178,center+.178,front+.033,3.410,3.724,3.824,m.edge)
        w.block(center-.145,center+.145,front+.084,3.411,3.822,3.995,m.white)
    # 利用原十等分玻璃压条位置，内侧槽钢连到门楣，不加照明或文字。
    w.block(45.028,58.172,3.303,3.410,3.575,3.703,m.edge)
    w.block(45.028,58.172,3.270,3.409,3.560,3.587,m.white)
    for i in range(2,9):
        x = 51.6+(i-5)*1.3212
        w.block(x-.044,x+.044,1.552,3.408,3.928,4.007,m.white)
        w.block(x-.025,x+.025,1.557,3.407,3.904,3.928,m.metal)
    # 雨篷外侧的两条薄边在原有端梁下返，终点在牌匾两旁。
    for x in (44.994,58.206):
        w.block(x-.051,x+.051,.189,3.405,3.829,4.005,m.edge)
        w.block(x-.066,x+.066,.191,3.408,3.807,3.840,m.white)


def decorate(s):
    """只挂接独立网格；可在同一场景重复调用。"""
    batches = (
        ('西山墙陶红框与大窗', _west_end, '校方樱桃河实拍与书塔航拍对位。框宽、玻璃分格推演。'),
        ('南翼横窗与层间陶板', _south, '沿原二十四跨窗台和遮阳放样，低层红墙及开启扇按东组照片推演。'),
        ('圆场东折翼', _east_turn, '以原轮廓第十七边和连窗高程为准，分带与南翼呼应。'),
        ('圆场门廊柱面与檐下', _porch, '保留原雨篷、门与坡阶位置，门楣收口及柱面为构造推演。'),
    )
    target = col(s, _GROUP)
    m = _palette()
    for name, build, basis in batches:
        if s.objects.get(_PREFIX+name) is not None:
            continue
        g = Craft()
        build(g, m)
        g.save(target, _PREFIX+name, basis)
