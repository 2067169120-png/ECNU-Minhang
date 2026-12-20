"""沿 R11 原桥轴加建。局部 u 顺桥，v 横桥，Z 为世界标高，单位米。"""
from studio import *
import math


_PREFIX = 'R12·bridge·'


class _Bridge:
    def __init__(self, start, end):
        self.base = start
        self.a = math.atan2(end[1] - start[1], end[0] - start[0])
        self.length = math.dist(start, end)
        self.g = Craft()

    def p(self, u, v, z):
        return pt(self.base, self.a, u, v, z)

    def box(self, u, v, z, length, width, height, m):
        self.g.box(self.p(u, v, z), length, width, height, self.a, m)

    def loft(self, a, b, m, end=None):
        # 两端轮廓均沿挤出方向看为顺时针，侧面可随端部收分。
        self.g.face(a[::-1], m)
        self.g.face(b, end or m)
        for j in range(len(a)):
            self.g.face([a[j-1], a[j], b[j], b[j-1]], m)

    def along(self, a, b, section, m):
        # (v,z) 截面逆时针，首尾标高可不同，端面保持铅直。
        if a[0] > b[0]:
            a, b = b, a
        self.loft(*[[self.p(x, y, h+dz) for y, dz in section]
                    for x, h in (a, b)], m)

    def across(self, v0, v1, outline, m, face=None):
        # (u,z) 截面逆时针，远端为正 v 时反转。
        poly = outline[::-1] if v1 > v0 else outline
        self.loft(*[[self.p(x, v, z) for x, z in poly] for v in (v0, v1)], m, face)

    def block(self, x, y, z, top, a, b, cut, m, shrink=0.):
        def rim(h, w, d):
            return [self.p(x+i, y+j, h) for i, j in (
                (-w+cut,-d),(w-cut,-d),(w,-d+cut),(w,d-cut),
                (w-cut,d),(-w+cut,d),(-w,d-cut),(-w,-d+cut))]
        self.loft(rim(z,a,b), rim(top,a-shrink,b-shrink), m)


