"""闵行校医院。保留 R11 门窗、题字、通道和前场，仅附加可见构造。"""
from studio import *


_P = 'R12·clinic·'
# campus_r11.build[69] 的世界坐标。第 1 边朝东，南端连续内退并折向西。
_PLAN = ((-299.58,311.58),(-285.81,312.65),(-280.69,283.43),(-284.22,282.67),
         (-282.77,276.97),(-284.97,270.84),(-292.74,269.80),(-296.85,288.10),
         (-297.10,293.51),(-298.36,298.08),(-299.05,303.05))
_COUNT = (3,7,0,1,1,2,4,1,1,1,2)


def _finishes():
    def coat(label, color, rough=.49, metal=.23, glow=0., grain=0.):
        return mat(_P+label,color,rough,metal,glow=glow,grain=grain)

    class Finishes:
        enamel = coat('灰绿烤漆','658b85',.45,.28)
        seal = coat('墨绿嵌条','275552',.49,.33)
        zinc = coat('银灰包边','bccbc7',.39,.49)
        light = coat('薄瓷白','e3e5dc',.51,.13)
        shade = coat('暗灰胶条','364746',.54,.11)
        mist = coat('雾绿下窗','96b1ab',.36,.18)
        cloud = coat('浅绿磨砂玻璃','b0c4bd',.4,.17)
        glass = coat('青灰上亮玻璃','57787e',.28,.22)
        face = coat('乳白字底','e2e6de',.42,.06,.126)
        glow = coat('檐下散光片','fff5de',.36,.07,.58)
        clay = coat('浅赭色屋面','aa7057',.74,.04,grain=6.1)
        ridge = coat('陶褐压缝','865743',.68,.09)
        lip = coat('砖红折边','965942',.58,.21)
    return Finishes()


class _Run:
    """沿各段真实墙体建局部坐标。正 u 向观者右，d 向室外，z 为绝对高度。"""
    def __init__(self,g,i,entry=False):
        a,b = _PLAN[i],_PLAN[(i+1)%len(_PLAN)]
        self.g = g
        self.L = hypot(a[0]-b[0],a[1]-b[1])
        self.angle = atan2(a[1]-b[1],a[0]-b[0])
        self.origin = pt(b,self.angle,14.833,.87) if entry else pt(b,self.angle,self.L/2)

    def p(self,u,d,z):
        return pt(self.origin,self.angle,u,-d,z)

    def box(self,u,d,z,w,t,h,m):
        self.g.box(self.p(u,d,z),w,t,h,self.angle,m)

    def rail(self,a,b,r,m,sides=10):
        self.g.tube(self.p(*a),self.p(*b),r,m,sides)

    def bar(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)


def _portal(p,m):
    b = p.box
    # 原字背 d=4.854，正面 4.895。保留 3 mm 退距，三处连接片藏于原笔画投影内。
    b(0,4.847,3.483,7.108,.008,1.104,m.face)
    for x,z in ((-.8164,3.7854),(.3039,4.3189),(.5422,4.1441)):
        b(x,4.854,z-.016,.034,.016,.032,m.shade)
    b(0,4.875,3.424,7.25,.091,.058,m.seal)
    b(0,4.916,4.614,7.36,.04,.072,m.enamel)
    b(0,4.914,4.598,7.304,.063,.021,m.zinc)
    # 雨棚边楣随原有中间高、两旁低的轮廓返到柱后。
    for sign in (-1,1):
        b(sign*3.592,4.853,3.461,.052,.08,1.156,m.zinc)
        b(sign*3.641,4.674,3.48,.056,.426,1.134,m.enamel)
        b(sign*3.612,4.606,3.477,.027,.29,1.134,m.seal)
        for i in range(5):
            u = sign*(3.659+(i+.5)*.595)
            b(u,4.694,3.499,.581,.036,.378,m.light)
            b(u,4.718,3.498,.58,.031,.082,m.enamel)
        b(sign*5.158,4.712,3.890,3.016,.073,.068,m.zinc)
        b(sign*6.611,2.836,3.496,.144,3.013,.405,m.light)
        b(sign*6.670,2.902,3.455,.088,3.184,.112,m.enamel)
        b(sign*6.623,2.849,3.900,.185,3.082,.081,m.seal)
        # 侧面端头包边，接回旧顶板和檐下。
        b(sign*6.565,2.844,3.797,.177,3.033,.039,m.zinc)
        b(sign*6.663,4.365,3.475,.079,.135,.46,m.enamel)
        # 柱原面 d=4.259。压条只在四道石缝间出现，保留柱脚与柱帽。
        for lo,hi in ((.768,1.37),(1.399,2.021),(2.050,2.671),(2.701,3.28)):
            b(sign*6.10,4.271,lo,.373,.035,hi-lo,m.light)
            b(sign*6.277,4.294,lo+.006,.041,.036,hi-lo-.012,m.enamel)
            b(sign*5.922,4.291,lo+.006,.028,.028,hi-lo-.012,m.zinc)
        b(sign*6.10,4.306,.407,.45,.049,.179,m.enamel)
        b(sign*6.10,4.305,3.329,.557,.071,.085,m.seal)
        # 门套两侧垂直压边，与壁灯和开启扇保持距离。
        b(sign*2.410,.837,.398,.025,.796,2.855,m.enamel)
        b(sign*2.517,1.359,.40,.088,.049,2.846,m.zinc)
        b(sign*3.836,1.305,.388,.071,.095,2.871,m.enamel)
        b(sign*3.848,1.319,3.237,.105,.122,.116,m.zinc)
        for h in (1.316,1.49):
            b(sign*3.108,1.093,h,1.018,.029,.026,m.zinc)
    b(0,1.449,3.299,7.594,.055,.113,m.enamel)
    b(0,1.479,3.298,7.61,.037,.026,m.zinc)
    # 将原五组灯留在各自的槽内。两道端框夹住原有六道横缝。
    for end in (-6.401,6.401):
        b(end,2.799,3.424,.085,3.186,.085,m.enamel)
    for u in (-4.771,-2.441,0.,2.441,4.771):
        for d in (2.669,3.031):
            b(u,d,3.432,1.708,.053,.069,m.enamel)
        for side in (-1,1):
            b(u+side*.849,2.85,3.434,.045,.32,.067,m.zinc)
    for u in (-5.964,-3.607,-1.218,1.218,3.607,5.964):
        b(u,2.808,3.461,.041,2.991,.042,m.zinc)
    for side in (-1,1):
        b(side*2.975,4.218,3.463,5.80,.085,.040,m.shade)
        b(side*2.975,4.218,3.448,5.733,.052,.018,m.glow)


