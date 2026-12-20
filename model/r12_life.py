"""闵行生科楼、资环楼。只追加独立外部构件，边号取自 campus_r11 的外环。"""
from studio import *
from math import atan2, hypot
from types import SimpleNamespace

_PREFIX = 'R12·life·'
_NOTE = '闵行校区，按原模型实测窗跨、层高和雨棚收边。开启扇、窗套、分缝及构造厚度为推演。'
# 世界坐标，已有二维底图的 y 在这里已取反。沿边前进，左侧为室外。
_EDGES = {
    '生院': ((-248.79,64.30),(-170.94,54.11)),
    '生东': ((-154.55,60.23),(-158.65,-2.97)),
    '生南': ((-185.28,29.65),(-275.43,37.80)),
    '生西': ((-275.43,37.80),(-276.07,78.00)),
    '资院': ((-179.13,119.35),(-248.79,113.23)),
    '资北': ((-277.47,166.23),(-146.35,147.89)),
    '资东': ((-146.35,147.89),(-156.60,92.84)),
    '资西': ((-276.07,78.00),(-277.47,166.23)),
}


class _Wall:
    def __init__(self, key):
        (x,y),(a,b) = _EDGES[key]
        self.g = Craft()
        self.x,self.y = (x+a)*.5,(y+b)*.5
        self.length = hypot(a-x,b-y)
        self.u,self.v = (a-x)/self.length,(b-y)/self.length
        self.angle = atan2(b-y,a-x)

    def pos(self,t,d,z):
        return (self.x+self.u*t-self.v*d,self.y+self.v*t+self.u*d,z)

    def box(self,l,r,back,front,z,h,m):
        assert l<r and back<front and h>0
        self.g.box(self.pos((l+r)*.5,(front+back)*.5,z),r-l,front-back,h,self.angle,m)

    def tilt(self,l,r,z0,z1,depth,m):
        # 玻璃嵌入四边框。下端向外，上端与现有横框咬合。
        def block(a,b,lo,hi,t0,t1,material):
            vs=[]
            for z in (lo,hi):
                d=.294+depth*(z1-z)/(z1-z0)
                vs.extend(self.pos(x,d+y,z) for x,y in ((a,t0),(b,t0),(b,t1),(a,t1)))
            for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                self.g.face([vs[i] for i in face],material)
        t=.033
        for a,b in ((l,l+t),(r-t,r)):
            block(a,b,z0,z1,-.026,.019,m.frame)
        for lo,hi in ((z0,z0+t),(z1-t,z1)):
            block(l+t,r-t,lo,hi,-.022,.017,m.frame)
        block(l+t,r-t,z0+t,z1-t,-.014,-.002,m.glass)
        for x in (l+.016,r-.016):
            self.g.beam(self.pos(x,.221,z0+.067),self.pos(x,.294+depth*.69-.022,z0+(z1-z0)*.31),.015,.016,m.steel)

    def save(self,c,n):
        self.g.save(c,_PREFIX+n,_NOTE)
        return len(self.g.f)


def _materials():
    def make(n,c,r=.58,k=.0,grain=0):
        return mat(_PREFIX+n,c,r,k,grain=grain)
    return SimpleNamespace(
        brick=make('生科陶砖侧口','955948',.76,grain=11),
        rib=make('生科陶砖竖肋','ae7059',.77,grain=9),
        clay=make('陶板阴角','694038',.72),
        frame=make('石墨灰窗框','3c4849',.34,.32),
        glass=make('上悬扇映天玻璃','587784',.19,.35),
        steel=make('亚光不锈钢窗撑','a1aaa8',.33,.54),
        edge=make('窗台浅灰折边','a9aba4',.38,.29),
        sand=make('资环浅砂色拼板','c8c3b4',.72,grain=7),
        reveal=make('资环深灰窗膀','8c887e',.68,grain=8),
        pale=make('资环米白收边','dfdacb',.61,grain=9),
        joint=make('板缝暗底','514d48',.78),
        bronze=make('生科雨棚古铜折边','755a44',.39,.46),
        ceiling=make('入口深灰铝板','5b6360',.39,.28))


