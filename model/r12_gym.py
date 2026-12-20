"""闵行体育馆。南阶随原门厅转角布置，主馆四折顶和东侧长窗按世界轴线。
只建本楼独立构件，原网格、共享材质和所有外部物件均只读。详见 qa/r12_gym。
"""
from studio import *


_P = 'R12·gym·'
# From the exact two stations in civic._G. d grows out toward the plaza.
_A = atan2(-.597, 9.938)
_C, _S = cos(_A), sin(_A)
_ORIGIN = (149.01 + .011 * _C, 312.85 + .011 * _S)


class _Grid:
    """Facade coordinates in metres. x is to the right, d is out, z is absolute."""
    def __init__(self, g, origin, angle=0.):
        self.g, self.origin, self.a = g, origin, angle
        self.c, self.s = cos(angle), sin(angle)

    def p(self, x, d, z):
        return (self.origin[0] + self.c*x + self.s*d,
                self.origin[1] + self.s*x - self.c*d, z)

    def box(self, x, d, z, w, depth, h, m):
        self.g.box(self.p(x, d, z), w, depth, h, self.a, m)

    def bar(self, a, b, w, h, m):
        self.g.beam(self.p(*a), self.p(*b), w, h, m)

    def pipe(self, a, b, r, m, n=8):
        self.g.tube(self.p(*a), self.p(*b), r, m, n)


class _Finish:
    def __init__(self):
        def make(label, color, rough=.52, metal=.0, grain=0.):
            return mat(_P+label, color, rough, metal, grain=grain)
        self.sand = make('浅米石板', 'd9c29f', .7, grain=8.8)
        self.buff = make('背阴砂岩', 'b39c7b', .73, grain=7.6)
        self.chalk = make('暖白外框', 'ece8da', .56)
        self.mortar = make('浅灰石槛', 'a89e8d', .69, grain=11.)
        self.steel = make('拉丝不锈钢', 'c7c9c4', .29, .61)
        self.frame = make('灰银铝框', '858e90', .33, .49)
        self.joint = make('板缝阴影', '3b454b', .68)
        self.sill = make('深灰压边', '485862', .39, .36)
        self.edge = make('踏沿旧黄漆', 'd5a93f', .6)
        self.foot = make('踏步灰白石板', 'd8d2c5', .68, grain=15.)
        self.sky = make('门厅灰青玻璃', '638592', .22, .31)
        self.glass = make('侧窗青灰玻璃', '435e6b', .22, .34)
        self.deep = make('夹缝深色玻璃', '293e50', .21, .32)
        self.shade = make('玻璃背衬', '232e37', .67)
        self.skin = [make('银灰挂板'+k, color, .46, .21)
                     for k, color in zip(('浅', '中', '暗', '亮'),
                                         ('c8cdd2','bac2ca','a9b5bf','d3d7d7'))]
        self.pearl = make('浅银卷边', 'd9dedd', .38, .36)
        self.zinc = make('屋面浅灰金属板', 'bdc6c9', .48, .31)
        self.seam = make('锌灰折边', '8d9da7', .47, .34)
        self.liner = make('挑檐底板', '75838b', .54, .17)


def _prism(g, top, bottom, lid, side, base=None):
    """Two matching CCW rings seen from the outside of the first cap."""
    g.face(top, lid)
    g.face(bottom[::-1], side if base is None else base)
    for j in range(len(top)):
        g.face([bottom[j-1], bottom[j], top[j], top[j-1]], side)


