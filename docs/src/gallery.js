/* This page works without WebGL and never requests campus geometry. */
const byId = id => document.getElementById(id);
const album = byId('pictures'), search = byId('query'), viewer = byId('viewer');
const chapters = [
    ['全部',1,45],['清晨与校门',1,7],['樱桃河',8,12],['图书馆与教学区',13,18],
    ['学院与实验楼',19,30],['公寓与食堂',31,36],['操场与大活',37,42],['暮色',43,45]
];
let selected = 0, current = 0, shown = [];
const num = index => String(index + 1).padStart(2, '0');
const photo = index => 'photos/' + num(index) + '.webp';
function show(index) {
    const [title, text, time] = chapterNotes[index];
    current = index;
    byId('position').textContent = num(index) + ' / 45　 ·　' + time;
    byId('viewTitle').textContent = title;
    byId('viewNote').textContent = text;
    byId('large').alt = title + '。' + text;
    byId('large').src = photo(index);
    byId('tour').href = './#shot=' + (index + 1);
    byId('prev').hidden = byId('next').hidden = shown.length < 2;
    if (!viewer.open) viewer.showModal();
    history.replaceState(null,'','#photo=' + (index + 1));
}
function step(delta) {
    if (!shown.length) return;
    const i = shown.indexOf(current);
    show(shown[(i + delta + shown.length) % shown.length]);
}
function filter() {
    const [,first,last] = chapters[selected];
    const words = search.value.toLocaleLowerCase().trim().split(/\s+/);
    shown = [];
    album.replaceChildren();
    chapterNotes.forEach(([title, text, time], i) => {
        const source = [num(i),title,text,time].join(' ').toLocaleLowerCase();
        if (i+1 < first || i+1 > last || !words.every(w => source.includes(w))) return;
        shown.push(i);
        const item = document.createElement('button');
        item.className = 'shot';
        const image = new Image();
        image.width = 1440; image.height = 810; image.alt = '';
        image.removeAttribute('height');
        image.loading = shown.length <= 3 ? 'eager':'lazy';
        image.src = photo(i);
        const id = document.createElement('em'), name = document.createElement('b'), timing = document.createElement('small');
        id.textContent = num(i); timing.textContent = time;
        name.append(id, title);
        item.append(image,name,timing);
        item.setAttribute('aria-label','第 ' + (i+1) + ' 镜，' + title + '，' + time);
        item.onclick = () => show(i);
        album.append(item);
    });
    byId('count').textContent = shown.length + ' / 45';
    byId('noMatch').hidden = !!shown.length;
    Array.from(byId('groups').children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===selected)));
}
chapters.forEach(([title],i)=>{
    const b = document.createElement('button');
    b.textContent = title;
    b.onclick = () => {selected=i;search.value='';filter();};
    byId('groups').append(b);
});
search.oninput = filter;
byId('reset').onclick = ()=>{selected=0;search.value='';filter();search.focus();};
byId('close').onclick = () => viewer.close();
byId('next').onclick = () => step(1);
byId('prev').onclick = () => step(-1);
viewer.addEventListener('close',()=>history.replaceState(null,'',location.href.split('#')[0]));
viewer.onkeydown = event=>{
    if(event.key === 'ArrowLeft') step(-1);
    if(event.key === 'ArrowRight') step(1);
};
viewer.onclick = event=>{if(event.target===viewer)viewer.close();};
let start;
byId('large').onpointerdown = e=>{start = e.clientX;};
byId('large').onpointercancel = ()=>{start = undefined;};
byId('large').onpointerup = e=>{
    if (Math.abs(e.clientX-start)>45) step(e.clientX<start?1:-1);
    start = undefined;
};
filter();
const initial = /^#photo=(\d{1,2})$/.exec(location.hash);
if (initial && +initial[1]>=1 && +initial[1]<=45) show(+initial[1]-1);
