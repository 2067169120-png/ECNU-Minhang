"""闵行两座冬厅。沿 R11 实际窗跨与门轴放样，保留原门、标识及室外交通。
局部 x 为面向楼时的右侧，y 向外，z 用世界标高。依据见 qa/r12_dining/sources.md。
"""
from studio import *
import math

_TAG = 'R12·dining·'
# build[54] 河西，build[40] 河东。上游二维 y 已转为北向。
_DAY = [(-328.30,382.88),(-321.13,391.55),(-324.20,401.74),(-308.32,419.58),
        (-291.42,421.62),(-283.23,382.37),(-327.79,376.26)]
_MOON = [(-213.19,439.61),(-193.83,444.42),(-188.39,441.41),
         (-182.34,424.56),(-163.59,411.31),(-202.30,400.48)]


class _Wall:
    def __init__(self, g, points, edge, along=0., out=0.):
        self.g = g
        a, b = points[(edge+1) % len(points)], points[edge]
        self.angle = math.atan2(b[1]-a[1], b[0]-a[0])
        self.origin = pt(a, self.angle, along, -out, 0.)
        self.length = math.dist(a,b)

    def p(self, x, y, z):
        return pt(self.origin, self.angle, x, -y, z)

    def box(self, x, y, z, w, d, h, finish):
        self.g.box(self.p(x,y,z), w,d,h,self.angle,finish)

    def beam(self, a,b,w,h,finish):
        self.g.beam(self.p(*a),self.p(*b),w,h,finish)

    def face(self, coords, finish):
        self.g.face([self.p(*v) for v in coords],finish)

    def pane(self, l,r,y,z,t,finish):
        self.face([(l,y,z),(r,y,z),(r,y,t),(l,y,t)],finish)


def _palette():
    def m(n, c, r=.42, metal=.0, grain=.0):
        return mat(_TAG+n, c, r,metal,grain=grain)
    return dict(
        ridge=m('赤褐檐顶','835747',.62,.09,grain=5.2),
        flashing=m('棕灰泛水','70554b',.54,.21,grain=4.3),
        clay=m('冬日陶板','b27151',.64,grain=7.3),
        clay2=m('冬日浅陶板','bf8062',.64,grain=7.3),
        burnt=m('赤褐陶板侧面','884e38',.59,grain=7.8),
        sand=m('米灰石材','d4c1a6',.66,grain=6.2),
        bronze=m('深铜窗框','614636',.31,.49),
        gold=m('香槟色压边','c6ab86',.3,.54),
        timber=m('冬日檐底暖色板','a98061',.52,.08),
        reveal=m('窗洞暗边','35383a',.51,.17),
        celadon=m('冬月青绿板','628584',.42,.25),
        deep=m('青石色窗侧','405d60',.5,.16),
        pale=m('月白色挑板','e0e0d4',.49,.15),
        tin=m('灰银压边','b1c2c4',.3,.48),
        silver=m('浅银铝框','d1dada',.28,.55),
        soffit=m('青灰檐底','788b8e',.5,.17),
        warmglass=[m('冬日高窗玻璃'+n,col,.153,.42) for n,col in
                   zip('甲乙丙',('586962','706959','53615e'))],
        coolglass=[m('冬月高窗玻璃'+n,col,.14,.48) for n,col in
                   zip('甲乙丙',('51767b','61888a','48656e'))])