def _stairs(c, m):
    g = Craft()
    p = _Grid(g, _ORIGIN, _A)
    # The R7/R11 treads overlap at the rear. Use each actual TOP front edge.
    # The threshold, mats and grate cover the middle of the uppermost tread.
    for j in range(10):
        front, z = .725 + .67*j, 1.131 - .112*j
        for side in (-1, 1):
            first = 6.31 if j == 0 else .002
            # Narrow steel downturn, with the visible edge in faded alternating
            # paint. No raising of the walking surface between the door leaves.
            x = side*(12.142 + first)*.5
            p.box(x, front-.002, z-.065, 12.142-first, .009, .055, m.sill)
            for k in range(10):
                a, b = max(first, 1.214*k), 1.214*(k+1)
                if b-a < .05:
                    continue
                color = m.edge if (k + (side > 0)) % 2 else m.foot
                p.box(side*(a+b)*.5, front-.022, z-.023, b-a-.004, .05, .03, color)
        # A narrow inset just behind the lip. The original nosings end at d-0.0215.
        if j:
            p.box(0, front-.093, z-.004, 23.86, .016, .011, m.joint)

    # The toe of the last tread ends a few centimetres short of P4 beneath
    # the central doors. Follow both surveyed P4 edges, without editing P4.
    cut = -1.612624
    def apron(x):
        return 6.858376 - (x-cut)*(.14652 if x < cut else .0081599)
    for a,b in ((-5.694,cut),(cut,5.694)):
        # End the toe flush with the plaza. Its back is keyed into the existing
        # last riser and remains below the visible yellow/white nosing.
        top=[p.p(x,d,z) for x,d,z in ((a,6.741,.1178),(a,apron(a),.1268),
                                     (b,apron(b),.1268),(b,6.741,.1178))]
        _prism(g,top,[(x,y,.029) for x,y,z in top],m.mortar,m.buff)
    # The outer R7 posts and the sloping blue tube are on different centrelines.
    # Keep the blue member as an offset lower rail, tie it to the new cap rail.
    for side in (-1, 1):
        x = side*12.18
        for j in range(4):
            d, z = .374+2.01*j, 2.222-.321*j
            p.pipe((x,d,z-.703), (x,d,z+.043), .038, m.steel)
            p.pipe((x,d,z+.035), (x,d,z+.112), .022, m.frame)
            zh = 2.16 - (d-.314)*1.28/6.55
            p.bar((x,d,zh), (side*12.25,d,zh), .043, .041, m.steel)
        for offset, radius in ((.102,.044),(-.37,.013),(-.545,.013)):
            p.pipe((x,.22,2.247+offset), (x,6.557,1.235+offset), radius, m.steel, 10)
        # Stepped thin stone facing on the exposed outside of both dark cheeks.
        for j in range(10):
            d, top = .374+j*.67, 1.534-.109*j
            p.box(side*12.537, d, .002, .053, .663, top-.026, m.mortar)
            p.box(side*12.372, d, top-.012, .394, .655, .042, m.foot)
        # Two thin horizontals attached to each existing central line of posts.
        for dz in (.248,.705):
            p.pipe((side*1.808,.866,1.026+dz), (side*1.808,6.192,.132+dz),
                   .011, m.steel, 6)
    g.save(c, _P+'南阶踏沿及双侧扶栏', '循既有十级台阶和四列栏杆。黄白分段及细横杆参照闵行校区春招近照，级高保持原值。')


def _screen(p, m, x1, x2, d, z0, z1, n, rows, glass, frame, w=.066):
    """Backed, glazed panel with separate pressure caps and recessed glazing."""
    mid, span = (x1+x2)/2, x2-x1
    p.box(mid,d-.098,z0+.007,span-.012,.136,z1-z0-.014,m.shade)
    p.box(mid,d-.024,z0+.014,span-.024,.041,z1-z0-.028,glass)
    for j in range(n+1):
        p.box(x1+w*.5+j*(span-w)/n,d+.017,z0+w-.004,w,.117,z1-z0-2*w+.008,frame)
    for z in (z0+w*.5, *rows, z1-w*.5):
        p.box(mid,d+.036,z-w/2,span-.018,.106,w,frame)


