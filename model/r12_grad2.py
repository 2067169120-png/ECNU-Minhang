"""闵行研十一至研十七。坐标取自 R11 各墙面基线，单位米。"""
from studio import *
from types import SimpleNamespace

_PREFIX = 'R12·grad2·'
# R11 已作墙厚偏移，不能改用底图的外包线。其第 7 项沿用已校正的研十四。
_WALLS = {
    11: ((654.3322,345.9635),(653.7176,329.201),(714.03,326.669),(714.03,344.0666)),
    12: ((725.9424,346.5828),(724.6964,331.1055),(743.4798,329.8624),(744.1196,334.3111),
         (786.9365,331.7619),(788.1848,347.901),(743.1613,352.3152),(740.602,345.327)),
    13: ((803.9373,358.0228),(802.7112,345.7518),(820.2848,345.1136),(823.4758,348.9349),
         (853.3,347.4746),(862.37,347.0306),(862.37,359.3476),(853.3,360.1424),
         (819.2722,363.1241),(817.9905,356.125)),
    14: ((580.1384,328.7704),(577.6601,312.0083),(637.98,306.3269),(641.1003,322.4548)),
    15: ((644.103,300.791),(642.857,285.3136),(665.5304,284.6734),(668.0989,289.1483),
         (703.1816,284.0694),(705.0616,304.005),(661.3114,309.0523),(658.1152,300.1532)),
    16: ((720.1838,304.5744),(718.3156,287.8577),(737.7763,288.4861),(740.3478,292.9561),
         (779.89,287.8787),(779.89,304.6302),(736.0722,309.0596),(730.9459,302.6817)),
    17: ((796.2718,315.3788),(795.0256,298.03),(812.6052,298.03),(816.4364,303.1216),
         (847.9,302.6373),(857.2396,302.4936),(855.9974,316.0704),(847.9,316.5188),
         (810.3388,318.5992),(809.695,312.2004)),
}
# 北廊边号、跨数、原楼梯竖窗跨（从零计）、南阳台各段与跨数、端墙边号。
_LAYOUT = {
    11: (3,17,(5,),   ((1,17),),       (0,2)),
    12: (5,13,(4,),   ((1,5),(3,12)),  (0,4)),
    13: (7,10,(3,),   ((1,5),(3,8)),   (0,5)),
    14: (3,17,(5,11), ((1,17),),       (0,2)),
    15: (5,13,(4,8),  ((1,6),),        (0,4)),
    16: (5,12,(4,8),  ((1,5),(3,11)),  (0,4)),
    17: (7,11,(3,7),  ((1,5),(3,9)),   (0,5)),
}
# 仅用作地层退让。坐标为门洞所在边起点至门轴的距离及原洞宽。
_DOORS = {11:(3,39.,5.25),12:(5,28.,5.45),13:(7,21.,5.30),14:(3,29.,5.65),
          15:(3,12.,5.55),16:(3,16.,5.30),17:(3,14.,5.50)}
_SILLS = ((4.413,7.160),(7.876,10.623),(11.338,14.086),(14.801,17.548),
          (18.264,21.011),(25.189,27.936),(28.652,31.399),(32.114,34.862))


def _materials():
    def new(label, tint, rough=.68, metal=0., grain=0.):
        return mat(_PREFIX+label,tint,rough,metal,grain=grain)
    return SimpleNamespace(
        lime=new('暖白挑梁','eee7d6',.65,grain=14.),
        sand=new('灰米水刷石','c7b8a2',.72,grain=17.),
        terra=new('陶粉隔墙','c3826c',.76,grain=8.),
        clay=new('赭红隔墙','ad6652',.76,grain=9.),
        recess=new('褐灰窗侧','78584c',.77,grain=12.),
        silver=new('缎面银钢','c6c6bb',.32,.58),
        zinc=new('灰锌折边','787d7a',.48,.42),
        dark=new('深茶色窗框','483e38',.47,.33),
        pane=new('青灰上悬扇','43595c',.23,.23),
        shade=new('灰褐滴水槽','605952',.57,.16))


