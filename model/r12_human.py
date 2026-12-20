"""闵行人文楼。仅向独立集合加几何，坐标均为东、北、上，单位米。"""
from studio import *
import math

_PREFIX = 'R12·human·'
_COLLECTION = _PREFIX + '人文楼'
_NOTE = '闵行人文楼 · 校方活动实拍、校图与分期影像参照。细部比例依原有楼体推演。'

# Campus footprint 288190694, chain 37 ... 29, after reversing the map's Y.
_EAST = ((260.80, -283.54), (271.18, -276.51), (278.66, -268.27),
         (284.52, -258.02), (285.74, -245.69), (282.70, -234.90),
         (277.11, -226.59), (269.77, -220.42), (263.04, -217.69))
_COUNTS = (9, 8, 9, 9, 8, 8, 7, 6)
# The two recessed curves follow the glass at the bottom of the existing drum.
# Ends are trimmed before the north and south return walls, and before the door.
_WN = ((184.2187,-246.5066), (183.0211,-246.8096), (181.8536,-247.1736),
       (180.7233,-247.5963), (179.6373,-248.0752), (178.6022,-248.6072),
       (177.6245,-249.1892), (176.7101,-249.8174), (175.8647,-250.4881),
       (175.0935,-251.1971), (174.4013,-251.9399), (173.7923,-252.7122),
       (173.2702,-253.5090), (172.8384,-254.3255), (172.7000,-254.6628))
_WS = ((172.7381,-260.7411), (172.8275,-260.9508), (173.2568,-261.7137),
       (173.7763,-262.4456), (174.3829,-263.1422), (175.0729,-263.7990),
       (175.8419,-264.4121), (176.6853,-264.9776), (177.5978,-265.4921),
       (178.5739,-265.9524), (179.6074,-266.3556), (180.6920,-266.6993),
       (181.8212,-266.9814), (182.9877,-267.2000), (184.1846,-267.3540))


class _Finish:
    def __init__(self):
        def m(title, color, rough=.6, metal=.0, grain=0.):
            return mat(_PREFIX + title, color, rough, metal, grain=grain)
        self.light = m('暖白细砂构件', 'e2e2d9', .68, grain=13.)
        self.soffit = m('廊底灰白板', 'b6bbb5', .74)
        self.sand = m('米灰花岗石', 'b2aba0', .73, grain=19.)
        self.pearl = m('浅色柱面', 'e7dfd2', .60, grain=18.)
        self.plinth = m('细凿柱脚石', '91847e', .75, grain=16.)
        self.frame = m('深青阳极铝框', '354949', .33, .48)
        self.edge = m('素铝压边', '98a8a4', .34, .52)
        self.shadow = m('石板暗缝', '393f40', .74)
        self.glass = tuple(m('东翼青玻璃' + key, c, .19, .36)
                           for key,c in zip('甲乙丙丁', ('355854','42655f','4b6964','536e66')))
        self.reflection = m('上悬扇青玻璃', '66847f', .17, .43)
        self.transom = m('深绿横窗玻璃', '2c4c4a', .235, .30)
        self.west = tuple(m('西厅深青玻璃' + key,c,.18,.43)
                          for key,c in zip('甲乙丙',('365253','415e5e','486665')))
        self.brown = tuple(m('檐下烟褐玻璃' + key,c,.185,.39)
                           for key,c in zip('甲乙丙',('534448','493e42','51474d')))
        self.silver = m('不锈钢扣件', 'c7c8c3', .23, .7)
        self.band = m('深色层间板', '3f5150', .43, .29)
        self.tile = m('浅褐陶砖', 'ac9076', .71, grain=14.)
        self.stone = m('窗间浅褐石', 'c7b49c', .77, grain=10.)
        self.court = m('庭院暗绿玻璃', '254b3d', .21, .32)
        self.court_light = m('庭院透绿玻璃', '3e6953', .20, .32)
        self.inner = m('梯段深色轮廓', '243b34', .56)