def _porch(c, m):
    g = Craft()
    p = _Grid(g, _ORIGIN, _A)
    # The side lights started one storey above a gap on either side of the
    # old 19.40 m glass box. Close only the two blind returns, behind the steps.
    for side in (-1,1):
        x1, x2 = sorted((side*9.637,side*12.348))
        _screen(p,m,x1,x2,.184,.733,5.431,3,(1.903,3.682),m.glass,m.frame)
        p.box(side*10.987,-.165,-.011,2.762,.716,.785,m.buff)
        p.box(side*10.987,.067,.752,2.782,.48,.125,m.mortar)
        p.box(side*12.647,-.612,-.017,.614,2.093,5.847,m.sand)
        p.box(side*12.666,-.593,.012,.675,2.158,.641,m.mortar)
        p.box(side*12.667,1.073,5.809,.676,.138,7.356,m.sand)
        # Piers take the weight of the wing returns as well as the high strip.
        p.box(side*12.698,-.318,5.693,.683,2.482,.35,m.chalk)
        p.box(side*12.687,.497,.754,.459,.165,4.711,m.buff)
        for z in (1.862,3.263,4.664,7.01,8.48,9.95,11.42,12.89):
            p.box(side*12.666,1.147 if z>6 else .584,z,
                  .658 if z>6 else .449,.021,.017,m.frame)
        # The left curtain wall otherwise has no return to the main shell.
        p.box(side*12.715,-1.575,5.809,.586,1.269,10.766,m.sand)
        p.box(side*12.699,.063,13.124,.624,2.116,3.414,m.sand)
        p.box(side*12.704,-1.248,-.014,.551,1.621,5.84,m.sand)
        # Return the sill across the two chinks beside the former lettering.
        p.box(side*7.249,.172,5.897,.585,1.859,7.204,m.chalk)
        p.box(side*6.557,.157,10.829,.921,1.638,2.183,m.glass)
        for z in (11.497,12.837):
            p.box(side*6.55,1.007,z,.94,.119,.074,m.frame)
        # Keep the original sloping stone frame and name legible.
        p.bar((side*7.079,1.276,5.941),(side*6.355,1.276,10.804),.15,.108,m.mortar)
        p.box(side*6.286,1.003,10.794,1.388,.804,.107,m.chalk)
    # The pre-existing lobby projects to the west of the R7 south edge.
    # Return its corner to the rear of the old glass box; stop short of the tree.
    p.box(-9.136,-1.619,5.923,6.66,1.738,10.508,m.buff)
    p.box(-9.148,-2.354,16.362,6.832,2.004,.362,m.sand)
    p.box(-9.161,-2.624,16.716,6.849,1.543,.188,m.chalk)
    p.box(-9.149,-3.232,5.927,6.715,.318,10.501,m.sand)
    p.box(-12.353,-2.641,-.015,.388,1.292,16.532,m.sand)
    p.box(-9.082,-2.784,5.931,6.686,.641,10.436,m.sand)
    p.box(-10.999,-2.125,-.013,2.651,3.087,5.993,m.sand)
    p.box(-9.041,-3.365,5.948,6.725,.168,10.349,m.mortar)
    p.box(0,-.124,12.935,25.991,2.64,.283,m.chalk)
    _screen(p,m,-12.349,12.349,.518,13.207,16.39,22,(14.173,15.68),m.sky,m.frame,.075)
    for j in range(7):
        p.box((j-3)*4.152,.18,13.142,.248,1.326,3.425,m.chalk)
    p.box(0,.029,16.387,25.98,2.882,.396,m.sand)
    p.box(0,.051,16.716,26.14,3.781,.224,m.chalk)
    p.box(0,1.897,16.675,26.129,.116,.064,m.frame)

    # Reuse the six actual R7 pier positions and the fifteen R11 soffit beams.
    # No supports are placed in the travel lanes or in the path of an open leaf.
    for i in range(6):
        x = (i-2.5)*3.18
        p.box(x,1.633,5.12,.345,.44,.176,m.frame)
        p.box(x,1.634,5.236,.529,.716,.208,m.steel)
        p.box(x,1.64,4.984,.313,.342,.147,m.chalk)
        if i in (0,5):
            p.bar((x,1.747,4.088),(x,4.906,5.516),.156,.19,m.frame)
            p.bar((x,1.786,4.292),(x,4.338,5.526),.096,.119,m.steel)
            p.box(x,1.798,3.949,.321,.136,.503,m.frame)
        # Short brackets meet a continuous transverse bearing beam.
        p.bar((x,1.779,4.976),(x,2.654,5.414),.144,.114,m.steel)
    p.box(0,2.726,5.361,22.915,.236,.179,m.sill)
    p.box(0,2.728,5.329,22.93,.284,.046,m.steel)
    p.box(0,6.173,5.451,23.175,.18,.11,m.frame)
    # Folded aluminium nose and narrow shadow rebate, with closed ends.
    p.box(0,6.399,5.482,23.265,.104,.324,m.frame)
    p.box(0,6.456,5.523,23.249,.031,.143,m.steel)
    p.box(0,6.451,5.687,23.262,.028,.053,m.joint)
    p.box(0,6.376,5.791,23.327,.247,.087,m.pearl)
    for side in (-1,1):
        p.box(side*11.614,3.411,5.481,.102,5.908,.337,m.frame)
        p.box(side*11.631,3.394,5.795,.124,5.957,.066,m.pearl)
    # Metal laps set above the actual top (5.821 m), clear of the old higher rear slab.
    for j in range(1,15):
        x = -11.592+j*23.184/15
        p.box(x,4.506,5.812,.042,3.743,.04,m.seam)
        p.box(x,6.475,5.488,.023,.019,.309,m.sill)
    g.save(c,_P+'南门翼窗与挑棚承梁','以原六柱、原十五根挑梁、原字面和门线为基准，补角窗封边、高窗、檐口和托梁。')


