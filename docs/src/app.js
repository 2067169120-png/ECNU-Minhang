/* Navigation and interaction. Every animation has a manual takeover path. */
let renderer,terrain,planImage,film,atlas,river;
const opticsOff={shiftY:0,lens:0,focus:0,iris:0};
const cam={x:0,y:0,z:1.66,yaw:0,pitch:0,fov:51,fly:false,...opticsOff};
const user={phase:0,quality:1,motion:true,fov:51,touch:false};
const view=$('view');
const keys=new Set();
const stick={x:0,y:0,z:0};
const EYE=1.66;
let ready=false,dirty=true,dialog=null,trip=null,planToken=0,planning=false,clean=false;
let angleDrift=0,lastTip=0,toastTimer,restoreTimer,recentMove=0,lastHud=0,lastDraw=0,lastClock=0,lastFrame=0;
let animationTime=5,fade=0,lightOverride=null,modeTip=0,drag=null,pad=null,blockedSince=0,autowalk=false;
const modeMobile=()=>matchMedia('(pointer:coarse)').matches;
const reduceMotion=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
function status(progress,message){
    showProgress(74+progress*.26,message);
}
function failure(err){
    ready=false;console.error(err);
    hideDialog();$('hud').inert=true;
    $('boot').hidden=false;$('boot').classList.add('failure');
    $('tryAgain').hidden=false;
    $('status').textContent=err?.message||'暂时无法打开三维校园。';
}
function toast(text,ms=2500){
    clearTimeout(toastTimer);
    $('toast').textContent=text;
    $('toast').hidden=clean||!text;
    toastTimer=setTimeout(()=>$('toast').hidden=true,ms);
}
function release(){
    keys.clear();stick.x=stick.y=stick.z=0;pad=drag=null;
    $('joystick').firstElementChild.style.transform='none';
}
function unlock(){if(document.pointerLockElement)document.exitPointerLock();}
function showDialog(id){
    if(dialog===id){hideDialog();return;}
    if(dialog)hideDialog();
    if(clean)toggleClean();
    release();unlock();dialog=id;
    $(id).showModal();
    $(id).scrollTop=0;
    $('toast').hidden=true;
    if(id!=='atlas')$(id).querySelector('[data-close]').focus({preventScroll:true});
    else $(id).querySelector('button[data-close]:not(.mobileOnly)').focus({preventScroll:true});
}
function hideDialog(){
    if(!dialog)return;
    $(dialog).close();dialog=null;
    release();view.focus({preventScroll:true});dirty=true;
}
function showRestore(){
    if(!clean)return;
    document.body.classList.add('reveal');
    clearTimeout(restoreTimer);
    restoreTimer=setTimeout(()=>document.body.classList.remove('reveal'),1650);
}
function toggleClean(){
    clean=!clean;
    $('hud').hidden=clean;$('restore').hidden=!clean;$('wayfinder').hidden=clean;
    $('toast').hidden=true;
    if(clean)showRestore();
    lastHud=0;dirty=true;
}
function syncOptions(){
    for(const b of document.querySelectorAll('[data-phase]'))b.setAttribute('aria-pressed',String(user.phase===+b.dataset.phase));
    for(const b of document.querySelectorAll('[data-quality]'))b.setAttribute('aria-pressed',String(user.quality===+b.dataset.quality));
    $('motion').checked=user.motion;$('touch').checked=user.touch;
    $('fov').value=user.fov;$('degrees').textContent=user.fov+'°';
    document.body.classList.toggle('touch',user.touch);
    $('qualityHint').textContent=(renderer.software?'当前浏览器使用软件绘制，建议轻量模式。':'')+
        ['缩短细节绘制距离，降低画面分辨率。','兼顾流畅度与近景树木、反射和建筑细部。','延长细节绘制距离，提升树木、倒影和阴影精度。'][user.quality];
    if(!trip||trip.type==='route')cam.fov=user.fov;dirty=true;
}
function resetOptions(){
    user.quality=renderer.software||modeMobile()||new URLSearchParams(location.search).get("quality")==="low"?0:1;user.phase=0;
    user.motion=user.quality>0&&!reduceMotion();user.touch=modeMobile();user.fov=51;
    syncOptions();
}
function applyMode(){
    $('walk').setAttribute('aria-pressed',String(!cam.fly));
    $('fly').setAttribute('aria-pressed',String(cam.fly));
    $('altControls').hidden=!cam.fly;
    stick.z=0;
    $('tip').innerHTML=cam.fly?'<kbd>W A S D</kbd> 飞行 <span>·</span> <kbd>E</kbd> 上升 <span>·</span> <kbd>Q</kbd> 下降 <span>·</span> <kbd>F</kbd> 落地':
        '<kbd>W A S D</kbd> 移动 <span>·</span> 拖动环顾 <span>·</span> <kbd>Shift</kbd> 加速 <span>·</span> <kbd>F</kbd> 切换模式';
    $('tip').style.opacity=trip?'0':'1';modeTip=performance.now()+9500;
    dirty=true;lastHud=0;
}
function locateGround(point,exact=false){
    const [x,y]=point;const floor=terrain.height(x,y);
    if(floor===null)return false;
    cam.x=x;cam.y=y;cam.fly=false;
    cam.z=exact?floor+EYE:mix(cam.z,floor+EYE,.59);
    return true;
}
function orient(target){
    cam.yaw=Math.atan2(target[0]-cam.x,target[1]-cam.y);
    cam.pitch=Math.atan2(target[2]-cam.z,Math.max(.01,Math.hypot(target[0]-cam.x,target[1]-cam.y)));
}
function placeEye(x,y,z,target){
    cam.x=x;cam.y=y;cam.z=z;
    if(target)orient(target);
}
function clearAir(){
    cam.x=clamp(cam.x,-920,1130);cam.y=clamp(cam.y,-986,997);
    cam.z=clamp(cam.z,terrain.clearance(cam.x,cam.y),474);
}
function endTrip(announce=false){
    ++planToken;planning=false;
    if(!trip)return;
    const travel=trip.type!=='route';
    trip=null;autowalk=false;lightOverride=null;fade=0;Object.assign(cam,opticsOff);
    $('caption').hidden=true;
    $('progress').hidden=true;$('shade').style.opacity=0;cam.fov=user.fov;
    const c=$('wayfinder');c.getContext('2d').clearRect(0,0,c.width,c.height);
    if(travel){cam.fly=true;clearAir();}
    applyMode();
    if(announce)toast(travel?(user.touch?'已接管飞行，点「步行」就近落地':'已接管飞行，按 F 就近落地'):'步行导航已结束');
}
function gotoPlace(p,air,silent=false){
    endTrip();release();unlock();
    if(air){
        cam.fly=true;
        placeEye(...p.fly,p.aim);clearAir();
        if(!p.aim){cam.pitch=rad(-71);cam.yaw=0;}
    }else{
        const target=terrain.near(p.anchor,56,.16)||terrain.rescue(p.anchor).point;
        locateGround(target,true);
        if(p.aim)orient(p.aim);else cam.pitch=0;
    }
    applyMode();cam.fov=user.fov;
    if(!silent)toast(p.name+'　·　'+(air?'飞行':'步行'),1650);
    renderHud(true);dirty=true;
}
// Bookmarks only resolve to the same surveyed destinations and camera cuts
// as the map and tour controls. Never interpret the hash as a URL or position.
const bookmarkKey=value=>value.normalize('NFKC').toLowerCase().replace(/[\s·]+/g,'');
const bookmarkPlaces=new Map();
function indexBookmarks(){
    for(const p of LANDMARKS){
        for(const key of [p.id,p.name])bookmarkPlaces.set(bookmarkKey(key),p);
        if(p.id.startsWith('bay-'))bookmarkPlaces.set(bookmarkKey(p.id.slice(4)),p);
    }
    for(const [name,key]of [['qiulin','spring'],['qiulinge','spring'],['qiushi','autumn'],['qiushige','autumn'],['图书馆','library']])
        bookmarkPlaces.set(name,BY_ID[key]);
}
function parseBookmark(hash){
    if(!hash||hash.length>512)return null;
    const raw=hash.substring(1);
    const args=new URLSearchParams(raw.includes('=')?raw:'walk='+raw);
    const [kind,value]=args.entries().next().value||[];
    if(!value)return null;
    if(kind==='shot'||kind==='film'){
        const cut=Number(value)-1;
        return /^\d{1,2}$/.test(value)&&cut>=0&&cut<film.length?{cut}:null;
    }
    if(!['walk','fly','air','poi','place','go'].includes(kind))return null;
    const place=bookmarkPlaces.get(bookmarkKey(value));
    const air=kind==='fly'||kind==='air'||['fly','air'].includes(args.get('mode'));
    return place?{place,air}:null;
}
function openBookmark(){
    const item=parseBookmark(location.hash);
    if(!item)return;
    hideDialog();
    if(clean)toggleClean();
    if(item.place)gotoPlace(item.place,item.air);
    else startTour('film',item.cut);
}
function saveBookmark(tag){
    // Some local-file viewers prohibit history changes. Exploration still works.
    try{history.replaceState(null,'',tag?'#'+tag:location.href.split('#')[0]);}catch{}
}
// Keep explicit jumps shareable. Free movement and automatic cuts leave the chosen start intact.
function visitPlace(p,air=false){
    gotoPlace(p,air);
    saveBookmark(p.id==='custom'?'':(air?'fly=':'walk=')+p.id);
}
function setMode(fly){
    endTrip();release();
    if(cam.fly===fly)return;
    if(fly){
        cam.fly=true;cam.z=Math.max(cam.z+4.3,5.9);clearAir();
        cam.pitch=Math.min(cam.pitch,rad(-3.5));
        toast(user.touch?'按住右侧箭头升降，拖动画面环顾':'飞行　·　E 上升，Q 下降，Shift 加速');
    }else{
        const p=[cam.x,cam.y],q=terrain.near(p,53,.24)||terrain.rescue(p).point;
        locateGround(q,true);cam.pitch=clamp(cam.pitch,-.25,.25);
        const d=dist2(p,q);
        toast(d>1?'已落在附近可行走地面，水平移动 '+Math.round(d)+' 米':'已切换步行');
    }
    applyMode();renderHud(true);
}
function roadside(){
    endTrip();release();
    const road=terrain.rescue([cam.x,cam.y]);
    locateGround(road.point,true);
    if(Math.abs(wrap(road.angle-cam.yaw))>Math.PI/2)road.angle+=Math.PI;
    cam.yaw=road.angle;cam.pitch=.012;
    applyMode();toast('已回到'+road.title+'　·　步行');
    renderHud(true);
}
function routeUI(){
    if(!trip)return;
    const foot=trip.type==='route';
    $('progress').hidden=false;
    $('scrub').hidden=foot;
    $('cutControls').hidden=trip.type!=='film';
    $('directionIcon').innerHTML=foot?'<svg><use href="#i-up"/></svg>':'<svg><use href="#i-tour"/></svg>';
    const playing=foot?autowalk:trip.play;
    $('playRoute').innerHTML='<svg><use href="#i-'+(playing?'pause':'play')+'"/></svg>';
    $('playRoute').title=foot?(playing?'暂停自动步行':'开始自动步行'):(playing?'暂停导览':'继续导览');
    $('playRoute').setAttribute('aria-label',$('playRoute').title);
    $('stopRoute').setAttribute('aria-label','结束导览或导航');
    $('tip').style.opacity='0';lastHud=0;dirty=true;
}
async function startNavigation(p,play=false){
    endTrip();release();unlock();
    if(cam.fly)setMode(false);
    const token=++planToken;
    const from=[cam.x,cam.y],to=terrain.near(p.anchor,54,.16)||terrain.rescue(p.anchor).point;
    if(dist2(from,to)<1.3){if(p.aim)orient(p.aim);dirty=true;toast('你已在'+p.name+'附近');return;}
    planning=true;toast('正在计算步行路线…',12000);
    await waitFrame();if(token!==planToken)return;
    const pts=await terrain.plan(from,to,async()=>{await waitFrame();return token===planToken;});
    if(token!==planToken)return;
    planning=false;
    if(!pts||pts.length<2){
        toast('未找到连通步道。请先回到道路，或在地图中直接跳转。',5400);return;
    }
    trip={type:'route',name:p.name,track:new Track(pts),pos:0,target:p,off:false};
    autowalk=play;
    routeUI();renderHud(true);
    toast(play?(user.touch?'自动步行中，拖动画面或摇杆可接管':'自动步行中，方向键或移动键可接管'):'沿指引前行，也可以按播放键自动步行',3100);
}
function togglePlayback(){
    if(!trip)return;
    if(trip.type==='route'){
        if(!autowalk){
            const q=trip.track.at(trip.pos),a=[cam.x,cam.y];
            if(trip.off||dist2(a,q)>.97||!terrain.clear(a,q)){
                startNavigation(trip.target,true);return;
            }
        }
        autowalk=!autowalk;
    }else trip.play=!trip.play;
    routeUI();renderHud(true);
}
function approachTurn(target,dt,response){
    cam.yaw=wrap(cam.yaw+wrap(target-cam.yaw)*(1-Math.exp(-dt*response)));
}
function stepRoute(dt,fast,manual){
    if(!trip||trip.type!=='route')return;
    let t=trip.track;
    if(autowalk&&manual){autowalk=false;routeUI();}
    if(!autowalk){
        const nearest=t.closest([cam.x,cam.y],Math.max(0,trip.pos-20));
        trip.pos=nearest.position;trip.off=nearest.distance>6;
        if(nearest.distance>1.1||trip.pos<t.length-1.1)return;
    }else{
        const d=(fast?8.2:3.85)*dt;
        // Visit every path vertex. Do not cut a corner over a rail or wheel.
        const nd=Math.min(t.cum[t.index(trip.pos)+1],trip.pos+d);
        const a=t.at(nd),b=t.at(Math.min(t.length,nd+2.7));
        if(trip.pos<.01&&Math.abs(wrap(angleTo(a,b)-cam.yaw))>1.12){
            approachTurn(angleTo(a,b),dt,7);dirty=true;return;
        }
        if(!terrain.clear([cam.x,cam.y],a)){
            autowalk=false;routeUI();toast('前方有障碍，已暂停。按播放键重新规划。');trip.off=true;return;
        }
        trip.pos=nd;locateGround(a);
        if(dist2(a,b)>.01)approachTurn(angleTo(a,b),dt,6.8);
        cam.pitch=mix(cam.pitch,.006,1-Math.exp(-dt*4));dirty=true;
    }
    if(trip.pos>=t.length-1e-6||!autowalk){
        const p=trip.target;if(autowalk)locateGround(t.at(t.length),true);
        endTrip();if(p.aim)orient(p.aim);
        toast('已抵达'+p.name,3500);dirty=true;
    }
}
async function stroll(from,to){
    hideDialog();gotoPlace(BY_ID[from],false,true);
    saveBookmark('');
    await startNavigation(BY_ID[to],true);
    if(trip?.type==='route'&&trip.target.id===to){
        const track=trip.track;
        cam.yaw=angleTo([cam.x,cam.y],track.at(Math.min(2.8,track.length)));
        cam.pitch=-.075;dirty=true;
    }
}
function selectCut(delta){
    if(trip?.type!=='film')return;
    const pos=clamp(trip.index+delta,0,film.length-1);
    trip.pos=film[pos].start;
    timeCamera(0);renderHud(true);
    saveBookmark('shot='+(pos+1));
}
function startTour(kind,cut=0){
    hideDialog();endTrip();release();unlock();cam.fly=true;
    trip=kind==='river'?{type:'river',name:'顺着樱桃河',track:river,length:river.length/7.15,pos:0,play:true}:
                         {type:'film',name:'影片机位巡游',length:durationOf(film),pos:film[cut].start,play:true};
    applyMode();routeUI();timeCamera(0);renderHud(true);
    toast(user.touch?'点上方按钮暂停，拖动画面接管飞行':'空格暂停，Esc 接管飞行',2400);
}
function timeCamera(dt){
    if(!trip||trip.type==='route')return;
    if(trip.play)trip.pos=Math.min(trip.length,trip.pos+dt);
    const s=trip.pos;
    if(trip.type==='river'){
        const d=s/trip.length*river.length;
        const a=river.at(d),b=river.at(Math.min(river.length,d+21));
        const behind=river.at(Math.max(0,d-3.8));
        const da=river.at(Math.min(d,river.length-19)),db=river.at(Math.min(d+19,river.length));
        placeEye(...a);cam.yaw=d>river.length-19?angleTo(da,db):angleTo(behind,b);
        cam.pitch=-.074-.073*Math.sin(Math.PI*d/river.length);
        cam.fov=54;
        const cap=RIVER_CAPTIONS.filter(q=>d>=q[0]).at(-1);
        trip.name=cap[1];
    }else{
        const {index,shot,camera,phase,frame}=filmPose(film,s,innerWidth/innerHeight);
        Object.assign(cam,camera);lightOverride=phase;
        if (trip.index!==index) {
            $('caption').textContent=chapterNotes[index][1];
            $('caption').hidden=false;
        }
        trip.shot=shot;trip.index=index;trip.frame=frame;
        trip.name=String(shot.id).padStart(2,'0')+'　'+chapterNotes[index][0];
        $('prevCut').disabled=index===0;
        $('nextCut').disabled=index===film.length-1;
    }
    dirty=true;
    if(s>=trip.length&&trip.play){endTrip();toast('导览结束，已切换到自由飞行');}
}

