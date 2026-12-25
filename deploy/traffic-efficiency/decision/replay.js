(()=>{
'use strict';
const blue='#096798',rust='#b54723',ink='#18384f',grey='#526e80';
const bound=x=>Math.max(0,Math.min(1,x));
const between=(t,a,b)=>bound((t-a)/(b-a));
const smooth=x=>x*x*(3-2*x);
const label=(x,y,s,fill=ink,anchor='start')=>`<text x="${x}" y="${y}" text-anchor="${anchor}" fill="${fill}">${s}</text>`;
const car=(name,color=blue,vehicle='car')=>`<g data-item="${name}" color="${color}"><use href="#drive-${vehicle}"/></g>`;
const impact=(name='hit')=>`<g data-item="${name}" opacity="0"><circle r="19" fill="none" stroke="#cb4016" stroke-width="3"/><path d="M-7-7L7 7M-7 7L7-7" stroke="white" stroke-width="7"/><path d="M-7-7L7 7M-7 7L7-7" stroke="#c5431c" stroke-width="4.5"/></g>`;
const draw=(el,x,y,angle=0,scale=1)=>el.setAttribute('transform',`translate(${x} ${y}) rotate(${angle}) scale(${scale})`);
const show=(el,visible)=>el.setAttribute('opacity',visible?1:0);
const stop=(el,x,y,active)=>{draw(el,x,y);show(el,active)};
const trace=(el,d)=>el.setAttribute('d',d);
const trail=(id,colour=blue)=>`<path data-item="${id}" stroke="${colour}" fill="none" stroke-width="3.5" stroke-linecap="round" opacity=".77"/>`;
const brake=(id)=>`<g data-item="${id}" opacity="0" stroke="#d73319" stroke-linecap="round" stroke-width="4"><path d="M0 -11v6M0 5v6M-6 -9v5M-6 4v5"/></g>`;
const scenes={
  zoox:{
    duration:10,
    layout:`<path class="road" d="M0 36H560V196H471Q453 196 453 214V240H381V214Q381 196 363 196H0Z"/>
    <path class="lane" d="M0 40H560M0 125H560"/>
    ${label(15,25,'Zoox 无人车',blue)}
    ${label(16,168,'路肩',grey)}
    <g data-item="forecast">
      ${label(417,25,'预计来车将驶入车道',rust,'middle')}
      <path d="M417 126V62" stroke="${rust}" stroke-dasharray="7 5" stroke-width="3"/>
      <path d="M409 65L417 50 425 65Z" fill="${rust}"/>
    </g>
    <g data-item="parked">
      ${label(337,224,'来车实际停在路肩',rust,'end')}
      <path d="M345 217L390 195 410 189" fill="none" stroke="${rust}" stroke-width="1.7"/>
    </g>
    ${trail('tail')}${car('side',rust)}${car('main')}${brake('lamp')}${impact()}`,
    render(e,t){
      const u=between(t,0,8);
      const x=45+320*(1.25*u-.1*u**2-.15*u**7);
      const v=between(x,154,365),y=82+79*smooth(v);
      const angle=Math.atan(79*6*v*(1-v)/211)*180/Math.PI;
      draw(e.main,x,y,angle,1.55);
      draw(e.side,417,166+53*(1-between(t,0,3.7))**2,-90,1.52);
      show(e.forecast,t>=1.1);
      show(e.parked,t>=3.7);
      trace(e.tail,'M5 82H'+Math.min(x,154)+(v?`C${154+211*v/3} 82 ${154+422*v/3} ${82+79*v*v} ${x} ${y}`:''));
      const a=angle*Math.PI/180;
      draw(e.lamp,x-36*Math.cos(a),y-36*Math.sin(a),angle,1.16);
      show(e.lamp,t>=6.25);
      stop(e.hit,400,161,t>=8);
      return [t<1.1?'右侧车辆正驶向主路':t<2.25?'Zoox 预判对方会继续前进':t<3.7?'Zoox 减速，向右避让':t<6.25?'对方已停在路肩，Zoox 仍向右避让':t<8?'Zoox 紧急制动，距离已不足':'Zoox 与停在路肩的车辆相撞','轨迹示意'];
    }
  },
  xpeng:{
    duration:10,
    layout:`<rect class="road" y="52" width="560" height="136"/>
    <path class="lane" d="M0 56H560M0 184H560"/>
    <path class="lane" stroke-dasharray="27 17" d="M0 120H560"/>
    ${label(12,27,'左后方货车',rust)}
    ${label(535,224,'原车道前车',grey,'end')}
    ${trail('tail')}${car('front',grey,'truck')}${car('rear',rust,'truck')}${car('main')}
    ${brake('frontLamp')}${brake('lamp')}
    <text data-item="tag" y="223" fill="${blue}" text-anchor="middle">小鹏 X9</text>
    <path data-item="leader" stroke="${blue}" stroke-width="1.65"/>
    ${impact()}`,
    render(e,t){
      const sec=Math.min(5.3,t/1.48);
      // Longitudinal progress reaches zero speed at :37. The driver presses the accelerator at :38.
      const d=Math.min(2,Math.max(0,sec-2)),f=Math.min(1.4,Math.max(0,sec-2));
      const x=70+86*(Math.min(sec,2)+d-d*d/4)+3*between(sec,5,5.3)**2;
      const front=239+75.5*(Math.min(sec,2)+f-f*f/2.8);
      const u=(x-70)/258, y=152-39*u*u*(2-u);
      const a=Math.atan(-39*u*(4-3*u)/258);
      draw(e.front,front,152,0,1.5);
      draw(e.rear,225-48*(5.3-sec),88,0,1.5);
      draw(e.main,x,y,a*180/Math.PI,1.56);
      e.tag.setAttribute('x',x);
      trace(e.leader,`M${x} 201V${y+24}`);
      trace(e.tail,`M0 152H70C${70+86*u} 152 ${70+172*u} ${152-26*u*u} ${x} ${y}`);
      stop(e.frontLamp,front-69,152,sec>=2);
      draw(e.lamp,x-36*Math.cos(a),y-36*Math.sin(a),a*180/Math.PI,1.2);
      show(e.lamp,sec>=2&&sec<5);
      stop(e.hit,294,105,sec===5.3);
      return [sec<2?'前车较慢，X9 开始向左变道':sec<3?'前车急刹，X9 跟着减速':sec<4?'变道约 55% 时，驾驶人介入转向':sec<5?'X9 跨线停下，左后方货车继续靠近':sec<5.3?'驾驶人踩下加速踏板，X9 再次起步':'变道尚未完成，左后方货车追尾','11:50:'+(33+Math.floor(sec))];
    }
  }
};
const reduce=matchMedia('(prefers-reduced-motion:reduce)');
const icon=d=>`<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
const players=new Map();
const observer=new IntersectionObserver(entries=>{
  for(const entry of entries){
    const state=players.get(entry.target);
    state.visible=entry.intersectionRatio>=.55;
    state.sync();
  }
},{threshold:[0,.55]});
for(const box of document.querySelectorAll('[data-replay]')){
  const {layout,duration,render}=scenes[box.dataset.replay];
  const source=box.querySelector('.source');
  const name=box.closest('figure').querySelector('h4').textContent;
  box.insertAdjacentHTML('afterbegin',`<svg class="footage" viewBox="0 0 560 240" role="img" aria-label="${name}">${layout}</svg>
  <div class="phase"><span></span><span class="stamp"></span></div>
  <div class="tools"><button type="button" class="run">${icon('<path class="pause-icon" d="M5 3h5v18H5zM14 3h5v18h-5z"/><path class="go-icon" d="M5 3L21 12 5 21Z"/>')}</button>
  <input aria-label="${name}，回放进度" type="range" min="0" max="1000" step="1" value="0">
  <button type="button" class="reset" title="从头重播" aria-label="从头重播">${icon('<path d="M5 8V3M5 8h5M5 8a8.4 8.4 0 1 1-1 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')}</button></div>`);
  box.querySelector('.tools').append(source);
  const e=Object.fromEntries([...box.querySelectorAll('[data-item]')].map(n=>[n.dataset.item,n]));
  const button=box.querySelector('.run'),range=box.querySelector('input'),caption=box.querySelector('.phase span'),stamp=box.querySelector('.stamp');
  let t=0,req,prev=0;
  const state={visible:false,paused:reduce.matches,sync};
  function paint(){
    const [desc,clock]=render(e,t);
    if(desc!==caption.textContent)caption.textContent=desc;
    if(clock!==stamp.textContent)stamp.textContent=clock;
    range.value=Math.round(t/duration*1000);
    range.setAttribute('aria-valuetext',clock+'，'+desc);
  }
  function tick(now){
    if(now-prev>=32){
      t=(t+Math.min((now-prev)/1000,.1))%duration;
      prev=now;
      paint();
    }
    req=requestAnimationFrame(tick);
  }
  function sync(){
    cancelAnimationFrame(req);
    const active=state.visible&&!state.paused&&!document.hidden;
    box.toggleAttribute('data-freeze',!active);
    button.title=active?'暂停':'播放';
    button.setAttribute('aria-label',button.title);
    if(active){prev=performance.now();req=requestAnimationFrame(tick)}
  }
  button.addEventListener('click',()=>{state.paused=!state.paused;sync()});
  box.querySelector('.reset').addEventListener('click',()=>{t=0;state.paused=false;paint();sync()});
  range.addEventListener('input',()=>{state.paused=true;t=duration*Number(range.value)/1000;sync();paint()});
  players.set(box,state);
  observer.observe(box);
  paint();
}
document.addEventListener('visibilitychange',()=>players.forEach(s=>s.sync()));
})();