def _handrails(p,m):
    # 原东侧正阶与北坡两条路线。新件仅附在已有扶手上，不占用铺地。
    def run(a,b,n,h,across):
        x,y,z = a
        length = hypot(b[0]-x,b[1]-y)
        dx,dy,dz = ((b[i]-a[i])/length for i in range(3))

        def point(t,q,r=0.):
            return (x+dx*t+across[0]*r,y+dy*t+across[1]*r,z+dz*t+q)

        # 灰绿色扶手包覆，端部回握弯管和接环都与原立柱相接。
        for j in range(n):
            a0 = j*length/n
            a1 = (j+1)*length/n
            p.rail(point(a0+.038,h),point(a1-.038,h),.039,m.seal,12)
            p.bar(point(a0+.012,.247,.026),point(a1-.012,.247,.026),.041,.103,m.enamel)
            p.bar(point(a0+.013,.255,.047),point(a1-.013,.255,.047),.012,.022,m.zinc)
        for j in range(n+1):
            u = j*length/n
            p.rail(point(u-.041,h),point(u+.041,h),.043,m.zinc,12)
            p.rail(point(u,.17),point(u,.343),.031,m.seal)
        for t,sg in ((0.,-1),(length,1)):
            path = [point(t,h)]
            for j in range(1,9):
                theta = j*pi/8
                path.append(point(t+sg*.118*sin(theta),h-.118*(1.-cos(theta))))
            for A,B in zip(path,path[1:]):
                p.rail(A,B,.031,m.enamel)
    for sign in (-1,1):
        run((sign*5.139,4.037,.36),(sign*5.139,5.505,.119),3,.856,(sign,0.))
        d = 2.481+sign*.881
        run((6.739,d,.36),(11.546,d,.079),3,.91,(0.,sign))

def _porch_windows(p,m):
    # 中间三跨被门洞切过。仅在两侧余窗内收口，最内侧止于现存门套外侧。
    for side in (-1,1):
        def b(x,d,z,w,t,h,matl):
            p.box(side*x,d,z,w,t,h,matl)
        b(4.812,1.084,.826,1.909,.251,.061,m.enamel)
        b(4.823,1.192,.841,1.91,.063,.052,m.zinc)
        b(4.831,1.038,3.158,1.884,.16,.089,m.seal)
        b(4.831,1.112,3.196,1.901,.048,.06,m.zinc)
        for x in (3.94,4.1464,4.897,5.679):
            b(x,1.044,.886,.053,.129,2.278,m.zinc)
            b(x,1.115,.898,.015,.021,2.242,m.light)
        # 避免将近门窄边误扩为整扇。下窗沿用外侧原有乳白与浅绿两种亮度。
        for j,(a,bx) in enumerate(((3.974,4.115),(4.18,4.862),(4.931,5.647))):
            width = bx-a
            mid = (bx+a)*.5
            b(mid,1.007,.897,width,.055,.693,m.cloud if j==1 else m.mist)
            b(mid,1.002,2.605,width,.047,.537,m.glass)
            for t in range(3):
                b(mid,1.037,1.40+.052*t,width-.008,.011,.013,m.cloud if j!=1 else m.mist)
        b(4.812,1.061,1.584,1.795,.077,.07,m.enamel)
        b(4.812,1.066,2.538,1.794,.088,.06,m.zinc)


