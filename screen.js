"use strict";
const $ = id => document.getElementById(id);
const film=$("film"), cinema=$("cinema"), book=$("book"), scrub=$("scrub");
const {shots,chapters}=tour;
const pad=n=>String(n).padStart(2,"0");
const clock=s=>pad(Math.floor(s/60))+":"+pad(Math.floor(s%60));
const shotAt=s=>Math.max(0,shots.findLastIndex(a=>a.at<=s+.0001));
const cover=()=>cinema.classList.contains("cover");
const thumb=i=>"thumb/"+pad(i+1)+".jpg";
const asset=()=> "output/NANCHANG_SUN_"+quality+".mp4";
let chosen=0,cue=-1,timer,quality="HD",pending=null,wasPlaying=false;
let buffering;
function hideBuffer(){
  clearTimeout(buffering);
  $("buffer").hidden=true;
}
function waitForVideo(){
  hideBuffer();
  buffering=setTimeout(()=>{
    if(!cover()&&!film.error&&(film.readyState<3||film.seeking))$("buffer").hidden=false;
  },350);
}
for(const name of ["waiting","seeking"])film.addEventListener(name,waitForVideo);
for(const name of ["playing","canplay","seeked","error","ended","pause"])film.addEventListener(name,hideBuffer);
film.controls=false;
film.tabIndex=-1;
function flag(button,yes){
  if(yes) button.setAttribute("aria-current","true");
  else button.removeAttribute("aria-current");
}
function icon(id,name,label){
  $(id).querySelector("use").setAttribute("href","#i-"+name);
  $(id).setAttribute("aria-label",label);
}
function draw(){
  const s=pending?.time??film.currentTime;
  scrub.value=s;
  scrub.style.setProperty("--p",Math.min(100,s*100/72)+"%");
  scrub.setAttribute("aria-valuetext",clock(s));
  $("elapsed").textContent=clock(s)+" / 01:12";
  const i=shotAt(s);
  if(i===cue)return;
  cue=i;
  $("now").textContent=pad(i+1)+"　"+shots[i].name;
  const chapter=chapters.findLastIndex(c=>i>=c[1]);
  [...$("chapters").children].forEach((b,j)=>flag(b,j===chapter));
}
function notice(message=""){
  $("notice").hidden=!message;
  $("notice").textContent=message;
}
function wake(){
  clearTimeout(timer);
  cinema.classList.remove("sleep");
  if(!film.paused)timer=setTimeout(()=>cinema.classList.add("sleep"),2350);
}
function showMovie(){
  cinema.classList.remove("cover");
  wake();
}
function play(){
  showMovie();
  film.focus({preventScroll:true});
  if(pending){pending.play=true;return}
  if(film.ended) film.currentTime=0;
  film.play().catch(e=>{
    if(e.name!=="AbortError"&&!film.error)notice("浏览器暂停了放映，请点播放键继续。");
  });
}
function toggle(){
  if(pending){pending.play=!pending.play;return}
  if(film.paused) play();
  else film.pause();
}
function seek(s,resume){
  showMovie();
  if(pending){pending.time=s;pending.play=resume;draw();return}
  if(!film.readyState){
    pending={time:s,play:resume};
    if(resume)film.play().catch(()=>{});
    waitForVideo();draw();return;
  }
  film.currentTime=s;
  draw();
  if(resume)play();
}
const jump=i=>seek(shots[Math.min(shots.length-1,Math.max(0,i))].at,true);
function step(d){
  const i=shotAt(pending?.time??film.currentTime);
  if(i+d<0||i+d>=shots.length)return;
  seek(shots[i+d].at,pending?.play??!film.paused);
}
function resize(){
  if(document.fullscreenElement)document.exitFullscreen();
  else if(cinema.requestFullscreen)cinema.requestFullscreen().catch(()=>notice("当前浏览器无法切换全屏。"));
  else if(film.webkitEnterFullscreen){showMovie();film.webkitEnterFullscreen()}
}
function setQuality(res){
  if(!pending)pending={time:film.currentTime,play:!film.paused};
  quality=res;
  notice();
  document.querySelectorAll("[data-res]").forEach(b=>b.setAttribute("aria-pressed",String(quality===b.dataset.res)));
  film.src=asset();
  film.load();
}
document.querySelectorAll("[data-res]").forEach(b=>b.onclick=()=>{
  if(quality!==b.dataset.res||film.error)setQuality(b.dataset.res);
});
film.addEventListener("loadedmetadata",()=>{
  if(!pending)return;
  const hold=pending;
  pending=null;
  if(hold.time>0)film.currentTime=hold.time;
  draw();
  if(hold.play)play();
});
film.addEventListener("error",()=>{
  if(quality==="4K"){
    setQuality("HD");
    notice("当前设备无法播放 4K，已切回高清。");
  }else{
    pending=null;
    notice(location.protocol==="file:"?"无法载入影片，请确认 output 文件夹与网页在同一目录，或直接打开 MP4。":"影片加载失败，请检查网络后点右上角的 1080p 重试。");
  }
});
film.onplaying=()=>{notice();icon("toggle","pause","暂停");wake()};
film.onpause=()=>{icon("toggle","play","播放");wake()};
film.onended=()=>{cinema.classList.add("cover");film.currentTime=0;draw()};
film.ontimeupdate=draw;
film.onvolumechange=()=>icon("sound",film.muted?"silent":"sound",film.muted?"打开声音":"静音");
$("poster").onclick=play;
$("toggle").onclick=film.onclick=toggle;
$("forward").onclick=()=>step(1);
$("back").onclick=()=>step(-1);
$("sound").onclick=()=>film.muted=!film.muted;
$("full").onclick=resize;
scrub.oninput=()=>{seek(+scrub.value,pending?.play??!film.paused);wake()};
cinema.onpointermove=cinema.onpointerdown=cinema.onfocusin=wake;
cinema.addEventListener("click",e=>{if(e.detail&&e.target.closest("button"))e.target.closest("button").blur()});

