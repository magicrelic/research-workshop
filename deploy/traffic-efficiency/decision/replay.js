(()=>{
'use strict';
const paths = {"keep":[[44.574,0.0],[46.702,0.0],[48.824,0.0],[50.921,0.0],[52.978,0.0],[54.985,-0.0],[56.936,-0.0],[58.827,-0.0],[60.66,-0.0],[62.442,-0.0],[64.183,-0.0],[65.893,-0.0],[67.583,-0.0],[69.261,-0.0],[70.935,-0.0],[72.608,-0.0],[74.285,-0.0],[75.966,-0.0],[77.651,-0.0],[79.34,-0.0],[81.031,-0.0],[82.723,-0.0],[84.415,-0.0],[86.106,-0.0],[87.796,-0.0],[89.485,-0.0],[91.171,-0.0],[92.855,-0.0],[94.538,-0.0],[96.22,-0.001],[97.901,-0.001],[99.58,-0.001],[101.259,-0.001],[102.937,-0.001],[104.615,-0.001],[106.293,-0.001],[107.97,-0.001],[109.647,-0.001],[111.323,-0.001],[112.999,-0.001],[114.675,-0.001],[116.351,-0.001],[118.026,-0.001],[119.701,-0.001],[121.376,-0.001],[123.05,-0.001],[124.724,-0.001],[126.399,-0.001],[128.073,-0.001],[129.746,-0.001],[131.42,-0.001],[133.093,-0.001],[134.766,-0.001],[136.44,-0.001],[138.113,-0.001],[139.786,-0.001],[141.458,-0.001],[143.131,-0.001],[144.804,-0.001],[146.477,-0.001],[148.149,-0.001],[149.822,-0.001],[151.494,-0.002],[153.166,-0.002],[154.838,-0.002],[156.51,-0.002],[158.182,-0.002],[159.854,-0.002],[161.527,-0.002],[163.199,-0.002],[164.871,-0.002],[166.543,-0.002],[168.215,-0.002],[169.887,-0.002],[171.56,-0.002],[173.232,-0.002],[174.904,-0.002],[176.575,-0.002],[178.247,-0.002],[179.919,-0.002],[181.59,-0.002]],"change":[[44.574,0.0],[46.702,0.001],[48.824,0.005],[50.921,0.023],[52.976,0.07],[54.979,0.157],[56.921,0.291],[58.798,0.471],[60.612,0.694],[62.37,0.956],[64.082,1.251],[65.759,1.574],[67.411,1.924],[69.047,2.295],[70.674,2.686],[72.298,3.093],[73.921,3.514],[75.547,3.943],[77.174,4.377],[78.806,4.812],[80.439,5.244],[82.075,5.668],[83.714,6.08],[85.355,6.476],[87.0,6.851],[88.648,7.203],[90.299,7.53],[91.954,7.828],[93.613,8.094],[95.276,8.327],[96.942,8.526],[98.611,8.691],[100.282,8.823],[101.956,8.926],[103.631,9.005],[105.307,9.063],[106.983,9.109],[108.659,9.15],[110.335,9.193],[112.009,9.24],[113.683,9.29],[115.356,9.34],[117.028,9.388],[118.7,9.434],[120.372,9.476],[122.044,9.514],[123.717,9.548],[125.389,9.578],[127.061,9.605],[128.733,9.628],[130.405,9.648],[132.077,9.666],[133.749,9.681],[135.421,9.693],[137.093,9.704],[138.766,9.713],[140.438,9.721],[142.11,9.727],[143.782,9.732],[145.454,9.736],[147.126,9.739],[148.799,9.742],[150.471,9.744],[152.143,9.746],[153.815,9.747],[155.487,9.748],[157.159,9.749],[158.831,9.749],[160.503,9.75],[162.175,9.75],[163.847,9.75],[165.518,9.75],[167.19,9.75],[168.861,9.75],[170.533,9.75],[172.205,9.75],[173.876,9.75],[175.548,9.75],[177.22,9.75],[178.891,9.75],[180.563,9.75]],"followA":[[0.001,9.751],[2.129,9.751],[4.249,9.751],[6.349,9.751],[8.433,9.751],[10.517,9.751],[12.612,9.751],[14.717,9.751],[16.825,9.751],[18.929,9.751],[21.026,9.751],[23.119,9.751],[25.214,9.751],[27.313,9.751],[29.415,9.751],[31.517,9.751],[33.616,9.751],[35.714,9.751],[37.811,9.751],[39.91,9.751],[42.009,9.751],[44.109,9.751],[46.209,9.751],[48.308,9.751],[50.406,9.751],[52.505,9.751],[54.603,9.752],[56.703,9.752],[58.802,9.752],[60.901,9.752],[62.999,9.752],[65.098,9.752],[67.197,9.752],[69.296,9.752],[71.395,9.752],[73.493,9.752],[75.592,9.752],[77.691,9.752],[79.79,9.752],[81.888,9.752],[83.987,9.752],[86.086,9.752],[88.185,9.752],[90.283,9.752],[92.382,9.752],[94.481,9.752],[96.58,9.752],[98.679,9.752],[100.777,9.752],[102.876,9.752],[104.975,9.752],[107.074,9.752],[109.172,9.752],[111.271,9.752],[113.37,9.752],[115.469,9.752],[117.567,9.753],[119.666,9.753],[121.765,9.753],[123.864,9.753],[125.963,9.753],[128.061,9.753],[130.16,9.753],[132.259,9.753],[134.358,9.753],[136.456,9.753],[138.555,9.753],[140.654,9.753],[142.753,9.753],[144.851,9.753],[146.95,9.753],[149.049,9.753],[151.148,9.753],[153.247,9.753],[155.345,9.753],[157.444,9.753],[159.543,9.753],[161.642,9.753],[163.74,9.753],[165.839,9.753],[167.938,9.753]],"followB":[[0.001,9.751],[2.129,9.751],[4.249,9.751],[6.349,9.751],[8.433,9.751],[10.517,9.751],[12.612,9.751],[14.717,9.751],[16.825,9.751],[18.929,9.751],[21.026,9.751],[23.119,9.751],[25.214,9.751],[27.313,9.751],[29.415,9.751],[31.517,9.751],[33.616,9.751],[35.701,9.751],[37.712,9.751],[39.617,9.751],[41.404,9.751],[43.01,9.752],[44.254,9.752],[45.537,9.752],[46.921,9.752],[48.412,9.752],[49.953,9.752],[51.58,9.752],[53.325,9.752],[55.206,9.752],[57.209,9.752],[59.221,9.752],[61.166,9.752],[63.015,9.752],[64.759,9.752],[66.409,9.752],[68.018,9.752],[69.656,9.752],[71.372,9.752],[73.135,9.752],[74.861,9.752],[76.525,9.752],[78.132,9.752],[79.703,9.752],[81.291,9.752],[82.96,9.751],[84.726,9.751],[86.499,9.751],[88.214,9.751],[89.862,9.751],[91.451,9.751],[93.017,9.751],[94.619,9.751],[96.313,9.751],[98.133,9.751],[100.022,9.751],[101.876,9.751],[103.652,9.75],[105.332,9.75],[106.93,9.75],[108.48,9.75],[110.045,9.75],[111.689,9.75],[113.427,9.75],[115.174,9.75],[116.869,9.75],[118.505,9.75],[120.089,9.75],[121.658,9.75],[123.272,9.75],[124.984,9.75],[126.805,9.75],[128.635,9.75],[130.403,9.75],[132.088,9.75],[133.697,9.75],[135.256,9.75],[136.82,9.749],[138.457,9.749],[140.19,9.749],[141.94,9.749]],"delay":[[40.71,-12.79],[41.07,-12.34],[41.74,-11.52],[42.57,-10.5],[43.32,-9.56],[43.95,-8.75],[44.87,-7.57],[46.64,-5.44],[49.66,-2.66],[53.37,-0.59],[57.76,0.45],[62.0,0.34],[64.82,-0.1]],"mainA":[[0.0,0.0],[12.41,-0.04],[25.07,-0.01],[37.59,0.01],[50.06,0.05],[62.8,-0.08],[75.46,-0.16],[88.61,-0.31],[102.34,-0.35],[116.3,-0.49],[130.07,-0.77]],"early":[[40.91,-12.57],[42.22,-10.96],[44.59,-8.19],[48.02,-4.83],[49.98,-3.3],[52.44,-1.5]],"mainB":[[0.0,0.0],[12.42,-0.04],[25.07,-0.02],[37.6,0.01],[46.31,0.08],[49.24,0.05]]};
const blue='#096798',rust='#b54723',ink='#18384f',grey='#526e80';
const bound=x=>Math.max(0,Math.min(1,x));
const between=(t,a,b)=>bound((t-a)/(b-a));
const smooth=x=>x*x*(3-2*x);
const interpolate=(t,points)=>{
  let i=1;
  while(i<points.length-1 && t>points[i][0])i++;
  const [a,x]=points[i-1],[b,y]=points[i];
  return x+(y-x)*between(t,a,b);
};
const label=(x,y,s,fill=ink,anchor='start')=>`<text x="${x}" y="${y}" text-anchor="${anchor}" fill="${fill}">${s}</text>`;
const lane=(y,h,offset=0)=>`<rect class="road" y="${y}" width="560" height="${h}"/><path class="lane" d="M0 ${y+3}h560M0 ${y+h-3}h560"/><path class="lane" stroke-dasharray="25 16" stroke-dashoffset="${offset}" d="M0 ${y+h/2}h560"/>`;
const car=(name,color=blue,vehicle='car')=>`<g data-item="${name}" color="${color}"><use href="#drive-${vehicle}"/></g>`;
const impact=(name='hit')=>`<g data-item="${name}" opacity="0"><circle r="19" fill="none" stroke="#cb4016" stroke-width="3"/><path d="M-7-7L7 7M-7 7L7-7" stroke="white" stroke-width="7"/><path d="M-7-7L7 7M-7 7L7-7" stroke="#c5431c" stroke-width="4.5"/></g>`;
const draw=(el,x,y,angle=0,scale=1)=>el.setAttribute('transform',`translate(${x} ${y}) rotate(${angle}) scale(${scale})`);
const show=(el,visible)=>el.setAttribute('opacity',visible?1:0);
const stop=(el,x,y,active)=>{draw(el,x,y);show(el,active)};
const trace=(el,d)=>el.setAttribute('d',d);
const trail=(id,colour=blue)=>`<path data-item="${id}" stroke="${colour}" fill="none" stroke-width="3.5" stroke-linecap="round" opacity=".77"/>`;
const brake=(id)=>`<g data-item="${id}" opacity="0" stroke="#d73319" stroke-linecap="round" stroke-width="4"><path d="M0 -11v6M0 5v6M-6 -9v5M-6 4v5"/></g>`;
const scenes={
  ford:{
    duration:9.6,
    layout:`<image href="decision/ford.png" x="0" y="0" width="560" height="138" preserveAspectRatio="none"/>
    <rect data-item="frame" x="1.5" y="1.5" width="181" height="135" stroke="#f7b643" stroke-width="3" fill="none"/>
    ${['前 2 秒','前 1 秒','碰撞时'].map((s,i)=>`<rect x="${i*188+6}" y="6" width="70" height="23" fill="#132938" rx="2"/>${label(i*188+41,24,s,'white','middle')}`).join('')}
    <rect y="141" width="560" height="99" class="road"/>
    <path class="lane" d="M0 181H560M0 232H560"/>
    ${label(16,168,'福特 Mach-E',blue)}${label(510,168,'静止前车',rust,'end')}
    ${trail('tail')}${car('main')}${car('other',rust)}${impact()}`,
    render(e,t){
      // Collision-relative times. Slow the final 400 ms to expose both recorded detections.
      const ahead=interpolate(t,[[0,2],[4.2,.4],[5.7,.2],[7.2,0]]);
      const x=455-202*ahead;
      draw(e.frame,ahead>1?0:ahead>0?188:376,0);
      draw(e.other,501,206);draw(e.main,x,206);trace(e.tail,`M21 206H${x}`);
      stop(e.hit,478,206,ahead===0);
      return [ahead>.4?'前方有静止车，记录中尚未检出':ahead>.2?'检出静止车，距前车 15 米':ahead>0?'距离缩至 8 米，仍未自动制动':'撞上前车，自动紧急制动未触发',ahead>0?'碰撞前 '+(Math.ceil(ahead*10)/10).toFixed(1)+' 秒':'碰撞时'];
    }
  },
  zoox:{
    duration:9.6,
    layout:`<path class="road" d="M0 34H560V185H466Q450 185 450 201V240H364V201Q364 185 348 185H0Z"/>
    <path class="lane" d="M0 41H560M0 129H560"/>
    <path d="M407 144V61" stroke="${rust}" stroke-width="3" stroke-dasharray="7 5" fill="none"/>
    <path d="M399 64L407 49 415 64Z" fill="${rust}"/>
    ${label(18,24,'无人车',blue)}${label(407,24,'预测：对方将驶入车道',rust,'middle')}
    ${label(20,165,'路肩',grey)}${label(304,222,'实际：对方停在路肩',rust,'end')}
    <path d="M314 214L356 184 386 173" fill="none" stroke="${rust}" stroke-width="1.7"/>
    <path data-item="aim" d="M190 84C297 84 317 150 413 161" fill="none" stroke="${blue}" stroke-dasharray="6 6" stroke-width="2.6"/>
    ${trail('tail')}${car('side',rust)}${car('main')}${impact()}`,
    render(e,t){
      const x=interpolate(t,[[0,36],[2.5,190],[4.3,287],[5.6,342],[6.5,365],[7.1,372]]);
      const u=between(x,190,397),y=84+76*smooth(u);
      const angle=Math.atan(76*6*u*(1-u)/207)*180/Math.PI;
      draw(e.main,x,y,angle);draw(e.side,407,159+55*(1-smooth(between(t,0,3.3))),-90);
      show(e.aim,t>=1.1&&t<7.1);
      trace(e.tail,'M5 84H'+Math.min(x,190)+Array.from({length:24},(_,i)=>{let j=(i+1)/24*u;return u?`L${190+j*207} ${84+76*smooth(j)}`:''}).join(''));
      stop(e.hit,395,158,t>=7.1);
      return [t<2.5?'右侧来车靠近，系统预计它会继续前进':t<3.8?'无人车减速，向右避让':t<7.1?'对方已经停下，正好挡住避让路线':'无人车急刹，仍与停下的车相撞','轨迹示意'];
    }
  },
  xpeng:{
    duration:9.6,
    layout:`${lane(36,164)}
    ${label(18,25,'左后方货车',rust)}${label(256,25,'小鹏 X9',blue,'middle')}${label(541,225,'原车道的前车',grey,'end')}
    <path data-item="leader" stroke="${blue}" stroke-width="1.5"/>
    ${trail('tail')}${car('front',grey,'truck')}${car('rear',rust,'truck')}${car('main')}${brake('frontLamp')}${brake('lamp')}${impact()}`,
    render(e,t){
      const sec=Math.min(5,t/1.52),shift=interpolate(sec,[[0,0],[.65,.025],[1.4,.13],[2,.25],[3,.55],[4,.69],[5,.71]]);
      const x=256+smooth(between(sec,4.7,5))*4,y=159-82*shift;
      const front=461-116*smooth(between(sec,2,4)),rear=59+8*sec+92*smooth(between(sec,2,5.25));
      e.leader.setAttribute('d',`M256 33V${y-17}`);
      draw(e.front,front,159);draw(e.rear,rear,77);
      draw(e.main,x,y,-8*smooth(between(sec,0,1))*(1-.6*smooth(between(sec,3,4))));
      trace(e.tail,`M0 159H34C128 159 185 ${y+3} ${x} ${y}`);
      stop(e.frontLamp,front-46,159,sec>=2);stop(e.lamp,x-23,y+2,sec>=2&&sec<4.8);stop(e.hit,236,90,sec===5);
      return [sec<2?'左侧有空隙，小鹏开始向左变道':sec<3?'前车急刹，小鹏跟着减速':sec<4?'变道约 55%，驾驶人介入转向':sec<5?'变道途中停车，左后方货车逼近':'驾驶人踩加速踏板，左后方货车追尾','11:50:'+(33+Math.floor(sec))];
    }
  },
  song:{
    duration:9.6,
    layout:`${label(14,24,'盘桥出口',ink)}${label(546,24,'大客车旁空间不足',rust,'end')}
    ${lane(32,83)}${label(14,144,'汇入主路后',ink)}${label(546,144,'等后车通过再变道',blue,'end')}
    ${lane(152,82)}
    <path d="M475 193H560" stroke="white" stroke-width="3.5"/>
    ${car('leader',grey)}${car('bus',rust,'bus')}${trail('a')}${car('upper')}
    ${car('other',rust)}${trail('b')}${car('lower')}
    <g data-item="warning"><path d="M310 53L325 53M310 47v12M325 47v12" stroke="#ba4222" stroke-width="3" fill="none"/></g>`,
    render(e,t){
      const top=smooth(between(t,0,4)),x=58+230*top,y=94-17*smooth(between(t,1,3.9));
      const truck=114+150*smooth(between(t,0,3.8));
      draw(e.leader,211+138*top,53);draw(e.bus,truck,53);draw(e.upper,x,y,-6*top,.92);
      trace(e.a,`M20 94C${x*.68} 94 ${x*.8} 94 ${x} ${y}`);
      show(e.warning,t>3.35);
      const change=smooth(between(t,4.2,7.2));
      const low=interpolate(t,[[0,143],[2,207],[4.2,241],[6,322],[7.5,427]]),ly=213-40*change-6*Math.sin(Math.PI*between(t,.8,3));
      draw(e.other,27+t*78,173);draw(e.lower,low,ly,-17*Math.sin(Math.PI*change),.92);
      trace(e.b,`M70 213H143Q185 ${t<3?ly:204} ${Math.min(231,low)} ${t<3?ly:213} C${Math.min(low,300)} 213 ${Math.min(low,320)} ${ly} ${low} ${ly}`);
      return [t<3.35?'两次并线，目标车道都有车接近':t<4.25?'上图驾驶人接管，下图等后车通过':t<7.2?'后车通过后，下图的车辆开始并线':'下图等待下一处空隙，在实线前并入','轨迹示意'];
    }
  },
  response:{
    duration:10.5,
    layout:`${label(14,24,'本车保持车道',blue)}${label(546,24,'后车继续直行',rust,'end')}
    ${lane(32,84)}${trail('ka')}${trail('fa',rust)}${car('keep')}${car('followA',rust)}
    ${label(14,144,'本车向右换道',blue)}${label(546,144,'后车减速跟随',rust,'end')}
    ${lane(152,84)}${trail('kb')}${trail('fb',rust)}${car('change')}${car('followB',rust)}
    <g data-item="gap"><path d="M485 107V233M416 224V233" stroke="${rust}" stroke-dasharray="4 3" stroke-width="1.7"/>
    <path d="M416 231H485" stroke="${rust}" stroke-width="2"/>
    ${label(476,184,'相差 9.3 米',rust,'end')}</g>`,
    render(e,t){
      const time=Math.min(8,t),frame=time*10;
      for(const [name,id,y] of [['keep','ka',53],['followA','fa',53],['change','kb',173],['followB','fb',173]]){
        plot(e[name],e[id],paths[name],frame,40,y,2.65,4.28,.83);
      }
      show(e.gap,time===8);
      return [time<1.4?'两组从相同位置出发，蓝车选择不同动作':time<4.5?'蓝车换道，右侧车道的后车开始减速':time<8?'对照上下两辆橙车，行驶距离拉开':'8 秒后，换道组的后车少走了 9.3 米',time.toFixed(1)+' 秒'];
    }
  },
  merge:{
    duration:10.5,
    layout:`${label(14,23,'提前汇入',blue)}${label(546,23,'误以为来车会让行',rust,'end')}
    ${label(14,143,'推迟汇入',blue)}${label(546,143,'等来车先过',rust,'end')}
    ${[0,120].map(y=>`<g transform="translate(0 ${y})">
    <path d="M194 31L250 89H560M0 89H560" fill="none" stroke="#d4e1e8" stroke-width="45"/>
    <path class="lane" d="M0 67H197M0 111H560M212 18L260 67H560" />
    <path d="M197 67H264" class="lane" stroke-dasharray="22 12"/>
    </g>`).join('')}
    ${trail('ta')}${trail('tb')}${car('early')}${car('mainB',rust)}${impact()}
    ${car('delay')}${car('mainA',rust)}`,
    render(e,t){
      const n=between(t,0,8)*12;
      plot(e.mainB,null,paths.mainB,n,34,89,4.2,3.7,.72);
      plot(e.early,e.ta,paths.early,n,34,89,4.2,3.7,.72);
      stop(e.hit,247,86,n>=5);
      plot(e.mainA,null,paths.mainA,n,34,209,4.2,3.7,.72);
      plot(e.delay,e.tb,paths.delay,n,34,209,4.2,3.7,.72);
      return [n<3.3?'主路来车继续前行，没有让行':n<5?'上图的蓝车继续汇入，下图的蓝车等待':n<8?'上图发生碰撞，下图让主路来车先过':'下图的蓝车在来车通过后完成汇入','仿真轨迹'];
    }
  }
};
function plot(el,tail,points,frame,x,y,sx,sy,k){
  const n=Math.min(points.length-1,frame);
  const i=Math.min(Math.floor(n),points.length-2),q=n-i,a=points[i],b=points[i+1];
  const dx=(b[0]-a[0])*sx,dy=(b[1]-a[1])*sy;
  const px=x+a[0]*sx+dx*q,py=y+a[1]*sy+dy*q;
  draw(el,px,py,Math.atan2(dy,dx)*180/Math.PI,k);
  if(tail)trace(tail,'M'+points.slice(0,i+1).map(([u,v])=>[x+u*sx,y+v*sy]).join('L')+`L${px} ${py}`);
}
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
  const fallback=box.nextElementSibling;
  if (fallback?.matches('.ego-road,.ego-time')) fallback.setAttribute('hidden','');
}
document.addEventListener('visibilitychange',()=>players.forEach(s=>s.sync()));
})();
