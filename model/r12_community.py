"""闵行学生社区及铁路南侧实验楼。仅增建，坐标取自 R11 的米制外轮廓。"""
from studio import *


_PREFIX = 'R12·community·'
_NAMES = {41: '学生共享空间', 53: '学生发展空间', 72: '生物实验室'}
# campus_r11.build 的首环，已经做过 y 翻号。顺时针，窗格按各实际边逐跨计数。
_PLAN = {
    41: (((-239.12,534.71),(-226.83,538.27),(-216.07,498.52),(-201.73,503.62),
          (-199.69,498.52),(-205.32,489.35),(-224.78,484.76)), (3,10,4,1,2,5,12), 6),
    53: (((-313.96,457.29),(-320.11,459.33),(-325.22,457.8),(-329.33,466.47),
          (-313.45,472.58),(-325.74,504.18),(-314.99,508.77),(-296.54,460.86)),
         (1,1,2,4,8,3,12,4), 6),
    72: (((-111.04,374.62),(-46.67,374.66),(-14.46,388.18),(-7.32,378.44),
          (-36.52,357.8),(-111.82,363.41)), (15,8,3,9,18,3), 4),
}
# 旧屋面凸起的外包投影。实验室中段机房与旁边的小箱相接，留一个联合缺口。
_PLANT = {
    41: ((-233.605,-231.255,518.936,520.786),(-231.408,-224.908,516.215,522.115),
         (-212.249,-209.899,492.435,494.285)),
    53: ((-316.616,-310.116,485.430,491.330),),
    72: ((-95.363,-93.013,368.346,370.196),(-69.292,-62.792,366.065,371.965),
         (-63.993,-61.643,366.349,368.199),(-39.720,-37.370,363.961,365.811),
         (-14.978,-12.628,377.091,378.941)),
}


def _palette():
    def finish(name, colour, rough=.55, metal=.18, grain=0.):
        return mat(_PREFIX+name, colour, rough, metal, grain=grain)

    class Paint:
        soil = finish('深棕泛水', '57382f', .59)
        clay = finish('棕红披檐', '884c3e', .68, .05, 7.)
        plain = finish('褐陶檐面', '79463b', .68, .05, 7.)
        seam = finish('陶瓦压棱', 'a66951', .61)
        tar = finish('暖灰屋心', '635e55', .78, .04, 4.)
        zinc = finish('铅灰折板', '454e50', .54, .21, 5.)
        ridge = finish('折板立缝', '788384', .42, .39)
        edge = finish('浅铝收口', 'c0c2ba', .41, .39)
        ivory = finish('暖白窗套', 'e1d8c4', .57)
        bronze = finish('茶铜压条', '845c42', .46, .32)
        timber = finish('浅木色格片', 'a97b52', .61, .09, 6.)
        iron = finish('墨灰托架', '434849', .48, .38)
        jade = finish('青灰窗梃', '738e90', .44, .32)
        shade = finish('水色上亮', '708d96', .32, .17)
        shade2 = finish('灰蓝上亮', '577681', .31, .19)
        silk = finish('浅麻帘面', 'adaba0', .81, .0)
    return Paint()


class _Wall:
    """u 沿墙向右，d 从外墙向外。门面处 d=0.30 对应 annex 原点。"""
    def __init__(self, g, a, b):
        self.g = g
        self.origin = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        self.angle = atan2(a[1]-b[1], a[0]-b[0])
        self.length = hypot(a[0]-b[0], a[1]-b[1])

    def at(self, u, d, z):
        return pt(self.origin, self.angle, u, -d, z)

    def box(self, u, d, z, width, depth, height, m):
        self.g.box(self.at(u,d,z), width, depth, height, self.angle, m)

    def pane(self, u, d, z, width, height, m):
        left,right = u-width/2,u+width/2
        self.g.face([self.at(left,d,z),self.at(right,d,z),
                     self.at(right,d,z+height),self.at(left,d,z+height)], m)
        # 折回玻璃基面，不把上亮架到旧横梃前方。
        self.g.face([self.at(left,d,z),self.at(left,.111,z),
                     self.at(right,.111,z),self.at(right,d,z)], m)