class _Wall:
    """Local x runs along the elevation, d points out of the building."""
    def __init__(self, g, a, b):
        self.g, self.a = g, a
        self.L = math.dist(a,b)
        ux,uy = ((b[i]-a[i])/self.L for i in (0,1))
        self.u, self.n = (ux,uy), (uy,-ux)
        self.angle = atan2(uy,ux)

    def p(self,x,d,z):
        return (self.a[0]+self.u[0]*x+self.n[0]*d,
                self.a[1]+self.u[1]*x+self.n[1]*d,z)

    def block(self,x0,x1,d0,d1,z0,z1,m):
        self.g.box(self.p((x0+x1)*.5,(d0+d1)*.5,z0),x1-x0,d1-d0,z1-z0,self.angle,m)

    def edge(self,a,b,w,h,m):
        self.g.beam(self.p(*a),self.p(*b),w,h,m)

    def sheet(self,x0,x1,d0,d1,z0,z1,m):
        # The inner leaf and its returns are already part of the parent frame.
        self.g.face((self.p(x0,d0,z0),self.p(x1,d0,z0),
                     self.p(x1,d1,z1),self.p(x0,d1,z1)),m)


def _offsets(path):
    normals=[]
    for a,b in zip(path,path[1:]):
        length=math.dist(a,b)
        normals.append(((b[1]-a[1])/length,(a[0]-b[0])/length))
    miters=[normals[0]]
    for a,b in zip(normals,normals[1:]):
        scale=1.+a[0]*b[0]+a[1]*b[1]
        miters.append(((a[0]+b[0])/scale,(a[1]+b[1])/scale))
    return miters+[normals[-1]]


def _ribbon(g,path,section,m,faces=None):
    """A single swept, end-capped profile with true mitres at every fold."""
    rings=[[(a[0]+d*n[0],a[1]+d*n[1],z) for d,z in section]
           for a,n in zip(path,_offsets(path))]
    g.face(rings[0],m)
    g.face(rings[-1][::-1],m)
    for r,s in zip(rings,rings[1:]):
        for i in range(len(section)):
            k=(i+1)%len(section)
            g.face((r[i],s[i],s[k],r[k]),faces.get(i,m) if faces else m)


def _sweep(g,path,d0,d1,z0,z1,m,under=None):
    _ribbon(g,path,((d0,z0),(d1,z0),(d1,z1),(d0,z1)),m,{0:under} if under else None)


def _pillar(g,base,profile,n=24):
    # Profile entries describe the finish up to the following ring.
    x,y=base
    circles=[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)] for z,r,_ in profile]
    # Existing slab supplies the bottom contact skin.
    g.face(circles[-1],profile[-1][2])
    for row,p,q in zip(profile,circles,circles[1:]):
        for i in range(n):
            j=(i+1)%n
            g.face((p[i],p[j],q[j],q[i]),row[2])


