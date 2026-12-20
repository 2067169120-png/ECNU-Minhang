"""Blender 5.3 scene construction. X is east, Y north and Z up; dimensions are metres."""
from common import *
from math import sin,cos,pi,tau,sqrt,atan2,radians,hypot
import random,numpy as np,re
R=random.Random(1028)
def rgb(s):
 if not isinstance(s,str):return tuple(s[:3])+(1.,)
 def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 s=s.strip('#');return tuple(lin(int(s[i:i+2],16)/255.)for i in (0,2,4))+(1.,)
def color_mul(q,f):return tuple(v*f for v in q[:3])+(1.,)
def col(scene,name):
 c=D.collections.get(name)
 if not c:c=D.collections.new(name);scene.collection.children.link(c)
 return c
def node(tree,tp,x=0,y=0,label=''):
 n=tree.nodes.new(tp);n.location=(x,y)
 if label:n.name=label;n.label=label
 return n
def setv(nt,src,dst):
 if isinstance(src,bpy.types.NodeSocket):nt.links.new(src,dst)
 else:dst.default_value=src
def shader(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mix(nt,x,y,blend,a,b,fac=1.,label=''):
 n=node(nt,'ShaderNodeMix',x,y,label);n.data_type='RGBA';n.blend_type=blend;n.clamp_factor=True
 for i,v in ((0,fac),(6,a),(7,b)):setv(nt,v,n.inputs[i])
 return n.outputs[2]
def mathnode(nt,op,x,y,a,b,label=''):
 n=node(nt,'ShaderNodeMath',x,y,label);n.operation=op;setv(nt,a,n.inputs[0]);setv(nt,b,n.inputs[1]);return n.outputs[0]
def noise(nt,x,y,scale,detail=3.,rough=.56,coord=None,label=''):
 n=node(nt,'ShaderNodeTexNoise',x,y,label);n.inputs['Scale'].default_value=scale;n.inputs['Roughness'].default_value=rough;n.inputs['Detail'].default_value=detail
 if coord is None:coord=node(nt,'ShaderNodeNewGeometry',x-206,y).outputs['Position']
 setv(nt,coord,n.inputs['Vector']);return n.outputs[0]
def ramp(nt,x,y,s,a,b,lo=.25,hi=.75):
 n=node(nt,'ShaderNodeValToRGB',x,y);n.color_ramp.elements[0].position=lo;n.color_ramp.elements[1].position=hi;n.color_ramp.elements[0].color=rgb(a);n.color_ramp.elements[1].color=rgb(b);setv(nt,s,n.inputs[0]);return n.outputs[0]
def bump(nt,bs,height,distance=.003,strength=.32,x=-200,y=-230):
 n=node(nt,'ShaderNodeBump',x,y);n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=distance;setv(nt,height,n.inputs['Height']);setv(nt,n.outputs[0],bs.inputs['Normal']);return n
def base(m):
 nt=m.node_tree;nt.nodes.clear();bs=node(nt,'ShaderNodeBsdfPrincipled',140,120);out=node(nt,'ShaderNodeOutputMaterial',460,130);nt.links.new(bs.outputs[0],out.inputs['Surface']);return nt,bs
def mat(name,colour,rough=.66,metal=.0,glow=0.,grain=0.,factor=1.):
 if D.materials.get(name):return D.materials[name]
 m=D.materials.new(name);m.use_nodes=True;q=color_mul(rgb(colour),factor);m.diffuse_color=q;m.roughness=rough;m.metallic=metal;nt,bs=base(m);bs.inputs['Base Color'].default_value=q;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if glow:bs.inputs['Emission Color'].default_value=q;bs.inputs['Emission Strength'].default_value=glow
 if grain:
  v=noise(nt,-820,0,grain,3.4);a=ramp(nt,-540,140,v,color_mul(q,.62),color_mul(q,1.26));nt.links.new(a,bs.inputs[0]);bump(nt,bs,v,.018/max(.4,grain)**.48,.42)
 return m
def mkmesh(name,v,f,mi,mats,wood=0):
 v=np.ascontiguousarray(v,dtype=np.float32).reshape(-1,3);f=np.ascontiguousarray(f,dtype=np.int32).reshape(-1,3);mi=np.ascontiguousarray(mi,dtype=np.int32);me=D.meshes.new(name)
 for m in mats:me.materials.append(m)
 me.vertices.add(len(v));me.vertices.foreach_set('co',v.reshape(-1));me.loops.add(len(f)*3);me.loops.foreach_set('vertex_index',f.reshape(-1));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='int32'));me.polygons.foreach_set('material_index',mi)
 if wood:
  smooth=np.zeros(len(f),dtype=bool);smooth[:wood]=True;me.polygons.foreach_set('use_smooth',smooth)
 me.update(calc_edges=True);return me