def _west(c,m):
    g=Craft()
    # Inner south-facing wall behind the west return. Its direction differs
    # from both the entry front and the sports hall. Leave the actual tree clear.
    p=_Grid(g,(122.26,326.55),atan2(-1.02,22.03))
    _screen(p,m,.144,21.66,.207,8.512,14.97,19,(9.529,11.802,13.941),m.glass,m.frame,.077)
    for j in range(6):
        x=.493+4.119*j
        p.box(x,1.358,-.013,.546,1.038,15.215,m.chalk)
        p.box(x,.664,-.015,.518,.696,.816,m.buff)
        p.box(x,.846,14.537,.539,1.725,.658,m.sand)
        p.box(x,1.352,.018,.607,1.129,.676,m.mortar)
        for z in (4.26,8.236,11.807):
            p.box(x,.918,z,.534,1.846,.32,m.chalk)
    for z in (4.352,8.294,11.865):
        p.box(10.8,1.447,z,21.197,.589,.292,m.chalk)
    p.box(10.817,.873,14.936,21.586,2.173,.642,m.sand)
    p.box(10.814,1.053,15.521,21.708,2.654,.193,m.chalk)
    # Side pier and tall narrow glazed corner at the angled end of the wing.
    p=_Grid(g,(105.36,321.45),atan2(-5.10,11.78))
    _screen(p,m,.24,12.615,.385,8.533,13.977,10,(10.641,12.876),m.glass,m.frame,.064)
    for x in (.698,3.034,5.37,7.706,10.042,12.378):
        p.box(x,.711,-.014,.327,.648,14.236,m.chalk)
        p.box(x,.289,8.536,.303,.722,5.617,m.chalk)
    for z in (4.315,8.202,11.541):
        p.box(6.414,.664,z,12.707,.574,.284,m.sand)
    p.box(6.412,.497,13.946,13.119,1.878,.486,m.sand)
    p.box(6.412,.558,14.379,13.225,2.203,.21,m.chalk)
    p=_Grid(g,(117.14,316.35),atan2(10.20,5.12))
    p.box(3.127,.542,-.013,5.843,.589,14.548,m.sand)
    p.box(3.126,.451,.013,5.924,.815,.632,m.buff)
    p.box(3.137,.112,14.414,6.026,1.881,.478,m.chalk)
    for j in range(1,11):
        p.box(3.13,.836,j*1.313,5.812,.024,.023,m.mortar)
    _screen(p,m,.128,1.392,.896,3.531,13.693,2,tuple(4.36+1.044*j for j in range(9)),m.sky,m.steel)
    g.save(c,_P+'西翼石端墙与退进框廊','闵行场馆报道中玻璃入口左手的深框廊和浅色转角。折墙与组距依现有西翼落位。')


# Edges of the four projecting faces. Keep the full R11 door and its wing
# lights in the slot to the west. Each tuple gives left/right, front/back,
# eave levels, number of columns, start of the return against the old wall.
_HALL = (
    (162.39,173.40,312.36,358.48,17.86,19.08,6,314.47),
    (175.51,183.76,307.91,361.51,19.03,19.64,4,309.62),
    (185.24,199.31,307.03,364.12,19.93,20.03,6,310.33),
    (200.96,216.53,308.65,361.79,18.47,18.53,6,310.22),
)


