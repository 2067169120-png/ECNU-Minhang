"""闵行大学生活动中心。沿用 build[39] 的世界轮廓及 R11 的三个门位。
屋顶边界、坡面和窗高从 R11 导出三角面量取。见 qa/r12_act/sources.md。
"""
from studio import *
from math import atan2, cos, sin, hypot, pi
from types import SimpleNamespace

_TAG = 'R12·act·'
_FIRST = '花园木台与错列坐阶'
_RIVER = ((89.48, 269.47), (174.51, 197.09))
_BRIDGE = ((174.51, 197.09), (230.34, 221.56))
_NORTH = ((193.46, 284.75), (169.39, 271.50))


class _Bay:
    """局部 x 沿楼面向右，d 为室外方向，z 是绝对标高。"""
    def __init__(self, g, axis):
        self.g = g
        (self.x, self.y), (u, v) = axis
        self.az = atan2(v-self.y, u-self.x)
        self.c, self.s = cos(self.az), sin(self.az)

    def at(self, x, d, z):
        return (self.x+self.c*x+self.s*d, self.y+self.s*x-self.c*d, z)

    def box(self, l, r, back, front, low, high, matl):
        if min(r-l, front-back, high-low) < .0007:
            raise ValueError(('大活构件尺寸', l, r, back, front, low, high))
        self.g.box(self.at((l+r)/2, (back+front)/2, low),
                   r-l, front-back, high-low, self.az, matl)

    def bar(self, a, b, w, h, m):
        self.g.beam(self.at(*a), self.at(*b), w, h, m)

    def prism(self, corners, bottom, top, side, cap=None):
        # 局部进深指向室外。把四边形在世界平面排成逆时针。
        pts = list(corners)
        if sum(x*v-u*y for (x,y),(u,v) in zip(pts, pts[1:]+pts[:1])) > 0:
            pts.reverse()
        lo = [self.at(x,d,bottom(x,d)) for x,d in pts]
        hi = [self.at(x,d,top(x,d)) for x,d in pts]
        if min(b[2]-a[2] for a,b in zip(lo,hi)) < .0006:
            raise ValueError('大学生活动中心台面倒置')
        self.g.face(lo[::-1], side)
        self.g.face(hi, cap or side)
        for j in range(len(pts)):
            self.g.face((lo[j-1], lo[j], hi[j], hi[j-1]), side)


def _palette():
    def paint(label, colr, rough=.58, metal=.0, grain=.0):
        return mat(_TAG+label, colr, rough, metal, grain=grain)
    return SimpleNamespace(
        pale=paint('米白石材', 'd5d2c6', .74, grain=7.5),
        stone=paint('浅灰台壁', 'bcbab2', .72, grain=10.),
        cap=paint('磨面压石', 'e5e2da', .56, grain=9.),
        joint=paint('深灰嵌缝', '5b5954', .78),
        walnut=paint('红褐木板', '984d37', .61, grain=6.),
        dark=paint('木台阴缝', '64372d', .68),
        wood=paint('暖色木板', 'ac5f43', .55, grain=5.),
        copper=paint('深木色立面', '804636', .57, grain=5.),
        moss=paint('深绿地被', '4e643a', .87, grain=4.),
        sedge=paint('屋顶浅草', '9b985b', .89, grain=6.),
        gold=paint('秋色草带', 'b5a06b', .86, grain=7.),
        border=paint('草带褐缘', '756145', .84),
        chalk=paint('暖白楼层带', 'f0ede4', .42, .14),
        shell=paint('藕粉窗间板', 'dfbfae', .72, grain=5.),
        rose=paint('窗洞浅褐侧板', 'b98f7f', .69),
        teal=paint('青绿窗框', '355d60', .31, .45),
        pin=paint('浅青压条', '85a6a3', .35, .48),
        steel=paint('金属折边', 'afb9b7', .32, .57),
        shade=paint('门廊暗边', '293e40', .41, .3),
        blue=paint('青绿釉面玻璃', '527978', .19, .35),
        deep=paint('深青背衬玻璃', '345a60', .20, .34),
        light=paint('映天玻璃', '709390', .22, .3),
    )


