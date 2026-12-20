"""闵行图书馆前场。R11 原构件只读，落位与实拍依据见 qa/r12_librarygrounds。"""
from studio import *
import random


_PREFIX = 'R12·librarygrounds·'
_A = .315
_AXIS = .94
_SIDES = (-1, 1)


def _p(u, v, z):
    # 沿用 library.py 的局部轴。v 向馆内，世界 y 已经翻转过。
    return pt((6., -220.), _A, u, v, z)


def _box(g, x, y, z, w, d, h, m, angle=0.):
    g.box(_p(x, y, z), w, d, h, _A+angle, m)


def _stone(g, x0, x1, y0, y1, z, m):
    g.face((_p(x0,y0,z), _p(x1,y0,z), _p(x1,y1,z), _p(x0,y1,z)), m)


def _strip(g, x0, x1, y0, y1, bottom, top, color):
    # 薄嵌片的四周回边落入既有铺装，不另铺一层地坪。反向绕行时为灯座留孔。
    pts = ((x0,y0), (x1,y0), (x1,y1), (x0,y1))
    for j, (x,y) in enumerate(pts):
        u,v = pts[j-1]
        g.face((_p(u,v,bottom), _p(x,y,bottom), _p(x,y,top), _p(u,v,top)), color)


def _field(c):
    g = Craft()
    r = random.Random(62131)
    # 2025/26 俯拍中，横向步行带以南为浅色通缝包围的深灰褐小块铺地。
    # 轴向树池止于 v=-44.407。两盏旧灯 (v=-50.73, -50.83) 在横向浅缝内。
    pavers = [mat(_PREFIX+name, color, .81, grain=13) for name,color in (
        ('暖灰小料','968e80'), ('栗灰小料','847e74'), ('浅褐小料','a09989'),
        ('石灰小料','9a9386'), ('深灰小料','797772'), ('褐砂小料','918878'))]
    joint = mat(_PREFIX+'嵌石灰缝', '706d62', .86, grain=16)
    pale = mat(_PREFIX+'浅砂岩分带', 'c5c2b9', .72, grain=8)
    edge = mat(_PREFIX+'银灰分带', 'b8b6ae', .74, grain=9)
    for side in _SIDES:
        for i in range(5):
            x = _AXIS+side*(12.80+i*6.02)
            for j in range(3):
                y = -58.657+j*5.25
                # 原 71 号网格 z=.109，原砂岩线最高 .111，薄嵌片完成面 .118。
                x0, x1, y0, y1 = x-2.46, x+2.46, y-2.095, y+2.095
                _strip(g, x0, x1, y0, y1, .106, .118, joint)
                for row in range(13):
                    a = y0+row*4.19/13
                    b = y0+(row+1)*4.19/13
                    # 两端切半石，每格内部错缝。灰缝与石料共边。
                    _stone(g,x0,x1,a,a+.011,.118,joint)
                    shift = .5*((row+i+j)%2)
                    for n in range(12+int(shift>0)):
                        left = max(x0, x0+(n-shift)*.41)
                        right = min(x1, x0+(n+1-shift)*.41)
                        _stone(g,left,right,a+.011,b,.118,r.choice(pavers))
                # 四边分带止于交点，保留原铺地作为通行十字和灯杆基座。
                for sign in _SIDES:
                    v = y+sign*2.238
                    u = x+sign*2.625
                    _strip(g, x-2.784,x+2.784,v-.134,v+.134,.107,.117,edge)
                    _strip(g, u-.159,u+.159,y0,y1,.107,.117,edge)
                    for n in range(4):
                        _stone(g,x-2.784+n*1.392,x-2.784+(n+1)*1.392,v-.134,v+.134,
                               .117,edge if (i+j+n)%5 == 0 else pale)
                        _stone(g,u-.159,u+.159,y0+n*1.0475,y0+(n+1)*1.0475,
                               .117,edge if (i+j+n)%4 == 0 else pale)
    g.save(c, _PREFIX+'广场两翼浅石分带和灰褐小料',
           '据两届航拍的方格和浅缝，沿原广场对称排布。块数、错缝和色差为推演。')


