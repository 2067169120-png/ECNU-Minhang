/* Fine exterior collision, connected route graph, safe placement and river camera path. */
const STEP_LIMIT=.565;
const dist2=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const lerpPoint=(a,b,u)=>a.map((v,j)=>mix(v,b[j],u));
const angleTo=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1]);
const nearestOn=(p,a,b)=>{
    const x=b[0]-a[0],y=b[1]-a[1];
    const t=clamp(((p[0]-a[0])*x+(p[1]-a[1])*y)/Math.max(.00001,x*x+y*y),0,1);
    return [a[0]+t*x,a[1]+t*y];
};
class Surface {
    constructor(grid,walk,street,links,campus,air){
        this.roofs=air;
        this.grid=grid;this.walk=walk;this.street=street;this.links=links;this.campus=campus;
        this.table=Array.from({length:256},(_,i)=>i===0?null:i<30?(i-29)*.1:i<65?(i-30)*.02:.7+(i-65)*.063);
        this.roads=[];
        for(const r of campus.roads){
            for(let j=1;j<r.p.length;j++){
                const v=r.p[j],a=r.p[j-1];
                this.roads.push({a:[a[0],-a[1]],b:[v[0],-v[1]],title:r.n,type:r.t,w:r.w});
            }
        }
        this.size=grid.N/grid.ppm;
        this.offsets=[1,this.size,-1,-this.size,1+this.size,this.size-1,-1-this.size,1-this.size];
    }
    height(x,y){
        const g=this.grid,i=Math.round((x-g.x)*g.ppm),j=Math.round((g.y-y)*g.ppm);
        if(i<0||j<0||i>=g.N||j>=g.N)return null;
        return this.table[this.walk[j*g.N+i]];
    }
    at(p){return this.height(p[0],p[1]);}
    clearance(x,y){
        const g=this.grid,n=g.N/2,i=Math.round((x-g.x)*g.ppm/2),j=Math.round((g.y-y)*g.ppm/2);
        const top=i<0||j<0||i>=n||j>=n?0:this.roofs[j*n+i]*.5;
        return Math.max(.85,top+.82,(this.height(x,y)??0)+.85);
    }
    fly(x,y,z,dx,dy,dz){
        const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.16));
        let hit=false;
        const attempt=(a,b)=>{
            const xx=clamp(x+a,-920,1130),yy=clamp(y+b,-986,997);
            const floor=this.clearance(xx,yy);
            if(floor>z+.34)return false;
            x=xx;y=yy;z=Math.max(z,floor);
            return true;
        };
        z=clamp(z+dz,this.clearance(x,y),474);
        for(let i=0;i<n;i++){
            const a=dx/n,b=dy/n;
            if(attempt(a,b))continue;
            hit=true;
            if(Math.abs(a)>Math.abs(b)){if(!attempt(a,0))attempt(0,b);}
            else if(!attempt(0,b))attempt(a,0);
        }
        return [x,y,z,hit];
    }
    point(ix){return [ix%this.size+this.grid.x+.5,this.grid.y-Math.floor(ix/this.size)-.5];}
    id(x,y){return (Math.floor(this.grid.y-y)*this.size+Math.floor(x-this.grid.x));}
    clear(a,b){
        // Traverse every 25 cm cell crossed, including both sides of an
        // exact diagonal corner. Equal tests for smoothing and actual motion.
        const g=this.grid,N=g.N,S=g.ppm,walk=this.walk,T=this.table;
        const x=(a[0]-g.x)*S+.5,y=(g.y-a[1])*S+.5;
        const endX=(b[0]-g.x)*S+.5,endY=(g.y-b[1])*S+.5;
        let i=Math.floor(x),j=Math.floor(y);
        const ex=Math.floor(endX),ey=Math.floor(endY);
        if(i<0||j<0||i>=N||j>=N||ex<0||ey<0||ex>=N||ey>=N)return false;
        const dx=endX-x,dy=endY-y,sx=Math.sign(dx),sy=Math.sign(dy);
        const tx=dx?1/Math.abs(dx):Infinity,ty=dy?1/Math.abs(dy):Infinity;
        let ax=dx?(sx>0?i+1-x:x-i)*tx:Infinity;
        let ay=dy?(sy>0?j+1-y:y-j)*ty:Infinity;
        let z=T[walk[j*N+i]];
        if(z===null)return false;
        while(i!==ex||j!==ey){
            const xx=i!==ex&&(j===ey||ax<=ay+1e-10);
            const yy=j!==ey&&(i===ex||ay<=ax+1e-10);
            if(xx&&yy&&(!walk[j*N+i+sx]||!walk[(j+sy)*N+i]))return false;
            if(xx){i+=sx;ax+=tx;}
            if(yy){j+=sy;ay+=ty;}
            const h=T[walk[j*N+i]];
            if(h===null||Math.abs(h-z)>STEP_LIMIT)return false;
            z=h;
        }
        return true;
    }
    open(p,r=.27){
        if(this.at(p)===null)return false;
        if(!r)return true;
        const [x,y]=p;
        return this.height(x-r,y)!=null&&this.height(x+r,y)!=null&&this.height(x,y-r)!=null&&this.height(x,y+r)!=null;
    }
    near(p,radius=105,margin=.31){
        if(this.open(p,margin)&&this.snap(p,3.8)>=0)return p.slice();
        const g=this.grid;
        let best,bd=Infinity;
        // A bounded spiral finds the closest safe quarter-metre cell, including courtyard edges.
        const cx=Math.round(p[0]*4),cy=Math.round(p[1]*4);
        const test=(i,j)=>{
            let d=i*i+j*j;
            if(d>=bd)return;
            let xy=[(cx+i)*.25,(cy+j)*.25];
            if(this.open(xy,margin)&&this.snap(xy,3.8)>=0){best=xy;bd=d;}
        };
        for(let r=0;r<=radius*4&&r*r<=bd;r++){
            for(let i=-r;i<=r;i++){
                test(i,-r);test(i,r);
                if(i!==-r&&i!==r){test(-r,i);test(r,i);}
            }
        }
        return best;
    }
    road(p,requireName=false){
        let bd=Infinity,road=null;
        for(const r of this.roads){
            if(requireName&&!r.title)continue;
            const point=nearestOn(p,r.a,r.b);
            const d=dist2(p,point);
            if(d<bd){bd=d;road={...r,point,dist:d};}
        }
        return road;
    }
    rescue(p){
        const candidates=[];
        for(const r of this.roads){
            const loc=nearestOn(p,r.a,r.b),dist=dist2(p,loc);
            candidates.push([dist,loc,r]);
        }
        candidates.sort((a,b)=>a[0]-b[0]);
        for(const [d,loc,r] of candidates){
            const point=this.near(loc,Math.max(1.9,r.w*.45),.44);
            if(point&&this.snap(point,2.7)!=-1)return {point,title:r.title||'最近道路',angle:angleTo(r.a,r.b),dist:d};
        }
        return {point:BY_ID.west.anchor.slice(),title:'光华门',angle:angleTo(BY_ID.west.anchor,BY_ID.west.aim)};
    }
    move(x,y,dx,dy){
        let z=this.height(x,y);
        if(z===null)return [x,y,0,true];
        const d=Math.hypot(dx,dy),n=Math.max(1,Math.ceil(d/.096));
        dx/=n;dy/=n;
        let hit=false;
        const attempt=(a,b)=>{
            const hh=this.height(x+a,y+b);
            if(hh===null||Math.abs(hh-z)>STEP_LIMIT||(a&&b&&!this.clear([x,y],[x+a,y+b])))return false;
            x+=a;y+=b;z=hh;return true;
        };
        for(let j=0;j<n;j++){
            if(attempt(dx,dy))continue;
            hit=true;
            if(Math.abs(dx)>Math.abs(dy)){
                if(!attempt(dx,0))attempt(0,dy);
            }else if(!attempt(0,dy))attempt(dx,0);
        }
        return [x,y,z,hit];
    }
    snap(p,r=6){
        const i=this.id(...p),n=Math.ceil(r);
        let best=-1,dmax=r;
        for(let y=-n;y<=n;y++)for(let x=-n;x<=n;x++){
            const k=i+x+y*this.size;if(!this.links[k])continue;
            const t=this.point(k);let d=dist2(p,t);
            if(d<dmax&&this.clear(p,t)){best=k;dmax=d;}
        }
        return best;
    }
    // A* runs over validated edges. Navigation is for this model only.
    async plan(a,b,yieldCheck=null){
        if(this.at(a)==null||this.at(b)==null)return null;
        if(dist2(a,b)<23&&this.clear(a,b))return [a,b];
        const start=this.snap(a),goal=this.snap(b);
        if(start<0||goal<0)return null;
        const W=this.size,N=W*W;
        if(!this.cost){
            this.cost=new Float32Array(N);this.parents=new Int32Array(N);
            this.flags=new Uint16Array(N);this.serial=0;
        }
        if(++this.serial>32000){this.serial=1;this.flags.fill(0);}
        let {cost,parents,flags,links,street}=this;
        const seen=this.serial,closed=seen+32768;
        const ex=goal%W,ey=Math.floor(goal/W);
        let nodes=[],weights=[],count=0;
        function push(id,g){
            const dx=Math.abs(id%W-ex),dy=Math.abs(Math.floor(id/W)-ey);
            const score=g+(.414214*Math.min(dx,dy)+Math.max(dx,dy))*10.55;
            let k=nodes.length;nodes.push(id);weights.push(score);
            while(k>0){
                const parent=(k-1)>>1;
                if(weights[parent]<=score)break;
                nodes[k]=nodes[parent];weights[k]=weights[parent];k=parent;
            }
            nodes[k]=id;weights[k]=score;
        }
        function pop(){
            const head=nodes[0],n=nodes.pop(),w=weights.pop();
            let k=0,s=nodes.length;
            if(s===0)return head;
            while(k*2+1<s){
                let c=k*2+1;
                if(c+1<s&&weights[c+1]<weights[c])c++;
                if(weights[c]>=w)break;
                nodes[k]=nodes[c];weights[k]=weights[c];k=c;
            }
            weights[k]=w;nodes[k]=n;return head;
        }
        flags[start]=seen;cost[start]=0;parents[start]=-1;push(start,0);
        while(nodes.length){
            const i=pop();
            if(flags[i]===closed)continue;
            if(i===goal){
                const keys=[];let k=i;
                while(k!==-1&&keys.length<N){keys.push(this.point(k));k=parents[k];}
                keys.reverse();keys.unshift(a);keys.push(b);
                // Conservative string pulling shortens grid corners, without crossing solids or water.
                const path=[a];
                for(let j=0;j<keys.length-1;){
                    let v=Math.min(keys.length-1,j+16);
                    while(v>j+1&&!this.clear(keys[j],keys[v]))v--;
                    if(!this.clear(keys[j],keys[v]))return null;
                    if(dist2(keys[j],keys[v])>.001)path.push(keys[v]);
                    j=v;
                }
                return path;
            }
            flags[i]=closed;
            const mask=links[i];
            for(let k=0;k<8;k++){
                if((mask&(1<<k))===0)continue;
                const j=i+this.offsets[k];
                if(flags[j]===closed)continue;
                const v=cost[i]+street[j]*(k>=4?1.414214:1);
                if(flags[j]!==seen||v<cost[j]-.0001){
                    flags[j]=seen;parents[j]=i;cost[j]=v;push(j,v);
                }
            }
            if((++count&32767)===0&&yieldCheck){
                if(!await yieldCheck())return null;
            }
        }
        return null;
    }
}
class Track {
    constructor(keys,spline=false){
        this.points=[];
        if(spline){
            for(let i=0;i<keys.length-1;i++){
                const a=keys[Math.max(0,i-1)],b=keys[i],c=keys[i+1],d=keys[Math.min(keys.length-1,i+2)];
                for(let j=0;j<32;j++){
                    const t=j/32;
                    this.points.push(b.map((v,k)=>v+.5*t*((c[k]-a[k])+t*((2*a[k]-5*v+4*c[k]-d[k])+t*(-a[k]+3*v-3*c[k]+d[k])))));
                }
            }
            this.points.push(keys[keys.length-1]);
        }else this.points=keys;
        this.cum=[0];
        for(let i=1;i<this.points.length;i++)this.cum.push(this.cum[i-1]+dist2(this.points[i-1],this.points[i]));
        this.length=this.cum[this.cum.length-1];
    }
    index(d){
        let lo=0,hi=this.cum.length-1;
        while(hi-lo>1){let m=(lo+hi)>>1;if(this.cum[m]<=d)lo=m;else hi=m;}
        return lo;
    }
    at(d){
        d=clamp(d,0,this.length);
        let i=this.index(d);
        const t=(d-this.cum[i])/Math.max(.00001,this.cum[i+1]-this.cum[i]);
        return lerpPoint(this.points[i],this.points[i+1],t);
    }
    closest(p,after=0){
        let best=Infinity,d=0;
        for(let i=Math.max(0,this.index(after)-2);i<this.points.length-1;i++){
            const a=this.points[i],b=this.points[i+1],q=nearestOn(p,a,b),dist=dist2(q,p);
            if(dist<best){best=dist;d=this.cum[i]+dist2(a,q);}
        }
        return {distance:best,position:d};
    }
}