def _save(c, g, label, desc):
    ob = g.save(c, _TAG+label, desc)
    ob['建筑'] = '大学生活动中心'
    return len(g.f)


def _seat(p, x, d, width, z, m, depth=.53):
    """照片中坐阶只有短边灰石和深红色座面。"""
    b = p.box
    l, r = d-width/2, d+width/2
    b(x, x+depth, l, r, z-.012, z+.177, m.dark)
    for i in range(4):
        a = x+i*depth/4
        b(a+.004, a+depth/4-.004, l+.012, r-.012, z+.176, z+.223, m.walnut)
    for u in (l-.136, r):
        b(x-.017, x+depth+.012, u, u+.136, z-.014, z+.225, m.pale)


def _deck(p, m, corners, zones, step=.225):
    # 四角按 左后、左前、右后、右前 给出。旧木台上方做水平抬面，
    # 下支承顺现有斜面，外沿与台阶之间仍留原两道边梯。
    a,b,c,d = corners
    def lerp(u,v,k):
        return tuple(x+(y-x)*k for x,y in zip(u,v))
    def xy(f,t):
        return lerp(lerp(a,c,f),lerp(b,d,f),t)[:2]
    def plane(x,y):
        ux,uy,uz = (c[j]-a[j] for j in range(3))
        vx,vy,vz = (b[j]-a[j] for j in range(3))
        return a[2]+((uz*vy-vz*uy)*(x-a[0])+(vz*ux-uz*vx)*(y-a[1]))/(ux*vy-vx*uy)
    # 原台身仅厚约 .267 m，局部下方与台阶脱开。收进约 6 cm 的托壁
    # 退在旧侧板后；下缘埋入原踏步，未向两侧可步行区域延伸。
    reach = 1.48 if a[0]>70 else (.97 if a[0]>39 else .63)
    for u,v,i,j in ((.008,.032,.009,.991),(.968,.992,.009,.991),
                    (.032,.968,.009,.029),(.032,.968,.971,.991)):
        p.prism((xy(u,i),xy(v,i),xy(v,j),xy(u,j)),
                lambda x,y:plane(x,y)-reach,lambda x,y:plane(x,y)-.237,m.stone)
    for left,right,z in zones:
        def rect(f0,f1,t0,t1):
            return (xy(f0,t0),xy(f1,t0),xy(f1,t1),xy(f0,t1))
        p.prism(rect(left,right,0,1), lambda x,y: plane(x,y)-.047,
                lambda x,y:z-.066,m.stone,m.dark)
        # 侧向收边用一条连续压石，端头衔接，板间仅露出暗底。
        for lo,hi in ((0.,.023),(.977,1.)):
            p.prism(rect(left,right,lo,hi), lambda x,y:z-.066,
                    lambda x,y:z+.018,m.pale,m.cap)
        length = (right-left)*hypot(c[0]-a[0],c[1]-a[1])
        n = max(3, round(length/step))
        pitch = (right-left)/n
        for j in range(n):
            f = left+j*pitch
            p.prism(rect(f+pitch*.018, f+pitch*.982, .023, .977),
                    lambda x,y:z-.066, lambda x,y:z, m.dark,
                    m.wood if j%7 in (0,4) else m.walnut)
        # 沿两边作有厚度的侧墙。高处后缘接上一级踏面。
        for lo,hi in ((.003,.018),(.982,.997)):
            p.prism(rect(left+.0009,right-.0009,lo,hi),
                    lambda x,y:z+.018, lambda x,y:z+.174, m.pale,m.cap)
        # 横向板缝按侧墙实际高度截断。
        u, v = xy(left,0.),xy(left,1.)
        for j in range(1,7):
            x,y=lerp(u,v,j/7)
            z0=plane(x,y)+.028
            if z0 < z-.127:
                p.box(x-.008,x+.003,y-.007,y+.007,z0,z-.083,m.joint)


