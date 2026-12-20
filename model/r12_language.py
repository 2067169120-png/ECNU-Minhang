"""闵行外语楼 · build[32]。只读原模型，按原轮廓的世界米制坐标附加构件。
资料及推演范围见 qa/r12_language/sources.md。只在 R11 基准上调用一次。
"""
from studio import *

_P = 'R12·language·'
# Site ring in Blender world XY. Each directed frame faces us from outside.
_RING = (
    (234.28,-425.56),(236.98,-427.99),(238.60,-433.10),(237.33,-436.97),
    (232.38,-440.37),(227.34,-440.19),(223.45,-438.76),(220.51,-434.71),
    (220.76,-429.12),(210.99,-430.14),(207.75,-417.75),(273.25,-403.74),
    (273.80,-412.89),(276.78,-411.82),(277.86,-415.59),(272.44,-417.75),
    (273.53,-420.45),(296.81,-415.87),(299.79,-413.44),(304.11,-421.79),
    (300.60,-425.56),(272.18,-431.21),(267.84,-417.75))


class _Frame:
    def __init__(self,g,i):
        self.g=g
        self.edge=i
        a,b=_RING[(i+1)%len(_RING)],_RING[i]
        self.x,self.y=(a[0]+b[0])/2,(a[1]+b[1])/2
        if i==16:
            self.x,self.y=287.4758,-417.7064
        self.a=atan2(b[1]-a[1],b[0]-a[0])
        self.c,self.s=cos(self.a),sin(self.a)
        self.L=hypot(b[1]-a[1],b[0]-a[0])

    def p(self,x,d,z):
        return self.x+self.c*x+self.s*d,self.y+self.s*x-self.c*d,z

    def box(self,x,d,z,w,t,h,m):
        # On the narrow western toe of the river wing R151 is only .706 m
        # away. Keep all low elements of that face in the .55 m reveal.
        if self.edge==20 and z<3.4:
            d,t=d*.542,t*.542
        self.g.box(self.p(x,d,z),w,t,h,self.a,m)

    def bar(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def tube(self,a,b,r,m):
        self.g.tube(self.p(*a),self.p(*b),r,m,10)


class _Surfaces:
    def __init__(self):
        def f(name,color,rough=.54,metal=0.,grain=0.):
            return mat(_P+name,color,rough,metal,grain=grain)
        self.white=f('釉白外墙板','e5e6e3',.51,.08)
        self.fog=f('雾灰侧板','cdd2d3',.57,.09)
        self.reveal=f('浅灰窗套','bec5c5',.51,.14)
        self.edge=f('银白包边','e3e3de',.39,.34)
        self.dark=f('深铅灰铝框','354147',.39,.41)
        self.shadow=f('暗缝背衬','515d61',.61)
        self.metal=f('拉丝不锈钢','b5c0bf',.32,.57)
        self.zinc=f('深灰金属盖板','738183',.42,.38)
        self.gray=f('青灰玻璃','4b666d',.23,.27)
        self.sky=f('雾青玻璃','829ea1',.27,.23)
        self.blue=f('浅青玻璃','69898e',.22,.27)
        self.deep=f('深色玻璃','354f59',.22,.24)
        self.base=f('暖灰基座石板','908d84',.73,grain=11.)
        self.trim=f('门廊浅石','d3cfc4',.69,grain=8.)
        self.bronze=f('入口暖铜收边','866950',.39,.47)
        self.soffit=f('檐底铝板','a2acae',.54,.19)


def _mitre(a,b):
    # Offset-line intersection: both projected depths stay exactly one metre.
    den=1+a.c*b.c+a.s*b.s
    return ((a.s+b.s)/den,-(a.c+b.c)/den)


def _drum(c,m):
    g=Craft()
    frames=[_Frame(g,i) for i in range(8)]
    nodes=[(frames[0].s,-frames[0].c)]
    nodes.extend(_mitre(frames[i-1],frames[i]) for i in range(1,8))
    nodes.append((frames[-1].s,-frames[-1].c))

    def at(j,d,z):
        x,y=_RING[j]
        dx,dy=nodes[j]
        return (x+d*dx,y+d*dy,z)

    def belt(inner,outer,z,h,front,side):
        # Continuous horizontal band. No coincident end caps at facet joins.
        for i in range(8):
            a,b=i+1,i
            q=[at(a,outer,z),at(b,outer,z),at(b,inner,z),at(a,inner,z)]
            r=[(x,y,z+h) for x,y,_ in q]
            g.face(r,side)
            g.face(q[::-1],side)
            for u,v in ((0,1),(2,3)):
                g.face([q[u],q[v],r[v],r[u]],front if u==0 else side)
            if i==0:
                g.face([q[1],q[2],r[2],r[1]],side)
            if i==7:
                g.face([q[3],q[0],r[0],r[3]],side)

    # Keep the lowest ring inside the real edge of the river walk. The
    # effective front offset is .812 m instead of .98 m beneath the first rim.
    # R11 bronze rims reach .801 m. The new dark frame is continuous around
    # all eight changes of heading. Use four shorter panels across the wider ones.
    belt(.145,.838,-.018,.529,m.base,m.reveal)
    belt(.337,.811,.47,.152,m.reveal,m.metal)
    belt(.354,.713,.588,3.448,m.shadow,m.shadow)
    belt(.354,.837,4.025,11.716,m.shadow,m.shadow)
    for i,p in enumerate(frames):
        a,b=at(i+1,.882,0.),at(i,.882,0.)
        left=(a[0]-p.x)*p.c+(a[1]-p.y)*p.s
        right=(b[0]-p.x)*p.c+(b[1]-p.y)*p.s
        count=4 if p.L>5.47 else 3
        step=(right-left)/count
        for j in range(count):
            x=left+(j+.5)*step
            for k in range(4):
                z=4*k
                bottom=.589 if not k else .062
                height=3.228-bottom
                gap=.104 if j==0 or j==count-1 else .024
                p.box(x,.856 if k else .745,z+bottom+.0013*i,step-gap,.078,height,
                      (m.gray,m.deep,m.blue,m.gray)[(i+j+2*k)%4])
                p.box(x,.861 if k else .751,z+3.193+.0013*i,step-gap-.003,.084,.819 if k<3 else .523,
                      m.sky if (j+i)%3 else m.blue)
            if j:
                p.box(left+j*step,.791,.561,.081,.094,3.526,m.dark)
                p.box(left+j*step,.916,4.068,.081,.124,11.736,m.dark)
        for k in range(4):
            # The small projecting casement seen in the lower corner of the
            # event photograph is confined to the glazing, away from footpaths.
            if (i,k) in ((2,1),(4,1),(6,2)):
                x=left+1.5*step
                z=k*4+1.526
                p.bar((x,.943,z),(x,1.117,z-.718),step-.146,.036,m.sky)
                for sign in (-1,1):
                    u=x+sign*(step-.145)*.5
                    p.bar((u,.938,z+.013),(u,1.122,z-.727),.045,.061,m.dark)
                p.box(x,1.12,z-.746,step-.096,.079,.057,m.metal)
    for j in range(9):
        g.tube(at(j,.772,.545),at(j,.772,4.099),.065,m.dark,8)
        g.tube(at(j,.923,4.064),at(j,.923,15.821),.074,m.dark,8)
    for z in (.626,1.548,2.384,3.211,4.044,4.88,5.736,6.492,7.258,
              8.047,8.868,9.667,10.463,11.225,12.046,12.854,13.671,14.459,15.239):
        belt(.764 if z<4 else .894,.832 if z<4 else .981,z,.071,m.dark,m.dark)
    for z in (4.035,8.028,12.023):
        belt(.626,1.141,z+.047,.112,m.metal,m.soffit)
        belt(1.102,1.191,z+.097,.089,m.edge,m.zinc)
    belt(.287,1.087,15.713,.411,m.white,m.soffit)
    belt(.701,1.208,16.089,.171,m.edge,m.zinc)
    belt(.263,.914,16.216,.339,m.fog,m.white)
    belt(.158,.961,16.531,.111,m.metal,m.edge)
    for i,s in ((0,1),(7,-1)):
        p=frames[i]
        p.box(s*(p.L/2-.012),.422,.128,.253,1.116,15.879,m.white)
        p.box(s*(p.L/2-.017),.982,.269,.195,.121,15.438,m.fog)
    g.save(c,_P+'橘园侧连续折弧窗与银色挑边','沿原八段临河圆体逐角相交。黑灰细格、雾青玻璃和外翻扇据校方橘园活动照片，楼上重复节奏与尺寸为推演。')


def _casement(p,m,x,z,w,high=True):
    # Existing glass starts 1.306 m above each datum and ends at 3.146 m.
    # Keep all panes behind independent returns, a horizontal fanlight and sill.
    for sign in (-1,1):
        p.box(x+sign*(w/2+.091),.282,z+1.132,.18,.531,2.171,m.white)
        p.box(x+sign*(w/2+.01),.348,z+1.248,.052,.338,1.958,m.dark)
    p.box(x,.342,z+1.144,w+.314,.612,.139,m.reveal)
    p.box(x,.591,z+1.219,w+.339,.198,.081,m.metal)
    p.box(x,.302,z+3.187,w+.263,.585,.133,m.white)
    p.box(x,.352,z+3.132,w+.089,.437,.059,m.dark)
    p.box(x,.318,z+2.697,w-.022,.181,.056,m.dark)
    if high:
        for s in (-1,1):
            p.box(x+s*w*.248,.293,z+2.732,.049,.141,.413,m.dark)
    p.box(x,.29,z+1.246,.077,.172,1.899,m.dark)


def _main(c,m):
    g=Craft()
    p=_Frame(g,10)
    pitch=3.4777
    # Measured R11: 19 alternately narrow or full-width positions.
    for j in range(-9,10):
        x=j*pitch
        small=j in (-9,-4,1,6)
        w=1.558 if small else 2.646
        for f in range(4):
            if f==0 and abs(j)<=2:
                continue
            z=f*4
            _casement(p,m,x,z,w,not small)
            # Routed panel joints and a dimensioned lintel in front of the old skin.
            p.box(x,.192,z+.478,pitch-.024,.394,.686,m.fog if small else m.white)
            p.box(x,.19,z+3.285,pitch-.029,.383,.629,m.white)
            for side in (-1,1):
                span=(pitch-w)/2-.173
                p.box(x+side*(pitch-span)*.5,.186,z+1.143,span-.027,.36,2.183,m.fog if small else m.white)
        if abs(j)>2:
            p.box(x,.154,-.022,pitch-.012,.526,.539,m.base)
    for f in range(4):
        z=f*4
        for a,b in ((-33.36,-6.47),(6.47,33.36)) if not f else ((-33.36,33.36),):
            p.box((a+b)/2,.291,z+3.865,b-a,.678,.239,m.reveal)
            p.box((a+b)/2,.569,z+4.015,b-a+.024,.254,.128,m.edge)
        if f:
            p.box(0,.503,z+.124,66.717,.425,.323,m.white)
            p.box(0,.683,z+.412,66.678,.149,.108,m.metal)
    for side in (-1,1):
        p.box(side*33.204,.277,-.015,.544,.842,16.302,m.white)
        p.box(side*33.387,.611,.184,.119,.216,15.531,m.fog)
    p.box(0,.389,15.831,67.113,1.091,.376,m.white)
    p.box(0,.874,16.144,67.207,.234,.152,m.edge)
    g.save(c,_P+'北翼白板窗套及分格上亮','按原十九个窗位保留宽窄交替和内侧原玻璃，套用橘园照可见的浅色分缝板与深色小格。北面色彩和上亮分格为推演。')


def _entrances(c,m):
    g=Craft()
    p=_Frame(g,10)
    # Preserve the offset sign to viewer-left and the original four ties.
    # Work on the perimeter of the steelwork, not in the 7.32 m aperture.
    for side in (-1,1):
        x=side*5.946
        p.box(x,.369,.306,.444,.963,3.312,m.trim)
        p.box(x,.835,.48,.249,.159,2.966,m.reveal)
        p.box(x,1.366,3.363,.332,2.018,.183,m.zinc)
        p.box(x,1.294,3.534,.414,2.416,.162,m.edge)
        p.bar((x,.881,2.96),(x,2.187,3.387),.13,.136,m.bronze)
        p.box(side*6.326,1.423,3.558,.151,2.889,.414,m.fog)
        p.box(side*6.337,1.451,3.929,.183,2.924,.115,m.edge)
        for j in range(4):
            p.box(side*4.291,.564,.455+.735*j,.353,.538,.709,m.trim)
        # Return the lower sidewalls into the surviving R11 spandrel.
        p.box(side*7.466,.185,.429,2.411,.369,.736,m.white)
        p.box(side*7.468,.183,3.259,2.414,.365,.612,m.white)
        p.box(side*8.483,.202,1.158,.372,.407,2.157,m.fog)
        p.box(side*7.493,.182,-.016,2.374,.456,.466,m.base)
        p.box(side*7.531,.31,3.853,2.301,.734,.261,m.white)
        _casement(p,m,side*6.955,0.,2.644,False)
    p.box(0,2.803,3.968,12.792,.249,.103,m.edge)
    p.box(0,2.851,3.424,12.438,.204,.059,m.bronze)
    p.box(0,1.272,3.451,11.832,.109,.129,m.zinc)
    for j in range(-4,5):
        p.box(j*1.286,1.666,3.527,.082,2.139,.143,m.soffit)
    # Short wing canopy: standing side frames stay on the existing oak supports.
    p=_Frame(g,16)
    for side in (-1,1):
        x=side*2.88
        p.box(x,.682,.408,.312,.326,2.787,m.reveal)
        p.box(x,.859,.475,.193,.066,2.633,m.edge)
        p.box(x,.869,3.069,.377,.991,.16,m.dark)
        p.bar((x,.853,2.805),(x,1.884,3.297),.085,.112,m.metal)
        p.box(x,1.425,3.24,.146,2.065,.099,m.metal)
        p.box(side*3.276,.277,.324,.45,.765,2.878,m.white)
        p.box(side*3.281,.299,3.166,.484,.904,.16,m.edge)
    g.save(c,_P+'双门廊端框及檐底托座','按原北侧主门、铜字板、拉索和短翼弧棚收口。保留楼名和原门槛，不改变台阶、坡道和扶栏。')


def _wing(c,m):
    g=Craft()
    # Inner north wall of the short wing. R11 fl and fe have separate origins.
    p=_Frame(g,16)
    for j in range(7):
        x=-7.435+j*3.261
        for k in range(4):
            if k==0 and j in (2,3):
                continue
            z=4*k
            w=1.469 if j in (0,5) else 2.477
            _casement(p,m,x,z,w,False)
            p.box(x,.244,z+.491,3.229,.51,.652,m.white)
            p.box(x,.252,z+3.313,3.227,.493,.713,m.white)
            for side in (-1,1):
                width=(3.261-w)/2-.172
                p.box(x+side*(3.261-width)/2,.184,z+1.132,width-.021,.41,2.163,m.fog)
    for z in (4.,8.,12.):
        p.box(2.358,.504,z+.128,22.894,.44,.408,m.white)
    p.box(2.355,.361,15.836,23.291,1.111,.382,m.white)
    p.box(2.35,.893,16.176,23.352,.182,.118,m.metal)
    # At the east end keep all existing vertical copper blades. A U-shaped
    # light surround and cap return across the former blank upper corners.
    p=_Frame(g,18)
    for x in (-4.152,1.971):
        p.box(x,.631,.243,.312,1.473,15.811,m.white)
        p.box(x,1.338,.469,.184,.133,15.259,m.reveal)
    for j in range(4):
        z=j*4
        p.box(-1.092,1.267,z+.476,6.342,.422,.236,m.white)
        p.box(-1.09,1.441,z+.652,6.366,.162,.111,m.metal)
        p.box(3.246,.446,z+.658,2.182,.937,.336,m.white)
        p.box(3.25,.475,z+3.359,2.191,.949,.938 if j<3 else .474,m.white)
        for x in (2.262,3.805,4.381):
            p.box(x,.424,z+.914,.237,.887,2.486,m.fog)
    p.box(0,.841,15.936,9.895,1.631,.367,m.white)
    p.box(0,1.571,16.269,9.927,.231,.129,m.edge)
    # The end screen turns toward the water over a short diagonal. Wrap
    # the blank return only, never continue the ribbon through this corner.
    for edge in (19,17):
        p=_Frame(g,edge)
        width=p.L-.027
        p.box(0,.239,-.019,width+.09,.693,.519,m.base)
        p.box(0,.234,.451,width+.032,.553,15.454,m.shadow)
        for j in range(8):
            z=.478+j*1.931
            for b in range(3):
                p.box((b-1)*width/3,.516,z,width/3-.022,.202,1.911,
                      m.fog if b==1 else m.white)
        p.box(0,.32,15.875,width+.249,1.122,.381,m.edge)
        for side in (-1,1):
            p.box(side*(width/2-.033),.427,.428,.204,.83,15.549,m.white)
    p=_Frame(g,11)
    for x,w in ((-3.869,1.287),(3.143,2.716)):
        p.box(x,.326,.277,w,.799,15.822,m.fog)
        for j in range(1,8):
            p.box(x,.726,.398+1.937*j,w-.021,.026,.021,m.shadow)
    for x in (-3.037,1.493):
        p.box(x,.578,.338,.302,1.035,15.89,m.white)
    for j in range(8):
        p.box(-.782,.913,.702+j*1.868,4.149,.374,.109,m.dark)
        p.box(-.781,.846,1.605+j*1.868,3.824,.116,.061,m.dark)
    p.box(0,.485,15.853,9.255,1.384,.372,m.white)
    p.box(0,1.169,16.148,9.331,.153,.124,m.edge)
    g.save(c,_P+'东短翼折角和楼梯窗深框','东端保留旧铜色格片与错折窗芯，附加白色回转外框。角窗位置沿用原模，框宽和层次推演。')


def _riverside(c,m):
    g=Craft()
    # The short wing had only a 1.18 m isolated slit on a 28.98 m facade.
    # Work in paired bays as seen between trees in the 2023 planting photos.
    for edge,n,span in ((20,9,28.206),(22,10,33.552)):
        p=_Frame(g,edge)
        pitch=span/n
        for j in range(n+1):
            x=(j-n/2)*pitch
            outer=j==0 or j==n
            p.box(x,.457,.022,.315 if outer else .194,1.023,3.582,m.white)
            p.box(x,.453,3.577,.319 if outer else .197,1.021,12.471,m.white)
            p.box(x,.974,.446,.234 if outer else .139,.076,3.128,m.fog)
            p.box(x,.969,3.551,.238 if outer else .143,.078,12.368,m.fog)
            p.box(x,.417,-.022,.361,.99,.551,m.base)
        for k in range(4):
            z=4*k
            p.box(0,.372,z+.409,span+.296,.927,.664,m.white)
            p.box(0,.399,z+3.568,span+.329,1.078,.851 if k<3 else .647,m.fog)
            p.box(0,.905,z+3.53,span+.37,.236,.183,m.white)
            p.box(0,.93,z+.956,span+.343,.228,.149,m.edge)
            p.box(0,.457,z+1.031,span-.154,.668,2.538,m.shadow)
            for r in (1.097,1.824,2.704,3.491):
                p.box(0,.876,z+r,span-.136,.153,.072,m.dark)
            for j in range(n):
                x=(j+.5-n*.5)*pitch
                p.box(x,.798,z+1.081,pitch-.203,.063,2.467,(m.gray,m.blue,m.deep,m.gray)[(j+k)%4])
                p.box(x,.834,z+2.827,pitch-.227,.029,.691,m.sky)
                for v in (-.5,0.,.5):
                    p.box(x+v*(pitch-.27),.862,z+1.041,.071,.132,2.521,m.dark)
                p.box(x,.831,z+.591,.018,.043,.347,m.reveal)
        p.box(0,.46,15.902,span+.531,1.497,.349,m.white)
        p.box(0,1.134,16.202,span+.565,.226,.123,m.edge)
    g.save(c,_P+'河岸白色凸框与三道横窗','外语楼樱桃河畔实拍可辨浅色突出框、深灰横格与浅青上亮。东段九跨、主楼南向十跨和上层重复为外观推演。')


def decorate(s):
    c=col(s,'R12·language·外语楼')
    m=_Surfaces()
    _drum(c,m)
    _main(c,m)
    _entrances(c,m)
    _wing(c,m)
    _riverside(c,m)
