"""闵行法学院楼，build[76]。只认 R11 校正后的对象身份及入口。
局部尺寸来自导出网格，校方图源和推演范围见 qa/r12_law/sources.md。
"""
from studio import *
from math import atan2, cos, dist, sin
from types import SimpleNamespace

_P = 'R12·law·'
_GATE = '行政与社区 · 法学院 · 退入门厅与遮阳'
_FIRST = '南翼深窗与开启扇'
_BASE = (-317.5576, 293.2263)
_A = .091033
# 从原 p[0] 取出，第二维已经反号。以各边的终点向前一点建局部轴。
_EDGES = {
    5: ((-305.59,299.83), (-306.43,311.10)),
    6: ((-305.59,294.62), (-305.59,299.83)),
    7: ((-329.58,292.43), (-305.59,294.62)),
    8: ((-349.69,289.91), (-329.58,292.43)),
    9: ((-359.15,288.73), (-349.69,289.91)),
    10: ((-356.62,274.44), (-359.15,288.73)),
}
# 1020 号对象的玻璃净边，首跨起点、宽、跨距、跨数。
_ROWS = {5:(1.0130,2.168,3.5536,3),6:(1.211,2.788,0.,1),
         7:(1.0821,2.3841,3.90832,6),8:(1.0855,2.3945,3.92545,5),
         9:(1.1871,2.7125,4.4466,2),10:(1.2217,2.8203,4.6242,3)}


class _Face:
    def __init__(self,g,edge=None):
        self.g=g
        if edge is None:
            self.x,self.y=_BASE
            self.a=_A
        else:
            (self.x,self.y),(u,v)=_EDGES[edge]
            self.a=atan2(v-self.y,u-self.x)
        self.c,self.s=cos(self.a),sin(self.a)

    def p(self,x,d,z):
        return self.x+self.c*x+self.s*d,self.y+self.s*x-self.c*d,z

    def box(self,l,r,b,f,z,h,m):
        if min(r-l,f-b,h-z)<.0006:
            raise ValueError(('法学院构件厚度',l,r,b,f,z,h))
        self.g.box(self.p((l+r)/2,(b+f)/2,z),r-l,f-b,h-z,self.a,m)

    def fold(self,l,r,profile,m):
        # 沿 x 挤出逆时针排列的 d-z 截面。
        u=[self.p(l,d,z)for d,z in profile]
        v=[self.p(r,d,z)for d,z in profile]
        self.g.face(u,m)
        self.g.face(v[::-1],m)
        for j in range(len(u)):
            self.g.face((u[j-1],v[j-1],v[j],u[j]),m)


def _palette():
    def paint(name,code,rough=.55,metal=0.,grain=0.,fill=0.):
        a=mat(_P+name,code,rough,metal,fill,grain)
        if fill:
            # 门厅深处仅为相机补色，避免把陈设变成照明源。
            a.cycles.emission_sampling='NONE'
            nt=a.node_tree
            ray=node(nt,'ShaderNodeLightPath',-570,-480)
            value=mathnode(nt,'MULTIPLY',-280,-488,ray.outputs['Is Camera Ray'],fill)
            nt.links.new(value,shader(a).inputs['Emission Strength'])
        return a
    return SimpleNamespace(
        frame=paint('灰黑铝合金窗框','394548',.37,.48),
        thin=paint('深灰玻璃压条','202d2e',.5,.18),
        edge=paint('铝合金折边','859192',.31,.57),
        reveal=paint('暖灰石材侧壁','b6ab99',.71,grain=8.),
        sill=paint('浅砂岩窗台','dfd7c8',.66,grain=12.),
        stone=paint('浅米洞口面板','d6cbb8',.61,grain=6.),
        glass=paint('灰青开启窗玻璃','526e76',.18,.36),
        green=paint('廊下石墨青板','49595b',.45,.28),
        returnwall=paint('廊柱青灰侧面','374749',.48,.24),
        shadow=paint('收口暗槽','263334',.59,.12),
        base=paint('青灰勒脚','74746e',.65,grain=8.),
        copper=paint('门套古铜','855c42',.35,.55),
        gold=paint('哑光香槟铝','bca380',.38,.51),
        wood=paint('门廊暖木饰面','935b3e',.54,grain=5.),
        ash=paint('门厅浅木格','cfb88f',.62,grain=5.,fill=.37),
        charcoal=paint('内墙炭灰背板','303638',.58,fill=.13),
        marble=paint('浅灰接待台石材','ddd9d4',.48,grain=8.,fill=.52),
        panel=paint('门厅暖白墙板','e1dbce',.56,fill=.38),
        clear=paint('门厅明玻','789395',.19,.18),
    )