def _slots(c, m):
    g=Craft()
    for index,(l,r,y,back,h,k,n,wall) in enumerate(_HALL):
        p=_Grid(g,(0,y))
        mid, span = (l+r)/2, r-l
        low = 3.774
        # The thin vertical windows are recessed between alternating cassettes.
        # A single backpan carries both the metal and each glazed slit.
        deep = wall-y
        p.box(mid,-(deep+.254)/2,low,span,deep-.254,h-low+.025,m.liner)
        p.box(mid,-(deep+.16)/2,low-.154,span+.064,deep-.143,.158,m.sill)
        p.box(mid,-.14,low-.104,span+.068,.305,.172,m.frame)
        p.box(mid,-.019,low-.084,span+.107,.128,.055,m.pearl)
        pitch=(span-.29)/n
        height=(h-.12-low)/4
        # The photographs resolve four alternating courses, not each seam.
        for row in range(4):
            z=low+.056+row*height
            stagger=(row+index)%2
            slots=[l+.145+(j+.5+stagger*.5)*pitch for j in range(n-stagger)]
            aperture=min(.484, pitch*.234)
            zh=height*.744
            sill=z+(height-zh)*.51
            for j,x in enumerate(slots):
                p.box(x,-.195,sill-.022,aperture+.038,.139,zh+.044,m.shade)
                p.box(x,-.118,sill+.039,aperture-.073,.036,zh-.078,
                      (m.glass,m.deep,m.glass)[(j+row)%3])
                p.box(x,-.058,sill+zh*.647,aperture-.027,.122,.045,m.frame)
                for side in (-1,1):
                    p.box(x+side*(aperture-.036)/2,-.064,sill,.036,.168,zh,m.sill)
                p.box(x,-.032,sill-.038,aperture+.041,.226,.073,m.frame)
                p.box(x,-.092,sill+zh-.026,aperture+.02,.186,.06,m.sill)
                p.box(x,-.111,z,aperture,.305,sill-z-.009,m.skin[(j+index)%3])
                p.box(x,-.117,sill+zh+.008,aperture,.298,z+height-sill-zh-.024,m.skin[(j+row+2)%3])
            cuts=[l]+[a for x in slots for a in (x-aperture/2,x+aperture/2)]+[r]
            for j,(u,v) in enumerate(zip(cuts[::2],cuts[1::2])):
                count=max(1,round((v-u)/.57))
                step=(v-u)/count
                for b in range(count):
                    key=(row*7+j*5+b*3+index)%11
                    tone=(0,1,3,0,1,2,0,3,1,0,1)[key]
                    face=.028+.009*(key%3)
                    p.box(u+(b+.5)*step,(face-.263)/2,z,step-.016,
                          face+.263,height-.016,m.skin[tone])
        for side in (-1,1):
            x=mid+side*(span-.039)/2
            p.box(x,.038,low+.021,.067,.107,h-low-.03,m.pearl)
        p.box(mid,.003,h-.102,span+.135,.206,.193,m.pearl)
        # Lower warm band. The old plinth remains visible below the high skin.
        y0=(312.685,308.116,308.511,309.031)[index]
        p=_Grid(g,(0,y0))
        thickness=wall-y0
        p.box(mid,-thickness*.5,2.812,span-.074,thickness+.084,.923,m.sand)
        p.box(mid,-thickness*.5,.654,span-.14,thickness+.018,.348,m.buff)
        p.box(mid,-thickness*.5,-.016,span-.173,thickness+.026,.682,m.mortar)
        _screen(p,m,l+.083,r-.083,.063,.949,2.853,n*2,(2.307,),m.glass,m.frame)
        for j in range(4):
            x=l+.317+j*(span-.634)/3
            p.box(x,.052,-.021,.453,.584,3.686,m.sand)
            p.box(x,.068,.009,.486,.605,.478,m.buff)
            p.box(x,.086,3.375,.548,.711,.248,m.buff)
        # Undercroft ceiling reaches back to the masonry instead of a flat stripe.
        p.box(mid,(y0-y)/2-.073,3.53,span-.19,y0-y+.196,.112,m.liner)
    g.save(c,_P+'南立面四组错缝银板与深窗','大活斜俯和运动场馆动图均能辨认四段浅色立面、错列窄窗、背后深色连接面和暖色基座。适配原门厅后的尺度为推演。')


