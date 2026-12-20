"""闵行光学大楼。只读两翼现有玻璃和门轴，在原坐标系内增补独立网格。"""
from studio import *
from types import SimpleNamespace


_PREFIX = 'R12·optics·'
# 从 R11 可见立面屋面和檐底三角形实测。外轮廓逆时针，内院顺时针。
_OUT = (
    ((-268.68,174.82),(-207.74,173.74),(-207.10,208.55),(-267.90,209.34)),
    ((-188.03,174.08),(-150.45,174.49),(-151.91,225.09),(-188.48,222.81)),
)
_IN = (
    ((-256.95,184.75),(-256.44,204.05),(-216.32,203.23),(-216.50,183.92)),
    ((-178.98,185.60),(-179.26,208.00),(-162.89,208.56),(-162.04,186.05)),
)
_SHELL = ('光学大楼西翼｜可见立面、架空感与长内院', '光学大楼东翼｜可见立面、较小内院')
# 与 science._ENTRIES 中西翼、东翼先后对应，世界 z 取绝对标高。
_DOOR = ((-248.687,176.3668,-.0175299,-.9998463),(-175.3117,176.1439,.01081,-.9999416))


class _Bay:
    """u 向观察者右侧，d 指向室外，z 向上。"""
    def __init__(self,g,a,b):
        self.g=g
        self.x,self.y=a
        self.L=hypot(b[0]-a[0],b[1]-a[1])
        self.c=(b[0]-a[0])/self.L
        self.s=(b[1]-a[1])/self.L
        self.az=atan2(self.s,self.c)

    def xyz(self,u,d,z):
        return self.x+self.c*u+self.s*d,self.y+self.s*u-self.c*d,z

    def block(self,l,r,d,e,z,t,ma,contact=None):
        if min(r-l,e-d,t-z)<.0009:
            raise ValueError(('光学楼尺寸',l,r,d,e,z,t))
        self.g.box(self.xyz((l+r)/2,(d+e)/2,z),r-l,e-d,t-z,self.az,ma)

        # R11 的立面有一部分为背向三角片。贴面构件省略完全埋住的接触面。
        if contact:
            j={'back':8,'left':10,'right':6}[contact]
            first=len(self.g.f)-12+j
            del self.g.f[first:first+2]
            del self.g.mi[first:first+2]

    def face(self,verts,ma):
        self.g.face([self.xyz(*v) for v in verts],ma)

    def section(self,l,r,profile,ma,open_back=False):
        # (d,z) 逆时针凸剖面，局部坐标左手。
        lower=[(l,d,z) for d,z in profile]
        upper=[(r,d,z) for d,z in profile]
        self.face(lower,ma)
        self.face(upper[::-1],ma)
        for k in range(int(open_back),len(lower)):
            self.face([lower[k-1],upper[k-1],upper[k],lower[k]],ma)

    def windows(self,tri,inside):
        x=tri[:,:,0]-self.x
        y=tri[:,:,1]-self.y
        d=x*self.s-y*self.c
        u=x*self.c+y*self.s
        z=tri[:,:,2]
        good=((np.ptp(d,1)<.0001)&(d.max(1)<-.10)&(d.min(1)>-2.1)
              &(u.min(1)>.1)&(u.max(1)<self.L-.1)&(np.ptp(z,1)>2.1))
        spans={}
        for i in np.flatnonzero(good):
            b=z[i].min()
            if b<4.40 or (inside and abs(d[i].mean()+.177)>.001):
                continue
            spans[round(float(u[i].min()),2),round(float(b),2)]=tuple(round(float(a),5) for a in
                      (u[i].min(),u[i].max(),d[i].mean(),b,z[i].max()))
        return sorted(spans.values(),key=lambda p:(p[3],p[0]))