def _door_glass(a):
    # 旧玻璃是封闭盒体，两次直透。保持玻璃厚度，不再叠一层。
    nt=a.node_tree
    nt.nodes.clear()
    out=node(nt,'ShaderNodeOutputMaterial',540,40)
    tr=node(nt,'ShaderNodeBsdfTransparent',-160,90)
    tr.inputs[0].default_value=(.81,.865,.86,1.)
    sky=node(nt,'ShaderNodeEmission',-145,-95)
    sky.inputs['Color'].default_value=rgb('869fa1')
    ray=node(nt,'ShaderNodeLightPath',-690,-200)
    power=mathnode(nt,'MULTIPLY',-420,-195,ray.outputs['Is Camera Ray'],.056)
    nt.links.new(power,sky.inputs['Strength'])
    add=node(nt,'ShaderNodeAddShader',225,34)
    nt.links.new(tr.outputs[0],add.inputs[0])
    nt.links.new(sky.outputs[0],add.inputs[1])
    nt.links.new(add.outputs[0],out.inputs['Surface'])
    a.diffuse_color=(*rgb('789395')[:3],.29)
    a.cycles.emission_sampling='NONE'


def _portal_mesh(s):
    # 不按旧地图名称检索，也不改任何共用材质。先对专有门廊网格整体验证。
    o=s.objects.get(_GATE)
    if (o is None or o.type!='MESH' or o.get('近景楼名')!='法学院'
            or o.data.users!=1 or len(o.users_scene)!=1 or o.library
            or o.data.library or o.data.shape_keys):
        raise ValueError('法学院独立门厅缺失或网格共用，未写入')
    me=o.data
    if (len(me.vertices)!=2368 or len(me.loop_triangles)!=3700
            or np.max(np.abs(np.array(o.matrix_world)-np.eye(4)))>1e-6):
        raise ValueError('法学院门厅不是本次核对的 R11 版本')
    slots={m.name:i for i,m in enumerate(me.materials)}
    window=slots['CIV · 玻璃 门斗暖褐']
    v=np.empty((len(me.vertices),3),np.float32)
    f=np.empty((len(me.loop_triangles),3),np.int32)
    ix=np.empty(len(f),np.int32)
    me.vertices.foreach_get('co',v.ravel())
    me.loop_triangles.foreach_get('vertices',f.ravel())
    me.loop_triangles.foreach_get('material_index',ix)
    c,y=cos(_A),sin(_A)
    origin=np.array((*_BASE,0.))
    axes=np.array(((c,y,0.),(y,-c,0.),(0.,0.,1.)))
    w=(v-origin)@axes
    x,d,z=w.T.copy()
    if (ix==window).sum()!=72 or w[f[ix==window],1].max()>-.15:
        raise ValueError('法学院门玻璃材质槽与基准不一致')
    # 旧四条竖框在玻璃正中，后缘与实体窗墙之间也有空隙。
    # 连同其装饰细条移至两端和窗间实墙，退回贴墙，底端接原勒脚。
    hit=np.zeros(len(v),bool)
    for name,depth in (('法学院 · 石墨青',.1185),('CIV · 香槟铝板',.728)):
        sel=ix==slots[name]
        ids=np.zeros(len(v),bool)
        ids[f[sel]]=True
        for a,b in ((-9.91,-11.466),(-7.08,-7.817),(6.21,7.817),(9.07,11.466)):
            use=(ids & (abs(x-a)<.095) & (d>depth-.001) & (d<.85)
                 & ((abs(z-.48)<.0001)|(abs(z-7.885)<.0001)|(abs(z-7.903)<.0001)))
            if use.sum()!=8 or use[f[~sel]].any():
                raise ValueError(('法学院竖框识别失败',a))
            w[use,0]+=b-a
            w[use&(z<1.),2]=.746 if depth<.5 else .758
            hit|=use
    v[hit]=w[hit]@axes+origin
    return me,v,window


def _save(c,g,name,detail):
    obj=g.save(c,_P+name,detail)
    obj['建筑']='法学院楼'
    return len(g.f)