def _bridges(c,m):
    g=Craft()
    for i,(left,right) in enumerate(zip(_HALL,_HALL[1:])):
        a,b=left[1],right[0]
        front=(312.633,308.414,309.046)[i]
        h=min(left[4],right[4])-.18
        p=_Grid(g,(0,front))
        levels=tuple(3.617+j*(h-3.617)/4 for j in range(4))
        if i==0:
            # Wrap around the sharp BEVEL at (174.51,314.31). A straight
            # ribbon would be hidden by the projecting corner of the R7 shell.
            corner=173.78
            south=308.043
            _screen(p,m,a-.026,corner+.034,0.,.595,h,1,levels,m.deep,m.frame,.054)
            p.box((a+corner)/2,-.185,-.016,corner-a+.082,.551,.66,m.buff)
            west=_Grid(g,(corner,front),-pi/2)
            _screen(west,m,-.024,front-south+.029,0.,.607,h-.019,4,[z+.027 for z in levels],m.deep,m.frame,.056)
            west.box((front-south)/2,-.137,-.018,.039+front-south,.417,.674,m.buff)
            southward=_Grid(g,(0,south))
            _screen(southward,m,corner-.052,b+.03,0.,.595,h,2,levels,m.deep,m.frame,.058)
            southward.box((b+corner)/2,-.114,-.012,b-corner+.051,.341,.667,m.buff)
            g.box(((corner+b)/2,(front+south)/2,h-.115),b-corner+.067,
                  front-south+.068,.156,0,m.glass)
        else:
            _screen(p,m,a-.031,b+.031,0.,.595,h,2,levels,m.deep,m.frame,.058)
            p.box((a+b)/2,-.185,-.018,b-a+.105,.551,.662,m.buff)
        # The strips between shells become narrow glazed roof valleys.
        last=min(left[3],right[3])
        hi=min(left[5],right[5])-.236
        width=b-a
        def points(x0,x1,y0,y1,z0,z1):
            return [(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)]
        upper=points(a-.024,b+.024,front-.024,last,h,hi)
        lower=[(x,y,z-.18) for x,y,z in upper]
        _prism(g,upper,lower,m.glass,m.sill)
        for j in range(1,21):
            u=j/21
            p.box((a+b)/2,-(last-front)*u,h+(hi-h)*u-.015,
                  width+.045,.086,.061,m.frame)
        for x in (a+.049,b-.049):
            g.beam((x,front,h),(x,last-.034,hi),.091,.101,m.steel)
        # Fold back the side of the taller volume at the joint with its neighbour.
        for x,j in ((a,i),(b,i+1)):
            face=_HALL[j][2]
            if front>face+.17 and not (i==0 and j==1):
                g.box((x,(front+face)/2,3.667),.141,front-face+.109,
                      _HALL[j][4]-3.7,0,m.sill)
        g.box(((a+b)/2,last-.084,15.033),width+.066,.286,hi-15.071,0,m.sill)
    g.save(c,_P+'三条退进玻璃缝','深竖缝在南面靠后，向上折回两片屋盖之间。屋缝玻璃与分格依据东侧夜景及屋顶阴影推演。')


