"""闵行秋实阁，工程 build[61]，对应校方餐厅名录地图 28。
外观时点沿用修缮前版本。仅增加独立网格，资料边界见 qa/r12_qshi/sources.md。
"""
from studio import *
from math import hypot, atan2, cos, sin, pi


_TAG = 'R12·qshi·'
# 世界 +Y 向北。沿用原 288194924 扇形边界，未引入外部几何。
_P = ((-198.77,-435.53),(-209.24,-431.64),(-216.91,-426.20),
      (-224.10,-417.49),(-227.40,-408.13),(-229.42,-395.39),
      (-227.91,-383.67),(-221.60,-374.23),(-213.57,-366.85),
      (-201.74,-361.48),(-198.62,-377.35),(-199.72,-391.97),
      (-198.46,-402.39),(-194.62,-413.74))


class _Palette:
    def __init__(self):
        def make(key,colour,rough=.64,metal=0.,grain=0.):
            return mat(_TAG+key,colour,rough,metal,grain=grain)
        self.clay = make('浅赤陶侧板','bb8465',.71,grain=10.)
        self.rose = make('浅粉褐板','ce9b7b',.73,grain=9.)
        self.sand = make('浅砂色挑眉','d6ad8b',.67,grain=11.)
        self.soil = make('赭褐返边','976249',.72,grain=8.)
        self.glass = make('灰青高窗玻璃','495c61',.192,.39)
        self.silver = make('浅青高窗玻璃','697776',.21,.36)
        self.bronze = make('深铜窗框','5b4237',.38,.46)
        self.steel = make('暖色拉丝金属','a68b6b',.32,.62)
        self.rubber = make('窗扇压胶','2e302f',.79)
        self.edge = make('折边金属压顶','74655b',.43,.48)
        self.stone = make('花岗石槽口','938b80',.76,grain=12.)
        self.soffit = make('浅灰褐檐底','b29d85',.67)
        self.ivory = make('石灰色门柱','d1c4ae',.67,grain=11.)
        self.sill = make('磨砂铝窗台','8c8278',.48,.41)