function steering(dx,dy,scale=.00385){
    if(!ready||dialog)return;
    if(trip&&trip.type!=='route')endTrip(true);
    if(autowalk){autowalk=false;routeUI();}
    cam.yaw=wrap(cam.yaw+dx*scale);
    cam.pitch=clamp(cam.pitch-dy*scale,-1.532,1.532);
    dirty=true;recentMove=performance.now();
}
function updateMovement(dt){
    const down=k=>keys.has(k)?1:0;
    const forward=down('KeyW')-down('KeyS')-stick.y;
    const lateral=down('KeyD')-down('KeyA')+stick.x;
    const rise=down('KeyE')+down('Space')-down('KeyQ')+stick.z;
    const horizontal=down('ArrowRight')-down('ArrowLeft'),vertical=down('ArrowDown')-down('ArrowUp');
    const fast=keys.has('ShiftLeft')||keys.has('ShiftRight');
    const manual=!!(forward||lateral||rise||horizontal||vertical);
    if(manual&&planning){endTrip();toast('已取消路线计算');}
    if(manual&&trip&&trip.type!=='route')endTrip();
    if(horizontal||vertical)steering(horizontal,vertical,dt*1.45);
    if(trip?.type==='route')stepRoute(dt,fast,manual);
    else if(trip?.play)timeCamera(dt);
    if(!manual||(!cam.fly&&!forward&&!lateral))return;
    const speed=cam.fly?(fast?54:14.3):(fast?6.85:2.65);
    const d=speed*dt/Math.max(1,Math.hypot(forward,lateral));
    const sy=Math.sin(cam.yaw),cy=Math.cos(cam.yaw);
    const dx=(forward*sy+lateral*cy)*d,dy=(forward*cy-lateral*sy)*d;
    let blocked=false;
    if(cam.fly){
        const dz=dt*(fast?34:8.85)*clamp(rise,-1,1);
        const [x,y,z,hit]=terrain.fly(cam.x,cam.y,cam.z,dx,dy,dz);
        blocked=hit&&Math.hypot(x-cam.x,y-cam.y)<Math.hypot(dx,dy)*.5;
        cam.x=x;cam.y=y;cam.z=z;
    }else{
        const [x,y,z,hit]=terrain.move(cam.x,cam.y,dx,dy);
        blocked=hit&&Math.hypot(x-cam.x,y-cam.y)<d*.36;
        cam.x=x;cam.y=y;
        cam.z=mix(cam.z,z+EYE,1-Math.exp(-dt*18));
    }
    if(blocked){
        if(!blockedSince)blockedSince=performance.now();
        else if(performance.now()-blockedSince>520){
            toast(cam.fly?'前方有楼体或构筑物，请上升后飞越。':(user.touch?'前方无法通行，可绕行或点「飞行」飞越。':'前方无法通行，可绕行或按 F 飞越。按 R 回到附近道路。'),2400);
            blockedSince=performance.now()+3200;
        }
    }else blockedSince=0;
    dirty=true;
}
const formatTime=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
function drawWay(){
    const box=canvas2d($('wayfinder'),1.5);if(!box||trip?.type!=='route')return;
    const {ctx:c,w,h}=box;
    const t=trip.track,sy=Math.sin(cam.yaw),cy=Math.cos(cam.yaw),sp=Math.sin(cam.pitch),cp=Math.cos(cam.pitch);
    const scale=.5*h/Math.tan(rad(cam.fov)*.5);
    c.lineCap='round';c.lineJoin='round';
    for(let s=24;s>=2.4;s-=2.35){
        const d=trip.pos+s;if(d>=t.length+.6)continue;
        const a=t.at(d),z=terrain.at(a);
        if(z===null||!terrain.clear([cam.x,cam.y],a))continue;
        const X=a[0]-cam.x,Y=a[1]-cam.y,Z=z+.16-cam.z;
        const md=X*sy+Y*cy,dep=md*cp+Z*sp;
        if(dep<=.5)continue;
        const x=w*.5+scale*(X*cy-Y*sy)/dep;
        const y=h*.5-scale*(Z*cp-md*sp)/dep;
        if(y>h*.875||x<0||x>w||y<h*.26)continue;
        const sz=clamp(59/s,3.8,15);
        c.save();c.translate(x,y);c.globalAlpha=clamp(1.35-s/23,.23,.94);
        const next=t.at(d+.5),last=t.at(d-.5);
        c.rotate(wrap(angleTo(last,next)-cam.yaw)*.9);
        c.beginPath();c.moveTo(-sz,sz*.27);c.lineTo(0,-sz*.29);c.lineTo(sz,sz*.27);
        c.strokeStyle='#08564e';c.lineWidth=5.1;c.stroke();
        c.strokeStyle='#f3e2a9';c.lineWidth=2.65;c.stroke();c.restore();
    }
}
function renderHud(force=false){
    if(!terrain||!atlas||clean)return;
    const time=performance.now();
    if(!force&&time-lastHud<84)return;
    lastHud=time;
    if(modeTip&&time>modeTip){$('tip').style.opacity=0;modeTip=0;}
    if(dialog)return;
    if(trip){
        $('routeName').textContent=trip.name;
        if(trip.type==='route'){
            const next=trip.track.at(trip.pos+4.2),turn=wrap(angleTo([cam.x,cam.y],next)-cam.yaw);
            $('directionIcon').style.transform='rotate('+turn+'rad)';
            $('routeInfo').textContent=trip.off?'已偏离路线 · 播放键重新规划':
                (autowalk?'自动步行':'步行引导')+'　'+Math.max(1,Math.round(trip.track.length-trip.pos))+' 米';
            drawWay();
        }else{
            $('directionIcon').style.transform='none';
            $('routeInfo').textContent=(trip.play?'导览中':'已暂停')+'　'+formatTime(trip.pos)+' / '+formatTime(trip.length);
            $('seek').value=String(1000*trip.pos/trip.length);
        }
    }
    const nearest=nearestPlace();
    let text=nearest.point.name;
    if(nearest.distance>48){
        const road=terrain.road([cam.x,cam.y],true);
        text=road&&road.dist<24?road.title:'闵行校区';
    }
    $('nearby').textContent=text;
    const bearing=((Math.round(cam.yaw*180/Math.PI)%360)+360)%360;
    const dir=['北','东北','东','东南','南','西南','西','西北'][Math.round(bearing/45)%8];
    const height=Math.round(cam.z*10)/10;
    $('readout').textContent=(cam.fly?'高度 '+height.toFixed(1)+' m　':'')+dir+' '+String(bearing).padStart(3,'0')+'°';
    drawPlan($('minimap'),false,null);
}
function advance(now){
    const dt=Math.min(.46,Math.max(0,(now-(lastClock||now))/1000));
    if(now>lastClock)lastClock=now;
    if(!document.hidden&&!dialog){
        const steps=Math.max(1,Math.ceil(dt/.054));
        for(let i=0;i<steps;i++)updateMovement(dt/steps);
    }
    return dt;
}
function frame(){
    if(!ready)return;
    const now=performance.now(),dt=advance(now);
    if(!document.hidden&&!dialog){
        const active=keys.size>0||pad||drag||stick.z||(trip?.play)||autowalk;
        if(active)recentMove=now;
        if(!cam.fly&&!autowalk){
            const h=terrain.height(cam.x,cam.y);
            if(h!==null&&Math.abs(cam.z-(h+EYE))>.002){
                cam.z=mix(cam.z,h+EYE,1-Math.exp(-dt*15));dirty=true;
            }
        }
        if(user.motion)animationTime+=dt;
        const fast=now-recentMove<295;
        const settle=!fast&&lastFrame<recentMove+295;
        const minGap=renderer.software&&user.quality===0?50:1000/72;
        const redraw=(dirty||settle||user.motion&&now-lastFrame>1000/24);
        if(redraw&&now-lastFrame>minGap&&renderer.ready()){
            renderer.draw(cam,user.quality,lightOverride??user.phase,animationTime,fast,trip?.shot);
            dirty=false;lastFrame=now;
        }
        if(active||trip||dirty||now-lastHud>420||lastHud===0)renderHud();
    }
    requestAnimationFrame(frame);
}
function setFov(n){
    if(trip&&trip.type!=='route')endTrip();
    user.fov=Math.round(clamp(n,32,80));cam.fov=user.fov;
    $('fov').value=user.fov;$('degrees').textContent=user.fov+'°';
    dirty=true;recentMove=performance.now();
}
function bindUI(){
    $('home').onclick=()=>visitPlace(BY_ID.west);
    $('mini').onclick=$('openMap').onclick=()=>atlas.open();
    $('openHelp').onclick=()=>showDialog('help');
    $('openSettings').onclick=()=>showDialog('settings');
    $('openTour').onclick=()=>showDialog('tourMenu');
    $('tourRiver').onclick=()=>{startTour('river');saveBookmark('');};
    $('quickTour').onclick=()=>{startTour('film');saveBookmark('shot=1');};
    $('tourFilm').onclick=()=>{startTour('film');saveBookmark('shot=1');};
    $('tourFrom').onclick=()=>{
        const index=+$('chapters').value;
        startTour('film',index);saveBookmark('shot='+(index+1));
    };
    $('filmSummary').textContent='沿影片的 '+film.length+' 段摄影机轨迹看校门、教学区与生活区。全程 '+formatTime(durationOf(film))+'，实时绘制。';
    $('prevCut').onclick=()=>selectCut(-1);
    $('nextCut').onclick=()=>selectCut(1);
    film.forEach((shot,i)=>{
        const title=String(shot.id).padStart(2,'0')+'　'+chapterNotes[i][0]+' · '+chapterNotes[i][2];
        $('chapters').add(new Option(title,i));
    });
    for(const [from,to,title,desc] of STROLLS){
        if(!BY_ID[from]||!BY_ID[to])continue;
        const b=document.createElement('button');
        b.dataset.from=from;b.dataset.to=to;
        const name=document.createElement('strong'),sub=document.createElement('small');
        name.textContent=title;sub.textContent=desc;
        b.append(name,sub);b.onclick=()=>stroll(from,to);$('strolls').append(b);
    }
    $('walk').onclick=()=>setMode(false);$('fly').onclick=()=>setMode(true);
    $('road').onclick=roadside;
    $('clean').onclick=$('restore').onclick=toggleClean;
    $('full').onclick=async()=>{
        try{
            if(document.fullscreenElement)await document.exitFullscreen();
            else await document.documentElement.requestFullscreen();
        }catch(_){toast('此窗口不支持网页全屏，可尝试浏览器的全屏键。');}
    };
    $('playRoute').onclick=togglePlayback;$('stopRoute').onclick=()=>endTrip(true);
    $('seek').oninput=()=>{
        if(!trip||trip.type==='route')return;
        trip.pos=trip.length*(+$('seek').value/1000);
        timeCamera(0);lastHud=0;
    };
    for(const b of document.querySelectorAll('[data-close]'))b.onclick=hideDialog;
    for(const d of document.querySelectorAll('dialog')){
        d.addEventListener('cancel',e=>{e.preventDefault();hideDialog();});
        d.addEventListener('click',e=>{
            if(e.target!==d)return;
            const r=d.getBoundingClientRect();
            if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)hideDialog();
        });
    }
    for(const b of document.querySelectorAll('[data-phase]'))b.onclick=()=>{
        if(trip?.type==='film')endTrip();user.phase=+b.dataset.phase;syncOptions();
    };
    for(const b of document.querySelectorAll('[data-quality]'))b.onclick=()=>{
        user.quality=+b.dataset.quality;syncOptions();
    };
    $('fov').oninput=e=>setFov(+e.target.value);
    $('motion').onchange=e=>{user.motion=e.target.checked;dirty=true;};
    $('touch').onchange=e=>{user.touch=e.target.checked;release();syncOptions();};
    $('reset').onclick=()=>{if(trip?.type==='film')endTrip();resetOptions();};
    $('osmData').onclick=()=>{
        const url=URL.createObjectURL(new Blob([JSON.stringify(terrain.campus)],{type:'application/json'}));
        const a=document.createElement('a');a.href=url;a.download='campus-ODbL-1.0.json';a.click();
        setTimeout(()=>URL.revokeObjectURL(url),5000);
    };
}