class _Side:
    """站在室外面对建筑，x 向右，d 向外。"""
    def __init__(self,g,i,j):
        pts=_WALLS[i]
        self.g,self.i,self.j=g,i,j
        self.x,self.y=pts[j]
        x,y=pts[(j+1)%len(pts)]
        a,b=x-self.x,y-self.y
        self.L=hypot(a,b)
        self.u,self.v=a/self.L,b/self.L
        self.az=atan2(b,a)
        self.margin=.46 if self.L>18 else .26

    def at(self,x,d,z):
        return self.x+x*self.u+d*self.v,self.y+x*self.v-d*self.u,z

    def box(self,l,r,a,b,z,t,m):
        self.g.box(self.at((l+r)/2,(a+b)/2,z),r-l,b-a,t-z,self.az,m)

    def face(self,points,m):
        self.g.face([self.at(*p) for p in points],m)

    def front(self,l,r,d,z,t,m):
        self.face(((l,d,z),(r,d,z),(r,d,t),(l,d,t)),m)

    def fold(self,l,r,section,materials):
        # 顺着横向扫出可见折面。断面从里向外、从上往下。
        for (a,b),(c,d),ma in zip(section,section[1:],materials):
            self.face(((l,a,b),(r,a,b),(r,c,d),(l,c,d))[::-1],ma)

    def flank(self,x,a,b,z,t,side,m):
        p=((x,a,z),(x,b,z),(x,b,t),(x,a,t))
        self.face(p[::-1] if side>0 else p,m)

    def clear(self,x,w):
        j,pos,span=_DOORS[self.i]
        return self.j!=j or abs(x-pos)>(w+span)*.5+1.21


def _gallery(p,m,count,stairs,earth):
    # 窗背、走廊栏板和廊柱分居三道不同的进深，保留原通廊净空。
    step=(p.L-2*p.margin)/count
    for j in range(count):
        x=p.margin+(j+.5)*step
        if j in stairs:
            # 竖窗两侧的红墙留出一段明暗过渡，立边从二层起步。
            for s in (-1,1):
                u=x+s*step*.358
                p.box(u-.084,u+.084,.707,1.014,3.401,19.124,m.lime)
                p.box(u-.046,u+.046,1.008,1.063,3.433,19.085,m.sand)
            for f in range(1,6):
                z=.18+f*3.20
                p.box(x-step*.325,x+step*.325,.834,1.136,z+.207,z+.279,m.lime)
                p.box(x-step*.311,x+step*.311,.733,.889,z+.189,z+.244,m.zinc)
            continue
        w=step*.647
        if p.clear(x,step):
            # 地层窗有原防护网，挑边止于窗上、下，避开网片。
            p.box(x-w/2-.126,x+w/2+.126,-.006,.316,.785,.872,m.sand)
            p.box(x-w/2-.161,x+w/2+.161,-.006,.371,2.581,2.688,m.lime)
        for f in range(1,6):
            z=.18+f*3.2
            for s in (-1,1):
                a=x+s*(w*.5+.041)
                b=a+s*.173
                p.flank(a,-.004,.192,z+.902,z+2.426,-s,m.recess)
                p.front(min(a,b),max(a,b),.192,z+.902,z+2.426,earth)
                p.flank(b,-.004,.192,z+.902,z+2.426,s,earth)
            h=z+2.335
            p.fold(x-w/2-.216,x+w/2+.216,
                   ((-.003,h+.119),(.287,h+.119),(.287,h),(-.003,h)),
                   (m.sand,m.lime,m.recess))
            # 旧高窗分格只有竖梃。横亮的折边在玻璃与原框最前沿之间。
            p.fold(x-w*.5+.022,x+w*.5-.022,
                   ((.077,z+1.995),(.143,z+1.995),(.143,z+1.942)),
                   (m.zinc,m.dark))
            l=x-step/2+.131
            r=x+step/2-(.255 if (j+1)%5==2 and j+1<count else .131)
            p.fold(l,r,((.651,z+.859),(.803,z+.846),(.803,z+.781),(.637,z+.757)),
                   (m.lime,m.sand,m.shade))
    # 檐下横梁留在柱后，避开每五跨一组的原落水管。
    for f in range(1,6):
        z=.18+3.2*(f+1)-(.065 if f==5 else 0)
        if f==5 and p.i in (13,17):
            # 原低翼组团的红棕檐带内缘低至 19.018 m。
            continue
        p.box(.506,p.L-.506,.283,.491,z-.301,z-.128,m.sand)
        p.box(.515,p.L-.515,.484,.522,z-.302,z-.228,m.lime)


