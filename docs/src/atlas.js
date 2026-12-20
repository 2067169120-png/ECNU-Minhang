/* Offline north-up plan. Compass dots, destinations and paths share the 3D camera's metre space. */
function canvas2d(el,maxDpr=2){
    const w=el.clientWidth,h=el.clientHeight;
    if(!w||!h)return null;
    const s=Math.min(devicePixelRatio||1,maxDpr);
    const x=Math.round(w*s),y=Math.round(h*s);
    if(el.width!==x||el.height!==y){el.width=x;el.height=y;}
    const ctx=el.getContext('2d');
    ctx.setTransform(s,0,0,s,0,0);ctx.clearRect(0,0,w,h);
    return {ctx,w,h};
}
function nearestPlace(x=cam.x,y=cam.y){
    let best=Infinity,p=null;
    for(const item of LANDMARKS){
        const d=Math.min(dist2([x,y],item.pin),dist2([x,y],item.anchor));
        if(d<best){best=d;p=item;}
    }
    return {point:p,distance:best};
}
const NICK={west:'西门 莲花南路 知行合一',east:'东门 虹梅南路',south:'南门 东川路500号',tower:'图书馆 圆楼',
    first:'一教 教学楼1',second:'二教 教学楼2',third:'三教 教学楼3',fourth:'四教 教学楼4',
    art:'艺传楼 艺术学院 传播学院',labA:'实验A楼 实验B楼 实验C楼 理科',labD:'实验D楼',
    library:'书塔 馆前',club:'大活 活动中心',roof:'大学生活动中心 大活屋顶',island:'樱桃河 湖心岛 木桥 岛桥',
    northbridge:'樱桃河 湖心岛 石桥',river:'樱桃河 河滨路 河畔',spring:'食堂 餐厅',summer:'食堂 餐厅 夏雨堂',
    autumn:'食堂 餐厅',winter:'食堂 餐厅',moon:'食堂 餐厅',culture:'大剧院 剧场 文化中心',
    dorm:'宿舍 本科生宿舍',dormwest:'宿舍 本科生宿舍',graduate:'宿舍 研究生宿舍',gym:'体育场 泳馆',life:'生命科学',
    westtrack:'田径场 跑道 足球场',easttrack:'田径场 跑道 足球场'};
