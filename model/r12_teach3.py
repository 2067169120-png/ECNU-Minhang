"""闵行第三教学楼。单位米，按 R11 轮廓逐边放样。详见 qa/r12_teach3。"""
from studio import *
from types import SimpleNamespace


_PREFIX = 'R12·teach3·'
_OLD = 'R11 · 教学 · 第三教学楼 · 折翼红墙白格 '
_RISE = (18.57 - 5.05) / 3.


class _Wall:
    """与 teach._Plane 同向，站在室外看楼时向右为 u，向外为 d。"""
    def __init__(self, g, pts, i):
        x, y = pts[i]
        a, b = pts[i-1]
        self.g = g
        self.x, self.y = x, y
        self.length = hypot(a-x, b-y)
        self.c, self.s = (a-x)/self.length, (b-y)/self.length
        self.yaw = atan2(b-y, a-x)

    def xyz(self, u, d, z):
        return (self.x+self.c*u+self.s*d, self.y+self.s*u-self.c*d, z)

    def uvz(self, point):
        x, y, z = point
        x, y = x-self.x, y-self.y
        return (x*self.c+y*self.s, x*self.s-y*self.c, z)

    def block(self, a, b, d, e, z, top, m):
        if min(b-a, e-d, top-z) < .0009:
            raise ValueError(('三教尺寸', a, b, d, e, z, top))
        self.g.box(self.xyz((a+b)/2, (d+e)/2, z), b-a, e-d, top-z, self.yaw, m)

    def rail(self, a, b, r, m, n=8):
        self.g.tube(self.xyz(*a), self.xyz(*b), r, m, n)

    def face(self, vertices, m):
        self.g.face([self.xyz(*v) for v in vertices], m)

    def pane(self, a, b, d, z, top, m):
        self.face([(a,d,z), (b,d,z), (b,d,top), (a,d,top)], m)

    def course(self, a, b, section, m):
        # 凸截面按 (d,z) 逆时针，局部坐标系左手。
        x = [(a,d,z) for d,z in section]
        y = [(b,d,z) for d,z in section]
        self.face(x, m)
        self.face(y[::-1], m)
        for j in range(len(x)):
            self.face([x[j-1], y[j-1], y[j], x[j]], m)


def _palette():
    def make(label, hexcode, rough=.52, metal=0., grain=0.):
        return mat(_PREFIX+label, hexcode, rough, metal, grain=grain)

    m = SimpleNamespace(
        ivory=make('暖白折边', 'e8e6dd', .46, .15),
        enamel=make('雾白釉板', 'c3d0cc', .29, .21),
        pale=make('廊下浅灰板', 'ced1cb', .54, .11),
        stone=make('石英灰基座', '88837b', .76, grain=18.),
        brick=make('陶红转角面', 'af5d4f', .70, grain=4.5),
        brickside=make('陶红侧面', '96493d', .71, grain=5.),
        shadow=make('暗缝', '283336', .65, .13),
        sash=make('青灰铝窗框', '38454a', .33, .53),
        brushed=make('亚光银灰铝条', '9ba5a6', .36, .46),
        steel=make('廊内扶手', 'a7b3b3', .27, .71),
        glass=make('端部深青玻璃', '2b434c', .16, .38),
        sky=make('端部映天玻璃', '445e66', .18, .34),
        ceiling=make('连廊顶板', 'e3e1d8', .63),
        floor=make('廊面暖灰石', 'aaa397', .61, grain=15.),
    )
    # 同一条视线只穿过一层新玻璃。后排仍使用本楼原有暗窗。
    m.clear = make('连廊外层清玻', '769195', .16, .25)
    shader(m.clear).inputs['Alpha'].default_value = .24
    m.clear.diffuse_color = (*rgb('769195')[:3], .24)
    return m


def _owned(s, edge):
    """只允许无变换、未链接、无共用的原三教独立分边网格。"""
    o = s.objects.get(_OLD+f'{edge:02d}')
    if (o is None or o.type != 'MESH' or o.data.users != 1 or
            o.library or o.data.library or o.data.shape_keys or
            len(o.users_collection) != 1 or
            o.users_collection[0].name != 'R11 · 第三教学楼 · 立面与体块' or
            o.get('建筑') != '第三教学楼' or o.get('轮廓边') != edge or
            not np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-6)):
        raise ValueError(f'三教 {edge} 面并非预期的独立 R11 对象，未执行改动')
    return o.data