def _west_entry(g,m):
    # The canopy soffit is at +3.080 and the existing arced apron at +0.239.
    # No edge, tread or letter in the central door group is moved or overlaid.
    for side in (-1,1):
        profile=[(.239,.531,m.plinth),(.429,.531,m.plinth),(.450,.499,m.shadow),
                 (.469,.499,m.pearl)]
        for z in (1.302,2.146,2.987):
            profile.extend(((z,.499,m.shadow),(z+.012,.499,m.pearl)))
        profile.extend(((3.045,.499,m.edge),(3.0799,.508,m.edge)))
        _pillar(g,(171.98,-257.69+side*3.932),profile)
    # Close the jamb from the recessed glazing to the front of the original portal.
    q=_Wall(g,(172.06,-257.69),(172.06,-258.69))
    for sign in (-1,1):
        x=sign*2.857
        q.block(x-.089,x+.089,-.393,.724,.2392,3.078,m.edge)
        q.block(x-.076,x+.076,.7245,.760,.274,3.063,m.light)
    q.block(-2.87,2.87,.761,.813,3.005,3.079,m.edge)
    # Photographs support cream piers, warm smoked point glazing and curved steps.
    # Keep the actual step geometry intact; use the inner wall only.
    for path in (_WN,_WS):
        _sweep(g,path,.002,.089,.23915,.403,m.plinth)
        _sweep(g,path,.0002,.059,.4035,3.078,m.shadow)
        _sweep(g,path,.060,.097,2.962,3.079,m.frame)
        for j,(a,b) in enumerate(zip(path,path[1:])):
            p=_Wall(g,a,b)
            for k,(z,h) in enumerate(((.408,1.346),(1.359,2.367),(2.380,2.953))):
                p.block(.008,p.L-.008,.0595,.081,z,h,m.brown[(j//2+k)%3])
            # Four stainless caps around each corner of adjacent panels.
            for x in (.087,p.L-.087):
                for z in (1.282,1.423,2.303,2.444):
                    g.tube(p.p(x,.0811,z),p.p(x,.099,z),.023,m.silver,5)


def _drum():
    # Ellipse fitted to 41 roof-edge vertices of the existing west wing.
    # Omit the first end at the north wing wall and the joint at the south wing.
    t=.115
    u=(cos(t),sin(t))
    return [(187.90-18.15*sin(i*pi/40)*u[0]-11.90*cos(i*pi/40)*u[1],
             -256.70-18.15*sin(i*pi/40)*u[1]+11.90*cos(i*pi/40)*u[0])
            for i in range(1,40)]


def _west_glazing(g,m):
    # Two original, differently divided exterior grids stand at 0.060 and up to
    # 0.122 from the glass. Enclose both inside ONE consistent curtain skin.
    path=_drum()
    _sweep(g,path,.061,.221,3.109,3.332,m.soffit,m.sand)
    _sweep(g,path,.124,.205,3.3323,3.525,m.band)
    _sweep(g,path,.134,.205,7.100,7.467,m.band)
    _sweep(g,path,.2054,.245,7.171,7.212,m.edge)
    _ribbon(g,path,((.068,11.171),(.264,11.171),(.300,11.204),
                    (.300,11.288),(.261,11.313),(.068,11.313)),m.edge,{0:m.soffit})
    _sweep(g,path,.062,.234,11.314,11.552,m.soffit)
    # One mullion on the radial bisector, not two intersecting end posts.
    for j,((x,y),n) in enumerate(zip(path,_offsets(path))):
        for lo,hi in ((3.5255,7.0995),(7.4675,11.1695)):
            g.box((x+.211*n[0],y+.211*n[1],lo),.054,.054,hi-lo,atan2(n[0],-n[1]),m.frame)
    for j,(a,b) in enumerate(zip(path,path[1:])):
        p=_Wall(g,a,b)
        for k,(lo,hi) in enumerate(((3.5255,7.0995),(7.4675,11.1695))):
            tone=(j//3 + (1 if j in (6,16,17,31) else 0) + k)%3
            p.block(.004,p.L-.004,.145,.179,lo,hi,m.west[tone])
            for z in (lo+.865,lo+2.413):
                p.block(.031,p.L-.031,.1794,.217,z,z+.039,m.frame)
            p.sheet(.042,p.L-.042,.1797,.1797,lo+.012,lo+.863,m.transom)
    for a,b,at in ((path[0],path[1],0),(path[-2],path[-1],1)):
        p=_Wall(g,a,b)
        x=p.L*at
        for lo,hi in ((3.526,7.099),(7.468,11.145)):
            p.block(x-.029,x+.029,.124,.143,lo,hi,m.frame)


def _prism(g,plan,z0,z1,side,cap):
    bottom=[(x,y,z0) for x,y in plan]
    top=[(x,y,z1) for x,y in plan]
    g.face(top,cap)
    g.face(bottom[::-1],cap)
    # R11 supplies both end skins. The two halves meet along an open joint.
    for i in (1,3):
        b=(i+1)%4
        g.face((bottom[i],bottom[b],top[b],top[i]),side)


def _eaves(g,m):
    # Wrap the existing 0.905 m ledge with a single folded nose. The soffit
    # closes the open underside on the three raised floor edges, including
    # the outside of each change in bearing. No faceted sawtooth ends.
    for z in (5.0,9.87,14.74):
        _ribbon(g,_EAST,((.975,z-.001),(1.109,z-.001),(1.155,z+.033),
                         (1.155,z+.457),(1.113,z+.491),(.975,z+.491)),m.light,
                {0:m.soffit,1:m.sand,3:m.soffit})
        _sweep(g,_EAST,.9053,1.114,z+.4914,z+.530,m.frame)
        _sweep(g,_EAST,.897,1.168,z+.5303,z+.575,m.soffit)
        # Fill the actual triangular void between perpendicular end cuts.
        # Inner white posts stay within d=.637. Cap only the exposed outer
        # cheek, leaving a continuous recess behind it.
        for j,v in enumerate(_EAST[1:-1],1):
            pre=_Wall(g,_EAST[j-1],v)
            post=_Wall(g,v,_EAST[j+1])
            n=_offsets(_EAST)[j]
            def edge_loop(d):
                return (pre.p(pre.L,d,0)[:2],(v[0]+d*n[0],v[1]+d*n[1]),post.p(0,d,0)[:2])
            # Profile the mitre with two quadrilateral solids. Each returns
            # to the adjacent cross-cut while the .905 m fascia remains intact.
            lower=edge_loop(.663)
            upper=edge_loop(.9047)
            for k in range(2):
                plan=[lower[k],upper[k],upper[k+1],lower[k+1]]
                _prism(g,plan,z+.0003,z+.5296,m.light,m.soffit)
        # The entry uprights end just inside the first raised edge. Split the
        # inner reveal above the two uprights, leaving the lettering untouched.
        for j,(a,b) in enumerate(zip(_EAST,_EAST[1:])):
            p=_Wall(g,a,b)
            spans=[(0.,p.L)]
            if j==2 and z<6:
                h=p.L/2
                spans=[(0.,h-3.565),(h-3.158,h+3.158),(h+3.565,p.L)]
            for lo,hi in spans:
                p.block(lo,hi,.652,.9745,z-.054,z-.0012,m.soffit)
    # Ground plinth leaves the full east landing, stairs and ramp undisturbed.
    for j,(a,b) in enumerate(zip(_EAST,_EAST[1:])):
        p=_Wall(g,a,b)
        parts=[(0.,p.L)] if j!=2 else [(0.,p.L/2-3.95),(p.L/2+3.95,p.L)]
        for x0,x1 in parts:
            p.block(x0,x1,.9053,.971,.247,.685,m.sand)
            p.block(x0,x1,.9053,.998,.698,.767,m.soffit)
    # Slightly projecting top return is independent of the slim original rail.
    _ribbon(g,_EAST,((.236,20.302),(1.05,20.302),(1.147,20.363),
                     (1.147,20.475),(.240,20.475)),m.light,{0:m.soffit,1:m.sand})
    _sweep(g,_EAST,.253,1.158,20.476,20.516,m.edge)


def _east_panes(g,m):
    # Read from the three 3.31 m-high green ribbons. The existing white
    # posts do not lie on a common normal, so the new fins stay inside them.
    bands=((1.,4.31),(5.88,9.19),(10.76,14.07))
    for j,(a,b) in enumerate(zip(_EAST,_EAST[1:])):
        p=_Wall(g,a,b)
        n=_COUNTS[j]
        pitch=p.L/n
        for row,(base,head) in enumerate(bands):
            low=base+1.16
            z=head-.749
            # The lower door opening is wider than the five missing panes.
            # Stay off its walls and its canopy supports, retaining the two end lights.
            skip=(row==0 and j==2)
            for k in range(n):
                if skip and 1<=k<=7:continue
                mid=(k+.5)*pitch
                x0=mid-.5*pitch+(.15 if k==0 else .071)
                x1=mid+.5*pitch-(.15 if k==n-1 else .071)
                shade=(j*3+row*2+k//2+(k in (1,5)))%4
                # Retain old back glazing, projecting a lighter upper daylight
                # panel and a darker lower fixed light in the same measured bay.
                p.block(x0,x1,.3703,.400,base+.045,low-.009,m.glass[shade//2])
                p.block(x0,x1,.3703,.400,low+.065,z-.022,m.glass[shade])
                p.block(x0,x1,.3703,.426,z-.021,z+.039,m.frame)
                # Pairs of short top-hung lights. Sparse, alternating openings
                # follow the shared sill; no new openings through the wall.
                swung=((j+row*3+k//2)%5==0 and not skip and 0<k<n-1)
                if swung:
                    x0+=.062
                    x1-=.062
                    # The backlight sits behind the two angled side rebates.
                    p.block(x0,x1,.3703,.404,z+.048,head-.039,m.transom)
                    for x in (x0+.016,x1-.016):
                        p.edge((x,.556,z+.078),(x,.465,head-.058),.029,.025,m.edge)
                    p.block(x0+.001,x1-.001,.539,.569,z+.041,z+.075,m.edge)
                    p.block(x0+.002,x0+.064,.4043,.484,head-.0557,head-.0397,m.frame)
                    p.sheet(x0+.031,x1-.031,.556,.465,z+.079,head-.058,m.reflection)
                else:
                    p.block(x0,x1,.3703,.412,z+.042,head-.032,m.glass[(shade+1)%4])
                # Existing central flat strips only occupy the centerline. A
                # deep continuous central pressure plate gives them a return.
                p.block(mid-.020,mid+.020,.4432,.479,base+.034,z-.023,m.frame)
            for k in range(n+1):
                if skip or k in (0,n):continue
                # Open joint between the two halves of a window group.
                x=pitch*k
                p.block(x-.030,x+.030,.3213 if row else .2763,.426,base+.039,head-.032,m.frame)
            if not skip:
                # Fine sill and shading reveal just behind the broad white edge.
                p.block(.147,p.L-.147,.4433,.459,base-.017,base+.033,m.edge)
        # A wider true return at the external corner closes the old open
        # vertical seam, preserving the faceted plan and the rib spacing.
        if j:
            q=_offsets(_EAST)[j]
            x,y=a
            for z0,z1 in ((.826,4.9457),(5.631,9.8156),(10.501,14.6856),(15.371,18.423)):
                g.box((x+.738*q[0],y+.738*q[1],z0),.163,.122,z1-z0,atan2(q[0],-q[1]),m.light)
            # Four end bearings tie the bisecting cover into the two wings.
            for zz in (.77045,5.57545,10.44545,15.31545):
                h=.055
                g.box((x+.816*q[0],y+.816*q[1],zz),.424,.305,h,
                      atan2(q[0],-q[1]),m.soffit)
        # Upper staggered cap ties the top row to its own grid.
        for k in range(n//2):
            x=p.L*(k+0.5)/(n//2)
            p.block(x-.046,x+.046,.2428,1.028,20.179,20.3018,m.soffit)


def _notch(g,m):
    # South-east recess. The retained porch tops out at +4.066 m. The two
    # oblique walls, shallow ribs and pipe along its axis remain as built.
    p=_Wall(g,(248.02,-283.22),(255.05,-278.45))
    mid=p.L/2.
    # Grey return panels backed by the original end wall. Two reveals turn the
    # narrow walk into the depth of the recess; vertical joints are left open.
    for sign in (-1.,1.):
        x=mid+sign*3.168
        p.block(x-.276,x+.276,.0873,.997,4.093,20.421,m.tile)
        p.block(x-.272,x+.272,.998,1.052,4.103,20.414,m.shadow)
        for i in range(20):
            z=4.108+i*.815
            p.block(x-.257,x+.257,1.053,1.118,z,z+.795,
                    m.stone if i%5 else m.sand)
    # The return turns through the recessed notch. The four narrow glazed
    # landings are a scale interpretation; campus access is unchanged.
    for row in range(4):
        base=4.111+row*4.09
        p.block(mid-2.883,mid+2.883,.2313,.536,base,base+4.074,m.shadow)
        p.block(mid-2.885,mid+2.885,.5363,1.128,base,base+.172,m.soffit)
        p.block(mid-2.885,mid+2.885,.5363,.573,base+.176,base+.724,m.band)
        p.block(mid-2.885,mid+2.885,.5733,.612,base+.725,base+.804,m.edge)
        p.block(mid-2.884,mid+2.884,.5363,.716,base+3.764,base+4.074,m.band)
        p.block(mid-2.884,mid+2.884,.7163,1.066,base+3.836,base+4.054,m.sand)
        for k in range(6):
            x=mid+(k-2.5)*.954
            p.block(x-.451,x+.451,.537,.579,base+.805,base+3.083,
                    m.glass[(k//2+row)%3])
            p.block(x-.451,x+.451,.5363,.577,base+3.151,base+3.761,m.transom)
        p.block(mid-2.862,mid+2.862,.5363,.618,base+3.087,base+3.149,m.frame)
        for k in range(7):
            x=mid+(k-3)*.954
            p.block(x-.023,x+.023,.6183,.681,base+.721,base+3.762,m.frame)
        for k in (-1,1):
            x=mid+k*.954
            p.block(x-.028,x+.028,.7163,1.109,base+.1725,base+3.835,m.soffit)
    # The end return of the arc was a bare recess with hairline marks
    # detached from its backing. Cap the narrow wall in warm masonry panels.
    # A slim set-back at the centre preserves the existing vertical pipe.
    turn=_Wall(g,(255.05,-278.45),_EAST[0])
    for left,right,count in ((1.18,3.762,2),(3.92,7.497,3)):
        for k in range(count):
            x0=left+k*(right-left)/count
            x1=left+(k+1)*(right-left)/count-.018
            turn.block(x0,x1,.0874,.164,4.095,20.417,m.sand)
            for j in range(10):
                z=4.096+j*1.633
                turn.block(x0,x1,.1644,.262,z,z+1.608,
                           m.stone if j%5 else m.tile)
    # Keep the model sign exactly as it is. These ribs sit on the existing
    # roof, inside the two side piers and behind the fascia.
    for k in range(8):
        x=mid+(k-3.5)*.920
        p.block(x-.041,x+.041,.317,5.286,3.9111,4.057,m.soffit)
        if k<7:
            p.block(x+.044,x+.876,.322,5.28,3.9113,3.942,m.glass[3])


def _court(g,m):
    # The existing courtyard stair window is centred 5.37 m west of the
    # midpoint. Its face is at +.855 and its old mullion backs at +.9475.
    p=_Wall(g,(187.33,-235.5),(220.47,-235.1))
    x=p.L*.5-5.37
    for row in range(5):
        z=.486+row*4.006
        for k in range(4):
            c=x+(k-1.5)*1.335
            for j in (0,1):
                zl=z+.006+j*1.916
                p.block(c-.606,c+.606,.8552,.888,zl,zl+1.826,
                        m.court_light if (k+row+j)%3==0 else m.court)
        p.block(x-2.614,x+2.614,.9479,1.021,z+1.834,z+1.920,m.inner)
        # A switchback stair glimpsed through the green glass. Interrupt
        # the silhouette at each vertical bar and at the half landing.
        for k in range(4):
            c=x+(k-1.5)*1.335
            a=z+.125+.425*k
            b=z+3.652-.425*k
            p.edge((c-.583,.907,a),(c+.583,.907,a+.381),.035,.097,m.inner)
            p.edge((c-.583,.907,b),(c+.583,.907,b-.381),.035,.097,m.inner)
        for k in (-2,2):
            c=x+k*1.335
            p.block(c-.034,c+.034,.9479,1.028,z+.004,z+3.761,m.frame)
    # Adjacent openings retain the original wall, panes and sill. Only the
    # central reveals receive the deeper, warm masonry cheeks from the photo.
    for u0,u1 in ((4.462,7.185),(15.210,17.933),(19.348,20.960),(22.375,25.098)):
        for k in range(5):
            z=1.333+4.09*k
            for s in (-1,1):
                x0=(u0-.216 if s<0 else u1+.156)
                p.block(x0,x0+.059,.0828,.411,z-.028,z+1.978,m.tile)
            p.block(u0-.216,u1+.216,.2314,.416,z+1.9785,z+2.153,m.stone)
            p.block(u0-.092,u1+.092,.3135,.404,z+1.837,z+1.9780,m.frame)
    # The first bay in the historic photo is a short horizontal opening. The
    # raised sill is confined to the low courtyard-facing light.
    p.block(19.253,21.055,.3078,.414,1.301,2.319,m.tile)
    p.block(19.253,21.055,.317,.476,2.3195,2.372,m.stone)


def decorate(s):
    existing=s.collection.children.get(_COLLECTION)
    if existing:
        if existing.get('完成'):
            return existing
        raise RuntimeError('人文楼独立集合已占用')
    c=col(s,_COLLECTION)
    palette=_Finish()
    count=0
    batches=[]
    for label,fn in (('东弧折角与白色挑梁',_eaves),
                     ('东翼三层幕墙与开启扇',_east_panes),
                     ('东南凹廊与雨棚',_notch),
                     ('西厅圆柱与点支玻璃',_west_entry),
                     ('西侧五号弧窗及檐口',_west_glazing),
                     ('庭院梯窗与砖墙进深',_court)):
        g=Craft()
        fn(g,palette)
        count+=len(g.f)
        batches.append((label,g))
    for label,g in batches:
        g.save(c,_PREFIX+label,_NOTE)
    c['说明']=_NOTE
    c['新增三角面']=count
    c['完成']=True
    return c
