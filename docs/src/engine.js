/* WebGL 2 renderer. Data access lives in loader.js. */
const $=id=>document.getElementById(id);
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const rad=d=>d*Math.PI/180;
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
const mix=(a,b,v)=>a+(b-a)*v;
const len=v=>Math.hypot(...v);
function norm(v){const m=Math.max(len(v),1e-9);return v.map(k=>k/m);}
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const waitFrame=()=>new Promise(done=>requestAnimationFrame(()=>done()));
const DAYLIGHT=[
    {az:-137,alt:38,tone:[.99,.858,.676],ambient:[.394,.467,.545],haze:[.752,.824,.887],dusk:0},
    {az:-39,alt:24,tone:[1.185,.88,.616],ambient:[.43,.465,.519],haze:[.862,.836,.788],dusk:.19},
    {az:-162,alt:11.6,tone:[1.249,.697,.284],ambient:[.321,.306,.34],haze:[.94,.747,.548],dusk:1}
];
function viewCamera(cam,aspect,mirror=false){
    const sy=1/Math.tan(rad(cam.fov)*.5),sx=sy/aspect;
    const s=Math.sin(cam.yaw),c=Math.cos(cam.yaw),v=Math.sin(cam.pitch),w=Math.cos(cam.pitch);
    const eye=[cam.x,cam.y,mirror?.064-cam.z:cam.z];
    const R=[c,-s,0],U=[-v*s,-v*c,(mirror?-1:1)*w],F=[w*s,w*c,(mirror?-1:1)*v];
    const near=clamp((cam.z-26)*.016,.105,3.8),far=1920;
    const projection=[sx,sy,(far+near)/(far-near),-2*far*near/(far-near)];
    // clip.y = dot(U,v)*sy - rise*clip.w. The bottom and top planes
    // inherit different coefficients of forwardV, including in the reflection.
    const rise=2*aspect*(cam.shiftY||0);
    const plane=(A,t,d=1)=>norm([d*F[0]+A[0]*t,d*F[1]+A[1]*t,d*F[2]+A[2]*t]);
    const planes=[plane(R,sx),plane(R,-sx),plane(U,sy,1-rise),plane(U,-sy,1+rise)];
    return {eye,R,U,F,projection,planes,mirror,rise,far};
}
function visible(view,x,y,z,r){
    const X=x-view.eye[0],Y=y-view.eye[1],Z=z-view.eye[2],planes=view.planes;
    for(let j=0;j<4;j++){
        const p=planes[j];
        if(X*p[0]+Y*p[1]+Z*p[2]<-r)return false;
    }
    return true;
}
function visibleBox(view,t){
    const X=t.x-view.eye[0],Y=t.y-view.eye[1],Z=t.z-view.eye[2],h=t.half;
    for(const p of view.planes){
        if(X*p[0]+Y*p[1]+Z*p[2] < -(Math.abs(p[0])*h[0]+Math.abs(p[1])*h[1]+Math.abs(p[2])*h[2]))return false;
    }
    return true;
}
function getContext(canvas){
    const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:true,stencil:false,
                     premultipliedAlpha:false,preserveDrawingBuffer:false,powerPreference:'default'});
    if(!gl)throw Error('当前浏览器没有提供 WebGL 2。请用支持 WebGL 2 的桌面浏览器打开，或浏览分镜相册。');
    return gl;
}
async function makeRenderer(canvas,notify){
    const gl=getContext(canvas);
    const meta=JSON.parse(source('scene')), plants=JSON.parse(source('plantsJSON'));
    let debug=gl.getExtension('WEBGL_debug_renderer_info');
    let vendor=debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):'';
    const software=/swiftshader|llvmpipe|microsoft basic render|software raster/i.test(vendor);
    const MAXTEX=gl.getParameter(gl.MAX_TEXTURE_SIZE);
    const MAXBUF=gl.getParameter(gl.MAX_RENDERBUFFER_SIZE);
    const MAXDIM=Math.min(MAXTEX,MAXBUF);
    const anis=gl.getExtension('EXT_texture_filter_anisotropic');
    let width=0,height=0,stage,mirror,shadowNear,shadowFar,shadowParams=null,lastMirror='';
    let sun,light,sR,sU,phase=0,quality=1,profile,clockTime=0;
    let inFlight=null;
    function ready(){
        if(!inFlight)return true;
        if(gl.clientWaitSync(inFlight,0,0)===gl.TIMEOUT_EXPIRED)return false;
        gl.deleteSync(inFlight);inFlight=null;return true;
    }
    const blank=gl.createVertexArray();
    const compile=(type,code)=>{
        const sh=gl.createShader(type);
        gl.shaderSource(sh,code);gl.compileShader(sh);
        if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)){
            let msg=gl.getShaderInfoLog(sh);console.error(msg,code);
            throw Error('图形着色器编译失败。'+msg);
        }
        return sh;
    };
    function program(v,f){
        const o=gl.createProgram();
        const vs=compile(gl.VERTEX_SHADER,v),fs=compile(gl.FRAGMENT_SHADER,f);
        gl.attachShader(o,vs);gl.attachShader(o,fs);gl.linkProgram(o);
        gl.deleteShader(vs);gl.deleteShader(fs);
        if(!gl.getProgramParameter(o,gl.LINK_STATUS))throw Error('图形管线初始化失败。'+gl.getProgramInfoLog(o));
        let u={};
        for(let i=gl.getProgramParameter(o,gl.ACTIVE_UNIFORMS)-1;i>=0;i--){
            const key=gl.getActiveUniform(o,i).name;u[key]=gl.getUniformLocation(o,key);
        }
        return {o,u};
    }
    notify(12,'初始化天空与日光');
    const programs={
        surface:program(solidVertex(false),solidFragment(false)),
        facade:program(solidVertex(true),solidFragment(true)),
        shadow:program(SOLID_SHADOW,NO_COLOR),
        prop:program(PROP_VERTEX,solidFragment(false)),propShadow:program(PROP_VERTEX,NO_COLOR),
        sky:program(QUAD,SKY_FS),water:program(WATER_VS,WATER_FS),
        leaf:program(plantVertex(false,false),plantFragment(false,false)),
        leafShadow:program(plantVertex(false,true),plantFragment(false,true)),
        crown:program(plantVertex(true,false),plantFragment(true,false)),
        crownShadow:program(plantVertex(true,true),plantFragment(true,true)),
        post:program(QUAD,POST)
    };
    let u;
    function use(p){gl.useProgram(p.o);u=p.u;}
    function int(k,v){if(u[k])gl.uniform1i(u[k],v);}
    function f(k,v){if(u[k])gl.uniform1f(u[k],v);}
    function v2(k,a,b){if(u[k])gl.uniform2f(u[k],a,b);}
    function v3(k,v){if(u[k])gl.uniform3fv(u[k],v);}
    function v4(k,v){if(u[k])gl.uniform4fv(u[k],v);}
    function sample(k,slot,tex){
        if(!u[k])return;
        gl.activeTexture(gl.TEXTURE0+slot);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(u[k],slot);
    }
    function texProps(s,t,mag,min){
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,s);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,t);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,mag);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,min);
    }
    function imageTexture(img,repeatX=false,repeatY=false,sharp=1){
        const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
        texProps(repeatX?gl.REPEAT:gl.CLAMP_TO_EDGE,repeatY?gl.REPEAT:gl.CLAMP_TO_EDGE,gl.LINEAR,gl.LINEAR_MIPMAP_LINEAR);
        if(sharp>1&&anis)gl.texParameterf(gl.TEXTURE_2D,anis.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(sharp,gl.getParameter(anis.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);
        return t;
    }
    function cameraTarget(w,h,onlyDepth=false){
        const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
        let color=null;
        if(!onlyDepth){
            color=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,color);
            texProps(gl.CLAMP_TO_EDGE,gl.CLAMP_TO_EDGE,gl.LINEAR,gl.LINEAR);
            gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,w,h);
            gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,color,0);
        }else{gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);}
        const depth=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,depth);
        let flt=onlyDepth?gl.LINEAR:gl.NEAREST;
        texProps(gl.CLAMP_TO_EDGE,gl.CLAMP_TO_EDGE,flt,flt);
        gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,w,h);
        if(onlyDepth){
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
        }
        gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
        if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('画面缓冲区不可用。请关闭占用显存的其它页面后重试。');
        gl.bindFramebuffer(gl.FRAMEBUFFER,null);
        return {fb,w,h,depth,color};
    }
    function destroy(t){
        if(!t)return;
        gl.deleteFramebuffer(t.fb);gl.deleteTexture(t.depth);if(t.color)gl.deleteTexture(t.color);
    }
    function bind(t){
        gl.bindFramebuffer(gl.FRAMEBUFFER,t?t.fb:null);
        gl.viewport(0,0,t?t.w:width,t?t.h:height);
    }
    function buffer(data,spec){
        const vao=gl.createVertexArray();gl.bindVertexArray(vao);
        const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
        for(const [n,size,type,norm,stride,off] of spec){
            gl.enableVertexAttribArray(n);gl.vertexAttribPointer(n,size,type,norm,stride,off);
        }
        return vao;
    }
    notify(18,'整理秋色与立面贴图');
    const textures={};
    for(const [key,rx,ry,sharp] of [['sky',true,false,1],['grain',true,true,1],['facade',false,false,4],['trees',false,false,2],['contact'],['ground',false,false,4]]){
        const img=await picture(key);
        textures[key]=imageTexture(img,rx,ry,sharp);
    }
    if(meta.format!==12||meta.materials.length!==meta.properties.length)throw Error('R12 材质表不完整');
    const palette=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,palette);
    texProps(gl.CLAMP_TO_EDGE,gl.CLAMP_TO_EDGE,gl.NEAREST,gl.NEAREST);
    // Two texels per material. Fixed row width works even on the minimum
    // WebGL 2 texture limit with all 65536 valid material indices.
    const stride=1024,rows=Math.ceil(meta.materials.length/(stride*4));
    const texels=new Uint8Array(stride*rows*8);
    texels.set(meta.materials);texels.set(meta.properties,rows*stride*4);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,stride,2*rows,0,gl.RGBA,gl.UNSIGNED_BYTE,texels);
    const letterBytes=await unpack('letters'),info=meta.letters;
    if(letterBytes.byteLength!==info.vertices*16+info.indices*4)throw Error('字牌索引缺失');
    const letterVAO=buffer(new Float32Array(letterBytes,0,info.vertices*4),[[0,4,gl.FLOAT,false,16,0]]);
    const letterEBO=gl.createBuffer();
    gl.bindVertexArray(letterVAO);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,letterEBO);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(letterBytes,info.vertices*16),gl.STATIC_DRAW);
    const letters=info.chunks.map(([first,num,x,y,z,hx,hy,hz])=>({first,num,x,y,z,half:[hx,hy,hz]}));
    gl.bindVertexArray(null);
    const surf=await unpack('surfaces');
    const signVAO=buffer(new Float32Array(surf,0,meta.signs*10),[
        [0,3,gl.FLOAT,false,40,0],[1,2,gl.FLOAT,false,40,12],[2,4,gl.FLOAT,false,40,20],[3,1,gl.FLOAT,false,40,36]
    ]);
    const waterData=new Float32Array(surf,meta.signs*40);
    const waterVAO=buffer(waterData,[[0,3,gl.FLOAT,false,12,0]]);
    const waterBoxes=[];
    for(let i=0;i<waterData.length;i+=9){
        let x=(waterData[i]+waterData[i+3]+waterData[i+6])/3;
        let y=(waterData[i+1]+waterData[i+4]+waterData[i+7])/3;
        let r=0;
        for(let j=i;j<i+9;j+=3)r=Math.max(r,Math.hypot(waterData[j]-x,waterData[j+1]-y));
        waterBoxes.push({x,y,r});
    }
    const lod=[];
    let packedCount=0;
    for(let k=0;k<meta.chunks.length;k++){
        notify(27+9*k,['展开全校建筑','读取河道与道路','还原窗框和挑檐','布置栏杆与步道','还原近景构件'][k]);
        const raw=new Uint16Array(await unpack('level'+k));
        const [n,indexCount]=meta.buffers[k];
        if(raw.length!==n*4+indexCount)throw Error('场景数据长度异常，请检查 HTML 是否完整。');
        const verts=new Uint16Array(n*4);
        packedCount+=indexCount/3;
        for(let col=0;col<4;col++){
            let last=0;
            for(let i=0,j=col*n;i<n;++i)verts[i*4+col]=last=(last+raw[j+i])&65535;
        }
        const vao=buffer(verts,[[0,4,gl.UNSIGNED_SHORT,false,8,0]]);
        const vbo=gl.getParameter(gl.ARRAY_BUFFER_BINDING);
        const ebo=gl.createBuffer(),idx=raw.subarray(n*4);
        for(let i=1;i<idx.length;i++)idx[i]+=idx[i-1];
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ebo);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);
        let tiles=meta.chunks[k].map(a=>{
            const center=[(a[8]+a[11])/200,(a[9]+a[12])/200,(a[10]+a[13])/200];
            const radius=Math.hypot(a[11]-a[8],a[12]-a[9],a[13]-a[10])*.005;
            return {first:a[0],num:a[1],base:a.slice(2,5),scale:a.slice(5,8),x:center[0],y:center[1],z:center[2],
                r:radius,kind:a[14],offset:a[15]*8,half:[(a[11]-a[8])*.005,(a[12]-a[9])*.005,(a[13]-a[10])*.005]};
        });
        lod.push({vao,tiles,vbo});
    }
    notify(70,'还原楼门、车篮与停车带');
    const props=JSON.parse(source('propsJSON'));
    const propDelta=new Uint16Array(await unpack('props'));
    const propData=new Int16Array(propDelta.length);
    for(let k=0,n=propDelta.length/4;k<4;k++){
        for(let i=0,v=0;i<n;i++)propData[i*4+k]=v=(v+propDelta[k*n+i])&65535;
    }
    const propVAO=buffer(propData,[[0,4,gl.SHORT,false,8,0]]);
    const poses=new Float32Array(await unpack('poses'));
    const matrices=gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER,matrices);
    gl.bufferData(gl.ARRAY_BUFFER,poses.byteLength,gl.DYNAMIC_DRAW);
    for(let k=0;k<4;k++){
        gl.enableVertexAttribArray(k+4);
        gl.vertexAttribPointer(k+4,k===3?2:4,gl.FLOAT,false,56,k*16);
        gl.vertexAttribDivisor(k+4,1);
    }
    const bins=props.models.map(m=>({...m,count:0}));
    for(let i=0;i<poses.length;i+=18)bins[poses[i]].count++;
    for(const m of bins)m.groups=m.lods.map(([start,size])=>({start,size,used:0,data:new Float32Array(m.count*14)}));
    function drawProps(view,pass){
        const depth=!!pass,ref=view?.mirror;
        if(depth&&pass.far)return;
        const center=depth?pass.origin:view.eye;
        const near=depth?[0,0,60]:ref?[0,0,74]:profile.cycles;
        const lamps=depth?[0,0,119]:ref?[0,0,157]:[18,58,257];
        for(const m of bins)for(const g of m.groups)g.used=0;
        for(let i=0;i<poses.length;i+=18){
            const model=bins[poses[i]],lamp=model.kind==='lamp',old=model.kind==='cycle';
            const ranges=lamp?lamps:near;
            const x=poses[i+1],y=poses[i+2],z=poses[i+3]+(lamp?3.:.56);
            const d=(x-center[0])**2+(y-center[1])**2+(z-center[2])**2;
            if(d>ranges[2]**2||(!depth&&!visible(view,x,y,z,lamp?3.38:1.27)))continue;
            const level=d<(ranges[0]*(old?.57:1))**2?0:d<ranges[1]**2?1:2;
            const g=model.groups[level];if(!g.size)continue;
            const j=g.used++*14;
            for(let k=0;k<14;k++)g.data[j+k]=poses[i+k+4];
        }
        gl.bindVertexArray(propVAO);gl.bindBuffer(gl.ARRAY_BUFFER,matrices);
        use(depth?programs.propShadow:programs.prop);
        int('depthOnly',depth?1:0);
        if(depth){applyShadow(pass);sample('palette',6,palette);}
        else{
            applyLight(view);sample('groundMap',4,textures.ground);
            sample('contact',5,textures.contact);sample('palette',6,palette);
        }
        for(const m of bins){
            for(const g of m.groups){
                if(!g.used)continue;
                f('units',m.scale);
                gl.bufferSubData(gl.ARRAY_BUFFER,0,g.data,0,g.used*14);
                gl.drawArraysInstanced(gl.TRIANGLES,g.start,g.size,g.used);
                counts.calls++;counts.faces+=g.used*g.size/3;
                if(!depth&&!ref){counts.linked+=g.used;counts.propFaces+=g.used*g.size/3;}
            }
        }
    }
    notify(75,'让乔木、芦苇和草甸落位');
    const vegetationVAO=buffer(new Int16Array(await unpack('plantGeo')),[
        [0,4,gl.SHORT,false,12,0],[1,4,gl.UNSIGNED_BYTE,true,12,8]
    ]);
    const crownsVAO=gl.createVertexArray();
    const vegetation=new Float32Array(await unpack('instances'));
    const instances=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,instances);
    gl.bufferData(gl.ARRAY_BUFFER,vegetation.byteLength,gl.DYNAMIC_DRAW);
    function instanceAttributes(vao){
        gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,instances);
        for(const i of [4,5]){
            gl.enableVertexAttribArray(i);
            gl.vertexAttribPointer(i,4,gl.FLOAT,false,32,(i-4)*16);
            gl.vertexAttribDivisor(i,1);
        }
    }
    instanceAttributes(vegetationVAO);instanceAttributes(crownsVAO);
    const grouped=[];
    for(const model of plants.models){
        for(const [first,count] of model.meshes)grouped.push({first,count,n:0,data:new Float32Array(model.count*8)});
    }
    const cards={n:0,data:new Float32Array(vegetation.length)};
    const counts={faces:0,calls:0,trees:0,sprites:0,draws:0};
    function stats(){return {software,vendor,faces:packedCount+meta.signs/3+meta.water/3+info.indices/3,signs:info.indices/3,trees:plants.trees,
        plants:plants.count-plants.trees,bikes:props.bikes,lamps:props.lamps,width,height,...{frame:{...counts}}};}
    function applyLight(view){
        v3('eye',view.eye);v3('rightV',view.R);v3('upV',view.U);
        v3('forwardV',view.F);v4('projection',view.projection);
        f('rise',view.rise);f('detailEnd',0);f('letterBias',0);
        f('invLogFar',1/Math.log2(1+view.far));
        v3('sun',sun);v3('sunTone',light.tone);v3('ambient',light.ambient);v3('haze',light.haze);
        f('dusk',light.dusk);int('phase',phase);int('mirrored',view.mirror?1:0);
        sample('sky',0,textures.sky);sample('grain',1,textures.grain);
        sample('nearShadow',2,shadowNear.depth);sample('farShadow',3,shadowFar.depth);
        v3('sR',sR);v3('sU',sU);
        v3('localOrigin',shadowParams.origin);v3('farOrigin',[144,0,0]);
        f('localSize',shadowParams.extent);f('farSize',1100);
        f('nearPixel',1/shadowNear.w);f('farPixel',1/shadowFar.w);
        int('shadows',profile.far?2:1);
    }
    function applyShadow(pass){
        v3('originShadow',pass.origin);v3('sR',sR);v3('sU',sU);v3('sL',sun);f('extent',pass.extent);
    }
    function paint(vao,num,start=0){
        gl.bindVertexArray(vao);gl.drawArrays(gl.TRIANGLES,start,num);
        counts.faces+=num/3;counts.calls++;
    }
    function solids(view,pass){
        const depth=!!pass,far=depth&&pass.far,mirrored=!depth&&view.mirror;
        if(depth){
            use(programs.shadow);applyShadow(pass);
        }else{
            use(programs.surface);applyLight(view);
            sample('groundMap',4,textures.ground);sample('contact',5,textures.contact);
            sample('palette',6,palette);
        }
        const eye=depth?pass.origin:view.eye;
        const ranges=depth?(far?[2300]:profile.shadowLevels):(mirrored?profile.reflectLevels:profile.levels);
        for(let k=0;k<ranges.length;k++){
            const level=lod[k];gl.bindVertexArray(level.vao);gl.bindBuffer(gl.ARRAY_BUFFER,level.vbo);
            const range=ranges[k];
            if(!depth)f('detailEnd',k>0?range:0);
            for(const t of level.tiles){
                if(depth&&((t.kind===2||t.kind===3)||t.z+t.half[2]<.32))continue;
                if(mirrored&&((t.kind===2||t.kind===3)||t.z+t.half[2]<.055))continue;
                if(!depth&&!visibleBox(view,t))continue;
                const dx=Math.max(0,Math.abs(eye[0]-t.x)-t.half[0]);
                const dy=Math.max(0,Math.abs(eye[1]-t.y)-t.half[1]);
                const dz=Math.max(0,Math.abs(eye[2]-t.z)-t.half[2]);
                let maxRange=t.kind==2&&!depth?profile.city:range;
                if(dx*dx+dy*dy+dz*dz>maxRange*maxRange)continue;
                v3('offset',t.base);v3('quantum',t.scale);
                gl.vertexAttribPointer(0,4,gl.UNSIGNED_SHORT,false,8,t.offset);
                gl.drawElements(gl.TRIANGLES,t.num,gl.UNSIGNED_SHORT,t.first*2);
                counts.faces+=t.num/3;counts.calls++;
            }
        }
        if(!depth){
            // Exact world-space float positions, culled by the building range.
            // No near/far glyph substitution or temporal blending of lettering.
            v3('offset',[0,0,0]);v3('quantum',[1,1,1]);f('detailEnd',0);f('letterBias',1);
            gl.bindVertexArray(letterVAO);
            for(const chunk of letters){
                if(!visibleBox(view,chunk))continue;
                const d=Math.hypot(Math.max(0,Math.abs(eye[0]-chunk.x)-chunk.half[0]),
                    Math.max(0,Math.abs(eye[1]-chunk.y)-chunk.half[1]),
                    Math.max(0,Math.abs(eye[2]-chunk.z)-chunk.half[2]));
                if(d>ranges[0])continue;
                gl.drawElements(gl.TRIANGLES,chunk.num,gl.UNSIGNED_INT,chunk.first*4);
                counts.faces+=chunk.num/3;counts.calls++;counts.letters+=chunk.num/3;
            }
            use(programs.facade);applyLight(view);sample('facade',7,textures.facade);
            sample('groundMap',4,textures.ground);sample('contact',5,textures.contact);
            paint(signVAO,meta.signs);
        }
    }

    function grow(view,pass){
        const depth=!!pass,far=depth&&pass.far,ref=!depth&&view.mirror;
        const center=depth?pass.origin:view.eye;
        const dist=far?[0,0,1590,0,0,0]:depth?profile.shadowTrees:ref?profile.refTrees:profile.plants;
        const visibleRadius=dist[2]*dist[2];
        cards.n=0;
        for(const g of grouped)g.n=0;
        for(let i=0;i<vegetation.length;i+=8){
            const k=vegetation[i],bush=k>=12;
            const x=vegetation[i+1],y=vegetation[i+2],z=vegetation[i+3],h=vegetation[i+6];
            let a=x-center[0],b=y-center[1],c=z+h*.50-center[2];
            const d=a*a+b*b+c*c;
            if(d>(bush?dist[5]*dist[5]:visibleRadius))continue;
            if(!depth&&!visible(view,x,y,z+h*.5,h*.86+1.44))continue;
            const n=bush?3:0;
            const lod=d<dist[n]*dist[n]?0:d<dist[n+1]*dist[n+1]?1:2;
            const g=lod==2?cards:grouped[k*2+lod];
            const j=g.n*8;const data=g.data;
            data[j]=x;data[j+1]=y;data[j+2]=z;data[j+3]=vegetation[i+7];
            data[j+4]=vegetation[i+4];data[j+5]=vegetation[i+5];data[j+6]=h;data[j+7]=k;
            g.n++;
        }
        function instancesDraw(g,isCard){
            if(!g.n)return;
            gl.bindBuffer(gl.ARRAY_BUFFER,instances);
            gl.bufferSubData(gl.ARRAY_BUFFER,0,g.data,0,g.n*8);
            gl.drawArraysInstanced(gl.TRIANGLES,isCard?0:g.first,isCard?6:g.count,g.n);
            counts.faces+=(isCard?2:g.count/3)*g.n;
            counts.calls++;
            if(isCard)counts.sprites+=g.n;else counts.trees+=g.n;
        }
        if(!far){
            use(depth?programs.leafShadow:programs.leaf);
            if(depth)applyShadow(pass);else applyLight(view);
            f('wind',clockTime*.95);
            gl.bindVertexArray(vegetationVAO);
            for(const g of grouped)instancesDraw(g,false);
        }
        if(cards.n){
            use(depth?programs.crownShadow:programs.crown);
            if(depth)applyShadow(pass);else applyLight(view);
            v3('lightFace',depth?sun:view.F.map(n=>-n));
            sample('botany',7,textures.trees);
            gl.bindVertexArray(crownsVAO);instancesDraw(cards,true);
        }
    }
    function shadows(pass,t){
        bind(t);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.04,1.1);
        solids(null,pass);drawProps(null,pass);grow(null,pass);
        gl.disable(gl.POLYGON_OFFSET_FILL);
    }
    function updateShadows(cam,changed){
        const snap=quality==0?30:24;
        const reach=cam.z>72?3:17;
        const origin=[Math.round((cam.x+Math.sin(cam.yaw)*reach)/snap)*snap,
                      Math.round((cam.y+Math.cos(cam.yaw)*reach)/snap)*snap,5];
        const extent=profile.radius;
        if(!shadowNear||profile.nearRes!=shadowNear.w){
            destroy(shadowNear);shadowNear=cameraTarget(profile.nearRes,profile.nearRes,true);changed=true;
        }
        if(!shadowFar||profile.farRes!=shadowFar.w){
            destroy(shadowFar);shadowFar=cameraTarget(profile.farRes,profile.farRes,true);changed=true;
        }
        if(changed&&profile.far)shadows({origin:[144,0,0],extent:1100,far:true},shadowFar);
        if(changed||!shadowParams||origin[0]!=shadowParams.origin[0]||origin[1]!=shadowParams.origin[1]){
            shadowParams={origin,extent,far:false};shadows(shadowParams,shadowNear);
        }
    }
    function prepareSize(q){
        const maxPixels=profile.pixels;
        const ratio=Math.min(devicePixelRatio||1,profile.dpr,Math.sqrt(maxPixels/(innerWidth*innerHeight)),MAXDIM/Math.max(innerWidth,innerHeight));
        const w=Math.max(4,Math.round(innerWidth*ratio)),h=Math.max(4,Math.round(innerHeight*ratio));
        const mw=Math.max(4,Math.round(w*profile.reflect)),mh=Math.max(4,Math.round(h*profile.reflect));
        if(w!=width||h!=height){
            canvas.width=width=w;canvas.height=height=h;
            destroy(stage);stage=cameraTarget(w,h);lastMirror='';
        }
        if(!mirror||mw!=mirror.w||mh!=mirror.h){
            destroy(mirror);mirror=cameraTarget(mw,mh);lastMirror='';
        }
    }
    function viewRender(view,target){
        bind(target);gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.disable(gl.DEPTH_TEST);use(programs.sky);applyLight(view);
        paint(blank,3);gl.enable(gl.DEPTH_TEST);
        solids(view);drawProps(view);grow(view);
    }
    const settings=[
        {levels:[1240,183,102,69,25],city:453,plants:[12,34,742,2,13,72],radius:75,nearRes:1024,farRes:4,far:false,
         shadowTrees:[0,24,181,0,0,0],shadowLevels:[156,68],reflectLevels:[218],refTrees:[0,0,284,0,0,25],
         pixels:1180000,dpr:1,reflect:.285,grade:1},
        {levels:[1445,328,157,109,40],city:721,plants:[24,60,975,6,23,126],radius:92,nearRes:2048,farRes:2048,far:true,
         shadowTrees:[0,55,192,0,0,43],shadowLevels:[186,122,79],reflectLevels:[425,107],refTrees:[0,20,498,0,0,45],
         pixels:2380000,dpr:1.5,reflect:.43,grade:2},
        {levels:[1710,496,261,163,83],city:1246,plants:[39,88,1337,11,34,181],radius:96,nearRes:3072,farRes:3072,far:true,
         shadowTrees:[14,85,212,0,14,68],shadowLevels:[194,159,122,61],reflectLevels:[688,188,84],refTrees:[9,36,725,0,10,70],
         pixels:5650000,dpr:2,reflect:.61,grade:2}
    ];
    let oldQ=-1,oldPhase=-1,oldAz=null,oldAlt=null;
    function draw(cam,q,day,time,fast=false,shot=null){
        counts.letters=counts.faces=counts.calls=counts.trees=counts.sprites=counts.propFaces=counts.linked=0;
        const azimuth=shot?.az??DAYLIGHT[day].az,elevation=shot?.el??DAYLIGHT[day].alt;
        const changed=day!==oldPhase||oldQ!==q||oldAz!==azimuth||oldAlt!==elevation;
        phase=day;light=DAYLIGHT[day];quality=q;
        profile={...settings[q],cycles:[[11,30,86],[17,47,128],[25,74,173]][q]};
        const slow=software&&q===0;
        if(slow){
            profile.cycles=fast?[6,13,46]:[11,25,76];
            profile.pixels=fast?235000:675000;
            profile.nearRes=768;profile.levels=[940,174,98,63,27];
            profile.city=210;profile.plants=[fast?6:12,fast?17:31,555,1,12,62];
            profile.shadowTrees=[0,0,160,0,0,0];profile.shadowLevels=[153];profile.grade=fast?0:1;
        }
        const opticalReach=clamp((cam.lens||32)/32,1,1.75);
        profile.levels=profile.levels.map((d,i)=>i?d*opticalReach:d);
        profile.nearRes=Math.min(profile.nearRes,MAXDIM);profile.farRes=Math.min(profile.farRes,MAXDIM);
        clockTime=time;
        const alt=rad(elevation),az=rad(azimuth);
        sun=[Math.cos(az)*Math.cos(alt),Math.sin(az)*Math.cos(alt),Math.sin(alt)];
        sR=norm([-sun[1],sun[0],0]);sU=cross(sun,sR);
        prepareSize(q);
        updateShadows(cam,changed);
        const main=viewCamera(cam,width/height);
        let reflect=false;
        if(cam.z<280&&cam.pitch<.75&&(!(fast&&slow)||shot)){
            for(const {x,y,r} of waterBoxes){
                if(Math.hypot(cam.x-x,cam.y-y)<r+(q===2?284:184)&&visible(main,x,y,.04,r)){reflect=true;break;}
            }
        }
        if(reflect){
            const key=[cam.x,cam.y,cam.z,cam.yaw,cam.pitch,cam.fov,main.rise,q,phase,width,height,azimuth,elevation].join(',');
            if(key!==lastMirror||changed){
                viewRender(viewCamera(cam,width/height,true),mirror);lastMirror=key;
            }
        }
        viewRender(main,stage);
        use(programs.water);applyLight(main);
        v2('resolution',width,height);int('hasMirror',reflect?1:0);f('time',clockTime);
        sample('reflection',6,mirror.color);
        paint(waterVAO,meta.water);
        bind(null);use(programs.post);
        gl.disable(gl.DEPTH_TEST);
        sample('litScene',0,stage.color);sample('depthImage',1,stage.depth);
        v2('invSize',1/width,1/height);v4('projection',main.projection);
        f('rise',main.rise);f('logFar',Math.log2(1+main.far));
        v3('optics',[cam.lens||0,cam.focus||0,cam.iris||0]);
        f('dusk',light.dusk);int('grade',profile.grade);
        paint(blank,3);
        gl.bindVertexArray(null);
        oldPhase=day;oldQ=q;oldAz=azimuth;oldAlt=elevation;
        counts.draws++;counts.mirror=reflect;counts.rise=main.rise;
        counts.mirrorRise=reflect?main.rise:null;counts.quality=q;
        if(inFlight)gl.deleteSync(inFlight);
        inFlight=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);gl.flush();
        return reflect;
    }
    notify(90,'准备阴影和倒影');
    return {draw,ready,stats,software,error:()=>gl.getError()};
}
