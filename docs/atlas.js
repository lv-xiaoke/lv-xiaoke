"use strict";
const projects = [
  {
    id:"enterprise-rag-qa", tone:"#77f4e8", hues:[180,206], orbit:.87,
    name:["Enterprise Agent","企业智能体"], category:["Agent systems","智能体系统"],
    about:["Check an expense claim against company policy in one conversation. The agent asks for missing details and can resume after a restart. The demo uses simulated records.",
      "在同一段对话里查报销进度、核对公司制度。智能体会追问缺失的信息，重启后也能继续查询。演示使用模拟数据。"],
    stack:["LangGraph","FastAPI","Chroma"]
  },
  {
    id:"enterprise-rag-platform", tone:"#ceb3ff", hues:[267,232], orbit:1.08,
    name:["RAG Platform","企业知识库"], category:["Retrieval","检索系统"],
    about:["Upload a PDF, ask a question and follow the citation back to the exact page and passage. Separate workspaces keep each tenant’s documents private.",
      "上传 PDF，提出问题，沿着答案里的引用定位到原文页码和段落。不同租户的文档在各自的工作空间内独立管理。"],
    stack:["pgvector","FastAPI","React"]
  },
  {
    id:"code_platform", tone:"#b0f699", hues:[130,191], orbit:.94,
    name:["CodeTop Local","CodeTop 本地版"], category:["Developer tools","开发者工具"],
    about:["Filter interview questions by company and frequency. Run solutions locally, get hints from an AI tutor and back up your notes and progress.",
      "按公司和考察频次筛选面试题，在本地运行代码。卡住时可以向 AI 助教要提示，练习进度和笔记都能备份。"],
    stack:["Python","React","SQLite"]
  },
  {
    id:"lesson-video-studio", tone:"#ffbc88", hues:[27,346], orbit:1.07,
    name:["Lesson Studio","知帧"], category:["Creative tools","创作工具"],
    about:["Turn an outline into a narrated lesson. Edit the script and storyboard, preview the voiceover and export the finished video as an MP4.",
      "从课程提纲开始，起草讲稿，逐节调整分镜和配音，预览完成后将整堂课在后台导出为 MP4 视频。"],
    stack:["Next.js","Remotion","Python"]
  },
  {
    id:"zhiguang", tone:"#8dc6ff", hues:[213,246], orbit:.89,
    name:["Zhiguang","知光"], category:["Backend systems","后端系统"],
    about:["Read discussions, generate summaries and ask follow-up questions. Behind the scenes, atomic counters and an event stream handle concurrent activity.",
      "阅读社区讨论，生成内容摘要，围绕帖子继续提问。后端通过原子计数和异步事件流处理高并发互动。"],
    stack:["Java 21","Redis","Kafka"]
  },
  {
    id:"open-source", tone:"#ff9bbe", hues:[339,284], orbit:1.07,
    name:["Open Source","开源贡献"], category:["Contributions","社区协作"],
    about:["Explore merged pull requests, from browser and bot controls in Orca to shell completions in Kubernetes. Each entry links to the upstream discussion.",
      "从 Orca 的浏览器与机器人控制，到 Kubernetes 的命令行补全，查看已合并的贡献与上游仓库里的讨论过程。"],
    stack:["Orca","Kubernetes","NoteGen"], url:"https://github.com/lv-xiaoke#user-content-open-source-contributions"
  }
];
const $ = key => document.querySelector(key);
let language = navigator.language.startsWith("zh") ? 1 : 0;
let focus = Math.max(0, projects.findIndex(p => p.id === location.hash.slice(1)));
function translate() {
  const pick = (a,b) => language ? b : a;
  document.documentElement.lang = pick("en","zh-CN");
  $("#language").textContent = pick("中文","EN");
  $("#title").textContent = pick("Project Atlas","项目星图");
  $("#hint").textContent = pick("Drag to rotate","拖动旋转星图");
  $("#reset").textContent = pick("Reset","复位");
  $("#plus").ariaLabel = pick("Zoom in","放大");
  $("#minus").ariaLabel = pick("Zoom out","缩小");
  $("nav").ariaLabel = pick("Projects","项目列表");
  projects.forEach((p,i) => {
    p.marker.lastChild.textContent = p.entry.lastChild.textContent = p.name[language];
    p.marker.ariaPressed = p.entry.ariaPressed = String(i === focus);
  });
  const p = projects[focus];
  $("article").style.setProperty("--tone",p.tone);
  $("#number").textContent = "0" + (focus + 1);
  $("#category").textContent = p.category[language];
  $("h1").textContent = p.name[language];
  $("#description").textContent = p.about[language];
  $("#stack").replaceChildren(...p.stack.map(item => {
    const tag = document.createElement("li");
    tag.textContent = item;
    return tag;
  }));
  $("#visit").href = p.url || "https://github.com/lv-xiaoke/" + p.id;
  $("#visit").textContent = p.url ? pick("View contributions","查看贡献") : pick("View on GitHub","查看仓库");
  document.title = p.name[language] + " · " + $("#title").textContent + " · Xiaoke Lv";
  if (field) positionPlanets();
}
$("#language").onclick = () => { language = 1 - language; translate(); };
window.addEventListener("hashchange", () => {
  focus = Math.max(0, projects.findIndex(p => p.id === location.hash.slice(1)));
  translate();
});
function seeded(seed) {
  return () => ((seed = Math.imul(seed,1664525) + 1013904223 >>> 0) / 4294967296);
}
function layer(w,h) {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  return canvas.getContext("2d");
}
// Render each world once at sprite resolution, using a lit spherical surface.
function planetSprite(p,i) {
  const c = layer(64,64), random = seeded(i + 9);
  const hue = p.hues[0], radius = [18,19,19,18,21,17][i];
  c.translate(32,32);
  function rings(start) {
    c.save();
    c.rotate(i === 0 ? -.36 : .37);
    [25,27,28,31].forEach((r,n) => {
      c.beginPath();
      c.strokeStyle = "hsl(" + hue + " 92% " + [60,91,72,65][n] + "%)";
      c.lineWidth = n === 1 ? 1.7 : .8;
      c.ellipse(0,0,r,r/4,0,start,start + Math.PI);
      c.stroke();
    });
    c.restore();
  }
  const ringed = i === 0 || i === 3;
  if (ringed) rings(Math.PI);
  for(let v=-radius; v<=radius; v++) {
    for(let u=-radius; u<=radius; u++) {
      const x=u/radius, y=v/radius;
      if (x*x+y*y > 1) continue;
      const z=Math.sqrt(Math.max(0,1-x*x-y*y));
      const light = .65*z - .56*y - .5*x;
      const surface = v + 3*Math.sin(x*2+i) - 3*z;
      const texture = ringed ? Math.cos(surface*1.45) :
        Math.sin(.32*u+.4*v) + Math.cos(.46*surface) + Math.sin(.7*y*u) + Math.sin(v*.68);
      const ocean = texture + random()*.8 < -.2;
      const value = 14 + 51*Math.max(0,light) + (ocean ? -7 : 7) + 5*texture + random()*9;
      const shine = z<.3 ? 18 : 0;
      c.fillStyle = "hsl(" + (ocean ? p.hues[1] : hue) + " 79% " + (Math.round(value/6)*6+shine) + "%)";
      c.fillRect(u,v,1,1);
    }
  }
  if(ringed) rings(0);
  return c.canvas;
}
const sky = $("#sky"), context = sky.getContext("2d"), space = $(".space");
let w,h,base,field,sparks,ignoreClick=false;
const motion = matchMedia("(prefers-reduced-motion: reduce)");
projects.forEach((p,i) => {
  for(const kind of ["entry","marker"]) {
    const b = document.createElement("button");
    b.className = kind === "marker" ? "planet" : "entry";
    b.style.setProperty("--tone",p.tone);
    b.append(planetSprite(p,i),document.createElement("span"));
    b.onclick = e => {
      if(ignoreClick && e.detail && kind === "marker") return;
      focus = i;
      translate();
      location.hash = p.id;
    };
    $(kind === "marker" ? "#planets" : "nav").append(b);
    p[kind] = b;
  }
});
translate();
function star(c,x,y,r,color) {
  c.fillStyle=color;
  c.fillRect(x-r,y,r*2+1,1);
  c.fillRect(x,y-r,1,r*2+1);
  if(r>1) c.fillRect(x-1,y-1,3,3);
}
function resize() {
  w=space.clientWidth;
  h=space.clientHeight - 46;
  const scale = Math.min(2,window.devicePixelRatio);
  sky.width=w*scale;
  sky.height=space.clientHeight*scale;
  context.setTransform(scale,0,0,scale,0,0);
  base = Math.min(w,h);
  const c=layer(w,space.clientHeight), random=seeded(42);
  sparks=[];
  for(let i=0;i<w*h/320;i++) {
    const x=Math.floor(random()*w), y=Math.floor(random()*h), t=random();
    c.globalAlpha=.2+.7*random();
    star(c,x,y,t>.99?2:t>.94?1:0,t>.93?"#fff0d4":"#9fcfff");
    if(i%21===0) sparks.push([x,y]);
  }
  for(let i=0;i<w*4;i++) {
    const x=Math.floor(random()*w);
    const y=Math.floor(h*(.76-.52*x/w+.12*(random()+random()+random()-1.5)));
    const side=random()>.96?3:1;
    c.fillStyle=random()>.5?"#8d91ff":"#8195fd";
    c.globalAlpha=random()*.4;
    c.fillRect(x,y,side,side);
  }
  if (window.innerWidth>840) {
    const fade=c.createLinearGradient(w*.86,0,w,0);
    fade.addColorStop(0,"#000");
    fade.addColorStop(1,"#0000");
    c.globalCompositeOperation="destination-in";
    c.fillStyle=fade;
    c.fillRect(0,0,w,c.canvas.height);
  }
  field=c.canvas;
  positionPlanets();
  draw(performance.now());
}
// Project circular orbits onto a tilted, foreshortened plane.
let yaw=0, tilt=.86, zoom=1;
function project(angle,radius) {
  const depth=Math.sin(angle)*radius;
  const perspective=1/(1-depth*.09);
  const rx=Math.min(.322*w,.63*h), ry=Math.min(.39*h,.55*w);
  return [w*.5+Math.cos(angle)*radius*rx*perspective*zoom,
    h*.46+depth*ry*tilt*perspective*zoom, perspective];
}
function ship(x,y) {
  const colors={a:"#83abf2",b:"#f6f9fa",c:"#ffc267",d:"#4971bf"};
  const rows=["         aaa","      abbbba","     abbdbb","  aaabbddb","  abbbbbba","   abbaa"," cc ab a","cc    a"];
  const size=base<430?1:2;
  rows.forEach((row,j) => [...row].forEach((code,i) => {
    if(colors[code]) {
      context.fillStyle=colors[code];
      context.fillRect(Math.floor(x)+i*size,Math.floor(y)+j*size,size,size);
    }
  }));
}
function draw(now) {
  const c=context, t=motion.matches?0:now*.001;
  c.clearRect(0,0,w,h+46);
  c.drawImage(field,0,0);
  sparks.forEach(([x,y],i) => {
    c.globalAlpha=.5+.5*Math.cos(i+t*1.6);
    star(c,x,y,1,"#c9fcff");
  });
  c.globalAlpha=1;
  for(const r of [.52,.87,.94,1.07,1.28]) {
    c.beginPath();
    for(let i=0;i<=180;i++) {
      const [x,y]=project(i*Math.PI/90,r);
      c.lineTo(x,y);
    }
    c.strokeStyle=r===1.07?"#a0def187":"#c4ccff54";
    c.setLineDash(r===.94 || r===1.28?[2,6]:[]);
    c.stroke();
  }
  const [cx,cy]=project(0,0);
  const rad=base*.17*zoom;
  const glow=c.createRadialGradient(cx,cy,0,cx,cy,rad);
  glow.addColorStop(0,"#fffad4");
  glow.addColorStop(.12,"#ffdb77");
  glow.addColorStop(.26,"#ff9f3e75");
  glow.addColorStop(.6,"#ff834427");
  glow.addColorStop(1,"#ff7d3000");
  c.fillStyle=glow;
  c.fillRect(cx-rad,cy-rad,2*rad,2*rad);
  const unit=Math.max(1.5,base/215)*zoom;
  c.save();
  c.translate(cx,cy);
  c.scale(unit,unit);
  c.globalAlpha=.83+.15*Math.cos(t*2);
  star(c,0,0,19,"#ffdb84");
  star(c,0,0,12,"#fff7ce");
  for(let i=-6;i<=6;i++){
    const width=[10,7,5,4,3,2,1][Math.abs(i)];
    c.fillStyle="#fffde4";
    c.fillRect(-width,i,2*width+1,1);
  }
  c.restore();
  const [sx,sy]=project(-.58+yaw,.52);
  ship(sx-6,sy-4+2*Math.cos(t));
}
function positionPlanets() {
  const widths = projects.map(p => p.marker.lastChild.offsetWidth);
  projects.forEach((p,i)=>{
    const [x,y,z]=project((i+4)*Math.PI/3+yaw,p.orbit);
    const size=Math.max(43,Math.min(122,base*.16)*z*zoom);
    p.marker.style.setProperty("--size",size+"px");
    p.marker.style.left=x+"px";
    p.marker.style.top=y+"px";
    const edge=widths[i]/2+1;
    p.marker.lastChild.style.transform="translateX("+(constrain(x,edge,w-edge)-x)+"px)";
  });
}
function constrain(n,min,max) { return Math.max(min,Math.min(n,max)); }
function magnify(delta) {
  zoom=constrain(zoom+delta,w<460 ? .89 : .76,1.09);
  positionPlanets();
  draw(performance.now());
}
$("#plus").onclick=()=>magnify(.1);
$("#minus").onclick=()=>magnify(-.1);
$("#reset").onclick=()=>{yaw=0; tilt=.86; zoom=1; magnify(0);};
space.addEventListener("wheel",e=>{
  if(e.ctrlKey || window.innerWidth<=840) return;
  e.preventDefault();
  magnify(-e.deltaY*.001);
},{passive:false});
let drag;
space.addEventListener("pointerdown",e=>{
  if(!e.isPrimary || e.button || e.target.closest(".controls")) return;
  ignoreClick=false;
  drag={x:e.clientX,y:e.clientY,yaw,tilt,id:e.pointerId};
});
space.addEventListener("pointermove",e=>{
  if(drag?.id!==e.pointerId) return;
  const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
  if(!ignoreClick && Math.hypot(dx,dy)<5) return;
  ignoreClick=true;
  space.setPointerCapture(e.pointerId);
  space.classList.add("drag");
  yaw=drag.yaw+dx*5/w;
  tilt=constrain(drag.tilt+dy*1.4/h,w<460 ? .72 : .59,.91);
  magnify(0);
});
for(const event of ["pointerup","pointercancel"]) {
  space.addEventListener(event,e=>{
    if(drag?.id===e.pointerId){drag=null;space.classList.remove("drag");}
  });
}
new ResizeObserver(resize).observe(space);
resize();
let frame, last=0;
function animate(now) {
  if(now-last>60) {draw(now);last=now;}
  if(!motion.matches) frame=requestAnimationFrame(animate);
}
motion.addEventListener("change",()=>{cancelAnimationFrame(frame);animate(performance.now());});
animate(performance.now());
