/* Shared shading for the Minhang exterior. Positions, sunlight and water all use Blender axes. */
const HEADER=`#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
`;
const CAMERA=`
uniform vec3 eye, rightV, upV, forwardV;
uniform vec4 projection;
uniform float rise,invLogFar;
vec4 projected(vec3 p){
  vec3 v=p-eye;
  float z=dot(v,forwardV);
  vec4 clip=vec4(dot(v,rightV)*projection.x,dot(v,upV)*projection.y,z*projection.z+projection.w,z);
  clip.y-=rise*clip.w;
  return clip;
}
// Use eye-space logarithmic depth in every scene color pass. Shadow maps
// remain linear in their own orthographic light coordinates.
float surfaceDepth(vec3 delta,float offsetMetres){
    float z=max(.0001,dot(delta,forwardV)-offsetMetres);
    return log2(1.+z)*invLogFar;
}
`;
const SUN=`
uniform vec3 sun,sunTone,ambient,haze;
uniform float dusk;
uniform int phase;
uniform sampler2D sky;
vec3 skyColor(vec3 dir){
    float az=atan(dir.y,dir.x)-atan(sun.y,sun.x);
    float t=asin(clamp(dir.z,-1.,1.))*0.63661977;
    // Match the bright source in the hemisphere to the shadow vector.
    float factor=phase==0 ? .42222 : (phase==1 ? .26667 : .12889);
    t=clamp(t,0.,1.);
    t=(t<factor)? t/(factor+.0001)* (phase==0?.532:(phase==1?.129:.068)):
       mix(phase==0?.532:(phase==1?.129:.068),1.,(t-factor)/(1.-factor));
    vec2 uv=vec2(.5-az*.159154943,(float(phase)+clamp(1.-t,.004,.996))/3.);
    vec3 s=textureLod(sky,uv,0.).rgb;
    float spec=max(dot(dir,sun),0.);
    float glow=pow(spec,38.)*.14+pow(spec,620.)*.27;
    float disc=smoothstep(.999938,.999974,spec);
    vec3 rgb=mix(s,haze,1.-smoothstep(-.05,.078,dir.z));
    rgb+=glow*sunTone*vec3(1.,.89,.69);
    return mix(rgb,vec3(1.12,1.075,.943),disc);
}
vec3 mist(vec3 color, vec3 delta){
    float d=length(delta);
    float a=1.-exp(-max(0.,d-9.)*(.00099+.00059*dusk));
    a=max(a,smoothstep(1020.,1750.,d));
    return mix(color,haze,clamp(a,0.,1.));
}
`;
const SHADOW_VERTEX=`
uniform vec3 originShadow, sR, sU, sL;
uniform float extent;
vec4 toShadow(vec3 p){
    vec3 v=p-originShadow;
    return vec4(dot(v,sR)/extent,dot(v,sU)/extent,-dot(v,sL)/(extent*1.8+70.),1.);
}
`;
const SHADOW=`
uniform highp sampler2DShadow nearShadow, farShadow;
uniform vec3 localOrigin,farOrigin,sR,sU;
uniform float localSize,farSize,nearPixel,farPixel;
uniform int shadows;
vec3 depthUVW(vec3 v,float extent){
    return vec3(dot(v,sR)/extent,dot(v,sU)/extent,-dot(v,sun)/(extent*1.8+70.))*.5+.5;
}
float insideMap(vec3 c){return 1.-smoothstep(.415,.495,max(abs(c.x-.5),abs(c.y-.5)));}
float solar(vec3 p, vec3 n){
    if(shadows==0)return 1.;
    float theta=abs(dot(n,sun));
    float slope=sqrt(max(0.,1.-theta*theta));
    float normalBias=1.72*slope+.64;
    vec3 local=depthUVW(p-localOrigin+n*localSize*nearPixel*normalBias,localSize);
    float mixIn=insideMap(local);
    float v=1.;
    if(shadows==2&&mixIn<1.){
        vec3 fd=depthUVW(p-farOrigin+n*farSize*farPixel*normalBias,farSize);
        fd.z-=farPixel*(.46+.45*slope);
        v=mix(1.,texture(farShadow,fd),insideMap(fd));
    }
    if(mixIn>.001){
        local.z-=nearPixel*(.25+.38*slope);
        vec2 off=vec2(.74,.31)*nearPixel;
        float f=texture(nearShadow,vec3(local.xy+off.xy,local.z));
        f+=texture(nearShadow,vec3(local.xy-off.xy,local.z));
        f+=texture(nearShadow,vec3(local.xy+vec2(-off.y,off.x),local.z));
        f+=texture(nearShadow,vec3(local.xy+vec2(off.y,-off.x),local.z));
        v=mix(v,.25*f,mixIn);
    }
    return v;
}
`;
const QUAD=HEADER+`
out vec2 coord;
void main(){
    vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
    coord=p*.5+.5;
    gl_Position=vec4(p,0.,1.);
}
`;
const SKY_FS=HEADER+CAMERA+SUN+`
in vec2 coord;
out vec4 outColor;
void main(){
    vec2 q=(coord*2.-1.+vec2(0.,rise))/projection.xy;
    vec3 ray=normalize(forwardV+rightV*q.x+upV*q.y);
    outColor=vec4(skyColor(ray),1.);
}
`;
const OBJECTS=`
layout(location=0) in vec4 coords;
uniform vec3 offset, quantum;
vec3 position(){return coords.xyz*quantum+offset;}
`;
const SOLID_SHADOW=HEADER+OBJECTS+SHADOW_VERTEX+`
void main(){ gl_Position=toShadow(position()); }
`;
const NO_COLOR=HEADER+`
void main(){}
`;
const MATERIAL_READ=`
uniform highp sampler2D palette;
void readSurface(int mid,out vec4 color,out vec4 traits){
    ivec2 uv=ivec2(mid & 1023,mid >> 10);
    color=texelFetch(palette,uv,0);
    traits=texelFetch(palette,uv+ivec2(0,textureSize(palette,0).y/2),0);
}
`;
const PROP_VERTEX=HEADER+CAMERA+SHADOW_VERTEX+`
    layout(location=0) in vec4 coords;
    layout(location=4) in vec4 modelX;
    layout(location=5) in vec4 modelY;
    layout(location=6) in vec4 modelZ;
    layout(location=7) in vec2 paint;
    `+MATERIAL_READ+`
    uniform float units;
    uniform int depthOnly;
    out vec3 relative;
    flat out vec4 appearance;
    flat out vec4 finish;
    void main(){
        vec4 local=vec4(coords.xyz*units,1.);
        vec3 p=vec3(dot(local,modelX),dot(local,modelY),dot(local,modelZ));
        relative=p-eye;
        gl_Position=depthOnly==1?toShadow(p):projected(p);
        float mat=abs(coords.w-paint.x)<.45 ? paint.y:coords.w;
        readSurface(int(mat+.5),appearance,finish);
    }`;