def _terraces(c,m):
    g = Craft()
    p = _Bay(g,_RIVER)
    # 来自 obj_157、155、151 的 304 号红褐木面四角与原 306 号突条上界。
    _deck(p,m, ((5.544,-14.272,1.389),(6.239,-4.357,1.454),
                (13.067,-13.932,2.001),(13.533,-4.488,2.047)),
          ((0.,1.,2.309),))
    _deck(p,m, ((24.556,-16.350,3.294),(24.782,-4.914,3.331),
                (32.909,-16.346,4.211),(33.048,-4.798,4.239)),
          ((0.,1.,4.419),))
    _deck(p,m, ((75.005,-17.759,9.841),(73.532,-3.743,9.638),
                (90.004,-16.607,12.122),(88.011,-3.431,11.839)),
          ((0.,.265,10.754),(.265,.695,11.737),(.695,1.,12.289)),.254)
    s = _Bay(g,_BRIDGE)
    _deck(s,m, ((40.548,-12.527,11.555),(39.788,-5.933,11.607),
                (56.014,-12.611,10.671),(55.202,-5.956,10.725)),
          ((0.,.738,11.792),(.738,1.,11.174)),.265)
    # 低台前错开的三条长坐阶，各自立于 148 号网格实有水平踏面上。
    for x,d,w,z in ((2.592,-8.54,6.61,.610),(3.791,-9.62,6.92,.753),
                    (4.972,-8.51,6.36,.897)):
        # 原踏鼻斜跨梯面而非正交；沿其偏角放置，四角都落在同一踏步。
        origin=p.at(x+.061*d,d,0)
        end=p.at(x+.061*d+1,d-.061,0)
        _seat(_Bay(g,(origin[:2],end[:2])),0.,0.,w,z,m,.49)
    # 木台近内庭一侧的短坐阶，留出台心和两侧纵向通行口。
    for x,d,w,z in ((6.84,-12.34,2.25,2.309),(25.49,-14.54,2.29,4.419),
                    (80.63,-15.08,2.32,11.737),(84.02,-15.08,2.32,11.737)):
        _seat(p,x,d,w,z,m,.66)
    for x,d in ((42.14,-10.67),(46.32,-8.13)):
        _seat(s,x,d,2.32,11.792,m,.74)
    return _save(c,g,_FIRST,'校方闵行大活天台实景及正俯照片。依原四组木面落水平平台，阶数与座面细部推演。')


def _ribbon(p, path, height, low, high, side, top):
    """沿一条变宽曲线铺连续色带。首尾封闭，相邻截面没有重叠端盖。"""
    def cross(x,d,w):
        return [p.at(x,v,height(x,v)+z) for v,z in
                ((d-w,low),(d+w,low),(d+w,high),(d-w,high))]
    prev = cross(*path[0])
    p.g.face(prev,side)
    for pt in path[1:]:
        nxt = cross(*pt)
        for j in range(4):
            p.g.face((prev[j-1],nxt[j-1],nxt[j],prev[j]),top if j==3 else side)
        prev=nxt
    p.g.face(prev[::-1],side)