def _diagonal(p,m,x,step,z,j):
    # 研十一、十五、十七原为竖栏。将成对斜纹扁钢接在原上下横管外侧。
    # 右端给落水管和管箍让位，仍可从空隙看见后面的门窗。
    l=x-step/2+.143
    r=x+step/2-(.27 if (j+1)%5==2 else .143)
    mid=.5*(l+r)
    for h,d in ((.158,1.14),(1.017,1.15)):
        p.fold(l,r,((1.075,z+h+.045),(d,z+h+.039),(d,z+h-.014),(1.072,z+h-.014)),
               (m.silver,m.silver,m.zinc))
    for s in (-1,1):
        a=mid+s*.02
        b=(l+.024 if s<0 else r-.024)
        # 斜纹分两层，相互错开 13 mm。两端分别咬入上下压边。
        for u,v,h,k,d in ((.0,.54,.189,1.025,1.117),(.23,.77,.189,1.025,1.117),
                          (.46,1.,.189,1.025,1.117),(.0,1.,1.025,.189,1.130)):
            x0=a+(b-a)*u
            x1=a+(b-a)*v
            t=.026
            face=((x0,d,z+h-t),(x1,d,z+k-t),(x1,d,z+k+t),(x0,d,z+h+t))
            p.face(face if s>0 else face[::-1],m.silver)


def _balconies(p,m,count,earth):
    step=(p.L-2*p.margin)/count
    metal=p.i in (11,15,17)
    for j in range(count):
        x=p.margin+step*(j+.5)
        u=x-step*.5
        for f in range(1,6):
            z=.18+3.2*f
            # 陶粉墙面沿原隔墙返入，避开外机和晾衣杆。
            inner=.561 if f==5 and p.i in (13,17) else .064
            p.flank(u+.213,inner,.931,z+.032,z+3.025,1,earth)
            p.front(u+.191,u+.213,.931,z+.032,z+3.025,earth)
            if metal:
                _diagonal(p,m,x,step,z,j)
            else:
                l=u+.129
                r=u+step-(.265 if (j+1)%5==2 else .129)
                # 实栏不覆第二层栅栏。原砖色下沿外露，压顶向外排水。
                p.fold(l,r,((1.056,z+.924),(1.192,z+.912),(1.192,z+.808),(1.073,z+.779)),
                       (m.lime,m.lime,m.sand))
                p.fold(l,r,((1.073,z+.274),(1.128,z+.269),(1.128,z+.194)),
                       (m.sand,earth))
    for f in range(1,7):
        z=.18+3.2*f-(.065 if f==6 else 0.)
        # 米白挑梁下翻，避开原有的衣杆和外沿排水管。
        a,b=p.margin-.088,p.L-p.margin+.088
        spans=((a,b),)
        if f==1 and p.j==_DOORS[p.i][0]:
            # 研十六、十七南侧一层横梁断开，端头在原有雨篷两侧柱上。
            x=_DOORS[p.i][1]
            spans=((a,x-3.185),(x+3.185,b))
        for l,r in spans:
            p.box(l,r,.953,1.081,z-.268,z-.131,m.sand)
            p.box(l+.002,r-.002,1.074,1.115,z-.269,z-.184,m.lime)