def _profiles(c,m):
    g=Craft()
    for i,(l,r,y,back,h,k,n,wall) in enumerate(_HALL):
        # Three transverse shallow vaults. The final valley lands on the
        # rear return, while the front ends sit directly on the panel boxes.
        span=r-l
        mid=(l+r)/2
        steps=6
        count=3*steps
        def profile(j):
            u=j/count
            t=(j%steps)/steps
            return y+(back-y)*u, h+(k-h)*u + 4*t*(1-t)*(.912+.047*i)
        for j in range(count):
            u,z=profile(j)
            v,w=profile(j+1)
            left=l-.085
            right=r+.084
            if i==3:
                right=216.948
            # Distinct exposed edge, darker underside and continuous standing laps.
            g.face([(left,u,z),(right,u,z),(right,v,w),(left,v,w)],m.zinc)
            g.face([(left,v,w-.204),(right,v,w-.204),(right,u,z-.204),(left,u,z-.204)],m.liner)
            for side,x in ((-1,left),(1,right)):
                edge=[(x,u,z-.204),(x,v,w-.204),(x,v,w),(x,u,z)]
                g.face(edge if side>0 else edge[::-1],m.pearl)
                # Set the clerestory behind the overhang. A deep closure meets
                # the existing sloping shell, with no open strip below the glass.
                a=l+.028 if side<0 else r-.028
                base=14.126 if j>=2*steps else 15.135
                if i==3 and side>0:
                    base=16.051
                    a=216.613
                glass=[(a,u,base),(a,v,base),(a,v,w-.154),(a,u,z-.154)]
                g.face(glass if side>0 else glass[::-1],m.glass if i==3 and side>0 else m.deep)
                g.box((a,u+.045,base-.046),.133,.096,z-base-.067,0,m.frame)
            if j==0 or j==count-1:
                y0,z0=(u,z) if j==0 else (v,w)
                q=[(left,y0,z0-.204),(right,y0,z0-.204),
                   (right,y0,z0),(left,y0,z0)]
                g.face(q if j==0 else q[::-1],m.pearl)
            if j%steps==0 and j:
                g.box((mid,u,z-.031),span+.195,.246,.102,0,m.seam)
            else:
                g.box((mid,u+.017,z-.021),span+.169,.051,.065,0,m.pearl)
            for col in range(1,5):
                # A locked lap has no visible underside. Continuous vertices
                # avoid the pointed gaps left by separate tilted beam ends.
                x=l+span*col/5
                pu=[(x-.021,u,z-.009),(x,u,z+.047),(x+.021,u,z-.009)]
                pv=[(x-.021,v,w-.009),(x,v,w+.047),(x+.021,v,w-.009)]
                for b in (0,1):
                    g.face((pu[b],pu[b+1],pv[b+1],pv[b]),m.seam)
                if not j:
                    g.face([(x0,y0-.003,z0) for x0,y0,z0 in pu[::-1]],m.seam)
                if j==count-1:
                    g.face([(x0,y0+.002,z0) for x0,y0,z0 in pv],m.seam)
        g.box((mid,back-.124,14.051),span,.234,k-14.182,0,m.liner)
        g.box((mid,back-.018,k-.315),span+.135,.183,.177,0,m.seam)
        for j in range(n+1):
            g.box((l+.066+j*(span-.132)/n,back-.018,14.188),
                  .123,.093,k-14.405,0,m.frame)
    g.save(c,_P+'四列浅拱屋盖与侧高窗','屋顶亮带和凹缝据校方夜航与存档卫星图。三段浅拱、接缝和檐高由可见拱线推演。')


def _east(c,m):
    g=Craft()
    p=_Grid(g,(215.99,309.73),pi/2)
    # The two long slots are visible from the outside courts. Preserve the
    # original low glazing and stop before the actual recessed northern corner.
    start, end=-.673,52.057
    mid=(start+end)*.5
    w=end-start
    p.box(mid,.287,6.529,w-.026,.724,9.545,m.buff)
    p.box(mid,.515,6.478,w+.168,.583,.392,m.frame)
    p.box(mid,.701,6.792,w+.15,.415,.102,m.steel)
    p.box(mid,.622,15.937,w+.212,.424,.192,m.pearl)
    for z0,z1 in ((6.869,8.911),(10.253,12.097),(13.498,15.967)):
        # Broad horizontal spandrels, broken at the joints of the long panels.
        for j in range(16):
            p.box(start+(j+.5)*w/16,.705,z0,w/16-.023,.217,z1-z0,m.sand)
        p.box(mid,.767,z0+.011,w+.037,.14,.054,m.buff)
    for z0,z1 in ((8.911,10.253),(12.097,13.498)):
        _screen(p,m,start+1.781,end-1.412,.706,z0-.017,z1+.017,28,
                (z0+.914,),m.glass,m.frame,.057)
        for a,b in ((start,start+1.785),(end-1.418,end)):
            p.box((a+b)/2,.697,z0,b-a,.228,z1-z0,m.sand)
        p.box(mid,.744,z0-.053,w-.032,.452,.121,m.steel)
        p.box(mid,.722,z1-.061,w-.108,.395,.116,m.liner)
        for j in (2,5,6,10,17,18,21,25):
            x=start+1.813+(j+.5)*(w-3.252)/28
            # Outward-falling top hung sash; closed side fillets keep it inset.
            a=(w-3.252)/28*.474
            top=z1-.118
            pts=[p.p(x-a,1.014,z0+.951),p.p(x+a,1.014,z0+.951),
                 p.p(x+a,.771,top),p.p(x-a,.771,top)]
            _prism(g,pts,[(u-.031,v,z) for u,v,z in pts],m.sky,m.sill)
            for sign in (-1,1):
                p.bar((x+sign*a,.768,top),(x+sign*a,1.017,z0+.943),.039,.045,m.steel)
            p.box(x,1.006,z0+.914,2*a+.045,.069,.065,m.steel)
    for x in (start+.123,end-.094):
        p.box(x,.333,6.733,.24,1.134,9.347,m.chalk)
    # The clerestory frame stands outboard of the highest R11 eave beam.
    p.box(mid,.563,15.988,w-.074,.188,.132,m.frame)
    g.save(c,_P+'球场侧双层带窗与浅色墙裙','东侧长条开口见闵行球场夜景。依据台阶右侧近照补部分外悬小扇和灰银压边，数量及尺寸属推演。')


