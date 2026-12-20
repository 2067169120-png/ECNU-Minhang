"""闵行物理楼。R11 之后追加。实拍与尺寸依据见 qa/r12_physics/sources.md。"""
from studio import *
from types import SimpleNamespace

_P = 'R12·physics·'
_NAMES = ('西北门分节圆柱', '门厅大面玻璃与横梁', '临河平台深窗与门楣',
          '内院横窗与层间折板', '东南口及沿河窗墙')


def _finish():
    def paint(n, c, rough=.47, metal=.0, grain=.0):
        return mat(_P+n, c, rough, metal, grain=grain)
    return SimpleNamespace(
        pearl=paint('珠白包柱铝板', 'e1e2e0', .34, .32),
        satin=paint('银灰收口', 'b7bfbd', .32, .51),
        cut=paint('暗缝背衬', '41494b', .56, .17),
        pale=paint('暖灰石板', 'd4cabe', .70, grain=13.),
        side=paint('砂岩侧壁', 'ae9e8b', .67, grain=11.),
        dark=paint('炭灰窗框', '35434a', .33, .44),
        sill=paint('浅米色窗槛', 'dfdbd2', .52, .08),
        mid=paint('灰铝压条', '79888d', .32, .41),
        shadow=paint('层间灰釉玻璃', '586e77', .31, .24),
        glass=tuple(paint(n, c, .22, .26) for n,c in
                    (('门厅明玻','98afb6'), ('门厅浅青玻璃','8ea6af'),
                     ('门厅天光玻璃','a6b9bf'), ('门厅侧片玻璃','718b95'))),
        reveal=paint('深色折檐', '445259', .36, .38),
        inside=paint('底板暖灰', 'b6afa4', .54, .08))


class _Frame:
    """面向建筑时向右为 u，向室外为 d，z 为绝对高程。"""
    def __init__(self, origin, normal):
        self.x, self.y = origin
        a, b = normal
        self.c, self.s = -b/hypot(a,b), a/hypot(a,b)
        self.angle = atan2(self.s, self.c)
        self.g = Craft()

    def at(self, u, d, z):
        return self.x+self.c*u+self.s*d, self.y+self.s*u-self.c*d, z

    def box(self, left, right, back, front, low, high, material):
        if min(right-left, front-back, high-low) < .0008:
            raise ValueError('物理楼构件尺寸异常')
        self.g.box(self.at((left+right)/2, (back+front)/2, low),
                   right-left, front-back, high-low, self.angle, material)

    def quad(self, vertices, material):
        self.g.face([self.at(*q) for q in vertices], material)

    def plate(self, l, r, d, z, top, material):
        self.quad(((l,d,z),(r,d,z),(r,d,top),(l,d,top)),material)

    def ledge(self, l, r, back, front, low, high, m):
        """外挑折板，前口下折，底部退进。"""
        section = [(back,low+.022),(front-.052,low+.022),(front-.052,low),
                   (front,low),(front,high-.014),(front-.014,high),(back,high)]
        for i, ((a,z),(b,t)) in enumerate(zip(section,section[1:]+section[:1])):
            self.quad(((l,a,z),(r,a,z),(r,b,t),(l,b,t)),
                      (m.inside,m.cut,m.mid,m.sill,m.satin,m.sill,m.side)[i])
        # 非凸截面分成主板及滴边，不让三角扇跨出折角。
        for x,step in ((l,1),(r,-1)):
            for poly in (((back,low+.022),(front,low+.022),(front,high-.014),
                          (front-.014,high),(back,high)),
                         ((front-.052,low),(front,low),(front,low+.022),
                          (front-.052,low+.022))):
                self.quad([(x,d,z) for d,z in poly[::step]],m.side)


def _round(w,m):
    # 旧双柱外接圆半径约 .231。新包柱的内孔半径 .247，支承在旧石脚和原梁下。
    # 与原木条相接的顶面 z=3.486。柱身大面与照片中的分节浅色圆柱对应。
    def jacket(x, bottom, top, bands, inner):
        d = 3.870
        def point(a,r,z):
            return (x+r*cos(a), d-r*sin(a), z)
        profile=[(inner,bottom),(.330,bottom),(.346,bottom+.016)]
        for k in range(1,bands):
            z=bottom+(top-bottom)*k/bands
            profile.extend(((.346,z-.011),(.331,z-.007),(.331,z+.007),(.346,z+.011)))
        profile.extend(((.346,top-.016),(.330,top),(inner,top)))
        for i in range(32):
            a,b=tau*i/32,tau*(i+1)/32
            for (r,z),(s,t) in zip(profile, profile[1:]+profile[:1]):
                material=m.pearl if r==s==.346 else m.cut if r==s else m.satin
                w.quad((point(a,r,z),point(b,r,z),point(b,s,t),point(a,s,t)),material)
    for x in (-5.05,4.72):
        jacket(x,.710,3.486,3,.247)
        jacket(x,3.945,7.852,4,.226)
        w.box(x-.362,x+.362,2.258,4.246,7.852,7.930,m.mid)
    # 横梁由圆柱托起，梁背与原层间压沿相接，保持露天夹空。
    w.box(-5.43,5.10,2.231,4.253,7.930,8.048,m.inside)
    w.box(-5.43,5.10,4.253,4.291,7.94,8.047,m.satin)
    w.box(-4.745,4.559,2.1425,2.231,7.935,8.040,m.mid)
    w.box(-5.43,5.10,2.231,4.291,8.048,8.078,m.pearl)