def _east_windows(g,m):
    # 东面四分下窗、两边原有短竖屏均保留。按原框加折口、上亮和遮阳收边。
    p = _Run(g,1)
    b = p.box
    step = (p.L-.64)/7
    for j in range(7):
        u = (j-3)*step
        for level in range(3):
            if level==0 and 2<=j<=4:
                continue
            z = .86+level*3.9
            for sign in (-1,1):
                b(u+sign*1.554,.186,z+.022,.063,.193,2.347,m.enamel)
                b(u+sign*1.647,.274,z-.066,.078,.038,2.411,m.light)
            b(u,.194,z+2.325,3.127,.224,.058,m.shade)
            b(u,.641,z+2.406,3.503,.054,.051,m.enamel)
            b(u,.416,z-.121,3.491,.055,.068,m.zinc)
            b(u,.202,z+.756,3.115,.053,.045,m.enamel)
            # 十字窗中间原压条略薄，增加垫条，不压过上下原窗槛。
            b(u,.164,z+.031,.056,.092,2.264,m.zinc)
            for q in range(4):
                x = u+(q-1.5)*.7484
                b(x,.136,z+1.743,.67,.055,.533,m.glass)
                if not level:
                    for h in (.548,.596,.644):
                        b(x,.169,z+h,.651,.008,.010,m.light)
            for x in (u-1.31,u+1.31):
                p.bar((x,.181,z+2.34),(x,.516,z+2.405),.054,.064,m.zinc)
        # 两组原有竖格栅的前沿在 d=.518，固定点按原脚逐层收口。
        if j in (1,5):
            for h in (4.16,7.69,8.13,11.51):
                b(u-1.6985,.296,h,.393,.609,.068,m.enamel)
    # 在主阶和坡道外侧减弱粉色墙脚对比，避免落到台阶和车位。
    for sign in (-1,1):
        b(sign*10.72,.239,.387,8.053,.037,.265,m.enamel)
        b(sign*10.72,.263,.616,8.076,.022,.042,m.zinc)


def _side_windows(g,i,m):
    p = _Run(g,i)
    b = p.box
    n = _COUNT[i]
    if not n:
        return
    step = (p.L-.64)/n
    # 原单跨宽窗的半宽上限 1.83 米。按玻璃面而非勒脚外边定位。
    width = min(3.66,.74*step)
    for col_idx in range(n):
        x = (col_idx-(n-1)/2)*step
        for floor in range(3):
            z = .86+3.9*floor
            for side in (-1,1):
                b(x+side*(width/2+.043),.162,z+.012,.079,.158,2.364,m.light)
                b(x+side*(width/2+.037),.251,z+.029,.044,.031,2.315,m.enamel)
            b(x,.162,z+2.312,width+.093,.161,.058,m.shade)
            b(x,.192,z+2.371,width+.304,.412,.119,m.light)
            b(x,.401,z+2.352,width+.319,.066,.078,m.enamel)
            b(x,.199,z-.076,width+.307,.414,.087,m.enamel)
            b(x,.412,z-.049,width+.314,.029,.059,m.zinc)
            b(x,.149,z+.763,width+.015,.097,.06,m.zinc)
            b(x,.161,z+1.67,width+.018,.082,.077,m.zinc)
            for q in (-1,0,1):
                b(x+q*width*.25,.148,z+.024,.054,.093,2.279,m.zinc)
            for q in range(4):
                u = x+(q-1.5)*width*.25
                w = width/4-.061
                b(u,.126,z+1.756,w,.034,.522,m.glass)
                if floor==0 or i in (0,3,4,5):
                    b(u,.141,z+.03,w,.067,.715,
                      m.cloud if (col_idx+q+floor+i)%4==0 else m.mist)
                if floor==0:
                    for h in (.54,.59,.64):
                        b(u,.178,z+h,w-.016,.014,.011,m.light)