def _gable_patch(s,pts):
    """东端山墙以陶红为主。保留原窗组，把宽玻璃转入与圆头相接的短回面。"""
    me=_owned(s,11)
    wall,turn=_Wall(None,pts,11),_Wall(None,pts,12)
    if len(me.vertices)!=840 or len(me.polygons)!=924:
        raise ValueError('三教东端网格版本不符')
    q=np.array([wall.uvz(v.co) for v in me.vertices])
    # 11 面原陶板完整，短回面 12 在旧版是无窗红墙。仅转向窗组和四条短挑边。
    glass=q[280:808]
    fins=q[808:840].reshape(4,8,3)
    expected=[[3.8015,-.214,.572],[wall.length-3.8715,.416,18.966]]
    if (not np.allclose([glass.min(0),glass.max(0)],expected,rtol=0.,atol=.00012)
        or not np.allclose(fins.min(1),[[3.912,-.091,z] for z in (4.951,9.492,14.033,18.453)],
                           rtol=0.,atol=.00012)
        or not np.allclose(fins.max(1)[:,:2],[wall.length-3.985,.591],rtol=0.,atol=.00012)):
        raise ValueError('三教东山墙窗组范围不符')
    for poly in me.polygons:
        if min(poly.vertices)<280<=max(poly.vertices):
            raise ValueError('三教东山墙窗组与原墙共点')
    updates=[]
    for i,(u,d,z) in enumerate(glass,280):
        x=.119+(u-3.8015)*(turn.length-.45)/(wall.length-7.673)
        updates.append((i,turn.xyz(x,.1435+(d+.214)*.51,z)))
    for j,row in enumerate(fins):
        for i,(u,d,z) in enumerate(row):
            x=wall.length-3.16+(u-3.912)*3.126/(wall.length-7.897)
            h=(5.505,10.0116667,14.5183333,18.19)[j]
            # 避开山墙面原水平陶板缝。压条背面贴着旧墙竖缝。
            updates.append((808+8*j+i,wall.xyz(x,.1425+(d+.091)*.295,
                            h+(z-row[:,2].min())*.511)))
    return me,updates


def _north_patch(s, wall):
    """只返回需要退进的坐标，建模完成后再写。"""
    me = _owned(s,6)
    vv = me.vertices
    # 用实际空间范围找到 9×9 外窗、背板、压条以及上方横墙底面。
    # 不按全场对象序号操作。R11 的相邻窗、两侧竖边和入口本身均独立。
    q = np.array([wall.uvz(v.co) for v in vv])
    u, d, h = q.T
    lights = ((u > 22.13) & (u < 33.59) & (d > -.070) & (d < .396)
              & (h > 4.25) & (h < 18.43))
    block = ((abs(u-27.8) < 5.251) & (abs(h-4.2) < .0002)
             & ((abs(d-.021) < .0002) | (abs(d+.266) < .0002)))
    expected = [[22.1555,-.069,4.268], [33.5845,.395,18.42]]
    if (len(vv) != 6592 or len(me.polygons) != 8968 or
            lights.sum() != 492 or block.sum() != 4 or
            not np.allclose([q[lights].min(0), q[lights].max(0)], expected,
                            rtol=0., atol=.00012) or
            not np.allclose(np.sort(u[block]), [22.55]*2 + [33.05]*2,
                            rtol=0., atol=.00012)):
        raise ValueError('三教北面门上窗组与 R11 依据不符，未执行改动')
    # 检查原窗与邻件不共用顶点，横墙只抬起四个底点，上缘和屋面不变。
    for poly in me.polygons:
        ids = list(poly.vertices)
        if lights[ids].any() and not lights[ids].all():
            raise ValueError('三教窗墙和邻件共点，未执行改动')
    q[lights,0] = 27.8 + (u[lights]-27.87)*(10.30/11.429)
    q[lights,1] -= 2.745
    q[lights,2] = 4.35 + (h[lights]-4.268)*(13.98/14.152)
    q[block,2] = 18.36
    return me, [(int(j),wall.xyz(*q[j])) for j in np.flatnonzero(lights|block)]