def _corners(poly):
    # 邻边法线交点，保留内折阴角，斜边不以矩形替代。
    ns = []
    for (x,y),(a,b) in zip(poly,poly[1:]+poly[:1]):
        length = hypot(a-x,b-y)
        ns.append(((y-b)/length,(a-x)/length))
    bis = []
    for (x,y),(a,b) in zip(ns[-1:]+ns[:-1],ns):
        div = 1.+a*x+b*y
        bis.append(((x+a)/div,(y+b)/div))
    return [(p,q) for p,q in zip(poly,bis)]


def _deck(g, corners, k, z, m):
    # 纵切内圈。每条带以奇偶交点配对，减去原有设备底座，避免整片穿过机房。
    ring = [(x-.145*u,y-.145*v) for (x,y),(u,v) in corners]
    holes = [(x-.004,X+.004,y-.004,Y+.004) for x,X,y,Y in _PLANT[k]]
    cuts = sorted({x for x,y in ring} | {v for a,b,c,d in holes for v in (a,b)})
    for a,b in zip(cuts,cuts[1:]):
        mid = (a+b)*.5
        edges = []
        for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):
            if min(x,X) < mid < max(x,X):
                slope = (Y-y)/(X-x)
                edges.append((y+slope*(a-x),y+slope*(b-x)))
        edges.sort(key=sum)
        intervals = list(zip(edges[::2], edges[1::2]))
        for x,X,y,Y in holes:
            if not x < mid < X:
                continue
            parts = []
            for lo,hi in intervals:
                if y >= sum(hi)/2 or Y <= sum(lo)/2:
                    parts.append((lo,hi))
                else:
                    if y > sum(lo)/2:
                        parts.append((lo,(y,y)))
                    if Y < sum(hi)/2:
                        parts.append(((Y,Y),hi))
            intervals = parts
        for (y,q),(Y,Q) in intervals:
            pts = [(a,y,z),(b,q,z)]
            if Q-q > .0002:
                pts.append((b,Q,z))
            if Y-y > .0002:
                pts.append((a,Y,z))
            g.face(pts, m.zinc if k == 72 else m.tar)
    if k == 72:
        # 铁路侧与南檐各按本翼长度分跨。两翼交界共用一条斜压边。
        for i,j,h,l,count in ((0,1,5,4,57),(1,2,4,3,29)):
            for r in range(1,count+(i==0)):
                def between(p,q):
                    return tuple(a+(b-a)*r/count for a,b in zip(ring[p],ring[q]))
                x,y = between(i,j)
                X,Y = between(h,l)
                dx,dy = X-x,Y-y
                length = hypot(dx,dy)
                spans = [(.052/length,1.-.052/length)]
                fold = r==count
                for xa,xb,ya,yb in holes:
                    # 直线与轴对齐机座求交。留出压边宽度，避免穿入小箱及机房。
                    pad = .113 if fold else .065
                    lo,hi = 0.,1.
                    for u,v,p,q in ((x,dx,xa-pad,xb+pad),(y,dy,ya-pad,yb+pad)):
                        if abs(v) < 1e-8:
                            if not p < u < q:
                                hi = -1.
                            continue
                        a,b = sorted(((p-u)/v,(q-u)/v))
                        lo,hi = max(lo,a),min(hi,b)
                    if lo < hi:
                        spans = [(a,b) for c,d in spans
                                 for a,b in ((c,min(lo,d)),(max(hi,c),d)) if b>a]
                for a,b in spans:
                    if (b-a)*length > .12:
                        g.beam((x+a*dx,y+a*dy,z+.016),(x+b*dx,y+b*dy,z+.016),
                               .178 if fold else .046,.039,m.edge if fold else m.ridge)