function solidVertex(sign){
    return HEADER+CAMERA+(sign?`
    layout(location=0) in vec3 pos;
    layout(location=1) in vec2 inputUV;
    layout(location=2) in vec4 area;
    layout(location=3) in float tile;
    out vec2 texUV;
    flat out vec4 bounds;
    flat out float tiled;
    vec3 position(){return pos;}
    `:OBJECTS+`
    `+MATERIAL_READ+`
    `)+`
    out vec3 relative;
    flat out vec4 appearance;
    flat out vec4 finish;
    void main(){
        vec3 p=position();
        gl_Position=projected(p);
        relative=p-eye;
    `+(sign?`
        appearance=vec4(1.,1.,1.,10./255.);finish=vec4(.5,0.,.69,0.);
        texUV=inputUV; bounds=area; tiled=tile;
    `:`
        readSurface(int(coords.w+.5),appearance,finish);
    `)+`}
    `;
}
function solidFragment(sign){
return HEADER+CAMERA+SUN+SHADOW+(sign?`
    in vec2 texUV;
    flat in vec4 bounds;
    flat in float tiled;
    uniform sampler2D facade;
`:'')+`
in vec3 relative;
flat in vec4 appearance;
flat in vec4 finish;
uniform float detailEnd,letterBias;
uniform sampler2D groundMap,grain,contact;
uniform int mirrored;
out vec4 outColor;
float grid(vec2 uv){
    vec2 fw=fwidth(uv);
    vec2 v=abs(fract(uv+.5)-.5);
    vec2 p=1.-smoothstep(vec2(.002),vec2(.009)+fw*.79,v);
    p*=min(vec2(1.),.015/max(fw,vec2(.0001)));
    return max(p.x,p.y);
}
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
    vec3 p=relative+eye;
    vec3 n=normalize(cross(dFdx(relative),dFdy(relative)));
    // The water camera flips the screen's handedness.
    if(mirrored==1)n=-n;
    if(mirrored==1 && p.z<.055)discard;
    float dist=length(relative);
    vec3 ray=relative/max(.001,dist);
    int t=int(appearance.a*255.+.5);
    vec3 color=appearance.rgb;
    // Each triangle uses its flat integer material index. Glass is fully
    // opaque, untinted by opacity maps, frames, or window-grid overlays.
    float offsetM=max(finish.b*(255./128.),letterBias*1.52)*.001;
    gl_FragDepth=surfaceDepth(relative,offsetM);
    float coverage=1.;
    if(detailEnd>0. && t!=6 && t!=11){
        coverage=1.-smoothstep(.78*detailEnd,detailEnd,dist);
    }
    vec2 worldUV=vec2((p.x+710.)/1720.,(860.-p.y)/1720.);
    vec2 aoUV=vec2((p.x+672.)/1632.,(816.-p.y)/1632.);
    vec2 flatUV=abs(n.z)>.6?p.xy:vec2(dot(p.xy,normalize(vec2(-n.y,n.x))),p.z);
    float fade=1.-smoothstep(75.,315.,dist);
    float roadStone=0.;
    if(t==1){
        vec3 q=texture(groundMap,worldUV).rgb;
        float isGrass=smoothstep(.012,.082,q.g-q.r);
        float isPath=smoothstep(.49,.69,q.r);
        roadStone=(1.-isGrass)*isPath;
        color=mix(mix(vec3(.306,.32,.336),vec3(.737,.713,.659),isPath),vec3(.429,.517,.27)*(q.g/.70),isGrass);
    }
    float occ=1.;
    if(p.z<.56 && n.z>.4){
        occ=1.-.43*texture(contact,aoUV).r;
    }
    float dotS=max(dot(sun,n),0.);
    float visibility=dotS>0. || t==6 ? solar(p,n) : 1.;
    vec3 noise=texture(grain,flatUV*.18).rgb-.5;
    vec3 macroTone=texture(grain,flatUV*.023+.39).rgb-.5;
    if(t==1||t==3){
        float moss=t==3?1.:smoothstep(.015,.065,color.g-color.r);
        vec3 field=texture(grain,flatUV*.0067).rgb-.5;
        color+=vec3(.113,.101,.056)*moss*field.g;
        color+=vec3(.078,.079,.035)*moss*macroTone.g;
        color*=1.+(noise.g*.26+noise.r*.38)*(.49+.51*moss)+macroTone.r*.18;
    }else if(t==5){
        color*=1.+noise.r*.33+noise.g*.16+macroTone.g*.061;
    }else if(t==8){
        color*=1.+texture(grain,vec2(flatUV.x*.07,flatUV.y*.51)).g*.31-.155;
    }else if(t!=6){
        color*=1.+noise.r*.12+macroTone.g*.064+noise.g*.06;
    }
    if(t==4||roadStone>.1){
        vec2 proj=mat2(.951,-.309,.309,.951)*flatUV;
        float seam=grid(proj/vec2(1.11,.558));
        float stain=hash(floor(proj/vec2(1.11,.558)))-.5;
        float w=t==4?1.:roadStone*.55;
        color*=1.+w*fade*(stain*.083-seam*.25);
    }
    `+(sign?`
    vec2 uv=vec2(texUV.x,1.-texUV.y);
    if(tiled>.5)uv=fract(uv);
    vec4 sampleColor=texture(facade,bounds.xy+uv*bounds.zw);
    if(sampleColor.a<.38)discard;
    color=sampleColor.rgb;
    `:'')+`
    float hemisphere=.74+.26*max(n.z,0.);
    vec3 diffuse=sqrt(ambient*hemisphere+sunTone*dotS*visibility);
    vec3 lit=color*diffuse*occ;
    if(coverage<1. && hash(floor(gl_FragCoord.xy))>=coverage)discard;
    if(t==6){
        vec3 r=reflect(ray,n);
        float edge=pow(1.-max(dot(-ray,n),0.),3.2);
        float rough=clamp(finish.r,.08,.95);
        float tinted=clamp(color.b-color.r+.45,.25,.78);
        r.xy+=vec2(macroTone.g,noise.g)*.016*fade;
        float tilt=r.z;
        vec3 glass=skyColor(r)*vec3(.71,.84,.909);
        float panorama=texture(grain,vec2(r.x*.39+r.y*.42+p.x*.0008,.049+p.y*.0039)).g;
        float bound=.055+panorama*.105+macroTone.g*.043;
        vec3 reflected=mix(vec3(.196,.24,.202)+panorama*vec3(.085,.133,.119),glass,smoothstep(bound-.037,bound+.007,tilt));
        float refl=clamp(.36+.49*edge-.12*rough,.20,.83);
        lit=mix(color*vec3(.823,.902,.94),reflected,refl);
        lit+=sunTone*pow(max(dot(r,sun),0.),mix(510.,95.,rough))*(.79-.45*rough);
        lit*=.85+.15*visibility;
        lit+=vec3(.035,.022,.009)*dusk*(1.-tinted);
    }else if(t==11){
        lit=mix(lit,vec3(.96,.96,.91),.45);
    }else if(t==7){
        lit=mix(lit,vec3(1.,.859,.59),.51+.46*dusk);
    }else{
        vec3 halfV=normalize(sun-ray);
        float exponent=mix(120.,14.,finish.r);
        float spec=pow(max(dot(n,halfV),0.),t==9?exponent:29.);
        lit+=sunTone*visibility*spec*(t==9?mix(.13,.44,finish.g):.049);
    }
    lit*=mix(.88,1.,smoothstep(0.,.97,p.z))+.105*max(n.z,0.);
    outColor=vec4(mist(lit,relative),1.);
}
`;
}