def _gallery(w, m):
    """门上三层通廊。浅色层带延续左右的窗台高度，退入原墙线以内。"""
    B = w.block
    # 原开洞宽 10.50。两侧内衬回到移后的框边，外侧填满旧压条至洞边。
    for a,b in ((22.55,22.65), (32.95,33.05)):
        B(a,b,-2.815,.408,4.327,18.36,m.ceiling)
    for a,b in ((22.1695,22.55), (33.05,33.5705)):
        B(a,b,.021,.407,4.327,18.36,m.ivory)
    B(22.17,33.57,.022,.408,18.36,18.464,m.pale)
    # 压顶、三块楼板、窗下墙和防坠栏。廊板前端为折板，不穿进原门檐。
    for j in range(4):
        step = j*_RISE
        low = 4.326 if not j else 4.061 + step
        level = 4.823 + step
        if j == 3:
            B(22.65,32.95,-2.35,.408,low,18.36,m.ceiling)
            B(22.65,32.95,.408,.493,low,18.36,m.ivory)
            w.course(22.17,33.57,[(.493,18.195),(.561,18.222),(.561,18.334),(.493,18.334)],m.ivory)
            break
        B(22.65,32.95,-2.35,.208,low,level-.058,m.ceiling)
        B(22.65,32.95,-2.35,.208,level-.058,level,m.floor)
        bot,top = 5.61+step,8.56766666667+step
        B(22.65,32.95,.208,.373,low,bot,m.pale)
        sill = 4.556+step
        B(22.65,32.95,.373,.44,low,sill-.035,m.ivory)
        B(22.65,32.95,.373,.461,sill-.035,sill,m.shadow)
        B(22.65,32.95,.373,.438,sill,bot-.105,m.enamel)
        for k in range(1,8):
            x=22.65+10.3*k/8
            B(x-.015,x+.015,.438,.463,sill,bot-.105,m.brushed)
        # 与旧两翼窗台相同的高度，薄鼻口上表面向外微落。
        w.course(22.17,33.57,[(.44,sill-.111),(.537,sill-.111),(.566,sill-.088),
                               (.566,sill-.048),(.44,sill-.041)],m.brushed)
        w.course(22.65,32.95,[(.373,bot-.105),(.58,bot-.105),(.608,bot-.078),
                               (.608,bot-.021),(.373,bot)],m.ivory)
        for x in (22.65,27.8,32.95):
            a,b=max(22.65,x-.211),min(32.95,x+.211)
            B(a,b,-.105,.475,bot,top,m.ivory)
            B(a,b,-2.35,-.105,top-.186,top,m.pale)
        for a,b in ((22.861,27.589),(28.011,32.739)):
            # 深侧框和四分格，内栏在玻璃之后。上亮低于旧侧翼檐线。
            for x in (a,b-.053):
                B(x,x+.053,.082,.345,bot,top,m.sash)
            a,b=a+.053,b-.053
            for z,h in ((bot,.061),(top-.594,.058),(top-.072,.072)):
                B(a,b,.131,.336,z,z+h,m.sash)
            for i in range(4):
                x=a+i*(b-a)/4
                if i:
                    for z,t in ((bot+.061,top-.594),(top-.536,top-.072)):
                        B(x-.027,x+.027,.149,.337,z,t,m.sash)
                l=x+(.027 if i else 0.)
                r=x+(b-a)/4-(.027 if i<3 else 0.)
                w.pane(l,r,.208,bot+.061,top-.594,m.clear)
                w.pane(l,r,.208,top-.536,top-.072,m.sky)
            w.g.beam(w.xyz(a,-.226,level+1.109),w.xyz(b,-.226,level+1.109),.055,.048,m.steel)
            for i in range(5):
                x=a+.037+(b-a-.074)*i/4
                B(x-.021,x+.021,-.246,-.206,level,level+1.085,m.brushed)
                if i==4:continue
                B(x+.021,x+(b-a-.074)/4-.021,-.24,-.212,level+.918,level+.943,m.steel)
        for x in (22.65,32.858):
            B(x,x+.092,-2.35,-.105,level,level+.111,m.stone)