def _roof(g, k, m):
    plan = _PLAN[k][0]
    corners = _corners(plan)
    lab = k == 72
    z = 12.15 if lab else 16.05
    _deck(g, corners, k, z+.022, m)
    # 旧檐顶在屋面以上 0.30 m，先立边，再沿各段斜收。按原设备缩窄局部坡带。
    notches = {(41,1):(.32,.60,1.90), (41,6):(.57,.78,.66),
               (53,4):(.29,.64,1.33), (53,6):(.27,.53,1.33)}
    for i,((A,U),(B,V)) in enumerate(zip(corners,corners[1:]+corners[:1])):
        def pos(t,d,h):
            return ((A[0]+d*U[0])*(1-t)+(B[0]+d*V[0])*t,
                    (A[1]+d*U[1])*(1-t)+(B[1]+d*V[1])*t, z+h)

        def band(d,h,D,H,finish):
            face = [pos(0,d,h),pos(1,d,h),pos(1,D,H),pos(0,D,H)]
            g.face(face[::-1] if d>0 and d==D and H>h else face, finish)

        if lab:
            band(-.145,.022,-.145,.365,m.zinc)
            band(-.145,.365,.535,.365,m.ridge)
            band(.535,.365,.535,.186,m.zinc)
            band(.535,.186,.465,.186,m.edge)
            continue
        band(.602,.273,.465,.273,m.soil)
        band(.602,.273,.602,.368,m.ivory)
        band(.602,.368,.602,.512,m.soil)
        band(.638,.512,.602,.512,m.clay)
        band(.638,.512,.638,.555,m.seam)
        run = 2.70 if k==41 else 2.46
        left,right,narrow = notches.get((k,i),(1.,1.,run))
        spans = [(0.,left,run),(left,right,narrow),(right,1.,run)]

        def top(t,d,lift=0.):
            return pos(t,d,.555+(.638-d)*.237+lift)

        length = hypot(A[0]-B[0],A[1]-B[1])
        for a,b,width in spans:
            if b <= a:
                continue
            n = max(1, round(length*(b-a)/.51))
            for j in range(n):
                l = a+(b-a)*j/n
                r = a+(b-a)*(j+1)/n
                # 披檐压棱做出小起伏，顺折角分扇。每片仅用三个四边面。
                tile = m.plain if (j+2*i)%7 in (0,1) else m.clay
                splits = ((l,0.),(l+.075*(r-l),.03),(l+.151*(r-l),0.),(r,0.))
                for f,((p,H),(q,J)) in enumerate(zip(splits,splits[1:])):
                    g.face([top(p,-width,H),top(q,-width,J),top(q,.638,J),top(p,.638,H)],
                           (m.seam,m.plain,tile)[f])
                    if f < 2:
                        g.face([top(p,.638,H),top(q,.638,J),top((q,p)[f],.638)], m.soil)
                        g.face([top(q,-width,J),top(p,-width,H),top((q,p)[f],-width)], m.soil)
            g.face([top(b,-width),top(a,-width),pos(a,-width,.022),pos(b,-width,.022)],m.soil)
        if narrow < run:
            for t in (left,right):
                side = [top(t,-run),top(t,-narrow),pos(t,-narrow,.022),pos(t,-run,.022)]
                g.face(side if t==right else side[::-1],m.soil)