def object3d(c,name,me):
 o=D.objects.new(name,me);c.objects.link(o);return o
def pt(base,angle,u=0,v=0,h=0):return (base[0]+cos(angle)*u-sin(angle)*v,base[1]+sin(angle)*u+cos(angle)*v,(base[2]if len(base)>2 else 0)+h)
class Craft:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.mm={}
 def face(self,vs,m):
  i=len(self.v);self.v.extend(vs);m=self.mm.setdefault(m,len(self.mm));
  for j in range(1,len(vs)-1):self.f.append((i,i+j,i+j+1));self.mi.append(m)
 def box(self,base,L,W,H,angle,m):
  j=len(self.v);self.v.extend([pt(base,angle,x*L,y*W,z*H) for z in (0,1) for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
  for a,b,c,d in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):self.f.extend([(a+j,b+j,c+j),(c+j,d+j,a+j)])
  self.mi.extend([self.mm.setdefault(m,len(self.mm))]*12)
 def beam(self,A,B,w,h,m):
  a,b=Vector(A),Vector(B);d=b-a;u=Vector((-d[1],d[0],0));
  if d.length<.0001:return
  if u.length==0:u=Vector((1,0,0))
  u=u.normalized()*(w/2.);v=d.cross(u).normalized()*(h/2.);p=[tuple(x) for end in (a,b)for x in (end-u-v,end+u-v,end+u+v,end-u+v)];j=len(self.v);self.v.extend(p)
  for k,l,r,s in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):self.f.extend([(k+j,l+j,r+j),(r+j,s+j,k+j)])
  self.mi.extend([self.mm.setdefault(m,len(self.mm))]*12)
 def tube(self,A,B,r,m,n=8,r2=None,cap=True):
  a=Vector(A);b=Vector(B);d=(b-a).normalized();u=d.orthogonal().normalized();v=d.cross(u);rx=r if r2 is None else r2;j=len(self.v);idx=self.mm.setdefault(m,len(self.mm));
  for k in range(n):
   t=k*tau/n;q=cos(t)*u+sin(t)*v;self.v.extend([tuple(a+q*r),tuple(b+q*rx)]);x=j+2*k;y=j+2*((k+1)%n);self.f.extend([(x,y,y+1),(y+1,x+1,x)]);self.mi.extend([idx,idx]);
   if cap and 0<k<n-1:self.f.extend([(j,y,x),(j+1,x+1,y+1)]);self.mi.extend([idx,idx])
 def ring(self,cen,normal,r,rr,m,n=44,cross=6):
  p=Vector(cen);d=Vector(normal).normalized();u=d.orthogonal().normalized();v=d.cross(u);idx=self.mm.setdefault(m,len(self.mm));j=len(self.v)
  for k in range(n):
   t=tau*k/n;q=u*cos(t)+v*sin(t)
   for i in range(cross):
    a=tau*i/cross;self.v.append(tuple(p+q*(r+rr*cos(a))+d*rr*sin(a)));x=j+k*cross+i;y=j+((k+1)%n)*cross+i;w=j+k*cross+(i+1)%cross;z=j+((k+1)%n)*cross+(i+1)%cross;self.f.extend([(x,y,z),(z,w,x)]);self.mi.extend([idx,idx])
 def save(self,c,name,record='依据 R7 外观和现场资料的艺术化细节，非测量数据。'):
  if not self.v:return
  me=mkmesh(name,self.v,self.f,self.mi,list(self.mm));o=object3d(c,name,me);o['说明']=record;return o