def _portal(w, m):
    """原门斗的两片白色洞口内衬、前缘梁底与檐端的真实侧面。"""
    def pair(a,b,back,front,z,t,ma):
        for side in (-1,1):
            l,r=sorted((27.8+a*side,27.8+b*side))
            w.block(l,r,back,front,z,t,ma)
    # 正面旧墙止于 d=.184，原分缝线最外侧 .2035。
    # 包边避开门框、阶侧栏杆、两根外柱与坡道，未改变门洞。
    for side in (-1,1):
        for j in range(4):
            z=.675+j*.88125
            b=max(.695,z+.015)
            t=min(3.896,z+.864)
            xa,xb=sorted((27.8+side*3.67,27.8+side*4.357))
            w.block(xa,xb,.184,.245,b,t,m.pale if j else m.stone)
            # 凹角保留深色分缝，斜倒口转向室外。
            a=27.8+side*3.67
            p=[(a,.245,b),(a+.104*side,.361,b),
               (a+.104*side,.361,t),(a,.245,t)]
            w.face(p if side>0 else p[::-1],m.ivory)
            l,r=sorted((a+.104*side,a+.687*side))
            w.block(l,r,.245,.361,b,t,m.ivory if j else m.pale)
    pair(3.666,4.362,.184,.368,3.896,3.93,m.brushed)
    # 通长门楣的下翻边位于檐口内，保留原格顶、照明及楼名立面。
    w.course(23.436,32.164,[(2.585,3.829),(2.663,3.752),(2.948,3.752),
                         (2.948,3.938),(2.585,3.938)],m.ceiling)
    w.block(23.436,32.164,2.948,2.959,3.752,3.938,m.shadow)
    pair(5.337,5.403,.316,2.894,3.938,4.326,m.ivory)
    pair(5.158,5.403,.316,2.894,3.861,3.938,m.pale)
    pair(5.158,5.403,.316,2.894,3.806,3.861,m.ivory)
    # 面向内庭的窄侧面回折，不盖住位于 d=3.06 的既有壁灯。
    for x,a in ((-4.671,2.037),(4.671,.365)):
        b=27.8+x
        for key in (-1,1):
            l,r=sorted((b+key*.231,b+key*.268))
            w.block(l,r,a,2.807,.684,3.617,m.brickside)
            w.block(l,r,a,2.807,3.617,3.682,m.brushed)
    pair(4.364,4.44,2.083,2.806,3.696,3.932,m.ivory)


def _end(w,m,r,n):
    """两处圆头突出体。层带采用连续的折面剖面，弧面不叠放整片圆筒。"""
    x=w.length/2
    # 端面原外饰面止于 .135，压顶 .244，屋面旧压边最低 20.011。
    # 弧形幕墙的背缝在两端收进旧墙，顶盖与旧压边分离。
    def arc(rad,z):
        return [(x-rad*cos(pi*i/n),.202+rad*sin(pi*i/n),z) for i in range(n+1)]
    def strip(z,t,a,b,ma):
        row,up=arc(a,z),arc(b,t)
        w.face([row[-1],row[0],up[0],up[-1]],m.brickside)
        for i in range(n):
            mat_i = ma if not isinstance(ma,tuple) else ma[i % len(ma)]
            w.face([row[i],row[i+1],up[i+1],up[i]],mat_i)
    # 从未被旧水平缝占用的陶板面伸出连续托条，半层带交替略窄。
    for a,b in ((.64,1.15),(4.30,4.65),(8.85,9.28),(13.49,13.94),(18.11,18.65)):
        for p in (x-r+.072,x+r-.072):
            w.block(p-.062,p+.062,.135,.202,a,b,m.brickside)
    w.block(x-r+.02,x+r-.02,.166,.202,19.762,19.958,m.brickside)
    w.face(arc(r+.088,-.035)[::-1],m.stone)
    strip(-.035,.516,r+.088,r+.088,m.stone)
    strip(.516,.595,r+.088,r+.045,m.pale)
    strip(.595,.688,r+.045,r+.045,m.ivory)
    strip(.688,.715,r+.045,r,m.brushed)
    floor = .715
    for j in range(8):
        top = 4.77 + (j-1)*_RISE/2
        h = .316 if j%2==0 else .496
        sill = top-h*.47
        strip(floor,sill,r,r,(m.glass,m.glass,m.sky,m.sky,m.glass))
        for i,(u,d,_) in enumerate(arc(r,floor)):
            # 窄铝竖梃咬在相邻两块玻璃的接缝，不落在楼板外面。
            phi=pi*i/n
            pos=w.xyz(u-.021*cos(phi),d+.021*sin(phi),floor)
            w.g.box(pos,.054,.042,sill-floor,w.yaw+phi-pi/2,m.sash)
        strip(sill,sill+.043,r,r+.048,m.shadow)
        strip(sill+.043,sill+.088,r+.048,r+.145,m.brushed)
        strip(sill+.088,sill+h-.032,r+.145,r+.145,m.ivory)
        strip(sill+h-.032,sill+h,r+.145,r,m.pale)
        floor=sill+h
    strip(floor,19.253,r,r,m.sky)
    strip(19.253,19.316,r,r+.081,m.brushed)
    strip(19.316,19.868,r+.081,r+.081,m.ivory)
    strip(19.868,19.944,r+.081,r+.172,m.pale)
    strip(19.944,19.995,r+.172,r+.172,m.ivory)
    w.face(arc(r+.172,19.995),m.stone)