def _eaves(c, points, m, warm):
    # R11 导出对象 958、963 的压顶高 11.823 / 12.063。按照多边形相邻边的
    # 外法线求斜接点，檐底、立面、上翻口逐段共用同一截面。
    g = Craft()
    top = 11.823 if warm else 12.063
    if warm:
        profile = [(-.024,-.632),(.59,-.632),(.847,-.535),(.847,-.442),
                   (.818,-.421),(.818,-.173),(.889,-.151),(.889,-.081),
                   (.938,-.052),(.938,.046),(-.29,.046)]
        keys = ['burnt','bronze','gold','reveal','clay','burnt','bronze','gold','gold','bronze']
    else:
        profile = [(-.024,-.507),(.63,-.507),(.768,-.431),(.768,-.365),
                   (.736,-.348),(.736,-.163),(.823,-.136),(.823,-.063),
                   (.875,-.037),(.875,.053),(-.28,.053)]
        keys = ['soffit','deep','silver','reveal','celadon','deep','pale','tin','pale','tin']
    # 俯视可辨褐色外带和浅色屋心。沿外轮廓和内凹折点连续回折，在原
    # 屋心压条之上留空，末端折回原屋面，不碰设备。
    profile.extend([(-.34,.094),(-.48,.094),(-.52,.074),
                    (-2.64,-.017),(-2.665,.004),(-2.741,.004),
                    (-2.797,-.04),(-2.797,-.203)])
    keys.extend(['flashing','ridge','flashing','ridge','flashing',
                 'gold' if warm else 'tin','flashing','flashing'])
    rings=[]
    for i,b in enumerate(points):
        a,d=points[i-1],points[(i+1)%len(points)]
        def outer(u,v):
            L=math.dist(u,v)
            return ((u[1]-v[1])/L,(v[0]-u[0])/L)
        v,w=outer(a,b),outer(b,d)
        scale=1.+v[0]*w[0]+v[1]*w[1]
        dx,dy=(v[0]+w[0])/scale,(v[1]+w[1])/scale
        rings.append([(b[0]+dx*r,b[1]+dy*r,top+z) for r,z in profile])
    for i,b in enumerate(rings):
        a=rings[(i+1)%len(rings)]
        for j,key in enumerate(keys):
            g.face([a[j],b[j],b[j+1],a[j+1]],m[key])
        # 外立板沿原墙等距分段，节点不跨转角。
        n=round(math.dist(a[4],b[4])/(1.63 if warm else 2.04))
        f=_Wall(g,points,i)
        for k in range(1,n):
            u=k/n
            q=tuple(x+(y-x)*u for x,y in zip(a[4],b[4]))
            h=profile[5][1]-profile[4][1]
            g.box((q[0],q[1],q[2]+.005),.021,.026,h-.010,f.angle,m['burnt' if warm else 'deep'])
    g.save(c,_TAG+('冬日厅·折线陶檐与挑底' if warm else '冬月厅·青白双层檐口'),
           '参照俯视影像的褐色边带沿旧女儿墙斜接，边带宽度和折边为推演。保留原屋心与风管。')


