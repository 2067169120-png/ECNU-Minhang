/* Film and map coordinates are metres, in the exterior scene. Each point keeps its own viewing direction.
   [id, group, display name, walking anchor, aim, aerial camera, map pin, short field note] */
const GROUPS=['全部','校门','河岸','教学','科研','生活','文体','楼门','停车'];
let LANDMARKS, BY_ID;
function loadPlaces(){
    LANDMARKS=JSON.parse(source('places')).map(([id,group,name,anchor,aim,fly,pin,note,tags,area],n)=>({id,group,name,anchor,aim,fly,pin,note,tags,area,n}));
    BY_ID=Object.fromEntries(LANDMARKS.map(p=>[p.id,p]));
}
const RIVER_PATH=[
    [-263,-84.5,4.6],[-236,-89.5,4.5],[-203,-92,4.8],[-179,-93,4.1],[-148,-101,4.0],
    [-122,-97,6.9],[-101,-93,7.4],[-72,-88,7.2],[-54,-81,5.4],[-33,-72,4.7],
    [-8,-62,4.2],[12,-49,4.6],[30,-34,5.6],[47,-17,6.1],[56,1,6.9],
    [82,14,6.6],[106,26,5.8],[129,38,5.2],[152,61,5.7],[164,87,6.5],
    [177,117,6.4],[180,143,6.8],[187,166,7.1],[208,180,6.4],[232,193,5.1],[256,200,4.5],[281,201,5.1],[312,197,8.7],[347,195,13.4]
];
const RIVER_CAPTIONS=[[0,'化学楼南岸'],[145,'河滨路桥头'],[205,'樱桃河 · 生态岛'],[320,'岛桥与林荫'],[394,'艺传楼水岸'],[513,'大夏路桥'],[586,'大学生活动中心'],[661,'夏雨厅北岸']];