def _window(p,m,l,width,z,old_sill,opening=False):
    b=p.box
    r=l+width
    mid=(l+r)/2
    h=z+2.028
    bar=z+1.5054
    # R11 玻璃在轮廓外 .111，旧框在 .094，细十字在 .123/.124。
    # 用三道真实深度区分墙体、外框和窄开启扇；原玻璃保持可见。
    for x1,x2 in ((l-.172,l-.061),(r+.061,r+.172)):
        b(x1,x2,-.004,.309,z+.021,h+.132,m.reveal)
        b(x1+.009,x2-.009,.307,.344,z+.028,h+.121,m.stone)
    b(l-.173,r+.173,-.006,.314,h+.132,h+.223,m.stone)
    b(l-.166,r+.166,.312,.364,h+.151,h+.217,m.sill)
    b(l-.060,r+.060,.008,.278,h+.061,h+.132,m.reveal)
    for x1,x2 in ((l-.061,l+.029),(r-.029,r+.061),(mid-.045,mid+.045)):
        b(x1,x2,.092,.218,z+.024,h+.061,m.frame)
    for lo,hi in ((z+.018,z+.082),(bar-.041,bar+.041),(h-.037,h+.061)):
        b(l+.029,r-.029,.109,.209,lo,hi,m.frame)
    # 两上亮窗、下四扇。会议室照片中可见相邻的开启拉手和深色框套。
    for a,bx in ((l+.029,mid-.045),(mid+.045,r-.029)):
        pivot=(a+bx)/2
        b(pivot-.031,pivot+.031,.108,.213,z+.082,bar-.041,m.frame)
        for x in (a+.013,bx-.013):
            b(x-.011,x+.011,.109,.165,bar+.041,h-.037,m.thin)
        for A,B in ((a,pivot-.031),(pivot+.031,bx)):
            b(A+.002,B-.002,.114,.169,z+.082,z+.121,m.thin)
            b(A+.002,B-.002,.114,.169,bar-.080,bar-.041,m.thin)
            for x in (A+.019,B-.019):
                b(x-.017,x+.017,.109,.182,z+.121,bar-.080,m.frame)
    # 窗槛与原挑板的上、下口相接，未设原挑板的侧翼另补底托。
    if not old_sill:
        b(l-.130,r+.130,-.005,.304,z-.084,z+.022,m.reveal)
    # 原挑板顶面在 z+.020，窗台向下咬合 1 mm。
    seat=z+(.019 if old_sill else .022)
    p.fold(l-.159,r+.159,[(.010,seat),(.412,seat),
            (.412,z+.064),(.354,z+.079),(.010,z+.080)],m.sill)
    b(l-.144,r+.144,.335,.388,z+.002,seat,m.edge)
    if opening:
        # 小幅外翻的上亮扇，内侧仍保留原窗玻璃，不切墙。
        a,bx=mid+.055,r-.039
        z0,z1=bar+.051,h-.048
        p.fold(a,bx,[(.303,z0),(.327,z0),(.241,z1),(.217,z1)],m.glass)
        for x in (a+.019,bx-.019):
            p.g.beam(p.p(x,.315,z0),p.p(x,.229,z1),.039,.041,m.frame)
        b(a,bx,.282,.347,z0-.019,z0+.026,m.frame)
        b(a,bx,.205,.251,z1-.018,z1+.018,m.edge)
        # 两端分别入固定压条和活动边框，避免撑杆悬在玻璃中间。
        for x in (a+.009,bx-.009):
            p.g.beam(p.p(x,.154,z0+.098),p.p(x,.309,z0+.031),.015,.020,m.edge)


def _wings(c,m):
    g=Craft()
    for edge,(left,width,stride,n) in _ROWS.items():
        p=_Face(g,edge)
        for j in range(n):
            for level in (0,1):
                if edge==7 and level==0 and j in (2,3):
                    continue
                op=(edge,j,level) in ((7,4,1),(7,0,0),(8,1,1),(8,3,0),(9,1,1),(10,1,1),(5,1,0))
                _window(p,m,left+stride*j,width,.86+3.9*level,edge in (7,8),op)
    return _save(c,g,_FIRST,'沿 R11 每个原窗的实有玻璃边布置深色双层窗套、上亮和下扇，开启位置为推演。')