class _Plane:
    """x 沿面向建筑时的右方量，d 朝外，z 是绝对标高。"""
    def __init__(self,g,a,b):
        self.g = g
        self.a,self.b = a
        dx,dy = b[0]-a[0],b[1]-a[1]
        self.w = hypot(dx,dy)
        self.u,self.v = dx/self.w,dy/self.w
        self.angle = atan2(dy,dx)

    def p(self,x,d,z):
        return self.a+x*self.u+d*self.v,self.b+x*self.v-d*self.u,z

    def box(self,x0,x1,d0,d1,z0,z1,m):
        if not (x0<x1 and d0<d1 and z0<z1):
            raise ValueError((x0,x1,d0,d1,z0,z1))
        self.g.box(self.p((x0+x1)/2,(d0+d1)/2,z0),
                   x1-x0,d1-d0,z1-z0,self.angle,m)

    def beam(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def rod(self,a,b,r,m,n=8):
        self.g.tube(self.p(*a),self.p(*b),r,m,n)

    def fold(self,left,right,section,materials):
        """封闭的凸截面。首点在后下端，顺次到后上端、外上缘和外下缘。"""
        a = [self.p(left,d,z) for d,z in section]
        b = [self.p(right,d,z) for d,z in section]
        self.g.face(a[::-1],materials[0])
        self.g.face(b,materials[0])
        for i,ma in enumerate(materials):
            j = (i+1)%len(section)
            self.g.face([a[i],a[j],b[j],b[i]],ma)


def _face(g,i):
    return _Plane(g,_P[(i+1)%len(_P)],_P[i])


def _transom(f,m,l,r,z,tilted):
    # 旧玻璃到 d=.1175，横梃到 .162。压条和开扇留在旧玻璃之外。
    y0,y1 = (.339,.192) if tilted else (.199,.199)
    lo,hi = z+1.862,z+2.828
    mid = (l+r)/2
    if tilted:
        f.beam((mid,y0,lo),(mid,y1,hi),r-l-.084,.035,m.glass)
        for x in (l+.034,r-.034):
            f.beam((x,y0+.012,lo-.012),(x,y1+.012,hi+.009),.067,.075,m.bronze)
    else:
        # 纯竖直 beam 的横向基底取世界轴，固定窗改用沿本段墙线旋转的箱体。
        f.box(l+.042,r-.042,.181,.216,lo,hi,m.silver)
        for x in (l+.034,r-.034):
            f.box(x-.0335,x+.0335,.106,.247,lo-.064,hi+.009,m.bronze)
    f.box(l+.052,r-.052,y0-.035,y0+.063,lo-.031,lo+.044,m.bronze)
    f.box(l+.048,r-.048,y1-.063,y1+.041,hi-.033,hi+.025,m.bronze)
    if tilted:
        for x in (l+.065,r-.065):
            f.beam((x,.103,lo+.37),(x,y0-.016,lo+.094),.026,.035,m.steel)
        for x in (l+.17,r-.17):
            f.rod((x-.061,.22,hi+.018),(x+.061,.22,hi+.018),.021,m.steel,8)
    else:
        f.box(l+.073,r-.073,.207,.233,lo+.046,lo+.07,m.rubber)


def _opening(f,m,start,count,n,side,upper_only=False):
    # 原有陶板缝与各片开间同模数。仅使用 obj_994 实际有玻璃的分段。
    pitch = f.w/n
    a,b = start*pitch,(start+count)*pitch
    # 首层与二层分别落在旧窗台，二层挑眉略深。
    for level,z in enumerate((1.25,5.56)):
        if upper_only and not level:
            continue
        top = z+2.89
        deep = (.614 if not level else .747) if side else (.541 if not level else .635)
        for x,left in ((a,True),(b,False)):
            x0,x1 = (x+.032,x+.19) if left else (x-.19,x-.032)
            f.box(x0,x1,.078,deep-.082,z-.071,top+.151,m.clay)
            f.box(x0+.017,x1-.019,deep-.093,deep-.055,z-.034,top+.091,m.rose)
            v = x1 if left else x0
            f.box(v-.028,v+.028,.119,.285,z+.071,top-.016,m.bronze)
        # 窗下灰褐斜台和外挑滴边，窗头上层压石，内侧为阴缝与回板。
        f.fold(a+.068,b-.068,((.081,z-.166),(.081,z+.039),
               (deep+.055,z-.033),(deep+.055,z-.111)),
               (m.soil,m.sill,m.edge,m.soil))
        f.box(a+.084,b-.084,deep-.031,deep+.046,z-.176,z-.113,m.bronze)
        f.box(a+.056,b-.056,.066,deep+.024,top+.074,top+.197,m.soil)
        f.box(a+.033,b-.033,.098,deep+.12,top+.194,top+.337,m.sand)
        f.box(a+.059,b-.059,deep+.044,deep+.128,top+.163,top+.202,m.edge)
        f.box(a+.163,b-.163,.153,.321,z+1.704,z+1.799,m.bronze)
        f.box(a+.176,b-.176,.303,.34,z+1.771,z+1.805,m.steel)
        # 逐扇做内侧企口。通风扇只占部分上亮，原下部窗芯、反光和窗帘保持可见。
        for j in range(count):
            x = a+j*pitch
            l = x+(.224 if j==0 else .055)
            r = x+pitch-(.224 if j==count-1 else .055)
            if j:
                f.box(x-.055,x+.055,.109,.312,z+.017,top+.085,m.bronze)
                f.box(x-.023,x+.023,.296,.341,z+.129,top+.069,m.steel)
            if (j+level+start)%3==1:
                _transom(f,m,l,r,z,True)
            elif j==0 or j==count-1 or j%4==0:
                _transom(f,m,l,r,z,False)
            else:
                f.box(l-.005,r+.005,.103,.224,top-.068,top+.029,m.bronze)
            # 靠近主入口的窄扇单独细分，下部透玻不加图案。
            if side or count<4:
                f.box(l+.009,l+.043,.108,.206,z+.072,z+1.719,m.rubber)
                f.box(r-.043,r-.009,.108,.206,z+.072,z+1.719,m.rubber)
                f.box(l+.029,r-.029,.113,.224,z+.06,z+.126,m.bronze)
        # 原两层窗之间做两道不同进深的中间带，不越过原陶板转角。
        if not level and not upper_only:
            f.box(a+.107,b-.107,.152,.392,4.754,5.192,m.rose)
            f.box(a+.092,b-.092,.353,.439,4.728,4.798,m.soil)
            for j in range(1,count):
                x = a+j*pitch
                f.box(x-.011,x+.011,.38,.405,4.803,5.184,m.soil)
        if count>=6:
            # 宽窗段由实体窗间框分组，原玻璃开间没有变动。
            for j in range(3,count-1,3):
                x = a+j*pitch
                f.box(x-.088,x+.088,.281,deep-.047,z+.022,top+.081,m.rose)
                f.box(x-.047,x+.047,deep-.065,deep-.009,z+.119,top+.043,m.soil)


def _windows(g,m):
    # (轮廓边、总模数、首窗序号、连续窗数)。东门上方的三格只在二楼。
    for i,n,start,count in ((1,7,0,7),(3,7,0,7),(5,8,0,8),(7,8,0,8),
                             (8,9,5,2),(9,11,0,11),(10,10,5,3),
                             (11,7,0,7),(12,8,4,2)):
        _opening(_face(g,i),m,start,count,n,i>=8,i==10)


def _ceramics(g,m):
    # 略向外折的墙同原模型的高低交替关系。原实墙不凭空改成满窗。
    # 两个大层间构件覆盖旧窄缝之外的实体带，贴近实拍背景的浅陶双线挑边。
    for i in range(14):
        f = _face(g,i)
        solid = i in (0,2,4,6,8,10,12)
        height = 10.448 if solid else 9.588
        d = .474 if solid else .588
        _coping(f,m,.045,f.w-.045,height,d)
        if not solid and i!=13:
            continue
        if i!=10:
            # 返边距原外墙中心不超过 .52 m。各面在转角处留出旧棱线。
            f.box(.16,f.w-.16,.149,.381,.544,.906,m.stone)
            f.box(.159,f.w-.159,.184,.409,.895,.971,m.soil)
        if i in (8,10,12):
            continue
        for z in (4.14,8.45):
            f.box(.137,f.w-.137,.167,.464,z+.068,z+.46,m.clay)
            f.box(.115,f.w-.115,.423,.505,z+.431,z+.539,m.rose)
            f.box(.127,f.w-.127,.196,.527,z+.541,z+.612,m.sand)
        # 南端第 13 边长 22.182 米，原图为整面陶板，收分成浅凹壁板。
        if i==13:
            step=f.w/15
            for k in (1,5,10,14):
                x=k*step
                f.box(x-.125,x+.125,.124,.6,.947,9.401,m.soil)
                f.box(x-.082,x+.082,.576,.653,1.026,9.378,m.rose)
            for a,b in ((1,5),(5,10),(10,14)):
                for level in (0,1):
                    z=1.179+level*4.31
                    x0=a*step+.187
                    x1=b*step-.187
                    f.box(x0,x1,.171,.294,z,z+2.884,m.soil)
                    for j in range(b-a):
                        l=x0+.051+(x1-x0-.102)*j/(b-a)
                        r=x0+.051+(x1-x0-.102)*(j+1)/(b-a)
                        f.box(l+.008,r-.008,.286,.344,z+.059,z+2.825,m.clay)
                    f.box(x0-.052,x1+.052,.277,.564,z+2.81,z+2.907,m.sand)
        else:
            for x in (.321,f.w-.321):
                f.box(x-.103,x+.103,.16,.419,.957,10.325,m.clay)
                f.box(x-.034,x+.034,.402,.453,1.013,10.273,m.rose)


def _coping(f,m,a,b,z,d):
    # 带顶面和下折的压顶，沿用旧高低墙顶，屋顶排风和圆天窗原位保留。
    f.fold(a,b,((-.206,z-.023),(-.206,z+.127),(d,z+.113),
                (d,z-.091),(.204,z-.126)),
           (m.edge,m.sill,m.sand,m.soil,m.clay))
    f.box(a+.011,b-.011,d-.064,d+.018,z-.128,z-.073,m.bronze)


def _entry(g,m):
    # 东门局部 x 为世界北向、d 为东向。旧门平面 d=-.405，门槛 .50，
    # 旧挑檐前缘 d=3.073、顶面 4.165，原栏杆范围 |x|约 3.97。
    f = _Plane(g,(-197.735,-385.),(-197.735,-384.))
    # 处理原门斗与斜墙之间的深返口，避开原门扇与灯。
    for s in (-1,1):
        x = 3.638*s
        f.box(x-.122,x+.122,-.512,.322,.479,3.895,m.ivory)
        f.box(x-.109,x+.109,.301,.414,.599,3.788,m.sand)
        f.box(x-.128,x+.128,.278,.426,.474,.684,m.stone)
        f.box(x-.136,x+.136,.236,.474,3.579,3.886,m.rose)
        # 两肩上部靠斜侧墙落座。只在挑檐上方接至真实的第 10 边。
        y = -1.405+.07524*x
        f.box(x-.232,x+.232,y-.055,-.204,4.157,4.679,m.clay)
        f.box(x-.225,x+.225,-.245,.448,4.185,4.637,m.rose)
        # 侧边返檐、檐下金属平缝及背衬，保留旧横梁和灯槽。
        edge = 4.345*s
        f.box(edge-.076,edge+.076,-.584,3.086,3.831,4.194,m.soil)
        f.box(edge-.087,edge+.087,-.553,3.038,4.186,4.236,m.sand)
        f.box(edge-.057,edge+.057,-.478,2.964,3.79,3.847,m.bronze)
        f.beam((s*3.85,-.083,3.757),(s*3.85,1.559,3.899),.111,.15,m.bronze)
    # 三级踏步原宽度和净空不动。挑檐前口折边，上部留深浅两道水平线。
    f.box(-4.397,4.397,2.992,3.172,3.93,4.197,m.clay)
    f.box(-4.418,4.418,3.115,3.218,4.191,4.257,m.sand)
    f.box(-4.354,4.354,3.158,3.198,3.92,3.968,m.bronze)
    for i in range(7):
        x = -4.255+i*1.217
        f.box(x+.009,x+1.206,-.506,3.075,4.162,4.209,m.edge)
        if i:
            f.box(x-.016,x+.016,-.461,3.057,4.187,4.232,m.steel)
    # 沿原棚口折回檐底，避开三组射灯及门扇净高。
    for edge in (-4.182,4.182):
        f.box(edge-.075,edge+.075,-.35,2.933,3.713,3.914,m.soffit)
        f.box(edge-.084,edge+.084,-.296,2.972,3.693,3.745,m.bronze)
    f.box(-4.277,4.277,2.902,3.014,3.747,3.944,m.soil)
    f.box(-4.236,4.236,2.93,3.044,3.716,3.766,m.steel)
    _back(f,g,m)
    _head(g,m,f)


def _back(f,g,m):
    # 东门后方有一段斜墙。上沿斜接，底面与原门楣相交，封住俯视可见的缝。
    x0,x1 = -4.241,4.236
    def pt(x,front,z):
        return f.p(x,-.437 if front else -1.49+.07524*x,z)
    a = [pt(x0,False,4.083),pt(x0,False,4.304),pt(x0,True,4.304),pt(x0,True,4.083)]
    b = [pt(x1,False,4.083),pt(x1,False,4.304),pt(x1,True,4.304),pt(x1,True,4.083)]
    g.face(a[::-1],m.clay)
    g.face(b,m.clay)
    for i,ma in enumerate((m.soil,m.edge,m.rose,m.soffit)):
        j=(i+1)%4
        g.face([a[i],a[j],b[j],b[i]],ma)


def _head(g,m,f):
    # 高窗下方双道浅色凸楣压入原墙。原上窗向北错开，勿按门中心对称造窗。
    q = _face(g,10)
    q.box(.343,q.w-.346,.131,.493,4.646,4.913,m.rose)
    q.box(.328,q.w-.315,.432,.567,4.888,4.997,m.sand)
    q.box(.351,q.w-.339,.173,.526,5.053,5.128,m.clay)
    # 门框五金分层，外侧把手在 d=-.257，所有压条落在上亮或下楣。
    for i in range(6):
        x = (i-2.5)*.947
        f.box(x-.418,x+.418,-.416,-.341,3.571,3.609,m.steel)
    for x in (-2.868,2.868):
        f.box(x-.037,x+.037,-.358,.008,3.077,3.758,m.sand)
        f.rod((x,-.262,3.658),(x,.013,3.658),.028,m.steel)


def decorate(s):
    name = 'R12·qshi·秋实阁陶板窗套与东门折檐'
    if hasattr(s,'objects') and s.objects.get(name) is not None:
        return
    c = col(s,'R12·qshi·秋实阁')
    m = _Palette()
    g = Craft()
    _windows(g,m)
    _ceramics(g,m)
    _entry(g,m)
    g.save(c,name,'闵行校区秋实阁。保留 R11 修缮前体量与东门，窗套进深及开启角推演，详见 qa/r12_qshi/sources.md。')