def _west_return(g,pts,m):
    """西北凹口接小端部。原凹口背窗留在内侧，三层构件均不到地面。"""
    # 03/05 两面平行且正南北。前缘取东西向，退入二者之间。
    w=_Wall(g,[(pts[3][0]+.144,-228.448),(pts[4][0]-.144,-228.448)],1)
    L=w.length
    back=_Wall(g,pts,4)
    # 后缘按 04 斜墙竖框外缘外放 2 mm 做梯形收口，避免出现透天的长缝。
    def back_edge(x):
        p=back.uvz(w.xyz(x,0,0))
        return (p[1]-.378)/back.c
    B=w.block
    for j in range(4):
        z=4.77+j*_RISE
        B(0,L,-2.748,.037,z-.29,z+.094,m.pale)
        plan=[(0,-2.748),(L,-2.748),(L,back_edge(L)),(0,back_edge(0))]
        bot=[(x,d,z-.29) for x,d in plan]
        top=[(x,d,z+(.142 if j<3 else .094)) for x,d in plan]
        w.face(top,m.floor if j<3 else m.pale)
        w.face(bot[::-1],m.pale)
        for k in range(4):
            w.face([bot[k-1],bot[k],top[k],top[k-1]],m.pale)
        # 避开红墙横竖嵌缝，把两头 9 mm 的安装缝以承托垫片接到侧墙。
        for a,b in ((-.009,0),(L,L+.009)):
            for d in (-2.53,-.354):
                B(a,b,d,d+.206,z-.274,z-.126,m.brushed)
        B(0,L,.037,.195,z-.29,z+.094,m.ivory)
        w.course(0,L,[(.036,z+.094),(.222,z+.094),(.222,z+.158),(.036,z+.181)],m.brushed)
        if j==3:
            break
        B(0,L,-2.748,.035,z+.094,z+.142,m.floor)
        # 从退进玻璃到前沿的横梁，红色两侧壁间只露出梁端。
        for x in (.113,L-.113):
            B(x-.113,x+.113,-2.748,.037,z+_RISE-.529,z+_RISE-.29,m.ceiling)
        B(.02,L-.02,-.182,.03,z+.142,z+.414,m.pale)
        B(.02,L-.02,.03,.095,z+.183,z+.414,m.enamel)
        w.g.beam(w.xyz(.016,-.074,z+1.26),w.xyz(L-.016,-.074,z+1.26),.061,.064,m.steel)
        for i in range(7):
            x=.069+i*(L-.138)/6
            w.rail((x,-.074,z+.414),(x,-.074,z+1.228),.024,m.brushed,8)
            if i<6:
                a=x+.024
                b=x+(L-.138)/6-.024
                B(a,b,-.096,-.052,z+.465,z+.507,m.sash)
                B(a,b,-.096,-.052,z+1.103,z+1.145,m.sash)
                w.pane(a,b,-.079,z+.507,z+1.103,m.clear)
        # 细竖边抵住两侧洞壁。前沿的回折保护原凹口，未延至地面。
        for a,b in ((0,.093),(L-.093,L)):
            B(a,b,-.463,-.204,z+.142,z+_RISE-.529,m.brickside)