def _gardens(c,m):
    g=Craft()
    # 原植池顶面截取的三点平面。路径均留在原花池内，不改树和现有撒点。
    beds = (
        (_RIVER,(17.080,-4.609,2.571),.1314,.0019,17.43,22.34,-8.63,3.32,0.),
        (_RIVER,(35.485,-4.776,4.628),.1673,.0017,35.99,40.18,-8.74,3.27,.41),
        (_RIVER,(44.565,-5.678,5.886),.1313,.0013,45.03,52.66,-10.25,4.10,.63),
        (_RIVER,(58.568,-4.766,7.556),.1693,.00172,59.96,71.68,-10.59,5.24,.31),
        (_RIVER,(92.834,-3.981,12.177),.0476,.0004,94.22,108.80,-7.76,3.22,.85),
        (_BRIDGE,(24.910,-5.894,12.291),-.0438,.0008,25.42,34.31,-7.69,1.27,.19),
        (_BRIDGE,(18.048,-.326,12.422),-.0532,.0012,18.81,34.42,-2.55,1.73,.14))
    for k,(axis,(x0,d0,z0),sx,sy,l,r,d,w,phase) in enumerate(beds):
        p=_Bay(g,axis)
        def height(x,y):
            return z0+sx*(x-x0)+sy*(y-d0)
        outer=[]
        center=[]
        for j in range(33):
            u=j/32
            a=2*pi*(u+phase)
            offset=w*(.21*sin(a)+.1*sin(2*a+.34))
            width=w*(.13+.39*sin(pi*u)**.48)*(.93+.16*cos(2*a))
            x=l+(r-l)*u
            outer.append((x,d+offset,width))
            center.append((x,d+offset,width*.82))
        _ribbon(p,outer,height,-.036,.076,m.border,m.moss)
        _ribbon(p,center,height,.076,.117,m.border,m.gold if k%3 else m.sedge)
        # 从俯拍可见的深浅弧线抽象出窄条秋草。短叶插入本次色带。
        for j in range(2,31,2):
            x,y,h=center[j]
            for sgn in (-1,1):
                v=y+sgn*.72*h
                z=height(x,v)+.112
                p.bar((x-.033,v,z),(x+.048,v+sgn*.045,z+.116+.048*sin(j)),
                      .045,.034,m.sedge if j%4 else m.moss)
    return _save(c,g,'屋顶花园弧形种植带','以原七块植池的坡面为基准，按航拍补深浅两层曲边及秋草。色带形状、草色和密度推演。')

def _water(c,m):
    g=Craft()
    p=_Bay(g,_RIVER)
    b=p.box
    # 987 号长翼实际 33+22+13 块玻璃。各排靠低端的窗顶被楼梯依次截短。
    rows=((0,.56,3.23,(1.1886,1.6214,1.91,2.19,2.47,2.61,2.9433)),
          (11,4.03,6.70,(4.82,5.14,5.30,5.7671,6.0786,6.5411)),
          (20,7.50,10.17,(8.08,8.575,8.895,9.205,9.515,9.8283)))
    for level,(first,z,full,ends) in enumerate(rows):
        x0=17.4695+2.859715*first
        # 从第一块完整窗至转角前收止，前沿不超出屋面水边投影。
        l,r=x0-.213,111.291
        if level:
            b(l,r,-.664,-.167,z-.509,z-.133,m.chalk)
            b(l+.002,r-.002,-.168,-.041,z-.535,z-.457,m.steel)
            b(l+.015,r-.013,-.169,-.058,z-.171,z-.118,m.cap)
            b(l+.018,r-.019,-.572,-.19,z-.577,z-.507,m.shade)
        for j in range(first,33):
            x=17.4695+j*2.859715
            y=x+2.2306
            h=ends[j-first] if j-first<len(ends) else full
            # 旧窗 d 在 -.583 到 -.525。侧壁把原浅框接到檐下，不动玻璃。
            for u,v in ((x-.164,x-.087),(y+.087,y+.164)):
                b(u,v,-.662,-.216,z-.071,h+.022,m.rose)
                b(u+.006,v-.006,-.217,-.157,z-.067,h+.014,m.pale)
            b(x-.081,y+.081,-.662,-.196,h+.037,h+.100,m.teal)
            if h-z>1.21:
                for ratio in (.25,.75):
                    xx=x+2.2306*ratio
                    b(xx-.018,xx+.018,-.587,-.416,z+.071,h-.081,m.teal)
                b(x+.031,y-.031,-.438,-.329,z+(h-z)*.655,z+(h-z)*.655+.052,m.pin)
            if j>first:
                # 以青釉窄背板连成同层窗带，保留隔跨浅粉窗间墙。
                if j%3:
                    b(x-.46,x-.169,-.662,-.361,z+.004,h-.127,m.deep)
                    b(x-.455,x-.174,-.362,-.302,z+.032,h-.145,m.blue)
                else:
                    b(x-.46,x-.169,-.662,-.170,z-.056,h+.044,m.shell)
            if level and j%2==0:
                b(x-.036,x-.013,-.169,-.153,z-.445,z-.183,m.pin)
    # 高端的立面与桥侧圆柱转接，暖白外檐在上窗之上，斜向接回上梯。
    b(92.016,111.35,-.616,-.126,10.346,10.534,m.chalk)
    b(92.023,111.346,-.128,-.039,10.387,10.487,m.steel)
    return _save(c,g,'樱桃河长翼分层窗带','原沿河各排玻璃和截短窗标高，补白色楼层挑边、青色窄板与实体窗侧壁。')