def _windows(g, k, m):
    plan, counts, front = _PLAN[k]
    lab = k == 72
    for i, (a,b) in enumerate(zip(plan,plan[1:]+plan[:1])):
        wall = _Wall(g,a,b)
        step = (wall.length-.64)/counts[i]
        width = step*(.74 if lab else .61)
        height = 2.301 if lab else 2.028
        transom = 1.68 if lab else 1.48
        trim = m.jade if lab else m.ivory if k==53 else m.bronze
        # 原台板上沿为 +.88，玻璃面 d=.111，压条在 .123/.124。
        # 补窗洞两侧、上口和窄正边，旧十字梃、窗台和窗间柱保持可见。
        for j in range(counts[i]):
            x = step*(j+.5-counts[i]/2)
            for floor in range(3 if lab else 4):
                if floor==0:
                    if i==front and abs(x)<4.:
                        continue
                    # 东端转角的两扇旧窗紧靠 R11 红线围挡，保留原状。
                    if lab and (i,j) in ((2,0),(3,8)):
                        continue
                z = .86+3.90*floor
                key = (7*i+3*j+11*floor+k)%17
                d = .205 if lab else .283 if k==53 else .245
                lintel = not lab and floor==3
                # 以窗内侧为起点绕洞口，转折处共用截面。只铺可见的折边。
                def section(offset, depth):
                    r = width/2+offset
                    top = height-.001 if lintel else height+.02+offset
                    return [wall.at(x+sign*r,depth,z+level)
                            for sign,level in ((-1,.021),(-1,top),(1,top),(1,.021))]

                inner = section(.027,.093)
                outer = section(.027,d)
                edge = section(.067,d)
                back = section(.067,.093)
                for l,r,c in ((inner,outer,m.iron),(outer,edge,trim),(edge,back,trim)):
                    for p in ((0,2) if lintel else (0,1,2)):
                        g.face([l[p],l[p+1],r[p+1],r[p]],c)
                # 上亮分两格，避开原有中梃。少量窗帘落下，老玻璃仍保留。
                for side in (-1,1):
                    u = x+side*(width/4+.016)
                    wall.pane(u,.116,z+transom+.055,width/2-.04,height-transom-.063,
                              m.shade if (key+side)%5<3 else m.shade2)
                    if (key+side)%11==0 and floor>0 and not lab:
                        fall = (.33,.61,.91)[(j+floor)%3]
                        wall.pane(u,.117,z+transom-fall,width/2-.047,fall-.012,m.silk)
                if lab:
                    # 每半扇各加一道窄竖梃，顶到底都避开原横梃。
                    for dx in (-.25,.25):
                        wall.box(x+dx*width,.150,z+.019,.049,.081,height-.026,m.edge)
                elif k==53:
                    wall.box(x,.156,z+.019,.079,.092,height-.020,m.ivory)
                else:
                    wall.box(x,.162,z+transom-.008,width+.018,.085,.071,m.timber)


def _river(g, wall, m):
    # 共享楼西面，原三片木格栅按 268 mm 出挑、68 mm 落差排列。
    # 端部与中间用薄斜臂接入窗间墙，避开原四根檐柱。
    for z in (6.90,10.792,14.683):
        for a,b in ((-22.545,-1.945),(1.925,22.525)):
            wall.box((a+b)/2,1.582,z-.184,b-a,.084,.147,m.timber)
            piers = (-21.387,-17.109,-8.555,-4.277,4.277,8.555,12.832,17.109,21.387)
            for x in (a+.073,b-.073,*(p for p in piers if a<p<b)):
                # 托件从砖墙开始，水平段接原第一格，末端斜向支住外缘。
                wall.box(x,.455,z-.036,.073,.944,.090,m.iron)
                g.beam(wall.at(x,.90,z-.02),wall.at(x,1.57,z-.192),.074,.080,m.iron)
        wall.box(0,.424,z+.105,3.738,.872,.12,m.ivory)
        wall.box(0,.892,z+.104,3.76,.08,.15,m.bronze)
    # 两组背水转角窗，沿各自的斜向折回，不横跨凹角和路径。
    for i in (4,5):
        q = _Wall(g,_PLAN[41][0][i],_PLAN[41][0][i+1])
        for z in (3.86,7.76,11.66,15.56):
            q.box(0,.335,z+.125,q.length-.26,.684,.156,m.clay)
            q.box(0,.693,z+.217,q.length-.21,.091,.080,m.ivory)
        step = (q.length-.64)/_PLAN[41][1][i]
        for j in range(_PLAN[41][1][i]):
            x = (j+.5-_PLAN[41][1][i]/2)*step
            for z in (6.914,10.814,14.704):
                q.box(x,.36,z,.61*step+.33,.728,.109,m.timber)