def _bio(c,m):
    total=0
    # R11 窗台挑出 .531 m，玻璃 .2195 m，净窗高 1.620 m。
    # 不穿越增设的内院砖肋或南面四处大肋。
    for key,count,step,barriers,title in (
        ('生院',25,3.08699,(-38.52,-34.235,-29.955,-25.675,-21.395,-17.115,
                             12.16,16.566,20.972,25.378,29.784,34.19,38.596),'生科楼·庭院实验窗与砖裙'),
        ('生东',20,3.09968,(),'生科楼·东翼横窗及错层陶砖窗间墙'),
        ('生南',28,3.18492,(-35.02,-16.356,8.6,30.52),'生科楼·南侧横窗及外挑窗楣'),
    ):
        p=_Wall(key)
        for i in range(count):
            x=(i-(count-1)*.5)*step
            if key=='生院' and -15.1<x<-4.5:continue
            free=lambda a,b:all(v<a-.29 or v>b+.29 for v in barriers)
            for j in range(1,5):
                z=j*4.05
                # 带窗下的砖裙与浅色台口分层，利用墙面和既有窗台之间的高度。
                l,r=x-step*.5+.105,x+step*.5-.105
                if free(l,r):
                    p.box(l,r,.080,.166,z+.466,.982,m.brick)
                    p.box(l+.025,r-.025,.166,.209,z+1.32,.128,m.rib)
                    p.box(l+.03,r-.03,.080,.322,z+1.464,.091,m.edge)
                    if key=='生东':
                        p.box(l+.008,r-.008,.080,.428,z+3.397,.088,m.clay)
                        p.box(l+.008,r-.008,.080,.478,z+3.485,.085,m.rib)
                # 只在部分窗跨向外支起上亮，避开旧框的三道竖分格。
                if (i*3+j*2)%7==1 and free(x-.19,x+.526):
                    p.tilt(x-.185,x+.52,z+2.90,z+3.303,.135 if j%2 else .095,m)
        if key=='生东':
            for i in (2,7,12,17):
                x=(i-10)*step
                # 抱住窗间肋，不延伸到首层通道。
                for j in range(1,5):
                    z=j*4.05
                    p.box(x-.087,x+.087,.385,.551,z+.262,1.257,m.brick)
                    p.box(x-.087,x+.087,.385,.551,z+1.645,2.478,m.brick)
                    p.box(x-.068,x+.068,.079,.385,z+.485,.621,m.clay)
                    p.box(x-.068,x+.068,.079,.385,z+2.133,1.140,m.clay)
                    p.box(x-.068,x+.068,.551,.614,z+.27,3.831,m.rib)
        total+=p.save(c,title)
    p=_Wall('生院')
    # 原雨棚正面 d=1.980，楼名范围 [-8.565,-4.395]，空开整个字牌。
    for a,b,n in ((-14.52,-8.68,6),(-4.28,-2.77,2)):
        p.box(a,b,1.977,2.008,3.267,.273,m.clay)
        for i in range(n):
            step=(b-a)/n
            p.box(a+i*step+.009,a+(i+1)*step-.009,2.008,2.044,3.284,.23,m.bronze)
    for l,r in ((-14.58,-14.54),(-2.74,-2.70)):
        p.box(l,r,.536,1.968,3.285,.248,m.bronze)
    # 上层六扇深窗在横框上方分出可开启高窗，保留大玻璃的竖向节奏。
    for j in range(1,5):
        z=4.05*j
        for i in (0,2,5):
            x=-13.5795+(i+.5)*8.489/6
            p.box(x-.676,x+.676,.178,.284,z+2.695,.061,m.frame)
            p.tilt(x-.643,x+.643,z+2.78,z+3.508,.164,m)
    return total+p.save(c,'生科楼·北门折边及通高窗')