def _read_glass(s,k):
    # 仅读取本楼材质对应的世界三角形。不替换、移动或复用旧网格。
    ob=s.objects.get(_SHELL[k])
    if not ob or ob.type!='MESH':
        raise ValueError('缺少 R11 光学楼原立面')
    me=ob.data
    wing=('光学西','光学东')[k]
    labels={'理科11｜'+wing+' · '+x for x in ('映树','明玻','深窗')}
    ids=[i for i,m in enumerate(me.materials) if m and m.name in labels]
    if len(ids)!=3:
        raise ValueError('光学大楼玻璃材质组有变')
    tr=me.loop_triangles
    mi=np.empty(len(tr),np.int32)
    tr.foreach_get('material_index',mi)
    f=np.empty((len(tr),3),np.int32)
    tr.foreach_get('vertices',f.ravel())
    v=np.empty((len(me.vertices),3),np.float32)
    me.vertices.foreach_get('co',v.ravel())
    mat4=np.array(ob.matrix_world)
    v=v@mat4[:3,:3].T+mat4[:3,3]
    return v[f[np.isin(mi,ids)]]


def _materials():
    def make(name,colour,rough=.53,metal=0.,grain=0.):
        return mat(_PREFIX+name,colour,rough,metal,grain=grain)
    return SimpleNamespace(
        pale=make('象牙色竖面板','ded9c9',.62,.03,8.),
        edge=make('暖灰石材折角','c1bba8',.65,.04,12.),
        white=make('雾银顶板','d5d7cf',.45,.16),
        titanium=make('钛灰压框','51636a',.34,.54),
        steel=make('拉丝铝合金','a9b6b9',.29,.64),
        dark=make('墨色断桥框','293940',.35,.46),
        bronze=make('古铜侧框','82735f',.41,.39),
        terracotta=make('褐陶竖肋','876f59',.77,.02,7.),
        shadow=make('窗框阴槽','2c3536',.66,.13),
        blue=make('檐下青灰玻璃','638391',.22,.32),
        grey=make('檐下映树玻璃','435e67',.215,.33),
        sky=make('窗扇浅明玻','809ca5',.20,.31),
        cool=make('门旁透青玻璃','587682',.245,.24),
        pearl=make('浅钛内衬','c2c6be',.46,.19),
    )