def _walk(c):
    g = Craft()
    r = random.Random(62041)
    grey = [mat(_PREFIX+name, color, .72, grain=9.5) for name,color in (
        ('中轴雾灰石','b4b4ae'), ('中轴灰青石','999e9d'), ('中轴浅麻石','c0bfba'),
        ('中轴铅灰石','898f91'), ('中轴灰白石','c8c7bf'))]
    # 旧台前铺装为 3.15 × 1.381 m 分格。只细分大格内的短石带，
    # 不覆盖旧粗缝。离最前一级 v=-25.881 仍有一整排余量。
    for j in range(8):
        center = -37.955+(j+.5)*1.381
        for i in range(-4,4):
            x = _AXIS+i*3.15
            if abs(i+.5)>2 and j%2:
                continue
            for k in range(4):
                _box(g,x+(k+.5)*.7875,center,.306,.747,.363,.008,
                     grey[(j+i+2*k)%4] if k%2 else grey[r.choice((0,2,4))])

    # 既有广场低层中轴。交替宽窄行，以中心直缝收住两面错缝的长短板。
    # 路灯 276 在 (0.609, -43.320)，单独给其基脚留出原铺面。
    for j in range(18):
        y = -61.43+j*1.255
        for sign in _SIDES:
            for k in range(3):
                y0 = y+(0.,.31,.63)[k]
                y1 = y+(.31,.63,1.255)[k]
                start = 0.
                for n in range(8):
                    end = min(5.38, start+(.449 if n==0 and k==1 and j!=14 else .897))
                    if end-start < .03:
                        break
                    x0,x1 = sorted((_AXIS+sign*start, _AXIS+sign*end))
                    if sign==-1 and j==14 and n==0 and k>0:
                        if k==1:
                            _strip(g,x1,x0,y0,y+1.255,.107,.117,grey[1])
                    else:
                        tint = r.choice((0,0,2,2,4)) if k==2 else r.choice((0,1,1,2,2,3,4))
                        _stone(g,x0,x1,y0,y0+.010,.117,grey[1])
                        _stone(g,x0,x0+.009,y0+.010,y1,.117,grey[1])
                        _stone(g,x0+.009,x1,y0+.010,y1,.117,grey[tint])
                    start = end
    _strip(g,_AXIS-5.38,_AXIS+5.38,-61.43,-38.84,.107,.117,grey[1])
    g.save(c, _PREFIX+'中轴步行带长短灰石嵌片',
           '参考校方图书馆前地面近照。保留台前原石缝和中央通道，嵌片宽度、色序按比例推演。')


def _crown(g, r, x, y, z, width, height, colors):
    # 两层收分，最低一圈埋入种植土或相邻的叶团中。
    phase = r.uniform(0,tau)
    rings = []
    for h, radius in ((0,.64),(.48,1.),(.84,.72)):
        ring = []
        for j in range(7):
            t = phase+j*tau/7
            d = width*radius*r.uniform(.86,1.12)
            ring.append(_p(x+cos(t)*d,y+sin(t)*d,z+height*(h+r.uniform(-.06,.026 if not h else .06))))
        rings.append(ring)
    for k in range(2):
        for j in range(7):
            a,b = rings[k], rings[k+1]
            g.face((a[j-1],a[j],b[j],b[j-1]), r.choice(colors[k:k+3]))
    tip = _p(x+.024,y-.013,z+height)
    for j in range(7):
        g.face((rings[2][j-1],rings[2][j],tip),r.choice(colors[2:]))


def _spray(g, r, x, y, z, extent, rise, colors):
    # 稀疏折叶打散直边，叶根嵌在已有绿篱或自有叶团内。
    t = r.uniform(0,tau)
    for j in range(3):
        a = t+j*2.094
        dx,dy = cos(a)*extent,sin(a)*extent
        base = _p(x,y,z)
        left = _p(x+.57*dx+.245*dy,y+.57*dy-.245*dx,z+.73*rise)
        right = _p(x+.57*dx-.245*dy,y+.57*dy+.245*dx,z+.73*rise)
        tip = _p(x+dx,y+dy,z+rise*r.uniform(.64,1.23))
        g.face((base,left,tip,right),r.choice(colors))