def _entry(w,m):
    # 933 号原幕墙从 u=-4.809 到 4.617。旧框 d=.3595，玻璃 d=.179。
    # 只在与合影重合的下段重排竖梃。向上逐层接回旧六格框轴。
    left,right=-4.757,4.562
    dx=(right-left)/10
    for j in range(10):
        x=left+j*dx
        for k,(lo,hi) in enumerate(((4.464,5.218),(5.264,7.207),(7.253,7.930))):
            glass=m.glass[3 if j in (0,9) else (j//3+k+1)%3]
            w.plate(x+.021,x+dx-.021,.385,lo,hi,glass)
        for z in (5.218,7.207):
            w.box(x+.021,x+dx-.021,.374,.433,z,z+.046,m.dark)
    for i in range(11):
        x=left+i*dx
        w.box(x-.021,x+.021,.370,.457,4.464,7.930,m.dark)
    w.box(left-.026,right+.026,.368,.463,4.458,4.464,m.mid)
    # 高位段保留玻璃；嵌在每一格的下窗及固定上亮与原横档相接。
    for k in (2,3):
        z=4.03*k+.49
        for i in range(6):
            l=-4.809+i*1.571+.036
            r=l+1.499
            w.box(l,r,.179,.278,z+.037,z+.370,m.shadow)
            w.box(l,r,.179,.309,z+.370,z+.405,m.mid)
            w.box(l,r,.179,.286,z+2.236,z+2.285,m.dark)
            x=(l+r)/2
            w.box(x-.019,x+.019,.179,.276,z+2.285,z+2.960,m.dark)
    z=11.96
    for i in range(6):
        x=-4.809+1.571*i
        w.box(x+.04,x+1.531,.360,.412,z-.304,z-.004,m.shadow)
        w.box(x+.084,x+1.487,.2955,.360,z-.257,z-.037,m.cut)


def _platform(w,m):
    # 311 号前玻璃面为 d=0。梁格节距 6.754，玻璃每跨 5 格，扇宽 1.2504。
    # 门扇在 19.2195..21.9045，前阶在 19.087..21.997，原台面和花槽完全保留。
    for bay in range(5):
        start=6.754*bay
        for j in range(5):
            if (bay,j) in ((2,4),(3,0),(3,1)):
                continue
            x=start+j*1.2504
            l,r=x+.038,x+1.2124
            # 玻璃下段向内收，细压口控制上下亮窗的比例。
            w.box(l,r,0,.040,12.566,12.825,m.shadow)
            w.box(l,r,0,.081,12.825,12.856,m.mid)
            w.box(l,r,0,.054,14.487,14.524,m.satin)
            if j in (1,3):
                w.box(l+.008,l+.040,0,.061,14.524,15.186,m.dark)
                w.box(r-.040,r-.008,0,.061,14.524,15.186,m.dark)
                w.box(l+.040,r-.040,0,.061,14.524,14.568,m.dark)
        # 原窗台上缘和顶框不动。窗顶深色折板搭接原混凝土楣梁底部。
        l,r=start+.045,start+6.207
        if bay==2:r=19.018
        if bay==3:l=22.075
        w.box(l,r,.027,.174,15.301,15.431,m.reveal)
        w.box(l,r,.174,.214,15.304,15.332,m.satin)
        w.box(l,r,-.012,.027,15.350,15.442,m.inside)
    # 以四处既有石垛控制窗洞进深。中间门扇所在石垛跳过。
    for x in (6.505,13.259,26.767):
        w.box(x-.182,x+.182,.059,.284,12.550,15.445,m.pale)
        for s in (-1,1):
            c=x+.154*s
            w.box(c-.019,c+.019,.284,.305,12.556,15.439,m.satin)
    # 上部连续深檐与入口短檐错开，入口玻璃和门槛未移动。
    for i in range(5):
        x=i*6.754
        w.ledge(x-.215,x+6.528,.292,.856,15.689,15.869,m)
    for x in (19.137,21.977):
        w.box(x-.026,x+.026,.606,.668,14.815,14.892,m.satin)


def _court(w,m):
    # 936 号四层院内横窗。三组连续窗间原有两道很窄实墙，向外折出窗膀，
    # 只在层间板和原窗台之间设遮蔽，不在院地立柱。
    openings=((-21.713067,-9.412,9),(-8.66,1.278,7),(1.945,11.323,7))
    for k in range(4):
        floor=.147+4.03*k
        z=floor+1.105
        for l,r,n in openings:
            dx=(r-l)/n
            for i in range(n):
                a,b=l+dx*i+.062,r-(n-1-i)*dx-.062
                w.box(a,b,.239,.325,z+.022,z+.384,m.shadow)
                w.box(a,b,.239,.356,z+.384,z+.395,m.mid)
                # 对应成组窗扇的两段侧边压口，止于现有横框以下。
                if i in (0,n-1):
                    x=a if i==0 else b-.184
                    w.box(x,x+.184,.239,.358,z+.449,z+1.353,m.side)
                    w.box(x,x+.184,.239,.358,z+1.439,z+1.879,m.side)
            w.ledge(l-.08,r+.08,.6055,.911,floor+3.266,floor+3.376,m)
        for l,r in ((-9.29,-8.793),(1.407,1.818)):
            w.box(l,r,.161,.513,floor+.085,floor+3.244,m.pale)
            w.box(l+.032,r-.032,.513,.558,floor+.092,floor+3.241,m.sill)
    # 原有窗下压沿突出到 .5225，实墙板留在其内，避免遮住任何教学窗。
    for k in range(1,4):
        z=.147+4.03*k
        for l,r,n in openings:
            dx=(r-l)/n
            for j in range(n):
                a=l+dx*j
                w.box(a+.009,a+dx-.009,.161,.277,z+.060,z+.942,m.pale)


def _river(w,m):
    # 东南地面口 852、877 和悬挂字 898。维持字的原可见区，包覆两侧薄檐边。
    for l,r in ((-3.55,-.536),(.536,3.55)):
        w.box(l,r,2.260,2.314,3.342,3.567,m.mid)
        w.box(l,r,2.314,2.354,3.348,3.541,m.reveal)
    w.box(-3.551,3.551,1.588,2.359,3.572,3.609,m.satin)
    for l,r in ((-3.47,-3.366),(3.366,3.47)):
        w.box(l,r,1.55,2.239,3.171,3.335,m.side)
    # 东南翼临河窗墙以旧窗两端为准，不向台阶及步行带落柱。
    # 坐标为第 18 边中点减去 PHS 的偏心 3.29004 m。
    for k in (1,2,3):
        z=4.03*k
        for l,r in ((-11.1978,-8.6799),(-7.8848,-5.367),(-4.5719,-2.054),
                    (-1.2589,1.2589),(2.5675,4.0584),(5.367,7.8848),
                    (8.6799,11.1978),(11.9929,14.5107)):
            a,b=l-3.29004,r-3.29004
            mid=(a+b)/2
            for x,y in ((a+.042,mid-.066),(mid+.066,b-.042)):
                w.box(x,y,1.2195,1.295,z+2.691,z+2.733,m.dark)
                w.box(x,y,1.2195,1.264,z+1.382,z+1.587,m.shadow)
            w.ledge(a-.040,b+.040,1.5305,1.696,z+1.211,z+1.295,m)


def decorate(s):
    if s.objects.get(_P+_NAMES[0]) is not None:
        return
    if s.objects.get('理科11 · 物理楼 · 外门与深门洞') is None:
        raise RuntimeError('需先合入 R11 物理楼入口')
    b=json.loads((ROOT / 'docs' / 'data' / 'campus.json').read_text('utf8'))['build'][33]
    assert b['n']=='物理楼' and b['id']==288190697
    p=[(x,-y) for x,y in b['p'][0]]
    def wall(i):
        (x,y),(u,v)=p[i:i+2]
        return ((x+u)/2,(y+v)/2),(y-v,u-x)
    assert p[4]==(-130.08,-518.5) and p[18]==(-16.12,-499.9)
    main=((-97.8505,-508.8991),(-.3330148,.9429216))
    deck=((-103.80020142,-523.40057373),(.35670112,-.93421856))
    river=((-27.9115,-502.6573),(.3073262,-.9516042))
    c=col(s,'R12·physics·物理楼')
    m=_finish()
    total=0
    for label,fn,frame in zip(_NAMES,(_round,_entry,_platform,_court,_river),
                              (main,wall(4),deck,wall(5),river)):
        w=_Frame(*frame)
        fn(w,m)
        total+=len(w.g.f)
        obj=w.g.save(c,_P+label,'闵行物理楼。校方照片可辨浅色分节柱和大面玻璃；具体几何及露台、院落节点按 R11 推演。')
        obj['建筑']='物理楼'
    assert total<=35000