def _bridge(c,m):
    g=Craft()
    p=_Bay(g,_BRIDGE)
    b=p.box
    # 原五根圆柱轴线 x=.47+5.4325*j，中心 d=.440，最大半径约 .433。
    # 白色水平檐带和柱间木色立面按桥头照片。原下层门、挑棚和字牌均留空。
    for j in range(4):
        x=.47+5.4325*j
        l,r=x+.454,x+5.4325-.454
        b(l,r,-.063,.327,8.167,8.313,m.shade)
        b(l+.003,r-.003,.326,.397,8.183,8.311,m.pin)
        b(l,r,-.062,.356,10.808,11.042,m.chalk)
        b(l+.015,r-.015,.354,.422,10.863,10.973,m.steel)
        # 立式深木板有前后两个面，每跨保留一对深窗色的窄缝。
        w=(r-l)/10
        for k in range(10):
            u=l+k*w
            if k in (2,7):
                b(u+.015,u+w-.015,-.054,.046,8.318,10.803,m.shade)
                b(u+.054,u+w-.054,.045,.071,8.513,10.618,m.deep)
                for q in (u+.017,u+w-.044):
                    b(q,q+.027,.045,.126,8.328,10.790,m.copper)
            else:
                b(u+.013,u+w-.013,-.053,.087,8.315,10.807,
                  m.copper if k%3 else m.walnut)
                b(u+.015,u+.039,.086,.127,8.328,10.793,m.dark)
        # 青玻后退，顶层分缝基于原横梃。柱间深挑边两端带回折。
        b(l+.016,r-.016,-.085,.144,6.316,6.483,m.teal)
        b(l+.025,r-.025,.142,.188,6.395,6.452,m.pin)
        if j in (0,3):
            b(l,r,-.083,.355,3.712,4.206,m.blue)
            b(l+.017,r-.017,.353,.413,3.701,3.771,m.steel)
            for k in (1,2,3):
                xx=l+(r-l)*k/4
                b(xx-.017,xx+.017,.353,.379,3.784,4.187,m.teal)
    # 保留旧弧窗和五柱，包檐在原 304 的前口 d=.98 之外。
    b(.034,32.984,.975,1.099,11.567,11.897,m.chalk)
    b(.026,33.003,1.097,1.154,11.578,11.637,m.steel)
    b(.048,32.972,1.096,1.178,11.848,11.909,m.cap)
    for i in range(1,13):
        x=.023+i*2.558
        b(x-.012,x+.012,1.097,1.107,11.649,11.834,m.pin)
    return _save(c,g,'桥头五柱廊厅与折檐','五柱净跨内补木色竖板、青玻层间板和暖白檐口。门位、开启扇、楼名及弧窗不动。')


