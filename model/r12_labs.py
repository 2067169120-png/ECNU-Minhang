"""华东师范大学闵行校区，实验 A、B、C 楼。只增加三栋的独立外观网格。
平面坐标已经转换为世界米，东为 +X，北为 +Y。见 qa/r12_labs/sources.md。
"""
from studio import *
from math import atan2, hypot


_TAG = 'R12·labs·'


class _Finish:
    def __init__(self):
        def make(name, rgb, rough=.64, metal=0., grain=0.):
            return mat(_TAG+name,rgb,rough,metal,grain=grain)
        self.sand = make('暖砂岩板','d5cabb',.74,grain=9.)
        self.pale = make('灰白预制板','dfdcd3',.71,grain=10.)
        self.taupe = make('褐灰框板','b09a85',.72,grain=9.)
        self.brick = make('赭褐拼板','a1745b',.68,grain=9.)
        self.umber = make('棕褐金属压边','805946',.39,.42)
        self.steel = make('浅银铝型材','acb4b5',.34,.52)
        self.slate = make('暖灰窗台','8d887f',.64,.13)
        self.dark = make('石墨色衬板','383d40',.59,.23)
        self.blue = make('深青窗框','304e59',.42,.47)
        self.bronze = make('古铜色竖框','56453c',.4,.47)
        self.cool = make('浅青檐口','a8bcbd',.48,.32)
        self.glass = make('灰蓝反射玻璃','506a76',.21,.36)
        self.light = make('浅青反射玻璃','69838a',.205,.34)
        self.smoke = make('烟褐玻璃','5a5850',.226,.31)
        self.zinc = make('锌灰金属屋面','7b8383',.51,.38)
        self.joint = make('暗灰收口','474847',.47,.34)