def _day_front(c,m):
    g=Craft()
    for edge,n in ((2,7),(3,5),(4,11)):
        f=_Wall(g,_DAY,edge)
        step=(f.length-.90)/n
        # 斜面有原 960 号外遮阳，东面没有。阳角处不将两个窗带重叠放样。
        hood=edge in (2,3)
        for z in (7.452,3.722):
            # 西北门高跨和东侧雨篷拉杆保留空隙。
            spans=[(.21,f.length-.21)]
            if z<4 and edge in (2,4):
                spans=[(.21,9.365),(21.081,f.length-.21)] if edge==2 else [(.21,16.20),(23.891,f.length-.21)]
            for l,r in spans:
                x=(l+r)/2
                f.box(x,.304,z+.088,r-l,.386,.277,m['burnt'])
                f.box(x,.462,z+.349,r-l+.034,.196,.062,m['gold'])
                f.box(x,.405,z+.025,r-l-.02,.259,.071,m['bronze'])
                count=max(1,round((r-l)/1.56))
                for k in range(count):
                    u=l+(k+.5)*(r-l)/count
                    f.box(u,.511,z+.098,(r-l)/count-.022,.057,.254,
                          m['clay2' if k%5==1 else 'clay'])
        for i in range(n):
            x=.45+(i+.5)*step
            # 原玻璃外缘为 .220；保留原分格，深色高窗与上下层分开。
            half=step*.425
            for k,z in enumerate((.721,4.451,8.181)):
                if k==0 and ((edge==2 and 3<=i<=5) or (edge==4 and 4<=i<=6)):
                    continue
                left,right=x-half,x+half
                for sign in (-1,1):
                    xx=x+sign*(half+.035)
                    f.box(xx,.305,z-.041,.09,.235,2.542,m['bronze'])
                    f.box(xx,.438,z-.027,.057,.049,2.508,m['gold'])
                # 框内保留通透大窗，下方旧窗台外缘加窄折边。
                f.box(x,.532,z-.066,2*half+.167,.095,.059,m['bronze'])
                f.box(x,.465,z-.018,2*half+.171,.278,.036,m['gold'])
                f.box(x,.324,z+1.801,2*half+.027,.206,.064,m['bronze'])
                for j in range(3):
                    a=left+j*(right-left)/3
                    b=a+(right-left)/3
                    f.pane(a+.003,b-.003,.248,z+1.847,z+2.481,m['warmglass'][(i+j//2+k)%3])
                    if j:
                        f.box(a,.286,z+1.85,.051,.096,.632,m['bronze'])
                if not hood:
                    # 面向学林路的一侧按现有高窗做较浅的横向挑板。
                    f.box(x,.356,z+2.48,2*half+.255,.665,.093,m['burnt'])
                    f.box(x,.694,z+2.468,2*half+.27,.076,.122,m['clay'])
                    f.box(x,.695,z+2.578,2*half+.289,.098,.049,m['gold'])
                else:
                    # 挑檐没有盖住的空隙补上深窗楣和支承片。
                    f.box(x,.352,z+2.49,2*half+.084,.343,.088,m['bronze'])
                    for sign in (-1,1):
                        xx=x+sign*(half-.104)
                        f.beam((xx,.319,z+2.451),(xx,.802,z+2.662),.055,.072,m['bronze'])
            if i<n-1:
                u=x+step*.5
                for k,z in enumerate((.552,4.191,7.923)):
                    if k==0 and ((edge==2 and 2<=i<=5) or (edge==4 and 3<=i<=6)):
                        continue
                    f.box(u,.271,z,.173,.446,3.094,m['sand'])
                    f.box(u,.507,z+.027,.119,.057,3.039,m['clay'])
    g.save(c,_TAG+'冬日厅·陶板横带与折面深窗',
           '依原七跨斜面、五跨北墙和学林路十一跨的玻璃与遮阳外缘定位。')


def _day_entry(c,m):
    g=Craft()
    f=_Wall(g,_DAY,2,15.225,-.93)
    # 原题名在深度 4.34，正面中央 4.612 米保留，不在文字前覆层。
    for sign in (-1,1):
        x=sign*4.054
        f.box(x,4.197,3.491,3.443,.151,.268,m['burnt'])
        f.box(x,4.252,3.447,3.458,.127,.067,m['gold'])
        f.box(x,4.221,3.757,3.481,.169,.08,m['bronze'])
        for j in range(4):
            f.box(sign*(2.785+j*.846),4.282,3.518,.819,.055,.205,m['clay2' if j==1 else 'clay'])
        # 边梁回到砖墙，收住旧分片雨篷侧面的开口。
        f.box(sign*5.689,2.556,3.471,.183,3.243,.317,m['burnt'])
        f.box(sign*5.728,2.55,3.773,.164,3.267,.061,m['gold'])
        f.box(sign*5.718,2.567,3.414,.18,3.242,.07,m['bronze'])
        # 左侧旧坡道内扶手高至 1.320，端柱下段保留原饰面。
        foot=1.382 if sign<0 else .444
        f.box(sign*4.916,1.681,foot,.414,.143,3.367-foot,m['clay'])
        for x0 in (4.773,5.059):
            f.box(sign*x0,1.754,foot+.025,.036,.046,3.325-foot,m['gold'])
        f.box(sign*4.909,1.656,3.231,.494,.343,.237,m['bronze'])
        f.beam((sign*4.907,1.784,3.159),(sign*4.907,3.91,3.383),.152,.153,m['bronze'])
        f.beam((sign*4.907,1.783,3.086),(sign*4.907,3.905,3.31),.178,.045,m['gold'])
        f.box(sign*3.433,1.064,.408,.087,.50,2.876,m['bronze'])
        f.box(sign*3.454,1.334,.438,.052,.074,2.833,m['gold'])
        # 侧亮石质下槛不跨门扇。
        f.box(sign*4.215,1.177,.426,1.016,.289,.147,m['sand'])
        f.box(sign*4.215,1.243,.569,1.024,.181,.043,m['gold'])
    # 向上贴合已有檐底，避开原灯和中央题字。
    for j in range(-6,7):
        x=.866*j
        f.box(x,2.318,3.455,.756,1.921,.063,m['timber'])
        f.box(x,2.313,3.42,.796,.051,.05,m['bronze'])
    f.box(0,1.331,3.373,6.841,.246,.112,m['bronze'])
    f.box(0,1.435,3.354,6.864,.086,.039,m['gold'])
    f.box(0,1.31,3.296,6.86,.202,.067,m['burnt'])
    g.save(c,_TAG+'冬日厅·西北门暖色折檐与回梁',
           '按现有门扇和两端陶柱布置，原题名和侧坡不变。')
    g=Craft()
    q=_Wall(g,_DAY,4,20.048,-.54)
    for sign in (-1,1):
        x=sign*2.815
        q.box(x,.897,2.973,1.218,.258,.266,m['burnt'])
        q.box(x,.966,3.215,1.266,.172,.071,m['gold'])
        q.box(sign*2.211,.876,.366,.132,.215,2.763,m['bronze'])
        q.box(sign*2.222,.997,.399,.083,.053,2.705,m['gold'])
        q.beam((x,.95,3.035),(x,2.936,3.337),.166,.158,m['bronze'])
        q.beam((x,.949,2.946),(x,2.944,3.247),.19,.042,m['gold'])
        q.beam((sign*3.598,.677,3.531),(sign*3.598,3.096,3.475),.148,.207,m['bronze'])
        q.beam((sign*3.598,.677,3.647),(sign*3.598,3.096,3.591),.169,.039,m['gold'])
    q.box(0,3.157,3.377,7.303,.098,.17,m['burnt'])
    q.box(0,3.186,3.531,7.347,.119,.051,m['gold'])
    q.box(0,3.126,3.346,7.335,.197,.041,m['bronze'])
    q.box(0,.889,3.274,6.932,.202,.172,m['clay'])
    g.save(c,_TAG+'冬日厅·学林路侧门斜挑梁',
           '依原斜玻璃顶的坡度和跨度，向两侧与前沿折回。')


def _moon_front(c,m):
    # 964 的玻璃为 11 跨南面、12 跨西面、6 跨东南短面。
    # 966 的两组竖屏最外缘在墙前 .771，屏后不另覆窗。
    g=Craft()
    for edge,n in ((4,11),(5,12),(3,6)):
        f=_Wall(g,_MOON,edge)
        step=(f.length-.9)/n
        south=edge==4
        for level in (3.639,7.449,11.259):
            pieces=[(.215,f.length-.215)]
            if south:
                pieces=[(.211,3.989),(7.666,32.531),(36.208,39.985)]
                if level<4.:
                    pieces[1:2]=[(7.666,14.09),(26.104,32.531)]
            for left,right in pieces:
                mid=(left+right)/2
                length=right-left
                f.box(mid,.297,level+.023,length,.499,.129,m['deep'])
                f.box(mid,.472,level+.137,length+.02,.204,.116,m['celadon'])
                f.box(mid,.551,level+.243,length+.047,.127,.058,m['pale'])
                f.box(mid,.375,level-.012,length-.016,.327,.044,m['tin'])
        for i in range(n):
            x=.45+(i+.5)*step
            if south and i in (1,9):
                continue
            for k,z in enumerate((.735,4.545,8.355)):
                if south and k==0 and 4<=i<=6:
                    continue
                hw=step*.425
                # 原西侧坡道的内栏在墙前 .496 起。只收浅相邻窗套下沿
                # 和东侧竖框，保留窗的原始宽度及扶手的连续圆管。
                ramp=south and not k and i==3
                for s in (-1,1):
                    a=x+s*(hw+.067)
                    inset=.104 if ramp and s>0 else 0.
                    f.box(a,.343-inset/2,z-.04,.115,.352-inset,2.607,m['pale'])
                    f.box(a-s*.058,.454-inset,z+.019,.028,.166,2.504,m['deep'])
                    f.box(a+s*.019,.539-inset,z-.016,.072,.066,2.556,m['silver'])
                # 宽窗深套两端折回石墙。上部按原横梃分为三片气窗，
                # 下部保留原大玻璃、原反射和细窗框。
                cut=.159 if ramp else 0.
                f.box(x,.397-cut/2,z-.062,2*hw+.255,.398-cut,.084,m['deep'])
                f.box(x,.509-cut,z+.012,2*hw+.289,.212,.059,m['pale'])
                f.box(x,.393,z+2.533,2*hw+.256,.524,.099,m['pale'])
                f.box(x,.623,z+2.499,2*hw+.279,.134,.045,m['deep'])
                f.box(x,.625,z+2.617,2*hw+.271,.15,.041,m['silver'])
                for j in range(3):
                    l=x-hw+2*hw*j/3
                    r=l+2*hw/3
                    f.pane(l+.003,r-.003,.251,z+1.901,z+2.529,
                           m['coolglass'][(i+k+j//2)%3])
                    if j:
                        f.box(l,.291,z+1.899,.046,.102,.639,m['tin'])
                f.box(x,.319,z+1.845,2*hw+.069,.201,.069,m['tin'])
                # 连续窗带向两端短折墙回转，近门的一段保持空净。
                if k or not south:
                    f.box(x,.33,z+2.397,2*hw+.061,.174,.045,m['silver'])
    g.save(c,_TAG+'冬月厅·月白窗套与青石横梁',
           '按 964 号玻璃的标高及跨宽补三面回框，南面原竖屏和门廊前不加窗。')

    g=Craft()
    f=_Wall(g,_MOON,4,20.098,-.81)
    # 两组竖屏前提供实际的侧框与挑耳。原片位置和转角均未调整。
    for x in (-14.286,14.286):
        for side in (-1,1):
            u=x+side*1.713
            f.box(u,1.312,.305,.122,.498,11.281,m['deep'])
            f.box(u,1.578,.315,.103,.072,11.248,m['pale'])
            f.box(u+side*.066,1.413,.311,.036,.311,11.249,m['tin'])
        for level in (.356,4.125,7.936,11.555):
            f.box(x,1.573,level,3.521,.222,.102,m['pale'])
            f.box(x,1.629,level-.034,3.548,.117,.046,m['deep'])
        for j in range(3):
            z=1.212+j*3.81
            for s in (-1,1):
                u=x+s*1.696
                f.beam((u,.938,z),(u,1.416,z+.235),.097,.106,m['tin'])
    g.save(c,_TAG+'冬月厅·两侧竖屏折框',
           '沿既有竖屏收口，端框按原板深度回到粉白外墙。')


def _moon_entry(c,m):
    g=Craft()
    f=_Wall(g,_MOON,4,20.098,-.81)
    def bow(x):
        return 4.05-.92*(x/6.174)**2

    # 原 14 段弧梁最宽 12.348 米，取相同节点，两端闭口。
    # 下口通长，上口在楼名两端竖向收口。端点落在旧折线弦上。
    low=[(-.035,3.363),(-.038,3.325),(-.117,3.315),(-.117,3.245),(.104,3.245),
         (.147,3.288),(.147,3.347),(.108,3.363)]
    high=[low[-1],(.108,3.514),(.153,3.536),(.153,3.624),(.051,3.665),
          (-.142,3.665),(-.142,3.548),(-.035,3.548),low[0]]
    low_keys=['deep','deep','deep','soffit','tin','pale','deep']
    high_keys=['celadon','deep','silver','pale','tin','deep','soffit','deep']
    def sweep(x0,y0,x1,y1,section,keys):
        for (d,z),(d1,z1),key in zip(section,section[1:],keys):
            f.face([(x0,y0+d,z),(x1,y1+d,z),(x1,y1+d1,z1),(x0,y0+d1,z1)],m[key])
    def endcap(x,y,section,reverse):
        # 两段截面由内部点分扇，避免在凹槽上直接三角化。
        d,z=(.015,3.559) if section is high else (.014,3.301)
        loop=section[::-1] if reverse else section
        for (u,h),(v,k) in zip(loop,loop[1:]+loop[:1]):
            f.face([(x,y+d,z),(x,y+u,h),(x,y+v,k)],m['deep'])
    outlines=[]
    for i in range(15):
        x=(i-7)*.882
        y=bow(x)
        outlines.append((x,y))
        if i in (0,14):
            s=-1 if not i else 1
            f.box(x+.031*s,(y+.978)/2,3.306,.136,y-.966,.293,m['celadon'])
            f.box(x+.054*s,(y+.94)/2,3.592,.151,y-.909,.062,m['silver'])
        if i in (1,3,4,6,7,8,10,11,13):
            # 深色腹板与下翼缘咬合原有雨篷肋，不占柱下空间。
            f.box(x,(y+1.226)/2,3.308,.075,y-1.201,.101,m['deep'])
            f.box(x,(y+1.234)/2,3.277,.106,y-1.224,.041,m['tin'])
    for i,((x0,y0),(x1,y1)) in enumerate(zip(outlines,outlines[1:])):
        # 沿旧折线切分面，柱头梁下口不跨过牌座顶面。
        cuts=[x0]+[x for x in (-2.193,2.193) if x0<x<x1]+[x1]
        def on_edge(x):
            return y0+(y1-y0)*(x-x0)/(x1-x0)
        for a,b in zip(cuts,cuts[1:]):
            ya,yb=on_edge(a),on_edge(b)
            sweep(a,ya,b,yb,low,low_keys)
            if abs((a+b)*.5)<2.193:
                sweep(a,ya,b,yb,[low[-1],high[-1]],['deep'])
            else:
                sweep(a,ya,b,yb,high,high_keys)
                if i in (0,13):
                    x,y=(a,ya) if i==0 else (b,yb)
                    endcap(x,y,low,i==13)
                    endcap(x,y,high,i==13)
                if b==-2.193 or a==2.193:
                    x=b if b<0 else a
                    endcap(x,on_edge(x),high,x<0)
    for s in (-1,1):
        u=s*4.775
        # 从原 Y 形双叉落点到弧梁的横向鞍座。
        # 旧灯座在 |x|=4.410、半径 .134，从鞍座下缘让出 .33 米。
        for l,r in ((4.048,4.245),(4.575,5.502)):
            f.box(s*(l+r)/2,3.235,3.333,r-l,.299,.082,m['deep'])
        f.box(u,3.239,3.402,1.503,.29,.084,m['pale'])
        for d in (-.591,.591):
            v=u+d
            f.beam((v,2.041,3.391),(v,bow(v)-.072,3.376),.097,.105,m['silver'])
        for z,r,h,finish in ((.476,.174,.082,'tin'),(2.608,.151,.112,'deep'),
                              (2.715,.143,.062,'silver')):
            g.tube(f.p(u,3.082,z),f.p(u,3.082,z+h),r,m[finish],12)
        # 灰绿立柱按 966 的边缘折回，避开原壁灯和门玻璃。
        a=s*5.306
        foot=1.344 if s<0 else .482
        for offset in (-.208,.208):
            f.box(a+offset,1.458,foot,.048,.088,3.312-foot,m['pale'])
        f.box(a,1.473,3.166,.544,.279,.165,m['deep'])
        f.box(a,1.49,3.302,.574,.314,.089,m['tin'])
        f.box(s*4.216,1.144,.409,1.722,.271,.134,m['deep'])
        f.box(s*4.216,1.201,.524,1.76,.181,.06,m['pale'])
        f.box(s*3.245,1.162,.388,.107,.296,2.962,m['silver'])
    f.box(0,1.273,3.371,6.59,.245,.108,m['deep'])
    f.box(0,1.409,3.344,6.662,.098,.061,m['silver'])
    g.save(c,_TAG+'冬月厅·弧形卷边与叉柱鞍座',
           '保持旧弧檐十四段和原题名。柱头、卷边和梁底为依原构件深化的外观推演。')


def decorate(s):
    c=col(s,'R12·dining·冬日厅和冬月厅')
    m=_palette()
    _eaves(c,_DAY,m,True)
    _day_front(c,m)
    _day_entry(c,m)
    _eaves(c,_MOON,m,False)
    _moon_front(c,m)
    _moon_entry(c,m)