def _central(c,m):
    # R11's middle deck was triangulated only at the boundary. The legacy
    # seams, however, interpolate an intermediate crest at Y=349.1. Span
    # those two real slopes, closing the perimeter along the surveyed outline.
    g=Craft()
    ridge=349.10
    def h(y):
        return 18.786-.062*abs(y-ridge)
    # South-to-north stations. The north-east corner slots behind the final
    # vault and returns to the earlier division at X=172.30.
    runs=(
        (313.235,143.208,160.717),
        (313.396,143.221,162.539),
        (325.465,144.213,162.539),
        (326.151,129.645,162.539),
        (ridge,129.645,162.539),
        (358.229,129.645,162.539),
        (358.411,129.645,172.362),
        (379.061,129.645,172.362),
        (385.177,142.673,172.362),
        (391.819,139.602,172.362),
        (392.849,142.601,172.362),
    )
    def strip(a,b):
        y,x,r=a
        yy,xx,rr=b
        upper=[(x,y,h(y)),(r,y,h(y)),(rr,yy,h(yy)),(xx,yy,h(yy))]
        g.face(upper,m.seam)
        for j in (0,2):
            u,v=upper[j-1],upper[j]
            base=13.935 if j==2 else 15.292
            g.face([(*u[:2],base),(*v[:2],base),v,u],m.liner)
            g.beam(u,v,.098 if u[1]>ridge or v[1]>ridge else .104,.106,m.frame)
    for a,b in zip(runs,runs[1:]):
        strip(a,b)
    # The tiny two projecting returns at the north edge follow the
    # original mapped angles; the air gap between them stays open.
    y0,l0,r0=runs[0]
    g.box(((l0+r0)/2,y0,16.339),r0-l0,.082,h(y0)-16.34,0,m.frame)
    y1,l1,r1=runs[-1]
    # A projecting peak, a notch and a shallow fall to the right-hand joint.
    apex=(151.457,395.918)
    notch=(154.568,y1)
    end=(r1,393.466)
    a,b,notch3,d,e=[(x,y,h(y)) for x,y in ((l1,y1),apex,notch,end,(r1,y1))]
    g.face([a,notch3,b],m.seam)
    g.face([notch3,e,d],m.seam)
    for u,v in ((d,notch3),(notch3,b),(b,a)):
        g.face([(*u[:2],13.978),(*v[:2],13.978),v,u],m.liner)
        g.beam(u,v,.096,.108,m.frame)
    g.face([(*e[:2],13.978),(*d[:2],13.978),d,e],m.liner)
    g.beam((129.577,ridge,h(ridge)),(162.53,ridge,h(ridge)),.284,.159,m.pearl)
    for j in range(51):
        y=327.08+j*1.22
        if abs(y-ridge)<.25:
            continue
        left=129.66 if y<379.04 else 129.66+(y-379.04)*2.131 if y<385.16 else 142.74-(y-385.16)*.462
        right=162.49 if y<358.46 else 172.30
        g.box(((left+right)/2,y,h(y)-.011),right-left,.034,.046,0,m.zinc)
    g.save(c,_P+'中脊双坡及边梁','按原压条的中脊高程和原模转角补连续承托面，保留原屋面及西侧弧边。')


def decorate(s):
    c=col(s,'R12·gym·体育馆')
    m=_Finish()
    _stairs(c,m)
    _porch(c,m)
    _west(c,m)
    _slots(c,m)
    _bridges(c,m)
    _profiles(c,m)
    _east(c,m)
    _central(c,m)