def _north(c,m):
    g=Craft()
    p=_Bay(g,_NORTH)
    b=p.box
    # 10 号边十二等分，原第六跨另有竖玻璃。P4 门轴在 21.751。
    # 三跨的门上窗做退台，两个水平挑边分别压住门廊和上层窗台下墙。
    for z in (4.87,8.89):
        b(13.98,27.211,-.213,.484,z-.644,z-.425,m.shell)
        b(14.00,27.191,.482,.692,z-.615,z-.428,m.chalk)
        b(14.022,27.171,.533,.722,z-.427,z-.389,m.steel)
        for j in range(6,12):
            x=1.145+j*2.28968
            b(x-.811,x+.811,-.212,.511,z+1.889,z+2.040,m.rose)
            b(x-.835,x+.835,.510,.674,z+1.895,z+2.025,m.pale)
            for sign in (-1,1):
                u=x+sign*.809
                b(u-.043,u+.043,-.212,.485,z-.098,z+1.888,m.shell)
                b(u-.029,u+.029,.483,.537,z-.083,z+1.872,m.teal)
            b(x-.647,x+.647,.314,.389,z+1.343,z+1.389,m.teal)
            if j in (8,9,10):
                b(x-.748,x+.748,-.212,.416,z-.424,z-.145,m.copper)
                for k in range(1,6):
                    xx=x-.748+k*.2493
                    b(xx-.011,xx+.011,.414,.443,z-.415,z-.153,m.dark)
    # 门棚原上面 z=3.768，外挑面 d=2.474。封侧、翻边，止于两侧原格栅。
    for x in (17.943,25.559):
        b(x-.038,x+.038,.118,2.482,3.767,3.905,m.pale)
    b(17.982,25.521,2.451,2.501,3.765,3.908,m.chalk)
    b(17.989,25.516,2.500,2.519,3.793,3.839,m.steel)
    return _save(c,g,'北院廊厅与上窗退台','按北翼入口上方原窗和原棚定位。白边、浅粉深窗和木色下裙属同楼推演。')


def _court(c,m):
    g=Craft()
    ref=_Bay(g,_RIVER)
    # 146 号的两段内院白墙。用短桥两端以外的实墙，不跨越原 147 号桥面。
    for a,b,n in (((87.044,-19.198),(77.841,-18.863),4),
                  ((71.163,-56.575),(82.279,-49.194),6)):
        start=ref.at(*a,0)[:2]
        end=ref.at(*b,0)[:2]
        p=_Bay(g,(start,end))
        w=hypot(b[0]-a[0],b[1]-a[1])
        box=p.box
        for row,z in enumerate((1.16,4.82,8.579)):
            l,r=.39,w-.39
            box(l,r,-.022,.113,z-.092,z+2.353,m.shade)
            box(l-.078,r+.078,.026,.294,z-.195,z-.089,m.chalk)
            box(l-.045,r+.045,.041,.252,z+2.353,z+2.506,m.pale)
            width=(r-l)/n
            for j in range(n):
                x=l+j*width
                for k in range(2):
                    u=x+width*k/2
                    box(u+.032,u+width/2-.032,.112,.147,z+.011,z+2.316,
                        (m.blue,m.deep,m.light,m.blue)[(j+row)%4])
                box(x+.022,x+width-.022,.146,.217,z+1.757,z+1.811,m.teal)
                box(x+width/2-.025,x+width/2+.025,.111,.238,z-.067,z+2.349,m.pin)
            for j in range(n+1):
                x=l+width*j
                box(x-.048,x+.048,.112,.293,z-.082,z+2.347,m.teal)
                if j%2==0:
                    box(x-.081,x+.081,.292,.395,z-.087,z+2.353,m.chalk)
    return _save(c,g,'内庭连桥两侧廊窗','两段原灰白内庭墙上的浅景窗组。按临河色系推演，保留原短桥和庭心弧纹。')


def decorate(s):
    if s.objects.get(_TAG+_FIRST) is not None:
        return
    c=col(s,'R12·act·大学生活动中心')
    m=_palette()
    total=sum(f(c,m) for f in (_terraces,_gardens,_water,_bridge,_north,_court))
    if total>35000:
        raise ValueError(('大活三角形预算',total))
    say(_TAG+'大学生活动中心',total,'新增三角形')
