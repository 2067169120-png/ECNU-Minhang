/* The photography table is sampled in seconds at its declared fps.
   Samples indexed by the same shot can interpolate. A cut always wins. */
let flights=null;
function durationOf(table){
    return flights?flights.frames.length/flights.fps:table.at(-1).start+table.at(-1).seconds;
}
function filmPose(table,time,aspect){
    const {frames,fps}=flights;
    const frame=Math.min(frames.length-1,Math.max(0,time*fps));
    const i=Math.min(frames.length-1,Math.floor(frame+1e-8));
    const a=frames[i],b=frames[i+1]||a,index=a[0],shot=table[index];
    const u=a[0]===b[0]?Math.max(0,frame-i):0;
    const sample=k=>a[k]+(b[k]-a[k])*u;
    const delta=b[4]-a[4];
    const yaw=a[4]+Math.atan2(Math.sin(delta),Math.cos(delta))*u;
    const lens=sample(7),x=sample(1),y=sample(2),z=sample(3);
    const fov=2*Math.atan(18/lens/Math.max(1,aspect))*180/Math.PI;
    return {index,shot,phase:shot.phase,frame:i,
        camera:{x,y,z,yaw,pitch:sample(5),shiftY:sample(6),lens,focus:sample(8),iris:sample(9),fov}};
}
const STROLLS=[
    ['library','entry-library1','沿花境登图书馆石阶','从广场出发，走到折角玻璃门前。'],
    ['bay-T01','entry-teach1','从单车旁走进一教门廊','沿东翼找楼名、门灯与扶手。'],
    ['fourth','entry-teach8','穿过四教南广场','从停车带前看弧墙和门阶。'],
    ['bay-B01','entry-residence1','河西公寓的楼前小路','绕过车轮，看看一号楼的门厅。'],
    ['bay-L07','entry-library2','从林下走上东侧平台','从迁至树下的单车旁走向图书馆侧门。'],
    ['northbridge','island','从北桥穿过生态岛','沿林间小道走到南桥桥头。']
];