def _classrooms(w,m,l,r,bays):
    """校方两张三教室内照都能辨出双道上亮与窄下扇，沿旧分跨加第二层。"""
    B=w.block
    span=(r-l)/bays
    panes=round(span/1.23)
    dx=span/panes
    for j in range(3):
        sill=5.61+j*_RISE
        split=sill+1.587
        for k in range(bays):
            start=l+k*span
            for i in range(panes):
                a=start+i*dx+(.25 if i==0 else .026)
                b=start+(i+1)*dx-(.25 if i==panes-1 else .026)
                B(a,b,.136,.209,split,split+.065,m.sash)
                if i%2==0 and i<panes-1:
                    continue
                x=(a+b)*.5
                B(x-.027,x+.027,.135,.214,sill+.053,split,m.sash)
                # 交错的活动窄扇有内外两道框，低处收口至原下框顶面。
                a,b=(x+.027,b) if (k+j)%2 else (a,x-.027)
                B(a,b,.149,.193,sill+.053,sill+.087,m.sash)
                B(a,b,.149,.193,split-.034,split,m.sash)
                for h in (a,b-.026):
                    B(h,h+.026,.149,.193,sill+.087,split-.034,m.sash)


def _east_base(w,m):
    """斜翼朝北一层的白色窗框带，避开窗扇与上悬窗开启范围。"""
    B=w.block
    l=1.81
    span=(w.length-6.883-2.069)/7
    r=2.069+4*span+.049
    # 白框按原教室连续窗上下沿收头，转角与柱线同轴。
    B(l,r,.021,.326,3.856,4.402,m.ivory)
    B(l,r,.326,.474,3.856,4.072,m.pale)
    B(l,r,.326,.499,4.072,4.402,m.ivory)
    B(1.944,r,.261,.306,.516,1.161,m.pale)
    B(1.944,r,.306,.391,.516,1.161,m.ivory)
    B(1.944,r,.021,.391,1.163,1.211,m.brushed)
    B(l,1.944,.021,.455,.516,3.856,m.ivory)
    for i in range(1,4):
        x=2.069+span*i
        B(x-.089,x+.089,.391,.45,.516,1.16,m.pale)
    for i in range(1,8):
        x=l+i*(r-l)/8
        if all(abs(x-2.069-span*j)>.101 for j in range(1,4)):
            B(x-.01,x+.01,.391,.402,.516,1.16,m.brushed)
        B(x-.01,x+.01,.499,.51,4.072,4.402,m.brushed)


def _portico(w,m):
    """东折翼架空首层。保留六根白柱、原横梁和廊后门，补齐柱跨纵梁与深窗。"""
    B=w.block
    columns=(5.253,14.734,20.802,26.973,33.156,39.447)
    # 连续下翻梁托在原横梁两侧，六根方柱原外缘 d=-.5005。
    for a,b in zip(columns,columns[1:]):
        l,r=a+.3195,b-.3195
        B(l,r,-.485,-.34,3.724,3.827,m.pale)
        B(a+.4185,b-.4185,-.485,-.34,3.827,3.858,m.pale)
        B(l,r,-.34,-.072,3.724,3.802,m.ivory)
        B(l,r,-.072,.145,3.724,3.802,m.ivory)
    # 东端柱廊上方的红梁与上层剖面退进，三排方孔外墙形成连续深窗套。
    B(4.20,40.53,.110,.286,3.915,4.222,m.brickside)
    B(4.20,40.53,.2495,.286,4.222,4.322,m.brickside)
    B(4.20,40.53,.286,.304,4.223,4.322,m.brick)
    w.course(4.2,40.53,[(.178,3.855),(.309,3.884),(.309,3.915),(.178,3.915)],m.pale)
    # 旧红色转角的竖缝原先只有三块外露白片，补进深与深色凹窗。
    for a,b in ((2.256,2.551),(3.517,3.812)):
        B(a,b,.18,.568,4.399,18.594,m.brickside)
        B(a,b,.568,.622,4.399,18.594,m.brick)
    B(2.551,3.517,.18,.603,18.46,18.594,m.brick)
    for j in range(3):
        z=5.797+j*4.539
        a,b=2.561,3.505
        B(2.551,3.517,.4395,.464,z-.511,z+1.369,m.glass)
        B(a,b,.464,.49,z+.19,z+.232,m.sash)
        B(a,b,.464,.49,z-.511,z-.465,m.sash)
        B(2.551,3.517,.5085,.59,z+1.379,z+2.819,m.ivory)
    # 同一块陶红面围住两列方窗。保留原孔内玻璃、灰框及石质窗台。
    xs=(4.078,5.8715,7.4905,8.5105,10.1295,11.961)
    B(xs[0],xs[-1],.25,.464,4.322,4.554,m.brick)
    z=4.554
    for j in range(3):
        y=5.896+j*4.539
        l,t=y-.144,y+1.654
        B(xs[0],xs[-1],.144,.464,z,l,m.brick)
        for a,b in zip(xs[::2],xs[1::2]):
            B(a,b,.144,.464,l,t,m.brick)
        for x in (6.681,9.32):
            w.course(x-.8095,x+.8095,[(.145,l),(.493,l),(.493,l+.033),(.366,l+.048),(.145,l+.053)],m.brickside)
            B(x-.8095,x+.8095,.145,.464,t-.024,t,m.brickside)
        z=t
    B(xs[0],xs[-1],.144,.464,z,18.594,m.brick)
    B(3.812,4.078,.18,.464,4.399,18.594,m.brick)
    for k in range(3):
        z=5.797+4.539*k
        B(4.078,11.961,.464,.472,z+2.519,z+2.535,m.brickside)