def _east(g, wall, m):
    # 发展空间东面，R11 两组各八片百叶上、下端原有空隙。
    for j,z in enumerate((4.209,8.117,12.025,15.943)):
        for left in (-16.392,15.65):
            mid = left+3.5*.457
            for level in (z-3.50,z-.39):
                wall.box(mid,.745,level,3.46,1.511,.107,m.bronze)
                wall.box(mid,1.522,level+.016,3.47,.062,.072,m.ivory)
            for t in range(8):
                x = left+t*.457
                wall.box(x,1.514,z-3.397,.062,.056,3.014,m.timber)
        # 跨层片底脚和顶帽，从墙皮到叶片背面。首层入口完全留空。
        for x in (-21.33,-14.22,-7.11,0.,7.11,14.22,21.33):
            if not j and not x:
                continue
            for level in (z-3.733,z-.339):
                wall.box(x,.51,level,.127,1.032,.118,m.iron)
        for lo,hi in ((-25.492,-5.807),(-4.833,25.492)):
            wall.box((lo+hi)/2,1.413,z+.078,hi-lo,.075,.106,m.bronze)
    # 南侧斜墙用单跨的浅侧翼，不加门牌或新的入口。
    q = _Wall(g,_PLAN[53][0][-1],_PLAN[53][0][0])
    step = (q.length-.64)/4
    for floor in range(4):
        for j in range(4):
            x = (j-1.5)*step
            level = .89+3.9*floor
            for sign in (-1,1):
                q.box(x+sign*(step*.305+.176),.306,level,.138,.63,2.314,m.ivory)
            q.box(x,.31,level+2.304,.61*step+.499,.646,.146,m.ivory)
            q.box(x,.66,level+2.314,.61*step+.499,.076,.104,m.bronze)


def _rail(g, wall, m):
    # 实验室主翼双层窄挑板，沿原来每跨 9.144 m 的分界封边。
    for z in (3.905,7.804,11.706):
        for j in range(-4,4):
            if z<4. and j in (-1,0):
                continue
            x = (j+.5)*9.144
            wall.box(x,1.479,z-.406,9.117,.086,.30,m.jade)
            wall.box(x,1.538,z-.155,9.117,.052,.054,m.edge)
            for dx in (-3.89,3.89):
                wall.box(x+dx,.337,z-.50,.077,.702,.227,m.iron)
                wall.box(x+dx,.182,z-.987,.114,.383,.17,m.jade)
    # 顺着东端转折，入口长翼的宽窗转为按短翼九个实有开间分组的窄挑板。
    q = _Wall(g,_PLAN[72][0][3],_PLAN[72][0][4])
    step = (q.length-.64)/9
    for z in (3.55,7.45,11.35):
        for j in range(3):
            x = (j-1)*step*3
            q.box(x,.415,z,step*3-.105,.84,.153,m.edge)
            q.box(x,.862,z-.04,step*3-.105,.089,.191,m.jade)
            for dx in (-step,step):
                g.beam(q.at(x+dx,-.006,z+.422),q.at(x+dx,.768,z+.127),
                       .064,.067,m.iron)
    # 接回已有成对立管，避开底层通道与门斗，不延伸到地面。
    for x in (-26.894,-14.81,12.66,27.23):
        for h in (2.841,6.703,10.565):
            wall.box(x,.369,h+.007,.162,.746,.076,m.iron)
            wall.box(x,1.062,h-.018,.578,.072,.128,m.edge)


def decorate(s):
    c = col(s,'R12·community·学生发展空间、学生共享空间、生物实验室')
    m = _palette()
    for k in (41,53,72):
        plan,_,i = _PLAN[k]
        g = Craft()
        _roof(g,k,m)
        _windows(g,k,m)
        wall = _Wall(g,plan[i],plan[(i+1)%len(plan)])
        {41:_river,53:_east,72:_rail}[k](g,wall,m)
        g.save(c,_PREFIX+_NAMES[k]+'·檐窗',
               '依闵行校区俯视影像、旧屋面和窗跨补建。构造、分缝和饰面是外观推演。')
    return c