def _door(g,k,m):
    x,y,a,b=_DOOR[k]
    p=_Bay(g,(x,y),(x-b,y+a))
    B=p.block
    half=(4.815,4.365)[k]
    dist=(1.31,1.08)[k]
    rim=(2.133,2.088)[k]
    mid=(3.3925,3.145)[k]
    first=(.498,.488)[k]
    head=(2.862,2.852)[k]
    ceil=(3.446,3.476)[k]
    # 门扇两侧的固定玻璃原面在 d=-.063。保留原磨砂横条及全部活动门扇。
    for sign in (-1,1):
        def pair(l,r,d,e,z,t,ma):
            i,j=sorted((sign*l,sign*r))
            B(i,j,d,e,z,t,ma)

        for i,(l,r) in enumerate(((rim,mid-.0315),(mid+.0315,half-.1575))):
            for z,t,ma in ((first,first+.72,m.grey),(first+.72,head-1.62,m.cool),
                           (head-1.43,head-.39,m.cool),(head-.39,head,m.blue),
                           (head+.093,3.316,m.sky)):
                pair(l,r,-.063,-.039,z,t,ma)
            # 上亮下口与窄门框在一起形成深浅两层小台阶。
            pair(l,r,-.039,.042,head-.425,head-.39,m.titanium)
            # 固定玻璃横框前的圆压条，两头止于原竖框。
            g.tube(p.xyz(sign*l,.050,head-.415),p.xyz(sign*r,.050,head-.415),
                   .008,m.steel,8)
            pair(l,r,.063,.104,first-.088,first,m.titanium)
            pair(l,r,.104,.12,first-.067,first-.04,m.steel)
        pair(mid-.030,mid+.030,.0595,.096,first,head,m.steel)
        pair(rim-.061,rim-.009,.085,.119,first,head,m.steel)
        # 侧壁镶边接到固定扇立框，不侵占原门槛。转向室外的一边用折面收边。
        pair(half-.185,half-.1575,.131,dist-.211,.68,3.325,m.pearl)
        for j in range(5):
            z=.69+j*.522
            pair(half-.227,half-.185,.151,dist-.231,z,z+.507,m.edge if not j else m.white)
        pair(half-.258,half-.227,.151,.183,.69,3.285,m.steel)
        pair(half-.258,half-.227,dist-.263,dist-.231,.69,3.285,m.titanium)
        # 原砖门垛正面旁的细窄回折。避让壁灯和东翼原楼名。
        pair(half-1.115,half-1.078,dist+.729,dist+.764,.653,3.131,m.steel)
        pair(half-1.045,half-.993,dist+.693,dist+.736,.653,3.131,m.bronze)
        for j in range(3):
            u=half-.92+j*.211
            pair(u,u+.042,dist+.693,dist+.726,.653,3.167,m.terracotta)
    # 原挑檐九根肋之间的浅色折板。灯具保留在原位置，不增光源。
    start=half-1.45
    step=2*start/8
    for j in range(8):
        l=-start+j*step+.018
        r=-start+(j+1)*step-.018
        z=3.228
        B(l,r,dist+.484,dist+1.649,z,3.273,m.white)
        B(l,r,dist+.484,dist+.532,3.204,z,m.titanium)
        B(l,r,dist+1.587,dist+1.649,3.203,z,m.steel)
    # 向内折的门厅顶板，真实让开原梁下口和玻璃顶框。
    end=dist+.115
    for j in range(6):
        l=-(half-1.19)+j*(half-1.19)/3
        r=l+(half-1.19)/3-.012
        B(l,r,.27,end,ceil-.064,ceil,m.white)
        p.section(l,r,[(end-.20,ceil-.064),(end,ceil-.145),
                        (end,ceil-.064)],m.pearl)
    cap=half-.77
    B(-cap,cap,dist+1.725,dist+1.76,3.273,3.396,m.titanium)
    B(-cap,cap,dist+1.76,dist+1.784,3.342,3.396,m.steel)
    # 罩面与原扁梁前缘间留阴槽，细鼻口压住折边。
    p.g.beam(p.xyz(-cap,dist+1.741,3.26),p.xyz(cap,dist+1.741,3.26),.032,.026,m.steel)



def _shadow_band(p,windows,k,j,m):
    """二层通长玻璃内退，按实测窗跨拆出竖肋与侧向玻璃折口。"""
    B=p.block
    if not windows:
        return
    depth=windows[0][2]
    l,r=windows[0][0],windows[-1][1]
    # 在已有折板底（8.44 米）下附着下翻外边、灰缝及浅色跨板。
    if (k==0 and j==1) or (k==1 and j==3):
        return
    a,b=.29,p.L-.29
    B(a,b,-.16,.076,8.361,8.44,m.pale)
    B(a,b,.076,.118,8.361,8.413,m.edge)
    B(a,b,-.223,-.160,8.391,8.44,m.shadow)
    # 沿原侧窗步长做到外角前，避开两翼之间的低连接体。
    step=(r-l)/(len(windows)-.22)
    count=max(1,round((r-l+.34)/step))
    for i in range(count):
        x=l-.16+i*(r-l+.32)/count
        y=l-.16+(i+1)*(r-l+.32)/count
        B(x+.006,y-.006,depth+.073,-.223,8.392,8.44,m.white)
    for i,(a,b,d,z,t) in enumerate(windows):
        # 基座上的带窗保留旧横档；窄扇按实拍限定在一部分主跨。
        center=(a+b)*.5
        spans=((z,6.23),(6.29,7.5163))
        for low,high in spans:
            B(center-.032,center+.032,d,d+.088,low,high,m.titanium,"back")
            if j==0 and (i%5 in (0,1,3) or abs(center-p.L*.35)<5):
                col=m.blue if i%5 in (0,1) else m.grey
                B(a,center-.032,d,d+.018,low,high,col,"back")
                B(center+.032,b,d,d+.018,low,high,m.grey if i%5!=3 else m.blue,"back")
        if j==0:
            B(center-.032,center+.032,d,d+.088,7.5873,t,m.titanium,"back")
            B(a,b,d,d+.065,t,t+.042,m.steel)
            # 上沿与原竖向宽肋对位，薄铝槽不是另加一层幕墙。
            if i and i%3!=2:
                x=.5*(windows[i-1][1]+a)
                B(x-.058,x+.058,d+.017,d+.178,4.35,8.24,m.dark,"back")
                B(x-.046,x+.046,d+.178,d+.204,4.35,8.24,m.titanium)
                B(x-.036,x-.017,d+.204,d+.213,4.413,8.171,m.steel)