function bindControls(){
    const travelCodes=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyE','KeyQ','ShiftLeft','ShiftRight','Space']);
    window.addEventListener('keydown',e=>{
        if(!ready||e.ctrlKey||e.metaKey||e.altKey)return;
        if(dialog){
            if(e.isComposing)return;
            if(e.code==='Escape'){e.preventDefault();hideDialog();}
            else if(e.code==='KeyM'&&dialog==='atlas'&&document.activeElement!==$('query'))hideDialog();
            return;
        }
        if(e.code==='Escape'){
            if(document.pointerLockElement)return;
            if(clean)toggleClean();else if(trip||planning){if(planning)toast('已取消路线计算');endTrip(true);}return;
        }
        if(e.code==='Space'&&trip){
            e.preventDefault();if(!e.repeat)togglePlayback();return;
        }
        if(travelCodes.has(e.code)){
            if(e.code==='Space'&&document.activeElement?.tagName==='BUTTON')return;
            e.preventDefault();
            if(!keys.has(e.code)){
                advance(performance.now());keys.add(e.code);
                if(!e.code.startsWith('Shift'))updateMovement(.019);
            }
            return;
        }
        if(e.repeat)return;
        const handler={
            KeyM:()=>atlas.open(),KeyL:()=>atlas.open(),KeyF:()=>setMode(!cam.fly),
            KeyR:roadside,KeyH:toggleClean,KeyT:()=>showDialog('tourMenu'),
            Home:()=>visitPlace(BY_ID.west),Slash:()=>showDialog('help'),
            Digit1:()=>visitPlace(BY_ID.west),Digit2:()=>visitPlace(BY_ID.library),
            Digit3:()=>visitPlace(BY_ID.island),Digit4:()=>visitPlace(BY_ID.club,true),
            Digit5:()=>visitPlace(BY_ID.green,true),
            Digit6:()=>visitPlace(BY_ID['entry-library1']),
            Digit7:()=>visitPlace(BY_ID['entry-teach1']),
            Digit8:()=>visitPlace(BY_ID['bay-L01']),
            Digit9:()=>visitPlace(BY_ID['bay-G02']),
            Digit0:()=>visitPlace(BY_ID['entry-residence1']),
            BracketLeft:()=>selectCut(-1),BracketRight:()=>selectCut(1)
        }[e.code];
        if(handler){e.preventDefault();handler();}
    });
    window.addEventListener('keyup',e=>{
        if(keys.has(e.code)){advance(performance.now());keys.delete(e.code);dirty=true;}
    });
    window.addEventListener('blur',release);
    document.addEventListener('visibilitychange',()=>{release();dirty=true;lastClock=0;});
    window.addEventListener('resize',()=>{dirty=true;lastHud=0;requestAnimationFrame(()=>{if(trip?.type==='film')timeCamera(0);atlas.draw();renderHud(true);});});
    view.oncontextmenu=e=>e.preventDefault();
    view.onpointerdown=e=>{
        if(!ready||dialog||document.pointerLockElement||drag)return;
        view.focus({preventScroll:true});
        view.setPointerCapture(e.pointerId);
        drag={id:e.pointerId,x:e.clientX,y:e.clientY,moved:false};
    };
    view.onpointermove=e=>{
        if(!drag||e.pointerId!==drag.id||document.pointerLockElement)return;
        const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
        if(Math.abs(dx)+Math.abs(dy)>.1){
            steering(dx,dy,(e.pointerType==='touch'?.0054:.0038)*cam.fov/51);
            drag.x=e.clientX;drag.y=e.clientY;drag.moved=true;
        }
    };
    function up(e){
        if(!drag||drag.id!==e.pointerId)return;
        if(!drag.moved)showRestore();drag=null;
    }
    view.onpointerup=view.onpointercancel=view.onlostpointercapture=up;
    document.addEventListener('mousemove',e=>{
        if(document.pointerLockElement===view)steering(e.movementX,e.movementY,.00205*cam.fov/51);
    });
    document.addEventListener('pointerlockchange',()=>{drag=null;if(document.pointerLockElement)toast('鼠标已锁定，按 Esc 释放。');});
    document.addEventListener('pointerlockerror',()=>toast('无法锁定鼠标，仍可按住拖动环顾。'));
    view.ondblclick=async()=>{
        if(!view.requestPointerLock||dialog||user.touch||trip)return;
        try{await view.requestPointerLock();}catch(_){toast('请按住拖动来环顾。');}
    };
    view.addEventListener('wheel',e=>{
        if(!dialog&&ready){
            e.preventDefault();const sign=Math.sign(e.deltaY);
            setFov(cam.fov+sign*3);
        }
    },{passive:false});
    let joy=$('joystick');
    function axis(e){
        if(pad!==e.pointerId)return;
        const r=joy.getBoundingClientRect(),x=e.clientX-(r.left+r.width/2),y=e.clientY-(r.top+r.height/2);
        const size=Math.max(r.width*.35,Math.hypot(x,y));
        stick.x=x/size;stick.y=y/size;
        joy.firstElementChild.style.transform='translate('+stick.x*r.width*.29+'px,'+stick.y*r.height*.29+'px)';
    }
    joy.onpointerdown=e=>{pad=e.pointerId;joy.setPointerCapture(e.pointerId);axis(e);};
    joy.onpointermove=axis;
    joy.onpointerup=joy.onpointercancel=joy.onlostpointercapture=e=>{
        if(pad!==e.pointerId)return;
        pad=null;stick.x=stick.y=0;joy.firstElementChild.style.transform='none';
    };
    for(const id of ['goUp','goDown']){
        const b=$(id);
        b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);stick.z=id==='goUp'?1:-1;};
        b.onpointerup=b.onpointercancel=b.onlostpointercapture=()=>{stick.z=0;};
    }
    // Return focus to the canvas after pointer actions; retain keyboard focus for Tab users.
    document.addEventListener('click',e=>{
        if(e.detail&&e.target.closest('button')&&!dialog&&!document.pointerLockElement)view.focus({preventScroll:true});
    });
}
async function boot(){
    const busy=$('boot');
    $('tryAgain').onclick=()=>location.reload();
    $('hud').inert=true;
    view.addEventListener('webglcontextlost',e=>{e.preventDefault();failure(Error('图形上下文已中断。请重新载入页面，再选择轻量画质。'));});
    try{
        if(!window.DecompressionStream)throw Error('此浏览器不支持解压校园数据。');
        getContext(view);
        await loadResources();
        loadPlaces(); indexPlaces(); indexBookmarks();
        status(4,'读取校园步道');
        const grid=JSON.parse(source('grid')),campus=JSON.parse(source('campus'));
        film=JSON.parse(source('film'));
        flights=JSON.parse(new TextDecoder().decode(await unpack('flights')));
        if(!flights.fps||flights.frames.length!==film.reduce((n,q)=>n+q.frames,0))
            throw Error('逐帧摄影数据不完整。');
        const [walk,street,link,map,air]=await Promise.all([unpack('walk'),unpack('streets'),unpack('links'),picture('plan'),unpack('air')]);
        if(walk.byteLength!==grid.N**2||air.byteLength!==grid.N**2/4||street.byteLength!==link.byteLength||link.byteLength!==(grid.N/grid.ppm)**2)
            throw Error('步道数据不完整。');
        terrain=new Surface(grid,new Uint8Array(walk),new Uint8Array(street),new Uint8Array(link),campus,new Uint8Array(air));
        planImage=map;
        river=new Track(RIVER_PATH,true);
        renderer=await makeRenderer(view,status);
        atlas=createAtlas();resetOptions();bindUI();bindControls();
        status(95,'从光华门出发');
        gotoPlace(BY_ID.west,false,true);
        renderer.draw(cam,user.quality,user.phase,animationTime,false);
        await waitFrame();
        while(!renderer.ready())await waitFrame();
        const error=renderer.error();if(error)throw Error('本机图形资源不足或图形管线未就绪，错误码 '+error);
        ready=true;
        status(100,'到达光华门');
        busy.hidden=true;$('hud').inert=false;view.focus({preventScroll:true});
        renderHud(true);applyMode();dirty=false;lastFrame=performance.now();recentMove=0;
        window.addEventListener('hashchange',openBookmark);
        openBookmark();
        requestAnimationFrame(frame);
    }catch(err){failure(err);}
}
boot();