for(const [i,[name,first,coverIndex]] of chapters.entries()){
  const b=document.createElement("button");
  b.innerHTML='<span class="scene"><img alt="" src="'+thumb(coverIndex)+'"><time>'+clock(shots[first].at)+'</time></span><b><em>'+pad(i+1)+'</em>'+name+'</b>';
  b.onclick=()=>jump(first);
  $("chapters").append(b);
}
function select(i){
  chosen=(i+shots.length)%shots.length;
  const shot=shots[chosen],n=pad(chosen+1);
  $("folio").textContent=n+" / "+shots.length+"　"+clock(shot.at)+(shot.at%1?".5":"");
  $("capt").textContent=shot.name;
  $("desc").textContent=shot.desc;
  $("raw").href=$("large").href=$("plate").src=shot.art;
  $("plate").alt=shot.name;
  $("clean").href="UHD/"+n+".png";
  [...$("grid").children].forEach((b,j)=>flag(b,j===chosen));
  const grid=$("grid"),target=grid.children[chosen];
  const d=target.getBoundingClientRect(),g=grid.getBoundingClientRect();
  if(d.top<g.top+2)grid.scrollTop-=g.top-d.top+4;
  if(d.bottom>g.bottom-2)grid.scrollTop+=d.bottom-g.bottom+4;
}
for(const [i,shot] of shots.entries()){
  const b=document.createElement("button");
  b.innerHTML='<img loading="lazy" alt="" src="'+thumb(i)+'">'+pad(i+1)+"　"+shot.name;
  b.onclick=()=>select(i);
  $("grid").append(b);
}
function openBook(){
  wasPlaying=pending?.play??!film.paused;
  film.pause();
  if(pending)pending.play=false;
  book.showModal();
  book.scrollTop=0;
  select(shotAt(pending?.time??film.currentTime));
}
$("catalog").onclick=$("now").onclick=openBook;
$("close").onclick=()=>book.close();
book.onclick=e=>{
  if(e.target===book){
    const b=book.getBoundingClientRect();
    if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)book.close();
  }
};
book.onclose=()=>{if(wasPlaying)play()};
$("prev").onclick=()=>select(chosen-1);
$("next").onclick=()=>select(chosen+1);
$("jump").onclick=()=>{wasPlaying=false;book.close();jump(chosen)};
document.addEventListener("keydown",e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return;
  const dir=e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0;
  if(book.open){if(dir){e.preventDefault();select(chosen+dir)}return}
  if(e.target===scrub && dir)return;
  if(dir){e.preventDefault();step(dir)}
  if(e.code==="Space"&&!e.repeat&&(!cover()||!e.target.matches("button:focus-visible"))){
    e.preventDefault();toggle();
  }
  if(e.code==="KeyF")resize();
  if(e.code==="KeyM")film.muted=!film.muted;
});
draw();