def _geo(c,m):
    total=0
    for key,count,step,title in (
        ('资北',38,3.46042,'资环楼·北路成对实验窗及拼板窗套'),
        ('资东',16,3.44350,'资环楼·东翼错落竖梃与凹窗'),
        ('资院',20,3.45142,'资环楼·南院实验窗及侧壁'),
    ):
        p=_Wall(key)
        for i in range(count):
            x=(i-(count-1)*.5)*step
            if key=='资北' and (-31.45<x<-20.45 or 34.1<x<42.1):continue
            if key=='资院' and 9.4<x<18.35:continue
            for j in range(1,5):
                z=j*4.14
                # 资环双扇窗两侧做阶梯状深窗膀，保留原窗台和支架。
                for s in (-1,1):
                    a=x+s*1.49
                    p.box(a-.054,a+.054,.079,.384,z+1.503,2.174,m.reveal if s<0 else m.sand)
                if key!='资院':
                    p.box(x-1.544,x+1.544,.079,.44,z+3.678,.119,m.pale)
                # 窗下竖向拼板以窗中梃分缝。首层以下不设构件。
                if key!='资院' and (i//2)%3==0:
                    for l,r in ((x-1.38,x-.012),(x+.012,x+1.38)):
                        p.box(l,r,.080,.164,z+.319,1.168,m.sand)
                if (i+2*j)%5==0:
                    side=-1 if (i+j)%2 else 1
                    mid=x+side*.637
                    # 南院 7.47 米处有原遮阳斜撑，开启片只落在临路外墙。
                    if key!='资院':
                        p.tilt(mid-.552,mid+.552,z+3.116,z+3.614,.156,m)
                    else:
                        p.box(mid-.561,mid+.561,.218,.260,z+2.55,.055,m.frame)
        total+=p.save(c,title)
    p=_Wall('资院')
    # 门楣实体正面 1.884 m，避开原楼名 [11.208,16.392] 和原挑梁下缘。
    for l,r in ((8.085,11.118),(16.482,19.515)):
        p.box(l,r,1.881,1.908,3.823,.366,m.joint)
        step=(r-l)/3
        for j in range(3):
            p.box(l+step*j+.012,l+step*(j+1)-.012,1.908,1.987,3.838,.331,m.sand)
        p.box(l,r,1.908,2.009,3.823,.015,m.ceiling)
    # 楼梯间原四列窗，避开西边一组竖片，折返窗楣依附原层间梁。
    for j in range(1,5):
        z=j*4.14
        for i in (1,2,3):
            x=10.799+(i+.5)*6.39/4
            p.box(x-.756,x+.756,.177,.261,z+2.493,.057,m.frame)
            if (i+j)%2:
                p.tilt(x-.745,x+.745,z+2.579,z+3.583,.184,m)
    return total+p.save(c,'资环楼·南门分板及楼梯间高窗')


def _west(c,m):
    # R16 一侧的两段立面在 y=78 共用端点。各用本段轴网，不跨楼转角。
    p=_Wall('生西')
    for j in range(1,5):
        z=4.05*j
        for pair in range(6):
            x=(2*pair-5)*3.23875
            # 双跨陶砖窗楣，边缘包灰色金属，下面保持原窗台和通长玻璃。
            p.box(x-3.122,x+3.122,.080,.473,z+3.401,.183,m.rib)
            p.box(x-3.122,x+3.122,.473,.530,z+3.401,.052,m.edge)
            p.box(x-3.122,x+3.122,.080,.157,z+.547,.931,m.brick)
            for dx in (-1.619375,1.619375):
                if (pair+j+(dx>0))%4==0:
                    p.tilt(x+dx-.193,x+dx+.506,z+2.899,z+3.302,.113,m)
    total=p.save(c,'生科楼·西路双跨砖楣与上亮')
    p=_Wall('资西')
    for j in range(1,5):
        z=4.14*j
        for i in range(25):
            x=(i-12)*3.49365
            # 道路一侧的高窗采用单跨折边。窄侧壁在两扇之间留出一段素墙。
            p.box(x-1.525,x+1.525,.080,.502,z+3.705,.138,m.pale)
            a=x+(-1.484 if i%2==0 else 1.484)
            p.box(a-.057,a+.057,.079,.427,z+1.498,2.206,m.sand)
            if (j+i)%8==0:
                p.tilt(x+.082,x+1.195,z+3.109,z+3.611,.128,m)
    return total+p.save(c,'资环楼·西路单跨浅石窗楣与侧壁')


def decorate(s):
    group=col(s,_PREFIX+'生科楼、资环楼')
    m=_materials()
    count=_bio(group,m)+_geo(group,m)+_west(group,m)
    if count>35000:raise ValueError(('生科楼、资环楼三角形超量',count))
    print(_PREFIX+'新增三角形',count)