def _front(c,m):
    g=Craft()
    p=_Face(g)
    b=p.box
    # 原门轴与墙轴相距 .300 m，原立面玻璃在 d=-.189。
    # 与改正后的四根旧竖框接合，门洞两侧均不延入台阶或坡地。
    for x in (-11.466,-7.817,7.817,11.466):
        for z,h in ((.750,3.857),(4.045,7.875)):
            b(x-.119,x+.119,-.304,.121,z,h,m.returnwall)
            for sign in (-1,1):
                u=x+sign*.098
                b(u-.009,u+.009,.120,.668,z+.036,h-.021,m.green)
        b(x-.139,x+.139,-.073,.765,.751,.917,m.base)
    # 旧挑边沿整个前翼悬出。用连续背板接至原墙并作返边。
    for z in (3.99,7.878):
        if z<5:
            spans=((-11.930,-4.239),(4.239,11.930))
        else:
            spans=((-11.930,11.930),)
        for l,r in spans:
            b(l,r,-.299,.015,z+.004,z+.237,m.green)
            b(l+.003,r-.003,-.099,.814,z-.051,z+.001,m.returnwall)
            b(l+.012,r-.012,.811,.898,z-.048,z-.008,m.edge)
            for a in (l+.002,r-.036):
                b(a,a+.034,.013,.853,z-.061,z-.048,m.shadow)
    # 原上方短竖板后缘 d=.119，挑板 d=.497 起，补足断开的檐下承托。
    b(-4.412,4.412,-.302,.499,6.849,6.961,m.reveal)
    b(-4.299,4.299,-.301,.121,6.978,7.548,m.returnwall)
    b(-4.336,4.336,-.302,1.068,7.552,7.628,m.green)
    b(-4.342,4.342,1.065,1.108,7.559,7.609,m.edge)
    for x in (-4.374,4.374):
        b(x-.041,x+.041,.006,.846,6.972,7.552,m.green)
    # 两层翼廊横向基准稳住转角。原屋面和女儿墙保持原状。
    for edge in (8,9):
        q=_Face(g,edge)
        a,v=_EDGES[edge]
        length=dist(a,v)
        for z in (3.86,8.03):
            q.box(.064,length-.078,.204 if z<5 else .301,.399,z+.006,z+.137,m.reveal)
            q.box(.066,length-.082,.397,.473,z+.058,z+.142,m.sill)
    return _save(c,g,'窗间竖框与檐下收边','四条旧框归位实墙，补其背部和檐板与墙线间支承。原屋面和场地不动。')


def _porch(c,m):
    g=Craft()
    p=_Face(g)
    b=p.box
    # 门廊为深色外框、米色石材折墙和暖木内衬三层。
    # 以既有台面 .422、侧柱前沿 1.542、雨篷前沿 2.915 定位。
    for sign in (-1,1):
        def side(u,v,d,f,z,h,t):
            b(*sorted((sign*u,sign*v)),d,f,z,h,t)
        side(2.862,3.882,1.539,1.593,.423,3.475,m.shadow)
        side(3.841,3.893,-.293,1.539,.423,3.494,m.returnwall)
        for lo,hi in ((.431,.766),(.779,1.339),(1.352,1.912),
                      (1.925,2.485),(2.498,3.058),(3.071,3.473)):
            side(2.879,3.213,1.592,1.653,lo,hi,m.green)
            side(3.227,3.879,1.592,1.664,lo,hi,m.stone)
            side(3.891,3.950,-.288,1.656,lo+.002,hi-.002,m.reveal)
        side(3.215,3.225,1.592,1.669,.434,3.466,m.gold)
        side(3.844,3.958,-.296,1.664,.424,.541,m.base)
        side(2.855,2.900,.760,1.592,.425,3.487,m.shadow)
        side(2.829,2.856,.771,1.609,.427,3.480,m.stone)
        side(2.811,2.829,.771,1.606,.429,3.475,m.copper)
        for j in range(4):
            d=-.541+j*.316
            side(2.770,2.800,d,d+.302,.469,3.490,m.wood)
        side(2.762,2.799,.717,.776,.461,3.489,m.gold)
        side(2.750,2.799,-.543,.717,.424,.571,m.copper)
        # 两根窄金属压边夹住石材端面，止于原题字板之后。
        side(4.232,4.306,-.205,2.525,3.494,3.942,m.green)
        side(4.305,4.349,-.189,2.521,3.524,3.573,m.gold)
        side(4.255,4.337,-.114,2.524,3.937,3.994,m.edge)
        side(3.899,4.228,.051,2.514,3.453,3.495,m.returnwall)
        side(3.965,4.097,1.517,2.524,3.412,3.455,m.copper)
        # 旧檐正面的两端回折，留出原字面和下方香槟色窄边。
        side(4.307,4.350,2.521,2.916,3.540,4.074,m.green)
    b(-4.309,4.309,2.508,2.917,4.094,4.143,m.edge)
    b(-4.337,4.337,2.914,2.963,4.107,4.153,m.gold)
    b(-3.894,3.894,1.534,1.656,3.474,3.494,m.green)
    # 跨中悬挑底衬嵌入已有十三根檩条间，避开灯块与门扇。
    pitch=(5.596+2.492)/12
    for i in range(-6,6):
        a=i*pitch+.066
        r=(i+1)*pitch-.066
        for d,f in ((.788,1.892),(2.124,2.515)):
            b(a,r,d,f,3.511,3.555,m.wood)
            for k in (1,2):
                x=a+(r-a)*k/3
                b(x-.004,x+.004,d+.018,f-.018,3.505,3.512,m.copper)
    # 两端固定玻璃的内外压条；不开合的侧扇才加宽下槛。
    for sign in (-1,1):
        l,r=sorted((1.8783*sign,2.670*sign))
        b(l,r,-.614,-.576,.578,.641,m.frame)
        b(l,r,-.615,-.577,2.892,2.950,m.frame)
        for x in (l+.014,r-.014):
            b(x-.014,x+.014,-.615,-.581,.641,2.891,m.frame)
    for j in range(6):
        u=(j-3)*.90967
        b(u+.030,u+.880,-.630,-.573,3.323,3.359,m.frame)
    return _save(c,g,'入户折墙与雨篷内衬','按现有门框、两侧柱和低挑檐作内外三层回折。保持原题字、灯、开启角、手把与台阶。')


