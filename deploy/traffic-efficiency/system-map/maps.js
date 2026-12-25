(()=>{
const maps={"wh":{"bounds":[[30.391227048952327,114.062],[30.660586278815586,114.539]],"places":[[232,59,"汉口"],[165,186,"汉阳"],[303,139,"武昌"],[405,114,"东湖",1],[341,231,"南湖",1],[316,32,"长江",1,-55],[103,81,"汉江",1,12],[447,257,"光谷"],[88,198,"经开区"]],"points":[{"name":"月湖桥一带","xy":[30.56793,114.2441],"shift":[-33,-26],"desc":"钛媒体根据乘客和市民反馈，列出月湖桥隧道附近的停驶情况。","source":"https://finance.sina.com.cn/cj/2026-04-01/doc-inhszayx4911260.shtml","credit":"钛媒体"},{"name":"墨水湖大桥","xy":[30.54101,114.22722],"shift":[-39,-8],"desc":"汉阳区江城大道跨墨水湖路段有车辆故障报告。","source":"https://finance.sina.com.cn/cj/2026-04-01/doc-inhszayx4911260.shtml","credit":"钛媒体"},{"name":"东风大道高架","xy":[30.49187,114.15189],"shift":[-24,56],"desc":"一名驾驶人称，他在东风大道高架上追尾了一辆停在路中的萝卜快跑。","source":"https://finance.sina.cn/2026-04-01/detail-inhsyncf5034581.d.html","credit":"中国经营报"},{"name":"南三环","xy":[30.50506,114.21304],"shift":[-12,44],"desc":"目击者在太子湖大桥至白沙洲大桥途中看见无人车停在路中。","source":"https://www.thepaper.cn/newsDetail_forward_32873476","credit":"澎湃新闻转载"},{"name":"杨泗港长江大桥","xy":[30.50944,114.25731],"shift":[18,52],"desc":"记者在二环线杨泗港长江大桥附近看到一辆无人车开着双闪停在最左侧车道。","source":"https://www.thepaper.cn/newsDetail_forward_32869860","credit":"上游新闻现场报道"},{"name":"雄楚高架","xy":[30.51208,114.35543],"shift":[16,-39],"desc":"雄楚高架有车辆故障报告。","source":"https://finance.sina.com.cn/cj/2026-04-01/doc-inhszayx4911260.shtml","credit":"钛媒体"},{"name":"民族大道","xy":[30.49588,114.39145],"shift":[4,70],"desc":"约 22 时，记者在中南民族大学北区学生公寓和北 2 门附近各看到一辆车停在路中，后车绕行。","source":"https://finance.sina.cn/2026-04-01/detail-inhsyncf5034581.d.html","credit":"中国经营报现场报道"},{"name":"高新大道","xy":[30.48782,114.45271],"shift":[6,-36],"desc":"高新大道沿线有车辆故障报告。","source":"https://finance.sina.com.cn/cj/2026-04-01/doc-inhszayx4911260.shtml","credit":"钛媒体"}]},"sf":{"bounds":[[37.72986948847819,-122.535],[37.82210174484976,-122.357]],"places":[[35,221,"太平洋",1],[471,56,"旧金山湾",1],[167,32,"金门大桥",1,-5],[395,158,"市中心"],[102,275,"日落区"],[166,96,"普雷西迪奥"],[430,243,"米慎湾"],[76,136,"列治文区"]],"points":[{"xy":[37.7817173006,-122.4531704308],"name":"普雷西迪奥高地","shift":[-31,-34],"stamp":"16:34","address":"Geary Blvd × Spruce St","id":"101003179733","note":"信号灯熄灭，左转车停在路口中央。"},{"xy":[37.77217562,-122.44584127],"name":"金门公园东侧","shift":[-34,37],"stamp":"18:20","address":"999 Masonic Ave","id":"101003180272","note":"车辆堵在路口至少 15 分钟，后车借对向车道绕行。"},{"xy":[37.7729129756,-122.4766943095],"name":"金门公园北侧","shift":[-23,-18],"stamp":"18:58","address":"18Th Ave × Fulton St","id":"101003180459","note":"4 辆车占住两条东行车道，其他车辆借对向车道绕行。"},{"xy":[37.80561721,-122.42018735],"name":"俄罗斯山","shift":[-25,-26],"stamp":"19:45","address":"2654 Hyde St","id":"101003180688","note":"车辆等待右转时占用了人行横道。"},{"xy":[37.77213716381451,-122.43048498150284],"name":"海斯谷","shift":[16,45],"stamp":"20:06","address":"Fillmore St × Haight St","id":"101003180785","note":"车辆停在路口不动。"},{"xy":[37.7467553726,-122.458728393],"name":"双峰以西","shift":[-21,-22],"stamp":"20:32","address":"Laguna Honda Blvd × Woodside Ave","id":"101003180876","note":"4 辆车阻碍 K、L、M 线接驳车通行。"},{"xy":[37.7731334104,-122.4374228206],"name":"海斯谷","shift":[16,45],"stamp":"21:40","address":"Divisadero St × Oak St","id":"101003181064","note":"车辆停在交叉口中央，阻挡交通。"},{"xy":[37.77402781,-122.43945375],"name":"海斯谷","shift":[16,45],"stamp":"21:43","address":"421 Broderick St","id":"101003181078","note":"车辆挡住了 Broderick 与 Fell 的交叉口。"},{"xy":[37.77296511,-122.44548994],"name":"金门公园东侧","shift":[-34,37],"stamp":"21:57","address":"1681 Fell St","id":"101003181113","note":"车辆并排停放，占据左转车道。"},{"xy":[37.78292541,-122.43247294],"name":"西增区","shift":[27,-26],"stamp":"22:10","address":"1426 Fillmore St","id":"101003181137","note":"市民反映无人车停车位置不当。"},{"xy":[37.7707476135,-122.4248526496],"name":"米慎区","shift":[42,11],"stamp":"23:20","address":"Guerrero St × Laguna St","id":"101003181347","note":"车辆停在路口，其他车辆被迫绕行。"}]}};
const credits='<a href="https://openfreemap.org/" target="_blank" rel="noopener">OpenFreeMap</a> · <a href="https://openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a> · <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a>';
for(const [city,data] of Object.entries(maps)){
 const el=document.getElementById('reach-'+city);
 const bounds=L.latLngBounds(data.bounds);
 const m=L.map(el,{scrollWheelZoom:false,zoomSnap:0,zoomAnimation:false,attributionControl:false,maxBounds:bounds,maxBoundsViscosity:1,boxZoom:false});
 const center=m.unproject(m.project(bounds.getNorthWest(),0).add(m.project(bounds.getSouthEast(),0)).divideBy(2),0);
 let z;
 function fit(){
   m.setMinZoom(0);
   m.invalidateSize({pan:false});
   z=m.getBoundsZoom(bounds,true);
   m.setMinZoom(z).setMaxZoom(z+3).setView(center,z,{animate:false});
   el.style.setProperty('--pin-scale',Math.min(1.15,el.clientWidth/540));
 }
 fit();
 L.control.attribution({prefix:false}).addTo(m).addAttribution(credits);
 L.control.scale({imperial:false,maxWidth:90}).addTo(m);
 L.imageOverlay('system-map/'+city+'.svg',bounds).addTo(m);
 for(const [x,y,name,water,angle] of data.places){
    const loc=m.unproject(m.project(bounds.getNorthWest(),0).add(m.project(bounds.getSouthEast(),0).subtract(m.project(bounds.getNorthWest(),0)).scaleBy(L.point(x/540,y/354))),0);
    const html='<div class="reach-place'+(water?' water':'')+'"><span style="rotate:'+(angle||0)+'deg">'+name+'</span></div>';
    L.marker(loc,{interactive:false,keyboard:false,zIndexOffset:-1000,icon:L.divIcon({className:'',iconSize:[0,0],html})}).addTo(m);
 }
 const dots=L.layerGroup().addTo(m);
 m.on('popupopen',({popup})=>{
   const box=popup.getElement();
   box.style.translate='';
   const r=box.getBoundingClientRect(), area=el.getBoundingClientRect();
   const shift=(a,b)=>Math.max(a,Math.min(0,b));
   const dx=shift(area.left+8-r.left,area.right-8-r.right);
   const dy=shift(area.top+8-r.top,area.bottom-8-r.bottom);
   box.classList.toggle('offset',!!(dx||dy));
   box.style.translate=dx+'px '+dy+'px';
 });
 m.on('dragstart zoomstart',()=>m.closePopup());
 function render(){
   dots.clearLayers();
   const groups=new Map();
   for(const point of data.points){
     const key=m.getZoom()-z>=2 && point.id?point.id:point.name;
     if(!groups.has(key))groups.set(key,[]);
     groups.get(key).push(point);
   }
   for(const group of groups.values()){
     const p=group[0];
     const position=L.latLngBounds(group.map(d=>d.xy)).getCenter();
     let [dx,dy]=p.shift;
     let label=p.name;
     if(p.id && m.getZoom()-z>=2){
       label=p.stamp;
       if(p.name==='金门公园东侧')dy=p.stamp==='18:20'?28:-32;
       if(p.name==='海斯谷'){dy=p.stamp==='21:40'?35:-30;dx=p.stamp==='21:43'?-26:18}
     }
     const html='<div class="reach-pin"><i style="width:'+Math.hypot(dx,dy)+'px;transform:rotate('+Math.atan2(dy,dx)+'rad)"></i><span style="left:'+dx+'px;top:'+dy+'px;transform:translate('+(p.name==='东风大道高架'||p.name==='高新大道'?'-50%':dx<0?'-100%':'0')+',-50%)">'+label+'</span><b>'+(group.length>1?group.length:'')+'</b></div>';
     const mark=L.marker(position,{riseOnHover:true,icon:L.divIcon({className:'',iconSize:[0,0],html})}).addTo(dots);
     mark.getElement().setAttribute('aria-label',p.name+(p.id?'，'+group.length+' 份投诉':'，现场报道'));
     const details=p.id?group.map(r=>'<div class="ticket"><a target="_blank" rel="noopener" title="311 工单 '+r.id+'" href="https://mobile311.sfgov.org/tickets/'+r.id+'">'+r.stamp+'　'+r.address+'</a><br>'+r.note+'</div>').join(''):'<br>'+p.desc+' <a target="_blank" rel="noopener" href="'+p.source+'">'+p.credit+'</a>';
     mark.bindPopup('<strong>'+p.name+'</strong>'+details,{maxWidth:258,autoPan:false,offset:L.point(0,-5)});
   }
 }
 render();
 m.on('zoomend',render);
 new ResizeObserver(fit).observe(el);
}
})();