def _upper(p,windows,k,j,m):
    """原深窗的窄缝、宽窗和错高小窗保留各自洞口。"""
    B=p.block
    # 由实拍可辨的上三层浅带，按外墙原两道层间带贴合。
    for z in (12.83,17.51):
        B(.052,p.L-.052,0,.098,z+.019,z+.325,m.pale,"back")
        p.section(.052,p.L-.052,[(0,z+.325),(.098,z+.325),(.131,z+.386),
                                  (.131,z+.422),(0,z+.422)],m.edge,True)
    B(.052,p.L-.052,0,.094,22.424,22.635,m.pale,"back")
    B(.052,p.L-.052,0,.081,22.641,22.814,m.edge,"back")
    for idx,(a,b,d,z,t) in enumerate(windows):
        width=b-a
        # 只在宽窗有可开启的分扇。正面 R11 已有下框、上亮、压台。
        if j==0:
            if width<.92:
                continue
            # 一侧暖灰石材深框与其内侧暗槽，位于实测侧壁内缘。
            B(a-.055,a-.019,-.190,-.012,z+.082,t-.104,m.titanium,"left")
            B(b+.019,b+.055,-.190,-.012,z+.082,t-.104,m.titanium,"right")
            B(a-.074,b+.074,0,.119,t+.073,t+.166,m.edge,"back")
            B(a-.074,b+.074,.119,.141,t+.073,t+.101,m.pale)
        elif width>.72:
            # 东西山墙和背面旧宽窗原有横梃，用错台压沿定义窗下阴影。
            B(a-.055,b+.055,-.189,-.004,z-.042,z-.016,m.edge,"left")
            # 右端也由旧窗侧面封闭。
            first=len(p.g.f)-4
            del p.g.f[first:first+2]
            del p.g.mi[first:first+2]
            if width>1.10:
                # 压条贴原口两侧；中梃按玻璃实际宽度分格。
                B(a-.055,a-.019,-.173,-.017,z+.082,t-.104,m.titanium,"left")
                B(b+.019,b+.055,-.173,-.017,z+.082,t-.104,m.titanium,"right")
        # 研究院转角照左侧可见几扇外开的窄扇。位置与角度为推演。
        if j not in (1,3) or not (.49<width<1.11) or idx%7 not in (0,3):
            continue
        low,high=z+.262,t-.336
        r=b-.014
        # 外开薄扇位于窗台以上，铰边抵住原竖向洞壁。
        A=(a-.055+.018*.399/hypot(r-a+.055,.399),-.061)
        C=(r,.338)
        hinge=p.xyz(*A,0)
        corner=p.xyz(*C,0)
        u=_Bay(p.g,hinge[:2],corner[:2])
        u.block(0,u.L,-.018,.018,low,low+.061,m.titanium)
        u.block(0,u.L,-.018,.018,high-.061,high,m.titanium)
        u.block(0,.043,-.018,.018,low+.061,high-.061,m.dark)
        u.block(u.L-.043,u.L,-.018,.018,low+.061,high-.061,m.dark)
        u.face([(.043,0,low+.061),(u.L-.043,0,low+.061),
                (u.L-.043,0,high-.061),(.043,0,high-.061)],m.sky)