def _lobby(c,m):
    g=Craft()
    p=_Face(g)
    b=p.box
    # 校方参观图的接待墙与正门玻璃近乎垂直。只在右侧设置浅景。
    # 原门洞后壁 d=-1.990，原地坪 z=.424。中央行进轴保持通畅。
    b(2.723,2.856,-1.985,-.756,.424,3.610,m.charcoal)
    for j in range(17):
        d=-1.955+j*.0715
        b(2.674,2.725,d,d+.039,.480,3.602,m.ash)
    b(2.656,2.844,-1.971,-.759,.424,.514,m.base)
    # 侧向的接待台连同短折边，避开原开启门。
    b(1.980,2.559,-1.910,-.966,.424,.517,m.charcoal)
    b(1.944,2.612,-1.949,-.929,.516,1.392,m.marble)
    b(1.910,2.628,-1.957,-.908,1.392,1.438,m.panel)
    b(1.953,2.571,-.931,-.913,.527,.567,m.edge)
    # 背景墙延续照片中的木格及浅色层板，避免制作无出处文字。
    b(.469,2.715,-1.994,-1.961,1.453,3.136,m.charcoal)
    for j in range(29):
        x=.477+j*.077
        b(x,x+.042,-1.962,-1.915,1.464,3.129,m.ash)
    b(-2.771,.452,-1.994,-1.966,.460,3.136,m.panel)
    b(-2.758,.455,-1.965,-1.930,.424,.541,m.base)
    for x in (-2.154,-1.255,-.353):
        b(x-.009,x+.009,-1.967,-1.954,.549,3.123,m.stone)
    # 背墙上缘止于原灯带下方，不加新光源或招牌。
    b(-2.793,2.711,-1.995,-1.957,3.139,3.215,m.ash)
    return _save(c,g,'门内浅石接待台与木格墙','参照校方法学院参观图，用浅色接待台和竖向木格表现侧厅。方向推演，未复制标牌和文字。')


def decorate(s):
    if s.objects.get(_P+_FIRST) is not None:
        return
    me,vertices,slot=_portal_mesh(s)
    c=col(s,'R12·law·法学院楼')
    m=_palette()
    _door_glass(m.clear)
    total=sum(fn(c,m) for fn in (_wings,_front,_porch,_lobby))
    if total>35000:
        raise ValueError(('法学院三角面预算',total))
    # 只改已核实为单一用户的法学院门廊，旧共享材质自身不写入。
    me.vertices.foreach_set('co',vertices.ravel())
    me.materials[slot]=m.clear
    me.update()
    say(_P+'法学院楼',total,'新增三角形')