function plantVertex(card,depth){
    // Instanced xyz + azimuth, nonuniform scale + species index.
    return HEADER+CAMERA+(depth?SHADOW_VERTEX:'')+`
    layout(location=4) in vec4 root;
    layout(location=5) in vec4 scales;
    uniform vec3 lightFace;
    uniform float wind;
    out vec3 relative;
    out float shade;
    `+(card?`
    out vec2 atlasUV;
    out vec3 softNormal;
    `:`
    layout(location=0) in vec4 geometry;
    layout(location=1) in vec4 color;
    out vec3 leafColor;
    flat out float leaf;
    `)+`
    void main(){
        vec3 p=root.xyz;
        float theta=root.w;
        float random=fract(12.37*sin(dot(root.xy,vec2(72.41,17.81))));
        shade=.891+random*.199;
        `+(card?`
        vec3 view=normalize(lightFace);
        vec2 uv=vec2((gl_VertexID==1||gl_VertexID==2||gl_VertexID==4)?1.:0.,
                     (gl_VertexID==2||gl_VertexID==4||gl_VertexID==5)?1.:0.);
        vec2 c=uv-.5;
        vec3 s=scales.xyz;
        vec3 center=p+vec3(0.,0.,s.z*.528);
        float top=step(.742,abs(view.z));
        vec3 rt=normalize(vec3(-view.y,view.x,0.)+vec3(.00001,0.,0.));
        vec3 uu=normalize(cross(view,rt));
        float width=(s.x+s.y)*.5;
        p=center+(rt*c.x*width+uu*c.y*mix(s.z,width,top))*1.45;
        float index=scales.w;
        atlasUV=(vec2(mod(index,4.),floor(index*.25)+4.*top)+vec2(uv.x,1.-uv.y))/vec2(4.,8.);
        softNormal=normalize(view*.38+rt*c.x*2.+uu*c.y*2.+vec3(0.,0.,.38));
        shade*=1.+.29*c.y;
        `:`
        vec3 v=geometry.xyz/18000.;
        vec3 delta=v*scales.xyz;
        float co=cos(theta);float si=sin(theta);
        delta.xy=mat2(co,si,-si,co)*delta.xy;
        leaf=step(1.5,geometry.w);
        float phase=wind+root.x*.71-root.y*.59;
        float sway=sin(phase+delta.x*1.49+delta.y*1.25)*.008+sin(phase*.518+delta.z*.6)*.011;
        delta.x+=sway*leaf*clamp(v.z+.19,.12,1.);
        p+=delta;
        leafColor=color.rgb;
        `)+`
        relative=p-eye;
        gl_Position=`+(depth?'toShadow(p)':'projected(p)')+`;
    }
    `;
}
function plantFragment(card,depth){
    if(depth) return card?HEADER+`
    in vec2 atlasUV;uniform sampler2D botany;
    void main(){ if(texture(botany,atlasUV).a<.37) discard; }
    `:NO_COLOR;
    return HEADER+CAMERA+SUN+SHADOW+`
    in vec3 relative;
    in float shade;
    uniform int mirrored;
    out vec4 outColor;
    `+(card?`
    in vec2 atlasUV;in vec3 softNormal;
    uniform sampler2D botany;
    `:`
    in vec3 leafColor;
    flat in float leaf;
    `)+`
    void main(){
        vec3 p=eye+relative;
        if(mirrored==1&&p.z<.04)discard;
        `+(card?`
        vec4 sampleColor=texture(botany,atlasUV);
        if(sampleColor.a<.34)discard;
        vec3 n=normalize(softNormal);
        float lf=.9;
        vec3 base=sampleColor.rgb;
        `:`
        vec3 n=normalize(cross(dFdx(relative),dFdy(relative)));
        float lf=leaf;
        vec3 base=leafColor;
        `)+`
        float ca=dot(n,sun);
        float sunlight=mix(max(0.,ca),.21+abs(ca)*.74,lf);
        float sh=solar(p,n);
        vec3 light=sqrt(ambient*(.76+lf*.244)+sunTone*sunlight*mix(sh,1.,.13*lf));
        vec3 color=base*light*shade;
        color+=vec3(.112,.093,.012)*lf*sh*pow(max(0.,dot(normalize(relative),sun)),4.);
        gl_FragDepth=surfaceDepth(relative,0.);
        outColor=vec4(mist(color,relative),1.);
    }
    `;
}
const WATER_VS=HEADER+CAMERA+`
layout(location=0) in vec3 pos;
out vec3 relative;
void main(){relative=pos-eye;gl_Position=projected(pos);}
`;
const WATER_FS=HEADER+CAMERA+SUN+SHADOW+`
uniform sampler2D reflection,grain;
uniform vec2 resolution;
uniform float time;
uniform int hasMirror;
in vec3 relative;
out vec4 outColor;
void main(){
    vec3 ray=normalize(relative);vec3 p=relative+eye;
    float dist=length(relative);
    vec2 w=mat2(.80,-.60,.60,.80)*p.xy;
    float t=time*.011;
    vec2 wave=vec2(texture(grain,w*.091+vec2(t,t)).b,
                   texture(grain,w.yx*.058+vec2(t*.41,-t)).b)-.5;
    wave+=vec2(texture(grain,p.xy*.019+vec2(0.,t*.19)).b,
               texture(grain,p.yx*.022+vec2(t*.41,0.)).b)-.5;
    wave+=.072*sin(p.xy*vec2(2.78,3.27)+time*.86);
    vec3 n=normalize(vec3(wave*vec2(.156,.104),1.));
    vec2 uv=gl_FragCoord.xy/resolution;
    float scale=(.018+.032/(1.+dist*.038))*(1.-smoothstep(160.,380.,dist));
    // The mirror camera and the water surface already have identical rise.
    // Texture coordinates are in the main framebuffer, so never add it twice.
    vec2 mirrorUV=uv+wave*vec2(.74,.74*resolution.x/resolution.y)*scale;
    vec3 ref=hasMirror==1?texture(reflection,clamp(mirrorUV,.002,.998)).rgb:skyColor(reflect(ray,n));
    float fresnel=.217+.667*pow(1.-clamp(dot(-ray,n),0.,1.),3.);
    float sh=solar(p,vec3(0,0,1));
    vec3 base=mix(vec3(.077,.209,.202),vec3(.146,.339,.321),sh);
    base+=texture(grain,w*.009).g*vec3(.025,.044,.032);
    float g=max(dot(reflect(ray,n),sun),0.);
    vec3 sparkle=(pow(g,305.)*.31+pow(g,1460.)*.87)*sh*sunTone;
    vec3 color=mix(base,ref*vec3(.87,.937,.97),fresnel)+sparkle;
    gl_FragDepth=surfaceDepth(relative,0.);
    outColor=vec4(mist(color,relative*.69),1.);
}
`;
const POST=HEADER+`
in vec2 coord;
uniform sampler2D litScene,depthImage;
uniform vec2 invSize;
uniform vec4 projection;
uniform float rise,logFar;
uniform vec3 optics;
uniform int grade;
uniform float dusk;
out vec4 outColor;
float luma(vec3 c){return dot(c,vec3(.27,.62,.11));}
vec3 antialias(vec3 m){
    vec3 nw=texture(litScene,coord+invSize*vec2(-.85,.85)).rgb;
    vec3 ne=texture(litScene,coord+invSize*vec2(.85,.85)).rgb;
    vec3 sw=texture(litScene,coord+invSize*vec2(-.85,-.85)).rgb;
    vec3 se=texture(litScene,coord+invSize*vec2(.85,-.85)).rgb;
    vec4 q=vec4(luma(nw),luma(ne),luma(sw),luma(se));
    float lo=min(min(q.x,q.y),min(q.z,q.w));
    float hi=max(max(q.x,q.y),max(q.z,q.w));
    if(hi-lo<max(.036,luma(m)*.083))return m;
    vec2 dir=vec2(q.z+q.w-q.x-q.y,q.x+q.z-q.y-q.w);
    float cut=max(dot(q,vec4(.03125)),.008);
    dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+cut),-5.,5.)*invSize;
    vec3 a=.5*(texture(litScene,coord+dir/6.).rgb+texture(litScene,coord-dir/6.).rgb);
    vec3 b=a*.5+.25*(texture(litScene,coord+dir*.5).rgb+texture(litScene,coord-dir*.5).rgb);
    float l=luma(b);
    return mix(m,(l<lo||l>hi)?a:b,.82);
}
float distAt(vec2 uv){
    float t=texture(depthImage,uv).r;
    return exp2(t*logFar)-1.;
}
vec3 recover(vec2 uv){return vec3((uv*2.-1.+vec2(0.,rise))/projection.xy,1.)*distAt(uv);}
float ao(){
    vec3 p=recover(coord);
    vec3 dx=dFdx(p),dy=dFdy(p);
    if(p.z>187.)return 1.;
    vec3 n=-normalize(cross(dx,dy));
    float radius=clamp(.32+p.z*.018,.32,1.38);
    float arc=min(31.,radius*projection.y/(p.z*invSize.y*2.));
    vec2 rot=vec2(.89443,.44721);float sum=0.;
    for(int i=0;i<10;i++){
        rot=mat2(-.7364,.6765,-.6765,-.7364)*rot;
        vec2 v=coord+invSize*rot*(1.8+arc*(float(i)+1.)*.092);
        vec3 delta=recover(v)-p;
        float len=max(.0001,length(delta));
        float k=max(0.,dot(n,delta)/len-.12)*(1.-smoothstep(radius*.37,radius*1.68,len));
        sum+=k;
    }
    return clamp(1.-sum*.085,.66,1.);
}
void main(){
    vec3 c=texture(litScene,coord).rgb;
    if(grade>0)c=antialias(c);
    if(grade>1)c*=ao();
    // Image-space thin lens approximation. Match mm lens and f-stop with
    // metre-space focus. Reject foreground leaks on building and railing edges.
    if(grade>0 && optics.x>0. && optics.z>0. && optics.y>.10){
        float z=max(.105,distAt(coord)),lens=optics.x*.001;
        float diameter=lens*lens*abs(z-optics.y)/(optics.z*z*max(.001,optics.y-lens));
        float radius=clamp(.5*diameter/(.036*invSize.x),0.,grade>1?3.7:1.85);
        if(radius>.35){
            vec3 sum=c;float weight=1.;
            vec2 dir=vec2(.917,.399);
            for(int i=0;i<8;i++){
                vec2 tc=coord+dir*invSize*radius*(.41+.084*float(i));
                float d=distAt(tc);
                float w=smoothstep(.67,.95,d/z);
                sum+=w*texture(litScene,tc).rgb;weight+=w;
                dir=mat2(-.737,.676,-.676,-.737)*dir;
            }
            c=mix(c,sum/weight,smoothstep(.35,1.6,radius));
        }
    }
    // Gentle print-like shoulder and corner falloff. Leave the sky bright.
    float l=luma(c);
    c=mix(vec3(l),c,1.069+.055*dusk);
    c=c*(1.027+.05*dusk)-vec3(.013,.011,.006);
    vec2 offset=(coord-.5)*vec2(1.,.77);
    c*=1.-.132*dot(offset,offset);
    c+=.0037*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5);
    outColor=vec4(clamp(c,0.,1.),1.);
}
`;