def _court(p,windows,m):
    """院内连续的窗台与退檐。白框以原洞的两侧为准。"""
    B=p.block
    # 原内院压顶至 23.11，外墙压顶至 23.20。留出原屋面泛水。
    B(.206,p.L-.206,0,.124,22.484,22.647,m.pale,"back")
    B(.206,p.L-.206,.124,.201,22.523,22.622,m.edge)
    for level in range(4):
        z=5.617+4.51*level
        row=sorted(x for x in windows if abs(x[3]-z)<.003)
        if not row:
            continue
        # 由同一跨横向联成有厚度的宽窗槛，压沿高低错开、迎水面微倾。
        l,r=row[0][0]-.145,row[-1][1]+.145
        B(l,r,0,.104,z-.493,z-.155,m.pale)
        B(l,r,.104,.138,z-.493,z-.449,m.titanium)
        p.section(l,r,[(0,z-.155),(.236,z-.155),(.236,z-.101),
                       (.193,z-.078),(0,z-.068)],m.edge)
        for i,(a,b,d,y,t) in enumerate(row):
            if i:
                u=(row[i-1][1]+a)*.5
                B(u-.112,u+.112,0,.136,y-.068,(t+.061 if level else 8.425),m.pale)
            # 院内通风开启扇的上边沿，窄边抵住深窗侧壁。
            B(a-.055,a-.021,-.140,-.009,y+.067,(t-.081 if level else 8.414),m.titanium)
            B(b+.021,b+.055,-.140,-.009,y+.067,(t-.081 if level else 8.414),m.titanium)
            if level:
                p.face([(a-.021,-.044,t-.125),(b+.021,-.044,t-.125),(b+.021,-.044,t-.081),(a-.021,-.044,t-.081)],m.steel)


def decorate(s):
    """已有 R11 楼体直接增补，两翼不合并，不写入原对象。"""
    if s.objects.get(_PREFIX+'西翼门庭与浅色檐底') is not None:
        return
    building=json.loads((ROOT / 'docs' / 'data' / 'campus.json').read_text('utf8'))['build'][73]
    if building['n']!='光学大楼' or building['id']!=535583343:
        raise ValueError('光学大楼轮廓不符')
    panes=[_read_glass(s,k) for k in range(2)]
    m=_materials()
    batches=[]
    def part(name,note):
        g=Craft()
        batches.append((g,name,note))
        return g
    for k,wing in enumerate(('西翼','东翼')):
        g=part(wing+'门庭与浅色檐底','原门扇、门轴、坡阶、灯及楼名均保留。内衬分格按旧门洞推演。')
        _door(g,k,m)
        under=part(wing+'内退玻璃与转折挑檐','按旧玻璃面与檐底标高逐跨收口，截面依据精密光谱院站转角照推演。')
        top=part(wing+'错窗深框与侧开扇','浅色层带，错高竖窗。以实测窗边界选择局部外开扇。')
        inner=part(wing+'内院深窗与檐口','按原内院四边贴合，窗槛与压沿做法推演。')
        for j in range(4):
            a,b=_OUT[k][j],_OUT[k][(j+1)%4]
            side=_Bay(under,a,b)
            windows=side.windows(panes[k],False)
            recessed=[v for v in windows if v[3]<8.4]
            upper=[v for v in windows if v[3]>8.4]
            if len(upper)<18 or len(recessed)<12:
                raise ValueError(('光学楼立面窗口数量异常',k,j))
            _shadow_band(side,recessed,k,j,m)
            _upper(_Bay(top,a,b),upper,k,j,m)
            court=_Bay(inner,_IN[k][j],_IN[k][(j+1)%4])
            _court(court,court.windows(panes[k],True),m)
    count=sum(len(g.f) for g,_,_ in batches)
    if count>35000:
        raise ValueError(('光学楼三角面预算',count))
    c=col(s,'R12·optics·光学大楼')
    for g,label,note in batches:
        obj=g.save(c,_PREFIX+label,note)
        obj['建筑']='光学大楼'
    say('R12·optics·光学大楼',count,'新增三角面')