def _planters(c, leaves):
    g = Craft()
    r = random.Random(6238)
    corner = mat(_PREFIX+'花池青灰角石','666b6a',.63,grain=8)
    side = mat(_PREFIX+'花池细面石','a29f94',.76,grain=8)
    lip = mat(_PREFIX+'花池磨面石沿','94968d',.51,grain=12)
    soil = mat(_PREFIX+'种植土','493a2c',.94,grain=22)
    ash = mat(_PREFIX+'坐面灰褐木','92735b',.66,grain=10)
    oak = mat(_PREFIX+'坐面暖木','a38367',.67,grain=9)
    flowers = [mat(_PREFIX+label, color, .75) for label,color in (
        ('浅粉花穗','dcabb7'), ('紫红花穗','b4637b'), ('米白花穗','ead9bf'))]
    # 两年照片可见花池的深色方角、浅腹板、条状坐面和中部低灌。
    # 不复制活动盆花。两道内沿相距 约 11.76 米，中轴不加障碍。
    for hand in _SIDES:
        x = _AXIS+hand*7.22
        for i in range(5):
            y = -59.36+3.94*i
            _box(g,x,y,.103,2.604,2.274,.094,corner)
            _box(g,x,y,.186,2.651,2.31,.337,side)
            _box(g,x,y,.505,2.61,2.27,.04,corner)
            _box(g,x,y,.541,1.832,1.495,.043,soil)
            for sx in _SIDES:
                for sy in _SIDES:
                    _box(g,x+sx*1.123,y+sy*.955,.113,.431,.434,.459,corner)
                    _box(g,x+sx*1.123,y+sy*.955,.565,.436,.439,.023,lip)
                for j in range(4):
                    _box(g,x+sx*(.965+j*.098),y,.537,.089,1.46,.057,oak if j%3==1 else ash)
                    _box(g,x,y+sx*(.792+j*.098),.536,1.793,.088,.058,ash if j%3==1 else oak)
            for sx in (-1,0,1):
                for sy in _SIDES:
                    _crown(g,r,x+sx*.547,y+sy*.364,.542,.33,.31+r.uniform(-.04,.05),leaves)
            h0 = r.uniform(.535,.65)
            _crown(g,r,x,y,.542,.468,h0,leaves)
            for j in range(21):
                t = j*2.39996
                d = .338*sqrt((j+.5)/21)
                _spray(g,r,x+d*cos(t),y+d*sin(t),.542+h0*(.87-.72*d),
                       r.uniform(.119,.189),r.uniform(.132,.227),leaves[1:])
            # 活动照片可辨淡粉和月白。仅在叶间添稀疏秋花，未复制节庆花盆。
            for j in range(6):
                a = tau*j/6
                _spray(g,r,x+.331*cos(a),y+.331*sin(a),.862,.136,.193,leaves[2:])
            for sx in (-1,0,1):
                for sy in _SIDES:
                    px = x+sx*.547
                    py = y+sy*.364
                    for j in range(9):
                        t = tau*j/9+r.uniform(-.24,.24)
                        dx,dy = cos(t),sin(t)
                        u,v = px+.167*dx,py+.167*dy
                        _spray(g,r,u,v,.719,.123,.175,leaves[1:])
                        if j%3 == (i+sx)%3:
                            h = r.uniform(.865,.974)
                            bud = _p(u,v,h)
                            root = _p(u-.042*dx,v-.042*dy,.746)
                            ring = [_p(u+.052*cos(t+n*pi/2), v+.052*sin(t+n*pi/2), h-.044)
                                    for n in range(4)]
                            tone = flowers[(j+i+sx+sy)%3]
                            for n in range(4):
                                g.face((root,ring[n],ring[n-1]),leaves[2])
                                g.face((ring[n-1],ring[n],bud),tone)
    g.save(c, _PREFIX+'中轴双列方池与木条坐面',
           '校方 2025、2026 俯拍可见两列石木方池。数量、坐面细分、常态灌木与摆位属推演。')


def _parterres(c, leaves):
    g = Craft()
    r = random.Random(62115)
    foot = mat(_PREFIX+'绿篱基脚灰石','837e70',.79,grain=10)
    curb = mat(_PREFIX+'斜切浅石边','c5bdaa',.67,grain=9)
    # 仅前缘。西端在旧植池前收住，东侧避开车区。原灯座从 .134 起。
    for ua,ub,lamps in ((-36.45,-12.16,(-29.72,-22.24,-14.81)),
                        (14.01,40.43,(16.12,23.32,30.52,37.72))):
        count = round((ub-ua)/1.16)
        width = (ub-ua)/count
        _box(g,(ua+ub)/2,-35.596,.104,ub-ua,.192,.139,foot)
        for j in range(count):
            x = ua+(j+.5)*width
            _box(g,x,-35.634,.231,width-.014,.091,.109,curb)
        for x in lamps:
            _box(g,x,-36.26,.106,.441,.441,.051,foot)
            _box(g,x,-36.26,.149,.401,.401,.041,curb)
        # 原篱顶 .789，避开各组分隔槽，叶尖控制在旧篱高度附近。
        start = -36.5 if ua<0 else 14.
        span = (24.35 if ua<0 else 41.2)/3
        for j in range(round((ub-ua)*6.0)):
            x = ua+(j+r.uniform(.18,.83))/6
            if min((x-start)%span,span-(x-start)%span)<.37:
                continue
            _spray(g,r,x,-35.259+r.uniform(-.006,.103),.752,
                   r.uniform(.117,.176),r.uniform(.099,.167),leaves[1:])
    g.save(c, _PREFIX+'两翼篱脚石边与前缘新叶',
           '按现有篱槽和盘灯落位，补绿篱外缘、石边和灯脚连接。不占台阶、树池、车区。')


def decorate(s):
    c = col(s, 'R12·librarygrounds·闵行图书馆广场与沿河步道')
    leaves = [mat(_PREFIX+label, color, .82, grain=13) for label,color in (
        ('深绿篱心','344821'), ('冬青叶背','48612a'), ('草绿叶面','638035'),
        ('黄绿嫩梢','839842'), ('向阳新叶','9aa851'))]
    _field(c)
    _walk(c)
    _planters(c, leaves)
    _parterres(c, leaves)