def _ends(p,m,levels):
    # 校方照片中端墙小窗上悬，顶端贴原窗框，部分下口外开。
    x=.427*p.L-.124*min(.568*p.L,6.84)
    for f in range(levels):
        z=.18+f*3.2+1.205
        p.fold(x-.396,x+.396,((-.006,z-.028),(.241,z-.034),(.241,z-.122),(-.006,z-.122)),
               (m.sand,m.sand,m.recess))
        for s in (-1,1):
            a,b=x+s*.311,x+s*.395
            p.flank(a,-.005,.193,z-.033,z+.778,-s,m.sand)
            p.front(min(a,b),max(a,b),.193,z-.033,z+.778,m.lime)
            p.flank(b,-.005,.193,z-.033,z+.778,s,m.lime)
        p.fold(x-.396,x+.396,((-.005,z+.865),(.246,z+.865),(.246,z+.778),(-.005,z+.778)),
               (m.sand,m.lime,m.sand))
        if f>0 and (p.i+2*f+p.j)%5<2:
            d=.317
            p.box(x-.273,x+.273,.097,.149,z+.702,z+.755,m.dark)
            p.face(((x-.269,d,z+.058),(x+.269,d,z+.058),
                    (x+.269,.114,z+.712),(x-.269,.114,z+.712)),m.pane)
            p.box(x-.277,x+.277,d-.019,d+.021,z+.037,z+.085,m.dark)
            for s in (-1,1):
                a=x+s*.257
                p.g.beam(p.at(a,d,z+.065),p.at(a,.111,z+.717),.028,.028,m.dark)


def _low_return(p,m):
    # 研十三与十七东端独立低翼，只延续五层。原小窗上方已有平挑板。
    for f in range(5):
        z=.18+3.2*f
        x=p.L*(.39 if p.j%2 else .57)
        for s in (-1,1):
            a=x+s*.781
            p.box(a-.054,a+.054,-.005,.248,z+.981,z+2.424,m.sand)
        p.box(x-1.389,x+1.389,.814,.934,z+2.623,z+2.762,m.lime)
        for j in range(-3,4):
            a=x+j*.415
            p.fold(a-.059,a+.059,((.293,z+2.736),(.838,z+2.736),(.838,z+2.636),(.293,z+2.636)),
                   (m.lime,m.sand,m.sand))
            for s in (-1,1):
                p.flank(a+s*.059,.293,.838,z+2.636,z+2.736,s,m.sand)


def _river_windows(p,m):
    # 研十五南侧八对原窗台。保留原金属遮阳、三道横栏、空调及顶层折板。
    for l,r in _SILLS:
        for f in range(1,6):
            z=.998+3.20*f
            for a in (l+.027,r-.027):
                p.box(a-.044,a+.044,.311,.521,z+.057,z+1.649,m.sand)
            # 最上层支架的下尖为 z+1.708，留出 24 mm。
            p.box(l-.086,r+.086,.314,.536,z+1.635,z+1.684 if f==5 else z+1.714,m.lime)
            p.fold(l+.127,r-.127,((.403,z+1.089),(.468,z+1.089),(.468,z+1.037)),
                   (m.zinc,m.dark))


def decorate(s):
    c=col(s,'R12·grad2·研究生公寓十一至十七号')
    m=_materials()
    for i,(j,count,stairs,balconies,ends) in _LAYOUT.items():
        name=_PREFIX+'研'+('十一','十二','十三','十四','十五','十六','十七')[i-11]+'号外廊与窗墙'
        if s.objects.get(name) is not None:
            continue
        g=Craft()
        earth=m.clay if i in (12,14,15,17) else m.terra
        _gallery(_Side(g,i,j),m,count,stairs,earth)
        for side,n in balconies:
            _balconies(_Side(g,i,side),m,n,earth)
        for side in ends:
            _ends(_Side(g,i,side),m,5 if i in (13,17) and side==5 else 6)
        if i in (13,17):
            for side in (4,6):
                _low_return(_Side(g,i,side),m)
        if i==15:
            _river_windows(_Side(g,15,3),m)
        g.save(c,name,'依原楼开间、廊柱与遮阳放样，斜纹栏和端窗参照闵行研宿区照片，逐楼分配及尺度为推演。')