class _Frame:
    """沿原墙由左至右量 x，d 轴朝室外，z 为绝对高度。"""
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
        self.g.box(self.p((x0+x1)*.5,(d0+d1)*.5,z0),
                   x1-x0,d1-d0,z1-z0,self.angle,m)

    def beam(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def rod(self,a,b,r,m):
        self.g.tube(self.p(*a),self.p(*b),r,m,8)

    def fold(self,x0,x1,section,materials):
        # 凸截面依序从里下、里上绕至外缘，封闭板口。
        a = [self.p(x0,d,z) for d,z in section]
        b = [self.p(x1,d,z) for d,z in section]
        self.g.face(a[::-1],materials[0])
        self.g.face(b,materials[0])
        for k,m in enumerate(materials):
            j = (k+1)%len(a)
            self.g.face([a[k],a[j],b[j],b[k]],m)


def _axis(g,xy,n):
    # 门廊局部零线是原墙线。各入口的内退量见 science._ENTRIES。
    return _Frame(g,xy,(xy[0]-n[1],xy[1]+n[0]))


def _top(f,m,a,b,z,depth,face):
    # 旧屋面压顶与浅挑板之间设置连续侧向返口。
    f.box(a,b,-.214,depth,z-.168,z+.038,face)
    f.box(a+.021,b-.021,depth-.047,depth+.029,z-.217,z-.166,m.joint)
    f.box(a-.032,b+.032,-.244,depth+.065,z+.036,z+.109,m.zinc)


def _sash(f,m,l,r,z,h,frame,quarter=False):
    # 普通原窗玻璃外沿 d=.220，原铝框约 .307。保留窗芯及旧横梃。
    for frac in ((.25,.75) if quarter else (.5,)):
        x = l+(r-l)*frac
        f.box(x-.022,x+.022,.213,.331,z+.015,z+h-.016,frame)
    f.box(l+.018,r-.018,.211,.337,z+h*.68,z+h*.68+.045,frame)


def _toplight(f,m,a,b,base,depth,rise,count,frame,panes):
    """低矮的退台采光段。背面不敞开，落脚在旧屋面，净让中部设备带。"""
    y = -.63
    back = y-depth
    f.box(a,b,back,y,base-.043,base+.192,m.dark)
    f.box(a+.014,b-.014,back+.009,back+.201,base+.185,base+rise-.139,m.slate)
    f.box(a+.055,b-.055,back+.186,y-.174,base+.19,base+rise-.171,m.dark)
    step = (b-a-.16)/count
    for j in range(count):
        x = a+.08+j*step
        f.box(x+.019,x+step-.019,y-.186,y-.041,base+.195,base+rise-.152,
              panes[j%len(panes)])
    for j in range(count+1):
        x = a+.08+j*step
        f.box(x-.039,x+.039,y-.193,y+.026,base+.184,base+rise-.123,frame)
    for x in (a+.043,b-.043):
        f.box(x-.05,x+.05,back,y-.022,base+.181,base+rise-.116,frame)
    f.box(a-.099,b+.099,back-.112,y+.16,base+rise-.164,base+rise,frame)
    f.box(a-.128,b+.128,back-.137,y+.192,base+rise-.002,base+rise+.058,m.zinc)


def _a(g,m):
    # A 楼东北长墙，13 号边。门上方原深窗范围 -5.15 至 5.39 米。
    f = _Frame(g,(82.42,167.55),(37.34,217.81))
    mid = f.w/2
    _top(f,m,.21,f.w-.21,20.846,.84,m.sand)
    # 由挑檐两侧向上抬起的浅框。框内窗芯和原牌不动。
    for x in (mid-5.29,mid+5.53):
        f.box(x-.212,x+.212,.048,1.117,4.135,21.827,m.sand)
        f.box(x-.122,x+.122,1.105,1.199,4.277,21.856,m.steel)
        f.box(x-.219,x+.219,.134,1.161,4.122,4.374,m.slate)
    f.box(mid-5.66,mid+5.9,-.559,1.303,20.719,21.884,m.sand)
    f.box(mid-5.701,mid+5.94,-.623,1.344,21.878,21.969,m.zinc)
    # 采光层与翼部天际线错一级，避开第 337 号网格的排风段。
    _toplight(f,m,mid-4.99,mid+5.21,20.78,2.38,2.326,7,m.blue,(m.glass,m.light,m.glass))
    for i in (-2,-1,0,1,2):
        x = mid+.12+i*1.478
        f.box(x-.059,x+.059,.105,.784,4.377,20.719,m.blue)
        f.box(x-.038,x+.038,.77,.834,4.39,20.698,m.steel)
    for k in range(2,5):
        z = k*4.12
        f.box(mid-5.09,mid+5.32,.315,.773,z-.148,z+.073,m.dark)
    # 长翼分为三至四跨一组，挑框随原窗间实体墙收头。
    for l,r in ((.67,10.67),(11.12,21.341),(21.59,28.278),
                (39.194,49.361),(49.619,59.913),(60.22,66.913)):
        for x in (l,r):
            f.box(x-.084,x+.084,.036,.586,4.249,20.724,m.sand)
        for k in range(1,5):
            z = 4.12*k
            f.box(l+.046,r-.046,.061,.648,z+.946,z+1.072,m.slate)
            f.box(l+.039,r-.039,.625,.716,z+.967,z+1.092,m.pale)
    # 主门两侧原 3.50 米开间的窄扇与窗间侧板分开，保持浅色主墙。
    for j in range(19):
        if j in (8,9,10):
            continue
        x = .45+(j+.5)*(f.w-.90)/19
        for k in range(1,5):
            z = k*4.12
            for sign in (-1,1):
                a = x+sign*.666
                f.box(a-.021,a+.021,.211,.339,z+1.646,z+3.561,m.blue)
            f.box(x-1.396,x+1.396,.062,.785,z+3.716,z+3.827,m.pale)
    # 西折翼朝 R43，重点加深连续竖窗和回折的上框。
    w = _Frame(g,(-44.83,130.02),(-51.86,97.88))
    _top(w,m,.32,w.w-.32,20.855,.636,m.sand)
    for l,r in ((.89,3.548),(4.47,7.1),(8.02,10.65),(22.25,24.88),(25.8,28.43),(29.36,31.99)):
        for k in range(1,5):
            z = 4.12*k+1.639
            _sash(w,m,l,r,z,1.936,m.blue,True)
            w.box(l-.106,r+.108,.113,.748,z+2.01,z+2.134,m.pale)
    for x in (14.465,18.431):
        w.box(x-.129,x+.129,.064,.802,3.969,20.72,m.sand)
        w.box(x-.079,x+.079,.795,.859,4.043,20.718,m.blue)
    w.box(14.313,18.584,.135,.891,4.064,4.284,m.blue)
    # 斜翼西南端原为宽实墙和一列小窗，用有厚度的凹框衔接两层屋缘。
    e = _Frame(g,(-51.86,97.88),(-29.16,74.02))
    _top(e,m,.118,e.w-.173,20.861,.677,m.sand)
    for x in (2.64,13.91,17.59,29.97):
        e.box(x-.161,x+.161,-.041,.549,.466,20.748,m.sand)
        e.box(x-.083,x+.083,.542,.606,.544,20.744,m.slate)
    for k in range(5):
        z = 4.12*k
        for l,r in ((2.772,13.776),(17.723,29.84)):
            e.box(l,r,-.01,.197,z+1.283,z+3.421,m.taupe)
            e.box(l+.129,r-.129,.193,.252,z+1.397,z+3.308,m.sand)
            e.box(l-.041,r+.041,.054,.5,z+3.434,z+3.571,m.pale)
    # 东北门挑檐两翼的折边在原楼名两端收止。
    p = _axis(g,(58.674,191.5983),(.7444273,.6677036))
    for l,r in ((-5.661,-2.212),(2.212,5.661)):
        p.fold(l,r,((3.326,4.102),(3.326,4.321),(3.971,4.511),(3.971,4.269)),
               (m.slate,m.steel,m.sand,m.dark))
        p.box(l+.037,r-.037,3.884,4.032,4.453,4.542,m.blue)
        for x in (l+.23,r-.23):
            p.beam((x,2.217,4.665),(x,3.873,4.328),.075,.103,m.steel)
    # 西口原玻璃檐之外的实心门楣，避让立牌与顶杆。
    p = _axis(g,(-47.5342,113.7726),(-.976904,.2136787))
    p.box(-2.937,2.937,.686,1.232,3.975,4.246,m.sand)
    for x in (-2.839,2.839):
        p.beam((x,1.173,4.103),(x,2.452,3.365),.094,.089,m.blue)


def _b(g,m):
    # B 楼东南折端，旧网格 913 的双开间保持完整。对准中间实墙而非窗中线。
    e = _Frame(g,(-47.06,172.64),(-33.64,184.74))
    _top(e,m,.035,e.w-.035,20.391,1.069,m.taupe)
    for a,b in ((.786,6.37),(e.w-6.695,e.w-1.259)):
        for x in (a,b):
            e.box(x-.117,x+.117,.11,.864,.364,20.285,m.taupe)
            e.box(x-.091,x+.091,.857,.928,.449,20.273,m.umber)
        for k in range(5):
            z = k*4.04+.968
            e.box(a+.064,b-.064,.147,.904,z-.247,z-.091,m.slate)
            e.box(a+.055,b-.055,.849,.945,z-.113,z-.03,m.taupe)
            e.box(a+.057,b-.057,.116,.977,z+2.537,z+2.76,m.brick)
            for i in (1,2,3):
                x = a+(b-a)*i/4
                e.box(x-.027,x+.027,.162,.472,z+.014,z+2.499,m.bronze)
    # 两个端仓略高于中间檐槽，朝向与南翼折端一致。
    for a,b in ((.721,6.576),(11.204,16.956)):
        _toplight(e,m,a,b,20.38,1.845,1.358,4,m.umber,(m.smoke,m.glass))
    # 朝内院长翼，叠合原有门雨棚和四层楼梯窗。
    f = _Frame(g,(-54.41,231.82),(-10.62,214.95))
    _top(f,m,.1,46.728,20.43,.824,m.taupe)
    for k in range(1,5):
        z = 4.04*k
        for a,b in ((.49,17.961),(28.958,46.391)):
            f.box(a,b,.057,.603,z+.124,z+.423,m.brick)
            f.box(a+.014,b-.014,.573,.678,z+.401,z+.494,m.taupe)
        for j in (0,1,2,3,4,8,9,10,11,12):
            a = .911+j*3.541
            _sash(f,m,a,a+2.618,z+1.609,1.899,m.bronze)
    # 从原门顶悬挑的双框沿楼梯窗外侧上转，顶端只高出主体一层板厚。
    for x in (18.184,28.738):
        f.box(x-.179,x+.179,.022,.936,3.908,20.972,m.brick)
        f.box(x-.107,x+.107,.923,1.043,4.041,20.903,m.taupe)
    for k in (2,3,4):
        z = k*4.04
        f.box(18.311,28.6,.318,.912,z-.121,z+.122,m.umber)
        f.box(18.348,28.566,.863,.975,z+.097,z+.163,m.taupe)
    f.box(17.953,28.968,-.324,1.16,20.633,21.064,m.brick)
    f.box(17.888,29.033,-.389,1.245,21.043,21.122,m.zinc)
    p = _axis(g,(-32.1088,224.4395),(-.3594931,-.9331477))
    for x in (-5.322,5.322):
        # 旧棚顶高 3.90，外部收口与原斜拉件分开。
        p.box(x-.142,x+.142,1.478,3.788,3.886,4.194,m.umber)
        p.beam((x,1.83,4.819),(x,3.723,4.094),.086,.139,m.taupe)
    p.box(-6.213,6.211,3.757,3.907,3.863,4.029,m.brick)
    p.box(-6.232,6.229,3.887,3.949,4.017,4.074,m.steel)
    # 南口斜墙的深窗垛和双折门套，留出原文字前方。
    w = _Frame(g,(-79.35,197.46),(-47.06,172.64))
    _top(w,m,.182,40.519,20.401,.777,m.taupe)
    for j in (1,2,4,7,9,10):
        x = .45+j*(w.w-.9)/11
        w.box(x-.086,x+.086,.05,.443,.519,20.249,m.brick)
        w.box(x-.054,x+.054,.432,.514,.625,20.213,m.taupe)
    for k in range(1,5):
        z = 4.04*k
        for j in (0,1,2,3,4,5,6,7,8,9,10):
            x = .45+(j+.5)*(w.w-.9)/11
            w.box(x-.064,x+.064,.213,.347,z+1.625,z+3.481,m.bronze)
    p = _axis(g,(-62.687,185.7239),(-.6094259,-.792843))
    p.box(-3.98,3.43,.904,2.14,3.422,3.612,m.taupe)
    for x in (-3.871,3.277):
        p.box(x-.097,x+.097,.766,2.19,3.269,3.731,m.umber)
        p.rod((x,1.075,4.251),(x,2.102,3.652),.034,m.steel)


def _c(g,m):
    # C 楼北口偏置窗间柱，保留原标牌、柱脚和东侧停车。北翼屋面为低平长檐。
    f = _Frame(g,(-96.93,271.26),(-128.27,275.08))
    _top(f,m,.138,31.449,19.547,1.041,m.pale)
    for k in range(1,5):
        z = 3.87*k
        f.box(.53,17.146,.059,.817,z+.983,z+1.164,m.pale)
        f.box(.549,17.128,.771,.882,z+1.148,z+1.225,m.cool)
        for j in range(5):
            x = .89+j*3.41
            _sash(f,m,x,x+2.519,z+1.546,1.819,m.blue,True)
        f.box(17.452,24.137,.208,.832,z+.02,z+.173,m.pale)
        f.box(17.501,24.086,.716,.912,z+.165,z+.231,m.cool)
    for x in (17.286,24.429):
        f.box(x-.173,x+.173,.041,.91,4.002,19.88,m.pale)
    f.box(17.089,24.632,-.313,1.132,19.827,20.146,m.cool)
    _toplight(f,m,17.252,24.489,19.53,2.17,1.772,5,m.pale,(m.light,m.glass,m.light))
    # 向南条窗在 916 基面上分三段收口，保留中间的成对竖窗。
    w = _Frame(g,(-133.70,196.50),(-97.90,202.23))
    _top(w,m,.162,36.065,19.552,1.074,m.pale)
    for k in range(1,5):
        z = k*3.87+.162
        for a,b,n in ((.704,15.069,10),(16.821,31.748,11)):
            w.box(a-.127,b+.13,.146,.957,z+2.998,z+3.154,m.pale)
            w.box(a-.139,b+.142,.91,1.003,z+3.136,z+3.21,m.cool)
            w.box(a-.077,b+.079,.084,.649,z+.592,z+.735,m.cool)
            w.box(a+.027,b-.027,.199,.459,z+2.351,z+2.414,m.blue)
            for j in range(1,n):
                x = a+(b-a)*j/n
                w.box(x-.031,x+.031,.179,.505,z+.801,z+2.868,m.blue)
        # 端部窄竖窗留足透明净宽。
        for x in (32.297,35.592):
            w.box(x-.094,x+.094,.132,.803,z+.047,z+3.856,m.pale)
    # 两段退进的连续窗带各自收边，中缝让开原双竖肋。端头上翻接回屋面。
    for left,right in ((.533,15.182),(16.701,31.855)):
        for x in (left,right):
            w.box(x-.095,x+.095,.107,1.058,4.155,19.693,m.pale)
            w.box(x-.06,x+.06,1.047,1.129,4.24,19.717,m.cool)
        w.box(left-.179,right+.179,-.296,1.277,19.648,20.092,m.pale)
        w.box(left-.21,right+.21,-.355,1.353,20.078,20.172,m.zinc)
        for k in range(1,5):
            z = k*3.87
            w.fold(left+.084,right-.084,
                   ((.441,z+.661),(.441,z+.902),(1.317,z+.851),(1.317,z+.748)),
                   (m.dark,m.cool,m.pale,m.slate))
            w.box(left+.099,right-.098,.518,.918,z+.427,z+.676,m.blue)
            for i in range(5):
                x = left+.365+(right-left-.73)*i/4
                w.beam((x,.175,z+.383),(x,1.209,z+.765),.114,.14,m.cool)
    # 窄端窗按原 916 中心竖梃位置加强，不占用南门地坪。
    w.box(32.258,35.716,.107,.743,19.302,20.687,m.cool)
    w.box(32.171,35.824,-.237,.899,20.656,20.774,m.pale)
    for k in range(1,5):
        z = k*3.87
        w.box(33.889,33.973,.197,.528,z+.803,z+3.39,m.blue)
        w.box(32.375,35.511,.153,.706,z+3.47,z+3.607,m.blue)
    # 西南端的横向浅窗带连接到内庭窄翼，避免与原外窗台占同一平面。
    p = _Frame(g,(-137.54,223.55),(-133.7,196.5))
    _top(p,m,.18,27.166,19.549,.823,m.pale)
    for k in range(1,5):
        z = k*3.87
        p.box(.411,26.872,.064,.632,z+.745,z+.959,m.cool)
        p.box(.358,26.927,.548,.713,z+.932,z+1.027,m.pale)
        for j in range(8):
            x = .88+3.304*j
            _sash(p,m,x,x+2.445,z+1.546,1.819,m.blue)
    # 北口原薄玻璃檐上方作双层悬片和偏置端头。南门仍沿旧斜撑轴线。
    p = _axis(g,(-112.7283,272.1178),(.1209935,.9926533))
    p.box(-6.298,6.265,3.682,3.856,3.887,4.113,m.pale)
    p.box(-6.32,6.31,3.842,3.929,4.082,4.157,m.cool)
    for x in (-5.342,5.342):
        p.box(x-.098,x+.098,1.133,3.765,3.879,4.164,m.cool)
        p.beam((x,1.283,4.467),(x,3.73,4.14),.092,.106,m.steel)
    p = _axis(g,(-108.9386,201.2936),(.1580443,-.987432))
    p.box(-2.886,3.611,.778,2.388,3.352,3.489,m.pale)
    p.box(-2.918,3.641,2.361,2.475,3.413,3.562,m.cool)
    for x in (-2.686,3.412):
        p.box(x-.074,x+.074,.72,2.421,3.296,3.606,m.blue)


def decorate(s):
    c = col(s,'R12·labs·实验A、B、C楼')
    m = _Finish()
    for name,build in (('实验A楼折翼与东北门框',_a),
                       ('实验B楼双跨与内庭挑廊',_b),
                       ('实验C楼分段横窗与北厅',_c)):
        label = _TAG+name
        if hasattr(s,'objects') and s.objects.get(label) is not None:
            continue
        g = Craft()
        build(g,m)
        g.save(c,label,'闵行实验楼组团。仅增加本栋外部构件。门位与原屋面保留，构造推演见 qa/r12_labs/sources.md。')