def decorate(s):
    """仅写入三教的独立批次和北面独占窗墙坐标。"""
    if s.objects.get(_PREFIX+'北庭三层连廊') is not None:
        return
    b=json.loads((ROOT / 'docs' / 'data' / 'campus.json').read_text(encoding='utf8'))['build'][20]
    if b['n']!='第三教学楼' or b['id']!=288190683 or len(b['p'][0])!=15:
        raise ValueError('三教轮廓版本不符')
    pts=[(x,-y) for x,y in b['p'][0]]
    patches=(_north_patch(s,_Wall(None,pts,6)),_gable_patch(s,pts))
    m=_palette()
    batches=[]
    def part(label,note):
        g=Craft()
        batches.append((g,label,note))
        return g

    g=part('北庭三层连廊','两翼分层贯通，原窗退后。廊内细部为推演。')
    _gallery(_Wall(g,pts,6),m)
    g=part('北门侧壁与檐端','依照原门庭宽阶和侧坡收边，门框及楼名保持原位。')
    _portal(_Wall(g,pts,6),m)
    g=part('西北弧窗与短廊','按校图和航拍补小圆头。短廊位置取原凹口，栏杆做法推演。')
    _end(_Wall(g,pts,2),m,2.074,16)
    _west_return(g,pts,m)
    g=part('东南弧窗','校方考区轮廓与斜航拍的折翼小端部，分格推演。')
    _end(_Wall(g,pts,13),m,1.26,12)
    g=part('北翼双道上亮与下扇','按校方三教会场照片恢复深框双上亮和分扇，沿原窗洞逐跨调整。')
    main=_Wall(g,pts,6)
    east=_Wall(g,pts,10)
    _classrooms(main,m,1.135,21.11,4)
    _classrooms(main,m,34.07,main.length-1.261,3)
    _classrooms(east,m,1.81,east.length-6.739,6)
    _east_base(east,m)
    g=part('东翼架空柱廊与折角深窗','保留原柱位、门和坡道。转角双列孔洞按校方光华门航拍推演进深。')
    east=_Wall(g,pts,14)
    _portico(east,m)
    _classrooms(east,m,12.26,39.449,5)

    count=sum(len(g.f) for g,_,_ in batches)
    if count>35000:
        raise ValueError(('三教三角面超预算',count))
    c=col(s,_PREFIX+'第三教学楼')
    for g,label,note in batches:
        obj=g.save(c,_PREFIX+label,note)
        obj['建筑']='第三教学楼'
    for me,patch in patches:
        for idx,xyz in patch:
            me.vertices[idx].co=xyz
        me.update()
    say('R12·teach3·第三教学楼',count,'新增三角面，局部调整点数',[len(a) for _,a in patches])