const layer=p=>p?.group>=7?p.group:0;
const typeLabel=g=>g===7?'楼门':g===8?'停车区':'地标';
const typeColor=p=>p.group===8?'#2a7290':p.group===7?'#a56431':'#416958';
const nickMap=[
    ['第一教学楼','一教 1教 教一 教学楼1'],['第二教学楼','二教 2教 教二 教学楼2'],
    ['第三教学楼','三教 3教 教三 教学楼3'],['第四教学楼','四教 4教 教四 教学楼4'],
    ['图书馆','书塔 馆前'],['本科生公寓','寝室 宿舍 本科生宿舍'],['研究生公寓','研宿 寝室 研究生宿舍'],
    ['青年教师公寓','青教公寓 青教宿舍'],['生科楼','生命科学'],['资环楼','资源环境'],['数统','数学 统计'],
    ['大学生活动中心','大活 学生活动中心'],['大零号湾','剧场 文化中心'],['绿色化学材料','绿化材 材料大楼'],
    ['法商','法商楼'],['艺术学院','艺传 艺术与传播'],['传播学院','艺传 艺术与传播'],['信息','信息学院'],
    ['河口海岸','河口所 河口楼'],['医院','医务室'],['绘本馆','美慧树'],['充电棚','充电 停车棚'],['车棚','停车棚'],
];
const numeral=n=>n<10?'零一二三四五六七八九'[n]:(n<20?'十':numeral(Math.floor(n/10))+'十')+(n%10?numeral(n%10):'');
const compact=s=>s.normalize('NFKC').toLowerCase().replace(/[\s·–\-、・\.]/g,'');
function searchWords(p){
    let words=[p.name,p.tags,GROUPS[p.group],GROUPS[p.area],NICK[p.id]||'',typeLabel(p.group)];
    for(const [key,names] of nickMap)if(p.name.includes(key))words.push(names);
    if(p.group===8)words.push('单车 自行车 车位 非机动车 停车区 停车场');
    if(p.tags.includes('宿舍'))words.push('寝室');
    if(p.group===7&&p.name.includes('东侧主门'))words.push('东门 主入口');
    if(p.group===8&&p.tags.includes('车棚'))words.push('停车棚');
    if(p.group===8&&p.name.includes('本'))words.push('本科生公寓');
    if(p.name.includes('秋林阁'))words.push('研究生生活区 秋林阁食堂');
    if(p.name.includes('秋实阁'))words.push('秋实阁食堂');
    if(p.name.includes('本')||p.name.includes('研究生')){
        const grad=p.name.includes('研究生');
        for(let i=1;i<=30;i++){
            const cn=numeral(i);
            const code=grad?'研':'本';
            if(p.name.includes('公寓'+i+'号')||
                new RegExp('(?:本|·\\s*)'+cn+'(?:楼|号|东|西|南|北|面)').test(p.name)){
                words.push(code+i+'号楼',code+cn+'号楼',code+cn+'楼',code+i+'宿舍',
                    (grad?'研究生':'本科生')+'宿舍'+i+'号楼',(grad?'研究生':'本科生')+'公寓'+cn+'号楼');
            }
        }
    }
    if(p.name.includes('二教'))words.push('第二教学楼');
    return words.map(compact).filter(Boolean);
}
let SEARCH;
function indexPlaces(){ SEARCH = new Map(LANDMARKS.map(p=>[p,searchWords(p)])); }
function matches(p,terms){
    return terms.every(w=>SEARCH.get(p).some(v=>{
        if(!v.includes(w))return false;
        if(!/[0-9一二三四五六七八九十]$/.test(w))return true;
        const after=v[v.indexOf(w)+w.length];
        return !after||!/[0-9一二三四五六七八九十]/.test(after);
    }));
}
function drawPlan(el,large,s){
    const box=canvas2d(el);if(!box)return;
    const {ctx:c,w,h}=box;
    const n=terrain.grid.N/terrain.grid.ppm;
    const center=large?s.center:[cam.x,cam.y];
    const scale=large?Math.min(w,h)/n*s.zoom:Math.min(w,h)/(cam.fly?clamp(297+cam.z*2.66,327,1530):201);
    const project=([x,y])=>[w*.5+(x-center[0])*scale,h*.5-(y-center[1])*scale];
    const [left,top]=project([terrain.grid.x,terrain.grid.y]);
    if(large)s.geo={w,h,scale,left,top};
    c.fillStyle='#e9e5d4';c.fillRect(0,0,w,h);
    c.drawImage(planImage,left,top,n*scale,n*scale);
    const path=(pts,color,width,skip=1)=>{
        c.beginPath();
        for(let i=0;i<pts.length;i+=skip){
            const [x,y]=project(pts[i]);
            if(i===0)c.moveTo(x,y);else c.lineTo(x,y);
        }
        c.strokeStyle=color;c.lineWidth=width;c.lineJoin='round';c.lineCap='round';c.stroke();
    };
    if(large){
        c.save();c.setLineDash([3,4]);
        const poly=terrain.campus.bound[0].map(([x,y])=>[x,-y]);
        path([...poly,poly[0]],'#466e605c',1);c.restore();
    }
    const [px,py]=project([cam.x,cam.y]);
    const ray=cam.yaw-Math.PI*.5;
    c.save();c.translate(px,py);
    const reach=large?59:46;
    const glow=c.createRadialGradient(0,0,4,0,0,reach);
    glow.addColorStop(0,'#006a68a3');glow.addColorStop(1,'#006a6800');
    c.fillStyle=glow;c.beginPath();c.moveTo(0,0);
    c.arc(0,0,reach,ray-.55,ray+.55);c.closePath();c.fill();c.restore();
    if(trip?.track){
        const route=trip.track.points,inc=trip.type==='river'?3:1;
        path(route,'#fffceb',large?6:5,inc);path(route,'#147b73',large?3.6:2.9,inc);
        if(trip.type==='route'){
            const [x,y]=project(route[route.length-1]);
            c.beginPath();c.arc(x,y,5,0,Math.PI*2);c.fillStyle='#b74726';c.fill();
        }
    }
    const highlight=large?s.active:null;
    const labelRects=[];
    const reserved=[];
    if(highlight){
        const [x,y]=project(highlight.pin);
        reserved.push([x-13,y-30,x+13,y+4]);
    }
    if(large)reserved.push([px-10,py-12,px+10,py+11],[w-58,h-187,w,h],[w-62,0,w,56],[0,0,47,56]);
    const detail=large?(s.zoom>=2.3||s.group||s.search||s.near||s.filtered.length<55):scale>.48;
    const show=(large?s.filtered:LANDMARKS).filter(p=>detail||p.group<7||p===highlight);
    if(large)$('mapLegend').textContent=detail?'棕色楼门 · 蓝色停车区 · 选中后可跳转':'放大查看楼门和停车区 · 点击选点';
    const locations=show.map(p=>({p,q:project(p.pin)}));
    function circle(x,y,r,color,line='#fbfcf3',stroke=1.5){
        c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill();c.strokeStyle=line;c.lineWidth=stroke;c.stroke();
    }
    const inside=([x,y])=>x>3&&y>3&&x<w-3&&y<h-3;
    for(const {p,q} of locations){
        if(!inside(q))continue;
        const col=p===highlight?'#ad4123':typeColor(p);
        if(large&&p.group>=7){
            const [x,y]=q,big=s.zoom>=2.9||s.filtered.length<=14;
            const r=big?6.6:3.8;
            c.fillStyle=col;c.strokeStyle='#fffdf2';c.lineWidth=1.4;
            c.beginPath();
            if(p.group===7){
                c.moveTo(x-r,y+r);c.lineTo(x-r,y-r*.15);c.arc(x,y-r*.15,r,Math.PI,2*Math.PI);
                c.lineTo(x+r,y+r);c.closePath();
            }else c.roundRect(x-r,y-r,r*2,r*2,2);
            c.fill();c.stroke();
            if(big){
                c.fillStyle='#fffdf2';c.font='bold 10px sans-serif';c.textBaseline='middle';c.textAlign='center';
                if(p.group===8)c.fillText('P',x,y+.6);
                else c.fillRect(x-1.8,y-2,3.6,8.1);
            }
        }else circle(...q,large?3.75:p.group<7?2.75:2.1,col,'#fbfcf3',large?1.5:1);
    }
    c.textBaseline='middle';c.textAlign='center';
    const labels=locations.filter(({q})=>inside(q));
    labels.sort((a,b)=>{
        const priority=z=>z.p===highlight?-1000:
           (['library','island','west','east','south','culture','graduate','dormwest','summer','club','lawn','coast','humanities','chemistry','gym','stone','green','westtrack','easttrack','first'].includes(z.p.id)?-80:0)+z.p.n;
        return priority(a)-priority(b);
    });
    for(const {p,q} of labels){
        const selected=highlight===p,[x,y]=q;
        if(!large&&(Math.abs(x-px)<34&&Math.abs(y-py)<23))continue;
        const size=large?(selected?14:12):10;
        c.font=(selected?'700 ':'600 ')+size+'px "Microsoft YaHei UI",sans-serif';
        if(!large&&p.group>=7)continue;
        if(large&&p.group>=7&&s.zoom<2.3&&!selected&&s.filtered.length>40)continue;
        const base=p.name.replace('闵行图书馆','图书馆').replace('大学森林 · ','').replace(' · 入口','');
        const text=p.group>=7?base.replace(/本科生公寓(?=\d)/,'本').replace(/研究生公寓(?=\d)/,'研'):base;
        const ww=c.measureText(text).width+8,hh=size+6;
        for(const [dx,dy]of [[0,selected?-39:-14],[0,15],[ww*.5+12,0],[-ww*.5-12,0]]){
            const xx=x+dx,yy=y+dy,x0=xx-ww*.5,y0=yy-hh*.5;
            if(x0<1||y0<1||x0+ww>w-1||y0+hh>h-1)continue;
            if(!large&&y0<36&&x0+ww>w-28)continue;
            if(!selected&&reserved.some(b=>x0<b[2]&&x0+ww>b[0]&&y0<b[3]&&y0+hh>b[1]))continue;
            if(labelRects.some(b=>x0<b[2]&&x0+ww>b[0]&&y0<b[3]&&y0+hh>b[1]))continue;
            c.strokeStyle='#faf8ea';c.lineWidth=3.5;c.lineJoin='round';
            c.strokeText(text,xx,yy);c.fillStyle=selected?'#a33b1e':'#334d44';c.fillText(text,xx,yy);
            labelRects.push([x0-3,y0-2,x0+ww+3,y0+hh+2,p]);break;
        }
    }
    if(large){
        s.labels=labelRects;s.marks=locations;
        if(highlight){
            const [x,y]=project(highlight.pin);
            const [ax,ay]=project(highlight.anchor);
            if(Math.hypot(ax-x,ay-y)>14){
                c.save();c.setLineDash([3,3]);path([highlight.pin,highlight.anchor],'#a94527',1.6);
                c.restore();circle(ax,ay,4,'#ad4222');
            }
            c.save();c.translate(x,y);
            c.fillStyle='#ac4529';c.strokeStyle='#fff9e5';c.lineWidth=2;
            c.beginPath();c.moveTo(0,3);c.bezierCurveTo(-3,-2,-11,-9,-11,-16);
            c.arc(0,-16,11,Math.PI,2*Math.PI);c.bezierCurveTo(11,-9,3,-2,0,3);c.fill();c.stroke();
            circle(0,-16,3.7,'#fff7dd','#fff7dd',1);c.restore();
        }
    }
    c.save();c.translate(px,py);c.rotate(cam.yaw);
    c.shadowColor='#17393050';c.shadowBlur=4;
    c.beginPath();c.moveTo(0,-12);c.lineTo(8.3,8.4);c.lineTo(0,5.2);c.lineTo(-8.3,8.4);c.closePath();
    c.lineWidth=2.3;c.strokeStyle='#fff';c.stroke();c.fillStyle='#075c59';c.fill();c.restore();
    if(large){
        const metres=[500,250,100,50,25,10].find(m=>m*scale<w*.163)||10;
        c.save();c.translate(15,h-68);
        if(w>260&&h>225){
            c.fillStyle='#284b42';c.font='11px "Microsoft YaHei",sans-serif';c.textAlign='left';
            c.fillText(metres+' 米',0,-8);c.fillRect(0,0,metres*scale,2);
            c.fillRect(0,-3,1,5);c.fillRect(metres*scale,-3,1,5);
        }
        c.restore();
    }
}
function createAtlas(){
    const map=$('mapLarge'),list=$('landmarks'),query=$('query');
    const s={zoom:1,center:[144,0],active:null,group:0,area:0,near:false,search:false,filtered:LANDMARKS,marks:[],labels:[],geo:null};
    const draw=()=>{if($('atlas').open)drawPlan(map,true,s);};
    const fit=()=>{s.center=[144,0];s.zoom=1;draw();};
    const limitCenter=()=>{
        s.center[0]=clamp(s.center[0],terrain.grid.x,terrain.grid.x+terrain.size);
        s.center[1]=clamp(s.center[1],terrain.grid.y-terrain.size,terrain.grid.y);
    };
    function local(e){const r=map.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top];}
    function world([x,y]){
        const {left,top,scale}=s.geo;return [terrain.grid.x+(x-left)/scale,terrain.grid.y-(y-top)/scale];
    }
    function zoom(f,point){
        const start=point?world(point):null;
        s.zoom=clamp(f*s.zoom,.8,18);
        if(start){
            const {w,h}=s.geo,scale=Math.min(w,h)/terrain.size*s.zoom;
            s.center=[start[0]-(point[0]-w/2)/scale,start[1]+(point[1]-h/2)/scale];
        }
        limitCenter();draw();
    }
    function choose(p,scroll=true){
        s.active=p;
        $('placeName').textContent=p?.name||'没有匹配的地点';
        $('placeNote').textContent=p?.note||'可更换关键词、清除筛选或在图上点选。';
        for(const id of ['jumpWalk','jumpFly','navigate'])$(id).disabled=!p;
        for(const button of list.querySelectorAll('button')){
            const on=button.dataset.key===p?.id;
            button.setAttribute('aria-pressed',String(on));
            if(scroll&&on)button.scrollIntoView({block:'nearest'});
        }
        if(p&&s.geo&&s.zoom>1.1){
            const [x,y]=p.pin;
            if(Math.abs(x-s.center[0])*s.geo.scale>.4*s.geo.w||Math.abs(y-s.center[1])*s.geo.scale>.4*s.geo.h)s.center=[x,y];
        }
        // Offer the closest related door or parking row. Distance is straight-line,
        // keeping it distinct from the actual route length calculated by A*.
        const related=$('related');
        related.hidden=true;
        if(p){
            const kind=p.group===7?8:7;
            const nearby=LANDMARKS.filter(t=>t.group===kind)
                .map(t=>[t,dist2(t.pin,p.pin)]).sort((a,b)=>a[1]-b[1])[0];
            if(nearby&&nearby[1]<120){
                const [q,d]=nearby;
                related.hidden=false;
                related.textContent='附近'+typeLabel(kind)+' · '+Math.round(d)+' m ›';
                related.title=q.name+'，直线距离约 '+Math.round(d)+' 米';
                related.onclick=()=>{
                    reset();fillList(false,q);s.zoom=Math.max(4.8,s.zoom);s.center=q.pin.slice();draw();
                };
            }
        }
        draw();
    }
    function fillList(first=true,target=null){
        const words=query.value.trim().replace(/([本研])\s+(\d+)/g,'$1$2')
            .replace(/(一教|二教|三教|四教|图书馆|公寓|体育馆|食堂|[本研][一二三四五六七八九十0-9]+)(楼门|车棚|停车|车篮|单车|自行车|宿舍|入口|正门|东门|北门|西门|南门)/g,'$1 $2')
            .split(/\s+/).map(compact).filter(Boolean);
        s.search=words.length>0;
        s.filtered=LANDMARKS.filter(p=>(!s.group||p.group===s.group)&&(!s.area||p.area===s.area)&&matches(p,words));
        const pos=[cam.x,cam.y];
        if(s.near)s.filtered.sort((p,q)=>dist2(pos,p.anchor)-dist2(pos,q.anchor));
        list.replaceChildren();
        const box=document.createDocumentFragment();
        for(const p of s.filtered){
            const b=document.createElement('button');
            b.dataset.key=p.id;b.title='点击选中，双击步行跳转';
            const tag=document.createElement('span'),title=document.createElement('b'),distance=document.createElement('small');
            tag.className='type'+layer(p);tag.textContent=p.group===8?'停车':p.group===7?'楼门':GROUPS[p.group];
            title.textContent=p.name;
            distance.textContent=Math.round(dist2(p.anchor,pos))+' m';
            distance.title='距步行落点的直线距离';
            b.append(tag,title,distance);b.onclick=()=>choose(p,false);b.ondblclick=()=>jump(p,false);
            box.append(b);
        }
        list.append(box);list.scrollTop=0;
        if(!s.search&&!s.group&&!s.near&&!target&&s.zoom>1&&document.activeElement===query)fit();
        if(!s.filtered.length){
            const b=document.createElement('button');
            b.className='clearSearch';b.textContent='清除搜索与筛选';
            b.onclick=()=>{reset();fillList();query.focus();};list.append(b);
        }
        $('count').textContent=s.filtered.length+' 处地点';
        for(const b of $('groups').children)b.setAttribute('aria-pressed',String(+b.dataset.group===s.group));
        $('sortNear').setAttribute('aria-pressed',String(s.near));
        $('district').value=String(s.area);
        if(s.search&&s.filtered.length&&!s.near){
            const xs=s.filtered.map(p=>p.pin[0]),ys=s.filtered.map(p=>p.pin[1]);
            const w=Math.max(...xs)-Math.min(...xs),h=Math.max(...ys)-Math.min(...ys);
            if(w<640&&h<640){
                s.center=[(Math.min(...xs)+Math.max(...xs))*.5,(Math.min(...ys)+Math.max(...ys))*.5];
                s.zoom=clamp(.68*terrain.size/Math.max(150,w,h),1,7.4);
            }else{s.zoom=1;s.center=[144,0];}
        }
        choose(target||s.filtered[0]||null,!first);
    }
    const jump=(p,air)=>{
        if(!p)return;
        hideDialog();visitPlace(p,air);
    };
    const reset=()=>{query.value='';s.group=s.area=0;s.near=false;s.active=null;};
    for(const index of [0,7,8]){
        const b=document.createElement('button');
        b.textContent=index===0?'全部':typeLabel(index);
        b.dataset.group=String(index);b.onclick=()=>{s.group=index;fillList();};
        $('groups').append(b);
    }
    GROUPS.slice(0,7).forEach((name,i)=>$('district').add(new Option(i?name:'全部区域',i)));
    $('district').onchange=e=>{s.area=+e.target.value;fillList();};
    $('sortNear').onclick=()=>{
        s.near=!s.near;
        if(s.near){s.center=[cam.x,cam.y];s.zoom=Math.max(3.8,s.zoom);}
        else fit();
        fillList();
    };
    query.addEventListener('input',e=>{if(!e.isComposing)fillList();});
    query.addEventListener('compositionend',()=>fillList());
    query.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing&&s.filtered.length)jump(s.filtered[0],false);});
    $('jumpWalk').onclick=()=>jump(s.active,false);
    $('jumpFly').onclick=()=>jump(s.active,true);
    $('navigate').onclick=()=>{if(!s.active)return;hideDialog();startNavigation(s.active);};
    $('fit').onclick=fit;$('zoomIn').onclick=()=>zoom(1.42);$('zoomOut').onclick=()=>zoom(1/1.42);
    $('locate').onclick=()=>{s.center=[cam.x,cam.y];s.zoom=Math.max(2.3,s.zoom);draw();};
    map.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-150,150)*.0022),local(e));},{passive:false});
    let start=null;
    map.onpointerdown=e=>{
        if(start||e.button!==0)return;
        map.setPointerCapture(e.pointerId);
        start={id:e.pointerId,p:local(e),center:s.center.slice(),moved:false};
    };
    map.onpointermove=e=>{
        if(!start||start.id!==e.pointerId||!s.geo)return;
        const q=local(e),p=start.p;
        if(!start.moved&&dist2(q,p)<4)return;
        start.moved=true;map.style.cursor='grabbing';
        s.center=[start.center[0]-(q[0]-p[0])/s.geo.scale,start.center[1]+(q[1]-p[1])/s.geo.scale];
        limitCenter();draw();
    };
    map.onpointerup=e=>{
        if(!start||start.id!==e.pointerId)return;
        const drag=start;start=null;map.style.cursor='';
        if(drag.moved)return;
        const q=local(e),[x,y]=q;
        const found=s.labels.find(r=>x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3]);
        let nearest=null,best=13;
        for(const marker of s.marks){
            const d=dist2(marker.q,q);
            if(d<best){nearest=marker.p;best=d;}
        }
        if(nearest||found){choose(best<6?nearest:found?.[4]||nearest);return;}
        const picked=world(q),pin=[clamp(picked[0],-669,957),clamp(picked[1],-813,813)];
        const anchor=terrain.near(pin,35,.22)||terrain.rescue(pin).point;
        const shift=dist2(anchor,pin);
        const note=shift<.5?'可在此处步行，或从上方俯瞰。':'此处无法直接步行，步行落点已移至约 '+Math.round(shift)+' 米外的可达地面。';
        choose({id:'custom',name:'地图选点',pin,anchor,note,aim:null,fly:[pin[0],pin[1],84]});
    };
    map.onpointercancel=()=>{start=null;};map.onlostpointercapture=()=>{start=null;};
    return {draw,open(){
        showDialog('atlas');reset();s.zoom=1;s.center=[144,0];
        fillList(false,nearestPlace().point);requestAnimationFrame(draw);
    }};
}