def _stonework(B, side, M):
    # 17 块券面与原有券缝同相。只增加外翻边，不向洞内缩净跨。
    for i in range(17):
        a, b = math.pi*i/17+.006, math.pi*(i+1)/17-.006
        def arc(r, t):
            return (r*math.cos(t), .15+r*math.sin(t))
        def segment(inner, outer, trim):
            return [arc(inner,a+trim),arc(outer,a+trim),
                    arc(outer,b-trim),arc(inner,b-trim)]
        def points(v, section):
            if side > 0:
                section = section[::-1]
            return [B.p(u, v*side, z) for u, z in section]
        v = 1.446 + (.010 if i == 8 else .003*(i % 3))
        m = M['wet'] if i in (0,16) else M['cut'+str((i*7+i//3)%3)]
        B.loft(points(1.395,segment(2.207,2.517,0)),
               points(v,segment(2.218,2.504,.002)), M['joint'], m)
    for sign in (-1,1):
        # 拱脚到临水第一皮石，避开两端歪斜的驳岸。
        B.box(sign*2.361,side*1.398,.019,.314,.098,.144,M['wet'])
        for i, (a,b) in enumerate(((2.534,3.30),(3.312,4.41),(4.422,5.26),(5.272,5.79))):
            height = (.150,.125,.140,.113)[i]
            poly = [(a,.019),(b,.019),(b,height),(a+.65*(b-a),height+.012),
                    (a,height+.006)]
            B.across(side*1.347,side*1.428,[(sign*x,z) for x,z in poly[::sign]],
                     M['tide'] if i % 2 else M['wet'])
        # 照片中伸出墙面的立石及其上方短挑石。斜肩与原石栏下缘同坡。
        u = 3.61
        h = 2.0494 - (u-2.72)*.7813/1.73
        B.block(sign*u,side*1.444,.026,.33,.185,.123,.021,M['wet'],.008)
        B.block(sign*u,side*1.437,.321,h-.214,.162,.106,.016,M['cut1'],.019)
        B.block(sign*u,side*1.464,h-.226,h-.138,.172,.126,.018,M['joint'],-.008)
        B.block(sign*u,side*1.468,h-.151,h-.025,.211,.150,.019,M['cut0'],-.015)


def _shangyi(c, M):
    # 图纸尚义桥道路段只指方向，中心和有效跨度取自 R11 273–277。
    cx, cy = -55.410568, -617.267640
    B = _Bridge((cx,cy), (cx+.97636971,cy+.21610690))
    for sign in (-1,1):
        for i in range(12):
            # 包住竖面最上部的磕角，倒棱退到踏面以下，保留完整原踏面。
            x, h = 6.657-.465*i, .500+.210*i
            section = [(-.017,-.088),(.008,-.088),(.019,-.074),
                       (.019,-.019),(.006,-.006),(-.017,-.006)]
            poly = [(sign*(x+dx),h+dz) for dx,dz in section[::sign]]
            B.across(-1.141,1.141,poly,M['step'+str((i+(sign>0))%3)])
    spans = [(-.67,.67,2.79,2.79)]
    for sign in (-1,1):
        for a,b,h,k in ((.89,2.50,2.79,2.1487),(2.72,4.45,2.0494,1.2681),
                        (4.67,6.32,1.1687,.4235)):
            spans.append((sign*a,sign*b,h,k))
    for side in (-1,1):
        _stonework(B,side,M)
        for j,(x,y,h,k) in enumerate(spans):
            # 低栏外沿露明石、叠涩与出檐，所有线脚均接入原栏板。
            def run(section, material):
                B.along((x,h),(y,k),[(side*v,z) for v,z in section[::side]],M[material])
            run([(1.325,-.112),(1.438,-.112),(1.476,-.079),(1.476,.019),
                 (1.46,.031),(1.325,.031)], 'cut1' if j%3 else 'cut2')
            run([(1.344,.022),(1.394,.022),(1.398,.063),(1.344,.063)],'joint')
            run([(1.351,.055),(1.382,.055),(1.389,.070),(1.389,.411),
                 (1.381,.43),(1.351,.43)],'panel' if j%2 else 'panel2')
            run([(1.338,.413),(1.383,.413),(1.406,.439),(1.406,.484),
                 (1.393,.496),(1.338,.496)],'cap')
        for sign in (-1,1):
            for u,z in ((.78,2.73),(2.61,2.039),(4.56,1.1584),(6.43,.31387)):
                x = sign*u
                B.block(x,side*1.399,z-.082,z+.06,.114,.085,.01,M['cut1'])
                B.block(x,side*1.314,z+.048,z+.595,.116,.091,.012,M['panel2'])
                B.block(x,side*1.275,z+.582,z+.622,.128,.121,.012,M['joint'])
                B.block(x,side*1.275,z+.663,z+.756,.117,.115,.009,M['cap'],.004)
                B.block(x,side*1.275,z+.751,z+.768,.114,.112,.009,M['cap'],.013)
    _abutments(B, (
        (6.14162,2.37809,-.15901,1.53974,1),
        (6.55959,-3.77582,-.2771,-1.52959,-1),
        (-6.67105,2.90943,-.14642,1.50074,-1),
        (-6.15605,-4.56614,-.28775,-1.44446,1)), M)
    B.g.save(c,_PREFIX+'尚义桥·斜沿石与踏步',
             '按原十二级踏步、十七块拱券及低石栏定位。校方七夕近照可见斜沿、竖石与方柱，分块尺寸及潮痕推演。')


def _rail(B, side, north, M):
    # 原立柱轴、端头和灯位。所有包面都落在既有 160 mm 边枕以内。
    n = round(B.length/1.87)
    y = (2.775 if north else 1.020)*side
    for i in range(n+1):
        x = i*B.length/n
        lamp = (i%4 == 0)
        if north:
            B.block(x,y,.421,.503,.086,.079,.009,M['base'],.004)
            B.block(x,y,.493,1.317 if lamp else 1.395,.083,.076,.008,M['post'])
            if lamp:
                B.block(x,y,1.415,1.433,.074,.072,.006,M['post'])
            z = 1.433 if lamp else 1.395
            # 四坡攒尖，顶端留一小块平面。
            B.block(x,y,z-.003,z+.045,.081,.075,.004,M['ivory'],.066)
        else:
            B.block(x,y,.426,.531,.078,.074,.009,M['iron'],.003)
            B.block(x,y,.519,1.286,.065,.061,.007,M['wood'])
            B.block(x,y,1.207,1.273,.072,.069,.007,M['iron'])
            for h in (.480,1.237):
                B.g.tube(B.p(x,y+side*.065,h),B.p(x,y+side*.084,h),
                         .017,M['pin'],8)
        if i == n:
            continue
        end = (i+1)*B.length/n
        if north:
            for j,(h,r,w) in enumerate(((.585,.072,.040),(.927,.073,.041),(1.266,.092,.057))):
                # 细暗榫口在两端，原有未被包住的细索留在栏间。
                for t in (x+.085,end-.085):
                    B.box(t,y,h-r-.006,.016,2*w+.013,2*r+.012,M['socket'])
                B.along((x+.089,h),(end-.089,h),
                        [(y-w,-r+.008),(y-w+.008,-r),(y+w-.008,-r),(y+w,-r+.008),
                         (y+w,r-.009),(y+w-.009,r),(y-w+.009,r),(y-w,r-.009)],
                        M['ivory'] if j!=1 else M['post'])
        else:
            # 木桥原有红棕色顶扶手和四道索保持连续，托木置于顶扶手下。
            B.g.beam(B.p(x+.059,y,1.254),B.p(end-.059,y,1.254),.094,.071,M['wood'])
            B.g.beam(B.p(x+.061,y,.571),B.p(end-.061,y,.571),.067,.086,M['cedar'])


def _fascia(B, side, north, M):
    # R96、R98 的外缘薄面为 z=.287。南桥外缘与木板轴有约 0.20° 夹角。
    if north:
        x0, x1, v0, v1 = 0., B.length, 3.21497*side, 3.21497*side
    elif side > 0:
        x0,x1,v0,v1 = .032436,23.997108,1.506820,1.423137
    else:
        x0,x1,v0,v1 = .022310,23.986982,-1.423137,-1.506819
    width = 2.855 if north else 1.10
    def edge(u):
        return v0+(v1-v0)*(u-x0)/(x1-x0)
    def slab(x, v, z0, z1, inset, out):
        return [B.p(x,y,z) for y,z in [(side*(width-.018),z0),
                (v+side*inset,z0),(v+side*out,z0+.023),(v+side*out,z1),
                (side*(width-.018),z1-.008)][::side]]
    # 旧薄翼的底板和滴水线。收口的顶边正接原外缘，不叠盖其表面。
    a = slab(x0,v0,.067,.287,-.055,0.)
    b = slab(x1,v1,.067,.287,-.055,0.)
    finish = M['base'] if north else M['bark']
    B.loft(a,b,finish)  # 内肩退低 8 mm，避免顶面和旧翼板共面。
    n = round(B.length/1.87)
    for i in range(n):
        p,q = x0+(x1-x0)*i/n+.006,x0+(x1-x0)*(i+1)/n-.006
        def board(u):
            v = edge(u)
            return [B.p(u,v+side*d,h) for d,h in
                    [(-.030,.128),(.014,.128),(.033,.147),(.033,.266),
                     (.021,.279),(-.030,.279)][::side]]
        B.loft(board(p),board(q), M['base2'] if north else M['wood' if i%3 else 'cedar'])
        if not north:
            for x in (p+.087,q-.087):
                v = edge(x)
                B.g.tube(B.p(x,v+side*.027,.209),B.p(x,v+side*.046,.209),.022,M['pin'],8)


def _landing(B, north, M):
    # 只封原 R96/R98 两端半圆的八段侧壁，开口朝向桥身。
    r, angle, x, y = (3.21497,0.,0.,0.) if north else (1.465,-.003491,.027374,.04184)
    for sign in (-1,1):
        centre = B.p(x,y,0.) if sign < 0 else B.p(B.length-x,-y,0.)
        axis = B.a+angle+(math.pi if sign<0 else 0.)
        for radius, low, high, depth, m in (
                (r,-.018,.287,.38,M['base'] if north else M['bark']),
                (r-.34,.261,.298,.062,M['base2'] if north else M['wood'])):
            def rim(i):
                a = axis+math.pi*(i-4)/8
                # 端部内角伸入旧梁。外角准确接到旧轮廓，顶面向内收低。
                back = pt(centre,axis,-.019) if i in (0,8) else centre
                return [pt(centre,a,radius,0.,low),
                        pt(back,a,radius-depth,0.,low+.006),
                        pt(back,a,radius-depth,0.,high-.005),
                        pt(centre,a,radius,0.,high)]
            prev = rim(0)
            B.g.face(prev[::-1],m)
            for i in range(1,9):
                nxt = rim(i)
                for j in range(4):
                    B.g.face([prev[j-1],prev[j],nxt[j],nxt[j-1]],m)
                prev = nxt
            B.g.face(prev,m)


def _abutments(B, rows, M):
    # R11 327 号驳岸盖石的局部中心、前进向量与朝水法线符号。
    # 每行只做桥肩外相邻的两块，顺老缝走，不把直线挡墙横跨河道。
    for x,y,du,dv,water in rows:
        length = math.hypot(du,dv)
        a = B.a+math.atan2(dv,du)
        for i in range(2):
            origin = B.p(x+i*du,y+i*dv,0.)
            def rim(u):
                return [pt(origin,a,u,water*v,z) for v,z in
                        [(.193,.024),(.263,.024),(.277,.103),(.266,.180),
                         (.248,.196),(.193,.196)][::water]]
            B.loft(rim(-length/2+.012),rim(length/2-.012),M['base2' if i else 'base'])
            B.g.box(pt(origin,a,0,water*.264,.021),length-.033,.039,.058+i*.012,a,M['tide'])


def decorate(s):
    c = col(s,'R12·bridge·尚义桥与生态岛桥')
    M = {k: mat(_PREFIX+name, color, rough, grain=grain)
         for k,name,color,rough,grain in (
             ('cut0','凿面灰青石','90968e',.80,14),
             ('cut1','旧青石','838b89',.80,12),
             ('cut2','霜灰券面','969b95',.75,10),
             ('joint','深灰石缝','505853',.82,12),
             ('wet','湿青石','505f5b',.53,10),
             ('tide','暗绿色潮痕','394b43',.57,15),
             ('panel','栏板浅青','979e99',.76,7),
             ('panel2','栏板灰青','8f9793',.78,9),
             ('cap','方柱压顶','aeb2a8',.70,9),
             ('step0','阶唇浅灰','a4a6a0',.71,21),
             ('step1','阶唇青灰','919994',.73,18),
             ('step2','阶唇磨石','999e9a',.75,20),
             ('post','米白方柱','c9c7b6',.74,18),
             ('ivory','象牙白横栏','d5d2c1',.67,17),
             ('socket','柱内榫眼','5e5b4b',.83,0),
             ('base','桥座石','777c71',.81,8),
             ('base2','岸石凿面','96968a',.81,11),
             ('wood','栗色护木','805031',.69,10),
             ('cedar','茶棕木枋','926441',.68,13),
             ('bark','深棕木梁','4b3023',.72,9))}
    M['iron'] = mat(_PREFIX+'黛黑扁铁','424846',.52,.42)
    M['pin'] = mat(_PREFIX+'旧铜栓帽','ad9671',.46,.48)
    _shangyi(c,M)
    for north,start,end,rows in (
        (True,(-2.95,28.15),(11.70,5.80),(
            (9.0696,4.82764,-.39108,-1.39469,1),
            (6.33203,-4.93519,-.39108,-1.39469,1),
            (24.87119,5.02904,.72233,1.31075,1),
            (20.72604,-4.42548,-.51985,-1.37281,-1))),
        (False,(27.4,-18.8),(40.55,-38.90),(
            (3.47722,2.45694,-.14326,1.50874,-1),
            (3.90701,-2.06929,.14326,-1.50874,1),
            (19.60285,1.90138,-.40293,1.41834,1),
            (20.02055,-2.35874,.08649,-1.42038,-1)))):
        B = _Bridge(start,end)
        for side in (-1,1):
            _rail(B,side,north,M)
            _fascia(B,side,north,M)
        _landing(B,north,M)
        _abutments(B,rows,M)
        B.g.save(c,_PREFIX+('生态岛北桥·方柱三栏' if north else '生态岛南桥·木枋与檐口'),
                 '既有桥位、桥面、柱灯与通行带不变。北桥三横栏按调研照推定，南桥沿原木板配色与旧外缘收口。')