def _corners(g,m):
    # 沿南端凹入的空白短墙折返，浅色竖条与实有转角相切。
    for i in (0,1,2,3,4,5,6,10):
        p = _Run(g,i)
        b = p.box
        for sign in (-1,1):
            x = sign*(p.L/2-.345)
            for z,height in ((.755,3.087),(4.055,3.691),(7.951,3.953)):
                b(x,.129,z,.264,.27,height,m.light)
                b(x,.272,z+.029,.103,.044,height-.051,m.enamel)
        if i!=1:
            for h in (3.911,7.811,11.846):
                b(0,.157,h,p.L-.102,.337,.098,m.light)
                b(0,.335,h+.021,p.L-.142,.049,.073,m.enamel)
            b(0,.234,.391,p.L-.198,.044,.262,m.enamel)
            b(0,.259,.618,p.L-.181,.028,.039,m.zinc)
    # 短墙无旧玻璃，保留实墙，不在拐角开门、开窗或挂新牌。
    turn = _Run(g,2)
    for z in (1.083,4.971,8.881):
        turn.box(0,.038,z,2.372,.091,2.206,m.enamel)
        for j in range(10):
            x = (j-4.5)*.235
            turn.box(x,.117,z+.056,.148,.082,2.092,m.light)
            turn.box(x+.071,.149,z+.048,.021,.054,2.118,m.zinc)


def _cover(g,m):
    # 两块设备底座都在原 12.15 米面上，按原轮廓内缩。以横截面开洞避让。
    plant = ((-292.737,-286.22,287.847,293.763),(-288.547,-286.18,304.119,305.986))
    normals = []
    for i,(x,y) in enumerate(_PLAN):
        X,Y = _PLAN[(i+1)%len(_PLAN)]
        length = hypot(X-x,Y-y)
        normals.append(((y-Y)/length,(X-x)/length))
    verts = []
    for i,(x,y) in enumerate(_PLAN):
        a,b = normals[i-1]
        c,d = normals[i]
        scale = 1./(1.+a*c+b*d)
        verts.append((x,y,scale*(a+c),scale*(b+d)))

    def rim(v,r,z):
        x,y,a,b = v
        return (x+r*a,y+r*b,z)

    # 俯视可见暖色屋面，保持屋脊、设备和旧檐口标高关系。折边两道明暗线。
    base = 12.177
    profile = ((-.161,base),(-.161,12.489),(.499,12.489),(.499,12.334),(.465,12.334))
    for a,b in zip(verts,verts[1:]+verts[:1]):
        for j,((r,z),(R,Z)) in enumerate(zip(profile,profile[1:])):
            g.face([rim(a,r,z),rim(b,r,z),rim(b,R,Z),rim(a,R,Z)],
                   (m.lip,m.clay,m.lip,m.shade)[j])
    # 屋面分幅沿东西向。按固定格距横切，单独处理小箱与机房的相交区间。
    outline = [rim(a,-.161,base)[:2] for a in verts]
    cuts = {y for x,y in outline} | {v for x,X,y,Y in plant for v in (y,Y)}
    rows = []
    for j in range(1,45):
        y = 269.66+j*.972
        if y < max(cuts)-.13 and min(abs(y-s) for s in cuts)>.054:
            cuts.update((y-.016,y+.016))
            rows.append(y)
    cuts = sorted(cuts)
    for a,b in zip(cuts,cuts[1:]):
        mid = (a+b)*.5
        edges = []
        for (x,y),(X,Y) in zip(outline,outline[1:]+outline[:1]):
            if min(y,Y)<mid<max(y,Y):
                slope = (X-x)/(Y-y)
                edges.append((x+(a-y)*slope,x+(b-y)*slope))
        edges.sort(key=sum)
        spans = list(zip(edges[::2],edges[1::2]))
        for x,X,y,Y in plant:
            if y<mid<Y:
                parts = []
                for lo,hi in spans:
                    if X<=sum(lo)/2 or x>=sum(hi)/2:
                        parts.append((lo,hi))
                    else:
                        if sum(lo)/2<x:
                            parts.append((lo,(x,x)))
                        if sum(hi)/2>X:
                            parts.append(((X,X),hi))
                spans = parts
        for (l,L),(r,R) in spans:
            face = [(l,a,base)]
            if r-l>.0002:
                face.append((r,a,base))
            face.append((R,b,base))
            if R-L>.0002:
                face.append((L,b,base))
            g.face(face,m.ridge if any(abs(mid-v)<.0001 for v in rows) else m.clay)


def decorate(s):
    c = col(s,'R12·clinic·校医院')
    m = _finishes()
    g = Craft()
    porch = _Run(g,1,True)
    _portal(porch,m)
    _handrails(porch,m)
    _porch_windows(porch,m)
    g.save(c,_P+'东廊红字衬框与扶手','沿原门轴、原题字、双柱、三级正阶及北坡。收口和配色为外观推演。')
    g = Craft()
    _east_windows(g,m)
    for i in range(len(_PLAN)):
        if i!=1:
            _side_windows(g,i,m)
    _corners(g,m)
    _cover(g,m)
    g.save(c,_P+'灰绿窗套与折角屋面','俯视影像与原校医院外壳校核。保留三排主窗，分格、折边和表面构造为推演。')
    return c
