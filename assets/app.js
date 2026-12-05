"use strict";
(() => {
  const D = window.RESEARCH_DATA;
  const $ = selector => document.querySelector(selector);
  const main = $("main"), detail = $("#detail");
  const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const plain = html => {const node=document.createElement("div");node.innerHTML=html;return node.textContent;};
  const original = (url, label="原文") => /^https?:\/\//.test(url) ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>` : "";
  const withoutTitle = html => html.replace(/^<h1>.*?<\/h1>\s*/s, "");
  const sources = new Map([...D.papers, ...Object.values(D.sourceSets).flat()].map(item => [item.id, item]));
  const researchNodes = new Map(D.research.nodes.map(item=>[item.id,item]));
  const titleCell = (item, extra="") => `<button class="item-title ${extra}" data-open="${esc(item.id)}" aria-haspopup="dialog" aria-expanded="false">${esc(item.title)}</button>`;
  const timeTypes = {year:"year",years:"year",date:"date"};
  const column = (key, label, width, filter=false, render=null) => ({key,label,width,filter:filter&&!timeTypes[key],render,type:timeTypes[key]||""});
  const publisherCell = names => names.length>3?`${esc(names.slice(0,2).join("、"))}<span class="publisher-count">等${names.length}部门</span>`:esc(names.join("、"));
  const carrierBatch = item => `${item.carrier_type}；${item.batch}`;
  const carrierUnits = (item,detail=false) => item.unit_groups.map(group=>`<p class="carrier-unit-group">${detail&&group.name?`<strong>${esc(group.name)}</strong><br>`:""}${esc(group.units)}</p>`).join("");
  const valuesOf = (item,key) => item[key]==null?[]:Array.isArray(item[key])?item[key]:[item[key]];
  const yearSpans = (item,key) => valuesOf(item,key).flatMap(value=>{
    const match=String(value).match(/^(\d{4})(?:[—–-](\d{4}))?$/);
    return match?[[Number(match[1]),Number(match[2]||match[1])]]:[];
  });
  const catalogRecords = items => items.flatMap(item=>[item,...catalogRecords(item.members||[])]);
  const roster = text => text.split(/\r?\n/).map(line=>line.replace(/^\s*\d+\s*[.、．]\s*/,"").trim()).filter(Boolean);
  const peopleNames = text => [...new Set(roster(text).map(name=>name.replace(/[（(][^）)]*[）)]/g,"").trim()).filter(Boolean))];
  const entityCell = (names,limit,label) => names.length?`${esc(names.slice(0,limit).join("、"))}${names.length>limit?"…":""}（${names.length}${label}）`:'<span class="muted">—</span>';
  const awardFieldLabel = field => `${field.name}（${field.codes.join("／")}）`;
  const facetPanel = $("#facet-panel");
  const views = new Map(), states = new Map();
  let currentView, currentCard=null, anchor=null, cardStack=[];
  let activeFacet=null;
  const sidebar=$("#site-navigation"),navigationToggle=$("#navigation-toggle");
  function closeNavigation(restoreFocus=false) {
    sidebar.classList.remove("is-open");navigationToggle.setAttribute("aria-expanded","false");
    if(restoreFocus)navigationToggle.focus({preventScroll:true});
  }
  navigationToggle.addEventListener("click",()=>{
    const open=sidebar.classList.toggle("is-open");navigationToggle.setAttribute("aria-expanded",String(open));
    if(open)sidebar.querySelector('[aria-current="page"]').focus({preventScroll:true});
  });
  sidebar.addEventListener("click",event=>{const link=event.target.closest("a");if(link?.hash===location.hash&&sidebar.classList.contains("is-open"))closeNavigation(true);});
  sidebar.addEventListener("focusout",event=>{if(sidebar.classList.contains("is-open")&&event.relatedTarget&&!sidebar.contains(event.relatedTarget)&&event.relatedTarget!==navigationToggle)closeNavigation();});
  document.addEventListener("pointerdown",event=>{if(!sidebar.contains(event.target)&&!navigationToggle.contains(event.target))closeNavigation();});
  document.addEventListener("keydown",event=>{if(event.key==="Escape"&&sidebar.classList.contains("is-open")){event.preventDefault();closeNavigation(true);}});
  matchMedia("(max-width: 1239px)").addEventListener("change",()=>closeNavigation());

  const allTabs=D.config.tabs.flatMap(tab=>[tab,...(tab.children||[]).map(child=>({...child,parent:tab.id}))]);
  for (const tab of allTabs) {
    let items, columns, placeholder, entries;
    if (tab.kind === "awards") {
      items=D.awards.map(raw => ({id:raw["序号"],title:raw["正式项目名称"],code:raw["原始获奖编号"],level:raw["等级"],year:raw["奖励年度"],group:raw["领域分类"],domain:raw["领域分类"].split("／")[1],domainCodes:raw["最新编号检索归类（分析）"],people:peopleNames(raw["完整主要完成人（顺序）"]),units:[...new Set(roster(raw["完整单位名单"]))],kind:raw["奖种"],raw,search:Object.values(raw).join(" ")}));
      columns=[column("year","年度",7,true),column("title","项目名称",33,false,item=>`${titleCell(item)}<span class="award-code">${esc(item.code)}</span>`),column("level","等级",8,true,item=>`<span class="award-level">${esc(item.level)}</span>`),column("group","领域分类",18,true,item=>`<span class="award-parent-name">${esc(item.kind)}</span>${esc(item.domain)}`),column("people","完成人",17,true,item=>entityCell(item.people,3,"人")),column("units","单位",17,true,item=>entityCell(item.units,2,"家"))];
      placeholder="搜索项目、人员、单位或技术关键词";
    } else if (tab.kind === "research") {
      items=D.research.nodes.map(raw=>({...raw,group:raw.type,search:JSON.stringify(raw)+" "+raw.sources.map(id=>JSON.stringify(sources.get(id))).join(" ")}));
      columns=[];
      placeholder="搜索方向、瓶颈、研究问题或来源";
    } else if (tab.kind === "papers") {
      items=D.papers.map(raw=>({id:raw.id,title:raw.title,group:raw.topic,publication:raw.venue,year:String(raw.year),raw,search:Object.values(raw).join(" ")+" "+(raw.note?plain(D.documents[raw.note].html):"")}));
      columns=[column("group","研究主题",17,true),column("title","论文题名",53,false,item=>titleCell(item,"paper-title")),column("publication","期刊 / 类型",21,true,item=>`${esc(item.publication)} · ${esc(item.raw.type)}`),column("year","年份",9,true)];
      placeholder="搜索论文、主题、期刊、编号或精读正文";
    } else if (tab.kind === "sources") {
      const industry=tab.dataset==="applications";
      items=D.sourceSets[tab.dataset].map(raw=>({id:raw.id,title:raw.title,group:industry?raw.domains:raw.category,summary:raw.summary,scope:industry?raw.stage:raw.evidence_type,region:industry?raw.locations:raw.region,date:raw.date,raw,search:Object.values(raw).join(" ")+" "+plain(raw.html)}));
      columns=industry
        ?[column("group","领域",16,true,item=>item.group.map(esc).join("<br>")),column("title",tab.itemLabel,23,false,item=>titleCell(item)),column("summary",tab.summaryLabel,30,false,item=>`<span class="industry-conclusion">${esc(item.summary)}</span>`),column("region","应用地区",14,true,item=>item.region.length?item.region.map(esc).join("<br>"):"—"),column("scope","应用阶段",8,true),column("date","最新进展",9,false,item=>esc(item.date||"—"))]
        :[column("group","领域",15,true),column("title",tab.itemLabel,23,false,item=>titleCell(item)),column("summary",tab.summaryLabel,32,false,item=>`<span class="summary-text">${esc(item.summary)}</span>`),column("scope","资料类型",18,true),column("date","资料日期",12)];
      placeholder=tab.searchPlaceholder;
    } else if (tab.kind === "catalog") {
      entries=new Map(catalogRecords(D.catalogs[tab.dataset]).map(raw=>[raw.id,{...raw,group:raw.department,raw,search:JSON.stringify(raw)}]));
      items=D.catalogs[tab.dataset].map(raw=>entries.get(raw.id));
      if(tab.dataset==="policies") {
        columns=[column("issuers","发布主体",28,true,item=>publisherCell(item.issuers)),column("title","政策要求",56,false,item=>titleCell(item)),column("date","发布日期",16)];
        placeholder="搜索政策、发布部门、年份或部署内容";
      } else if(tab.dataset==="programmes") {
        for(const item of items)item.specialty_batch=`${item.specialty} · ${item.batch}`;
        columns=[column("department","部门",12,true),column("year","年份",7,true),column("specialty_batch","专项与批次",27,true,item=>`${esc(item.specialty)}<br>${esc(item.batch)}`),column("title","项目／指南方向",35,false,item=>titleCell(item)),column("unit","牵头承担单位",19,true)];
        placeholder="搜索官方项目、指南方向、专项、单位、编号或年份";
      } else {
        for(const item of items)item.carrier_batch=carrierBatch(item);
        columns=[column("department","部门",12,true),column("year","年份",7,true),column("carrier_batch","载体类型与批次",23,true),column("title","重点布局方向",27,false,item=>titleCell(item)),column("unit_groups","依托单位",31,false,item=>carrierUnits(item))];
        placeholder="搜索官方方向、依托单位、部门、年份或批次";
      }
    } else {
      const doc=D.documents[tab.document],parts=doc.sections.length?doc.sections:[{title:doc.title,html:withoutTitle(doc.html)}];
      items=parts.map((part,i)=>({id:`section-${i+1}`,title:part.title,group:doc.title,summary:plain(part.html),raw:part,search:plain(part.html)+" "+part.title}));
      columns=[column("title","专题",30,false,item=>titleCell(item)),column("summary","内容",70,false,item=>`<span class="summary-text">${esc(item.summary)}</span>`)];
      placeholder="搜索专题标题与正文";
    }
    for(const item of items)item.search=(item.title+" "+item.search).normalize("NFKC").toLocaleLowerCase();
    views.set(tab.id,{...tab,items,entries,columns,placeholder});states.set(tab.id,{query:"",filters:{},ranges:{},sort:"default",scroll:0,selected:null});
  }

  function filtered(view,omit="") {
    const state=states.get(view.id),words=state.query.normalize("NFKC").trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const matches=item=>words.every(word=>item.search.normalize("NFKC").toLocaleLowerCase().includes(word))&&Object.entries(state.filters).every(([key,selected])=>key===omit||!selected.length||selected.some(value=>valuesOf(item,key).includes(value)))&&Object.entries(state.ranges).every(([key,[from,to]])=>key===omit||yearSpans(item,key).some(([start,end])=>end>=from&&start<=to));
    return view.items.filter(matches);
  }
  function facetLabel(col) {
    const state=states.get(currentView.id),count=col.type==="year"?Number(Boolean(state.ranges[col.key])):(state.filters[col.key]||[]).length;
    return `${esc(col.label)}${count?`<span class="facet-selection-count">${count}</span>`:""}${col.type&&state.sort!=="default"?`<span class="sort-selection" aria-hidden="true">${state.sort==="ascending"?"↑":"↓"}</span>`:""}`;
  }
  function filterHeader(col) {
    if(!col.filter&&!col.type)return esc(col.label);
    return `<button class="${col.type?"column-time":"column-facet"}" data-facet="${col.key}" aria-label="${col.type==="date"?"排序":"筛选"}${esc(col.label)}" aria-haspopup="dialog" aria-expanded="false">${esc(col.label)}</button>`;
  }
  function closeFacet(restoreFocus=false) {
    if(!activeFacet)return;
    const trigger=activeFacet.trigger;trigger.setAttribute("aria-expanded","false");facetPanel.hidden=true;activeFacet=null;
    if(restoreFocus&&trigger.isConnected)trigger.focus({preventScroll:true});
  }
  function positionFacet() {
    if(!activeFacet)return;
    const rect=activeFacet.trigger.getBoundingClientRect();
    facetPanel.style.left=`${Math.max(12,Math.min(rect.left,innerWidth-facetPanel.offsetWidth-12))}px`;
    facetPanel.style.top=`${Math.max(12,Math.min(rect.bottom+8,innerHeight-facetPanel.offsetHeight-12))}px`;
  }
  function syncFacetActions() {
    if(!activeFacet)return;
    const col=currentView.columns.find(col=>col.key===activeFacet.key),state=states.get(currentView.id);
    $("#facet-clear").hidden=col.type==="date";
    $("#facet-clear").disabled=!(state.filters[col.key]?.length||state.ranges[col.key]);
    $("#facet-clear").setAttribute("aria-label",`清空${col.label}筛选`);
    for(const button of $("#facet-sort").querySelectorAll("button"))button.setAttribute("aria-pressed",String(button.dataset.sortOrder===state.sort));
  }
  function yearBounds(col) {
    const years=currentView.items.flatMap(item=>yearSpans(item,col.key).flat());
    return [Math.min(...years),Math.max(...years)];
  }
  function syncYearControls() {
    const col=currentView.columns.find(col=>col.key===activeFacet.key),[min,max]=yearBounds(col),[from,to]=states.get(currentView.id).ranges[col.key]||[min,max];
    for(const [id,value] of [["year-from",from],["year-to",to],["year-lower",from],["year-upper",to]]) {
      const input=document.getElementById(id);input.min=min;input.max=max;input.value=value;input.disabled=min===max;
    }
    $("#year-lower").setAttribute("aria-valuemax",to);$("#year-upper").setAttribute("aria-valuemin",from);
    $("#year-lower").setAttribute("aria-valuetext",String(from));$("#year-upper").setAttribute("aria-valuetext",String(to));
    $("#year-selection").style.left=`${100*(from-min)/(max-min||1)}%`;
    $("#year-selection").style.right=`${100*(max-to)/(max-min||1)}%`;
    $("#year-lower").style.zIndex=from===max?"3":"1";
  }
  function changeYear(endpoint,value) {
    if(!value.trim()||!Number.isFinite(Number(value))){syncYearControls();return;}
    const col=currentView.columns.find(col=>col.key===activeFacet.key),state=states.get(currentView.id),[min,max]=yearBounds(col),range=state.ranges[col.key]||[min,max];
    const year=Math.max(min,Math.min(max,Math.round(Number(value))));
    const from=endpoint==="from"?Math.min(year,range[1]):range[0],to=endpoint==="to"?Math.max(year,range[0]):range[1];
    if(from===min&&to===max)delete state.ranges[col.key];else state.ranges[col.key]=[from,to];
    syncYearControls();updateRows(false);
  }
  function renderFacetOptions() {
    const col=currentView.columns.find(col=>col.key===activeFacet.key);
    $("#facet-search").hidden=Boolean(col.type);$("#facet-options").hidden=Boolean(col.type);
    $("#facet-sort").hidden=!col.type;$("#year-filter").hidden=col.type!=="year";
    syncFacetActions();
    if(col.type){if(col.type==="year")syncYearControls();positionFacet();return;}
    const {key}=activeFacet,state=states.get(currentView.id),selected=state.filters[key]||[],counts=new Map();
    for(const item of filtered(currentView,key))for(const value of new Set(valuesOf(item,key)))counts.set(value,(counts.get(value)||0)+1);
    $("#facet-title").textContent=`筛选${col.label}（${counts.size.toLocaleString("zh-CN")}）`;
    const query=$("#facet-search").value.normalize("NFKC").trim().toLocaleLowerCase();
    if(currentView.kind==="awards"&&key==="group") {
      renderAwardFieldOptions(counts,selected,query);positionFacet();return;
    }
    const options=[...new Set(currentView.items.flatMap(item=>valuesOf(item,key)))].filter(value=>(counts.has(value)||selected.includes(value))&&value.normalize("NFKC").toLocaleLowerCase().includes(query));
    if(currentView.dataset==="applications"&&key==="group") {
      const order=new Map(D.awardFields.flatMap(award=>award.fields).map((field,i)=>[field.name,i]));
      options.sort((a,b)=>order.get(a)-order.get(b));
    } else if(currentView.dataset==="applications"&&key==="scope") {
      const order=["研发验证","推广应用","规模应用"];
      options.sort((a,b)=>order.indexOf(a)-order.indexOf(b));
    } else options.sort(key==="year"?(a,b)=>Number(b)-Number(a):(a,b)=>(counts.get(b)||0)-(counts.get(a)||0)||a.localeCompare(b,"zh-CN"));
    $("#facet-options").innerHTML=options.length?options.map(value=>`<label class="facet-option"><input type="checkbox" value="${esc(value)}"${selected.includes(value)?" checked":""}><span class="facet-option-label">${esc(value)}</span><span class="facet-option-count" aria-label="${counts.get(value)||0} 条记录">${counts.get(value)||0}</span></label>`).join(""):'<p class="facet-empty">没有匹配的选项</p>';
    positionFacet();
  }
  function renderAwardFieldOptions(counts,selected,query) {
    const chosen=new Set(selected);activeFacet.groups=new Map();
    const matches=text=>text.normalize("NFKC").toLocaleLowerCase().includes(query);
    $("#facet-options").innerHTML=D.awardFields.map((award,index)=>{
      const fields=award.fields.filter(field=>(counts.has(field.id)||chosen.has(field.id))&&(!query||matches(award.name)||matches(awardFieldLabel(field))));
      if(!fields.length)return "";
      activeFacet.groups.set(award.name,fields.map(field=>field.id));
      const count=fields.reduce((sum,field)=>sum+(counts.get(field.id)||0),0),open=!!query||activeFacet.expanded.has(award.name),id=`award-fields-${index}`;
      return `<section class="facet-award-group" aria-label="${esc(award.name)}的领域"><div class="facet-award-heading"><button type="button" class="facet-award-toggle" data-award-expand="${esc(award.name)}" aria-label="展开或收起${esc(award.name)}的领域" aria-expanded="${open}" aria-controls="${id}"></button><label class="facet-option facet-award-parent"><input type="checkbox" data-award-parent="${esc(award.name)}"><span class="facet-option-label">${esc(award.name)}</span><span class="facet-option-count">${count}</span></label></div><div class="facet-award-children" id="${id}"${open?"":" hidden"}>${fields.map(field=>`<label class="facet-option"><input type="checkbox" value="${esc(field.id)}"${chosen.has(field.id)?" checked":""}><span class="facet-option-label">${esc(awardFieldLabel(field))}</span><span class="facet-option-count" aria-label="${counts.get(field.id)||0} 条记录">${counts.get(field.id)||0}</span></label>`).join("")}</div></section>`;
    }).join("")||'<p class="facet-empty">没有匹配的领域</p>';
    syncAwardFieldSelection();
  }
  function syncAwardFieldSelection() {
    const selected=new Set(states.get(currentView.id).filters.group||[]);
    for(const input of $("#facet-options").querySelectorAll('input[data-award-parent]')) {
      const values=activeFacet.groups.get(input.dataset.awardParent),chosen=values.filter(value=>selected.has(value)).length;
      input.checked=chosen===values.length;input.indeterminate=chosen>0&&chosen<values.length;
    }
    for(const input of $("#facet-options").querySelectorAll('.facet-award-children input'))input.checked=selected.has(input.value);
  }
  function openFacet(trigger) {
    if(activeFacet?.trigger===trigger){closeFacet(true);return;}
    closeFacet();activeFacet={key:trigger.dataset.facet,trigger,expanded:new Set()};trigger.setAttribute("aria-expanded","true");
    const col=currentView.columns.find(col=>col.key===activeFacet.key);
    $("#facet-title").textContent=col.type==="date"?`${col.label}排序`:`筛选${col.label}`;$("#facet-search").value="";$("#facet-search").placeholder=`搜索${col.label}`;
    facetPanel.hidden=false;renderFacetOptions();$(col.type==="year"?"#year-from":col.type==="date"?'#facet-sort [aria-pressed="true"]':"#facet-search").focus({preventScroll:true});
  }
  $("#facet-search").addEventListener("input",renderFacetOptions);
  $("#facet-options").addEventListener("click",event=>{
    const button=event.target.closest('[data-award-expand]');if(!button)return;
    const open=button.getAttribute("aria-expanded")!=="true",award=button.dataset.awardExpand;
    button.setAttribute("aria-expanded",String(open));document.getElementById(button.getAttribute("aria-controls")).hidden=!open;
    if(open)activeFacet.expanded.add(award);else activeFacet.expanded.delete(award);positionFacet();
  });
  $("#facet-options").addEventListener("change",event=>{
    const checkbox=event.target.closest('input[type="checkbox"]');if(!checkbox)return;
    const state=states.get(currentView.id),key=activeFacet.key,selected=new Set(state.filters[key]||[]);
    const values=checkbox.dataset.awardParent?activeFacet.groups.get(checkbox.dataset.awardParent):[checkbox.value];
    for(const value of values)if(checkbox.checked)selected.add(value);else selected.delete(value);
    state.filters[key]=[...selected];updateRows(false);
    if(currentView.kind==="awards"&&key==="group")syncAwardFieldSelection();
  });
  $("#facet-clear").addEventListener("click",()=>{
    const state=states.get(currentView.id);delete state.filters[activeFacet.key];delete state.ranges[activeFacet.key];updateRows();
    $(currentView.columns.find(col=>col.key===activeFacet.key).type==="year"?"#year-from":"#facet-search").focus({preventScroll:true});
  });
  $("#facet-sort").addEventListener("click",event=>{
    const button=event.target.closest("[data-sort-order]");if(!button)return;
    states.get(currentView.id).sort=button.dataset.sortOrder;updateRows(false);
    if(currentView.columns.find(col=>col.key===activeFacet.key).type==="date")closeFacet(true);
  });
  for(const [id,endpoint] of [["year-from","from"],["year-to","to"],["year-lower","from"],["year-upper","to"]]) {
    const input=document.getElementById(id);input.addEventListener(input.type==="range"?"input":"change",event=>changeYear(endpoint,event.target.value));
  }
  $("#year-slider").addEventListener("pointerdown",event=>{
    if(event.target.tagName==="INPUT"||event.button!==0)return;
    const col=currentView.columns.find(col=>col.key===activeFacet.key),[min,max]=yearBounds(col);if(min===max)return;
    event.preventDefault();const rect=event.currentTarget.getBoundingClientRect(),value=min+Math.round((max-min)*Math.max(0,Math.min(1,(event.clientX-rect.left)/rect.width)));
    const [from,to]=states.get(currentView.id).ranges[col.key]||[min,max],lower=Math.abs(value-from)<=Math.abs(value-to);
    changeYear(lower?"from":"to",String(value));$(lower?"#year-lower":"#year-upper").focus();
  });
  $("#facet-close").addEventListener("click",()=>closeFacet(true));
  document.addEventListener("pointerdown",event=>{if(activeFacet&&!facetPanel.contains(event.target)&&!event.target.closest("[data-facet]"))closeFacet();});
  document.addEventListener("keydown",event=>{if(activeFacet&&event.key==="Escape"){event.preventDefault();closeFacet(true);}});
  window.addEventListener("resize",positionFacet);
  function renderFilterChips() {
    const state=states.get(currentView.id),chips=[];
    const addChip=(key,value,label,range=false)=>{
      const chip=document.createElement("button");chip.type="button";chip.className="filter-chip";chip.textContent=`${label} ×`;
      chip.dataset.key=key;chip.dataset.value=value;if(range)chip.dataset.range="true";
      chip.setAttribute("aria-label",`移除筛选：${label}`);chips.push(chip);
    };
    for(const col of currentView.columns) {
      for(const value of state.filters[col.key]||[])addChip(col.key,value,`${col.label}：${value}`);
      const range=state.ranges[col.key];
      if(range)addChip(col.key,"",`${col.label}：${range[0]===range[1]?range[0]:range.join("–")}`,true);
    }
    const reset=$("#reset-filters");$("#active-filters").replaceChildren(...chips,reset);$("#filter-summary").hidden=chips.length===0;
  }
  function renderNavigation(view) {
    const link=(tab,label=tab.label,count="",root=false)=>`<a class="navigation-link${root?" navigation-root":""}" href="#${esc(tab.id)}"${tab.id===view.id?' aria-current="page"':""}><span>${esc(label)}</span>${count?`<span class="navigation-count">${esc(count)}</span>`:""}</a>`;
    $("#topic-navigation").innerHTML=`<ul class="navigation-tree">${D.config.tabs.map(tab=>{
      if(!tab.children?.length)return `<li>${link(tab,tab.label,"",true)}</li>`;
      return `<li><h2 id="navigation-${esc(tab.id)}" class="navigation-group-title">${esc(tab.label)}</h2><ul class="navigation-children" aria-labelledby="navigation-${esc(tab.id)}">${[{...tab,label:tab.overviewLabel},...tab.children].map(child=>`<li>${link(child,child.label,tab.kind==="catalog"?`${views.get(child.id).items.length}${views.get(child.id).countUnit}`:"")}</li>`).join("")}</ul></li>`;
    }).join("")}</ul>`;
  }
  function renderList(view) {
    closeFacet();
    renderNavigation(view);
    researchObserver.disconnect();
    const parent=D.config.tabs.find(tab=>tab.id===(view.parent||view.id));
    const title=parent.children?.length&&view.id===parent.id?parent.overviewLabel:view.label;
    const context=parent.children?.length?`<span class="page-parent">${esc(parent.label)}</span><span class="page-divider" aria-hidden="true">/</span>`:"";
    const state=states.get(view.id);
    if(view.kind==="research") {
      renderResearch(view,`<div class="page-heading">${context}<h1 id="view-title">${esc(title)}</h1></div>`);
      return;
    }
    main.innerHTML=`<div class="page-heading">${context}<h1 id="view-title">${esc(title)}</h1></div><div class="toolbar"><label class="search-box"><span class="sr-only">检索${esc(view.label)}</span><input id="search" type="search" value="${esc(state.query)}" placeholder="${esc(view.placeholder)}" autocomplete="off"><button id="clear-search" class="quiet" aria-label="清空搜索"${state.query?"":" hidden"}>清空</button></label><p id="result-count" class="result-count" role="status" aria-live="polite"></p></div><div id="list-scroll" class="table-scroll" role="region" aria-label="${esc(view.label)}列表" tabindex="0"><table class="catalog-table ${esc(view.kind)}-table"><caption class="sr-only">${esc(view.label)}完整列表</caption><colgroup>${view.columns.map(col=>`<col style="width:${col.width}%">`).join("")}</colgroup><thead><tr>${view.columns.map(col=>`<th scope="col">${filterHeader(col)}</th>`).join("")}</tr></thead><tbody id="list-rows"></tbody></table></div>`;
    const summary=document.createElement("div");summary.id="filter-summary";summary.className="filter-summary";summary.hidden=true;
    summary.innerHTML='<div id="active-filters" role="group" aria-label="已选筛选条件"><button id="reset-filters" class="quiet" type="button">重置筛选</button></div>';
    $("#list-scroll").before(summary);
    $("#search").addEventListener("input",event=>{state.query=event.target.value;updateRows();});
    $("#clear-search").addEventListener("click",()=>{state.query="";$("#search").value="";updateRows();$("#search").focus();});
    $("#reset-filters").addEventListener("click",()=>{
      closeFacet();state.filters={};state.ranges={};updateRows();$("#search").focus({preventScroll:true});
    });
    $("#active-filters").addEventListener("click",event=>{
      const chip=event.target.closest(".filter-chip");if(!chip)return;
      const key=chip.dataset.key;if(chip.dataset.range)delete state.ranges[key];else state.filters[key]=state.filters[key].filter(value=>value!==chip.dataset.value);updateRows();
      main.querySelector(`[data-facet="${key}"]`).focus({preventScroll:true});
    });
    updateRows();$("#list-scroll").scrollTop=state.scroll;
    $("#list-scroll").addEventListener("scroll",event=>{state.scroll=event.target.scrollTop;positionFacet();},{passive:true});
  }
  function updateRows(refreshFacet=true) {
    const view=currentView,state=states.get(view.id),items=filtered(view),timeCol=view.columns.find(col=>col.type);
    if(timeCol) {
      if(state.sort!=="default") {
        const value=item=>{const values=timeCol.type==="year"?yearSpans(item,timeCol.key).flat():valuesOf(item,timeCol.key).filter(Boolean);return values.length?(timeCol.type==="year"?Math.max(...values):values[0]):null;};
        items.sort((a,b)=>{
          const left=value(a),right=value(b);if(left===null||right===null)return left===null?right===null?0:1:-1;
          return (timeCol.type==="year"?left-right:String(left).localeCompare(String(right)))*(state.sort==="ascending"?1:-1);
        });
      }
      main.querySelector(`[data-facet="${timeCol.key}"]`).closest("th").setAttribute("aria-sort",state.sort==="default"?"none":state.sort);
    }
    $("#result-count").textContent=`${items.length} / ${view.items.length} ${view.countUnit||"项"}`;$("#clear-search").hidden=!states.get(view.id).query;
    main.querySelectorAll("[data-facet]").forEach(trigger=>{
      const col=view.columns.find(col=>col.key===trigger.dataset.facet),selected=Boolean(state.filters[col.key]?.length||state.ranges[col.key]);
      trigger.innerHTML=facetLabel(col);trigger.classList.toggle("active",selected||Boolean(col.type&&state.sort!=="default"));
      trigger.setAttribute("aria-label",`${col.type==="date"?"排序":"筛选"}${col.label}${col.type?`，${{default:"默认顺序",ascending:"正序",descending:"倒序"}[state.sort]}`:""}`);
    });
    syncFacetActions();
    renderFilterChips();
    $("#list-rows").innerHTML=items.length?items.map(item=>`<tr data-entry="${esc(item.id)}">${view.columns.map(col=>`<td class="cell-${col.key}">${col.render?col.render(item):esc(item[col.key])}</td>`).join("")}</tr>`).join(""):`<tr><td colspan="${view.columns.length}" class="empty-state"><strong>没有匹配的条目</strong></td></tr>`;
    if(activeFacet&&refreshFacet)renderFacetOptions();
  }

  function researchPath(id) {
    const edges=new Set(),nodes=new Set(id?[id]:[]);
    if(!id||!researchNodes.has(id))return {edges,nodes};
    const middle=new Set(),kind=researchNodes.get(id).column;
    D.research.edges.forEach((edge,index)=>{
      if(edge.from===id||edge.to===id){edges.add(index);middle.add(kind==="direction"?edge.to:edge.from);}
    });
    if(kind!=="bottleneck")D.research.edges.forEach((edge,index)=>{
      if(kind==="direction"?middle.has(edge.from):middle.has(edge.to))edges.add(index);
    });
    edges.forEach(index=>{nodes.add(D.research.edges[index].from);nodes.add(D.research.edges[index].to);});
    return {edges,nodes};
  }
  function highlightResearch(id=states.get("research").selected) {
    const graph=$("#research-graph");
    if(!graph)return;
    const path=researchPath(id);
    graph.querySelectorAll("[data-graph-node]").forEach(button=>{
      button.classList.toggle("is-related",path.nodes.has(button.dataset.graphNode));
      button.classList.toggle("is-dimmed",Boolean(id)&&!path.nodes.has(button.dataset.graphNode));
      button.setAttribute("aria-pressed",String(button.dataset.graphNode===id));
    });
    graph.querySelectorAll("[data-graph-edge]").forEach(line=>{
      const related=path.edges.has(Number(line.dataset.graphEdge));
      line.classList.toggle("is-related",related);
      line.classList.toggle("is-dimmed",Boolean(id)&&!related);
    });
  }
  function drawResearchEdges() {
    const graph=$("#research-graph");
    if(!graph||matchMedia("(max-width: 700px)").matches)return;
    const svg=graph.querySelector("svg"),bounds=graph.getBoundingClientRect();
    svg.setAttribute("viewBox",`0 0 ${bounds.width} ${bounds.height}`);
    graph.querySelectorAll("[data-graph-edge]").forEach(line=>{
      const edge=D.research.edges[Number(line.dataset.graphEdge)];
      const a=graph.querySelector(`[data-graph-node="${edge.from}"]`).getBoundingClientRect();
      const b=graph.querySelector(`[data-graph-node="${edge.to}"]`).getBoundingClientRect();
      const x1=a.right-bounds.left,y1=a.top+a.height/2-bounds.top,x2=b.left-bounds.left,y2=b.top+b.height/2-bounds.top;
      const bend=(x2-x1)*.5;
      line.setAttribute("d",`M ${x1} ${y1} C ${x1+bend} ${y1}, ${x2-bend} ${y2}, ${x2} ${y2}`);
    });
  }
  const researchObserver=new ResizeObserver(drawResearchEdges);
  window.addEventListener("resize",drawResearchEdges);
  function updateResearchGraph() {
    const view=currentView,items=filtered(view),visible=new Set(items.map(item=>item.id)),graph=$("#research-graph");
    const maximum=Math.max(3,...D.research.columns.map(column=>items.filter(item=>item.column===column.id).length));
    graph.style.setProperty("--frontier-height",`${maximum*78-14}px`);
    const lines=D.research.edges.map((edge,index)=>visible.has(edge.from)&&visible.has(edge.to)?`<path data-graph-edge="${index}"/>`:"").join("");
    graph.innerHTML=`<svg class="frontier-lines" aria-hidden="true">${lines}</svg>`+D.research.columns.map(column=>{
      const entries=items.filter(item=>item.column===column.id);
      return `<section class="frontier-column" aria-labelledby="frontier-heading-${column.id}"><h2 class="frontier-mobile-heading">${esc(column.label)}</h2><div class="frontier-nodes">${entries.length?entries.map(item=>`<button type="button" class="frontier-node" data-graph-node="${item.id}" data-related-view="research" data-related-id="${item.id}" aria-haspopup="dialog" aria-expanded="false" aria-pressed="false">${esc(item.title)}</button>`).join(""):'<p class="frontier-empty">无匹配条目</p>'}</div></section>`;
    }).join("");
    $("#result-count").textContent=`${items.length} / ${view.items.length} 项`;
    $("#clear-search").hidden=!states.get(view.id).query;
    highlightResearch();
    requestAnimationFrame(drawResearchEdges);
  }
  function renderResearch(view,heading) {
    const state=states.get(view.id);
    main.innerHTML=heading+`<div class="toolbar"><label class="search-box"><span class="sr-only">检索前沿问题</span><input id="search" type="search" value="${esc(state.query)}" placeholder="${esc(view.placeholder)}" autocomplete="off"><button id="clear-search" class="quiet" aria-label="清空搜索"${state.query?"":" hidden"}>清空</button></label><p id="result-count" class="result-count" role="status" aria-live="polite"></p></div><div id="research-scroll" class="frontier-scroll" role="region" aria-label="前沿问题关联图" tabindex="0"><div class="frontier-headings">${D.research.columns.map(column=>`<h2 id="frontier-heading-${column.id}">${esc(column.label)}</h2>`).join("")}</div><div id="research-graph" class="frontier-graph"></div></div>`;
    $("#search").addEventListener("input",event=>{state.query=event.target.value;state.scroll=0;$("#research-scroll").scrollTop=0;updateResearchGraph();});
    $("#clear-search").addEventListener("click",()=>{state.query="";state.scroll=0;$("#search").value="";updateResearchGraph();$("#research-scroll").scrollTop=0;$("#search").focus();});
    $("#research-scroll").addEventListener("scroll",event=>{state.scroll=event.target.scrollTop;},{passive:true});
    const graph=$("#research-graph");
    graph.addEventListener("pointerover",event=>{const button=event.target.closest("[data-graph-node]");if(button)highlightResearch(button.dataset.graphNode);});
    graph.addEventListener("pointerleave",()=>highlightResearch());
    graph.addEventListener("focusin",event=>{const button=event.target.closest("[data-graph-node]");if(button)highlightResearch(button.dataset.graphNode);});
    graph.addEventListener("focusout",()=>highlightResearch());
    updateResearchGraph();
    researchObserver.observe(graph);
    $("#research-scroll").scrollTop=state.scroll;
  }

  const section=(title,text)=>text?`<section class="detail-section"><h3>${esc(title)}</h3><p>${esc(text)}</p></section>`:"";
  function cardContent(ref) {
    if(ref.type==="document") {
      const doc=D.documents[ref.id];return {title:doc.title,group:"专题文章",body:`<article class="prose">${withoutTitle(doc.html)}</article>`,links:""};
    }
    if(ref.type==="directory") {
      const view=views.get(ref.view);return {title:view.label,group:"关联资料",body:`<ul class="related-list">${view.items.map(item=>`<li><button data-related-view="${view.id}" data-related-id="${esc(item.id)}">${esc(item.title)}</button><span>${esc(item.group)}</span></li>`).join("")}</ul>`,links:""};
    }
    const view=views.get(ref.view),item=view.kind==="catalog"?view.entries.get(ref.id):view.items.find(i=>i.id===ref.id),raw=item.raw;
    let title=item.title,body,links="";
    if(view.kind==="awards") {
      const urls=text=>[...new Set(text.match(/https?:\/\/[^\s；;]+/g)||[])];
      body=`<p class="publication">${esc(item.year)} 年度　${esc(item.kind)}　${esc(raw["等级"])}　${esc(raw["原始获奖编号"])}</p>`+section("技术创新点",raw["技术创新点（来源归纳）"])+section("应用及科学影响（公开披露）",raw["应用及科学影响（公开披露）"])+`<div class="detail-grid">${section("主要完成人（正式顺序）",raw["完整主要完成人（顺序）"])}${section(raw["单位口径"],raw["完整单位名单"])}</div>`+section("领域编号",item.domainCodes)+section("资料发布主体与日期",[raw["技术应用资料发布主体"],raw["技术应用资料日期"],raw["技术应用资料类型"]].filter(Boolean).join("；"))+section("历史名称说明",raw["历史名称说明"]);
      links=urls(raw["正式目录"]).map(url=>original(url,"正式授奖目录")).join("")+urls(raw["技术应用来源"]).map((url,i)=>original(url,`技术应用来源 ${i+1}`)).join("");
    } else if(view.kind==="papers") {
      const doc=raw.note?D.documents[raw.note]:null;title=doc?.title||item.title;
      body=(doc?`<p class="english-title">${esc(item.title)}</p>`:"")+`<p class="publication">${esc(raw.id)}　${esc(raw.venue)}，${esc(raw.year)}　${esc(raw.type)}</p>`+(doc?`<article class="prose">${withoutTitle(doc.html)}</article>`:section("研究主题",raw.topic));
      links=original(raw.url,"论文原文");
    } else if(view.kind==="research") {
      body=(item.status?section("阶段",item.status):"")+item.html;
      const relations=D.research.edges.filter(edge=>edge.from===item.id||edge.to===item.id);
      body+=`<section class="detail-section"><h3>关联方向与问题</h3><ul class="related-list">${relations.map(edge=>{const related=researchNodes.get(edge.from===item.id?edge.to:edge.from);return `<li><button data-related-view="research" data-related-id="${related.id}">${esc(related.title)}</button><span>${esc(related.type)} · ${esc(edge.reason)}</span></li>`;}).join("")}</ul></section>`;
      const citations=[...new Set([...item.sources,...relations.flatMap(edge=>edge.sources)])];
      body+=`<section class="detail-section"><h3>原始来源</h3><ul class="related-list">${citations.map(id=>{const s=sources.get(id);return `<li><button data-source="${id}">${esc(s.title)}</button><span>${esc(s.venue||s.evidence_type)} · ${esc(s.year||s.date)} · ${original(s.url,"原文")}</span></li>`;}).join("")}</ul></section>`;
    } else if(view.kind==="sources") {
      body=view.dataset==="applications"?`<article class="prose industry-article">${raw.html}</article>`:`<p class="publication">${esc(raw.date)}　${esc(raw.evidence_type)}</p><article class="prose">${raw.html}</article>`;links=original(raw.url,"官方原文");
    } else if(view.kind==="catalog"&&view.dataset==="policies") {
      const fields=[["发布主体",raw.issuers.join("、")],["发布日期",raw.date],["文件类型",raw.category],["文号",raw.code]];
      body=`<dl class="policy-meta">${fields.map(([label,value])=>`<div><dt>${label}</dt><dd>${esc(value||"—")}</dd></div>`).join("")}</dl>`+section("政策要求",raw.summary||"—");
      if(raw.parentId&&view.entries.has(raw.parentId))body+=`<section class="detail-section"><h3>所属政策</h3><button class="quiet" data-related-view="${view.id}" data-related-id="${esc(raw.parentId)}">${esc(view.entries.get(raw.parentId).title)}</button></section>`;
      if(raw.members?.length)body+=`<section class="detail-section"><h3>配套部署</h3><ul class="related-list">${raw.members.map(member=>`<li><button data-related-view="${view.id}" data-related-id="${esc(member.id)}">${esc(member.title)}</button><span>${esc(member.summary)}</span></li>`).join("")}</ul></section>`;
      body+=`<section class="detail-section"><h3>原文依据</h3><ul>${raw.evidence.map(e=>`<li>${original(e.url,e.title)}${e.published?` · ${esc(e.published)}`:""}${e.locator?` · ${esc(e.locator)}`:""}</li>`).join("")}</ul></section>`;
    } else if(view.kind==="catalog"&&view.dataset==="programmes") {
      const fields=[["部门",raw.department],["年份",raw.year],["计划类别",raw.programme],["专项",raw.specialty],["年度与批次",raw.batch],["条目类型",raw.category],["指南条目",raw.guide_code],["项目编号",raw.code],["牵头承担单位",raw.unit],["项目负责人",raw.lead],["实施周期",raw.period],["中央财政经费",raw.amount]];
      body=`<dl class="policy-meta">${fields.filter(([,value])=>value).map(([label,value])=>`<div><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>`;
      if(raw.original_text)body+=`<section class="detail-section"><h3>指南原文</h3><p>${esc(raw.original_text).replace(/\n\s*\n/g,"</p><p>")}</p></section>`;
      body+=`<section class="detail-section"><h3>原文依据</h3><ul>${raw.evidence.map(e=>`<li>${original(e.url,e.title)}${e.published?` · ${esc(e.published)}`:""}${e.locator?` · ${esc(e.locator)}`:""}</li>`).join("")}</ul></section>`;
      links=raw.evidence.filter(e=>/\.pdf(?:[?#]|$)/i.test(e.url)).map(e=>original(e.url+(raw.page?`#page=${raw.page}`:""),"官方 PDF")).join("");
    } else if(view.kind==="catalog"&&view.dataset==="carriers") {
      const fields=[["部门",raw.department],["年份",raw.year],["载体类型与批次",carrierBatch(raw)],["重点布局方向",raw.title]];
      body=`<dl class="policy-meta carrier-meta">${fields.map(([label,value])=>`<div><dt>${label}</dt><dd>${esc(value)}</dd></div>`).join("")}<div><dt>依托单位</dt><dd>${carrierUnits(raw,true)}</dd></div></dl>`;
      body+=`<section class="detail-section"><h3>原文依据</h3><ul>${raw.evidence.map(e=>`<li>${original(e.url,e.title)}${e.published?` · ${esc(e.published)}`:""}${e.locator?` · ${esc(e.locator)}`:""}</li>`).join("")}</ul></section>`;
      links="";
    } else if(view.kind==="catalog") {
      body=`<p class="publication">${esc(raw.department)}　${esc(raw.category)}　${esc(raw.year)}　${esc(raw.status)}</p>`+section("发文主体",raw.issuer)+section("批准或认定部门",raw.approval_department)+section("主管或省级管理单位",raw.supervising_unit)+section("所属专项",raw.programme)+section("任务与研究内容",raw.summary)+section("指南指标（摘录）",raw.indicators)+section("组织或承担单位",raw.unit)+section("共建单位",raw.co_build_units)+section("专业管理机构",raw.managing_agency)+section("负责人或公开汇报人",raw.lead)+section("专家委员会主任",raw.expert_chair)+section("公开编号",raw.code)+section("执行期或申报窗口",raw.period)+section("经费",raw.amount)+section("上下级任务关系",raw.parent)+section("申报与实施条件",raw.conditions)+`<section class="detail-section"><h3>来源与定位</h3><ul>${raw.evidence.map(e=>`<li>${original(e.url,e.title)}${e.published?` · ${esc(e.published)}`:""}${e.locator?` · ${esc(e.locator)}`:""}</li>`).join("")}</ul></section>`;
      if(raw.parentId&&view.entries.has(raw.parentId))body+=`<section class="detail-section"><h3>所属任务</h3><button class="quiet" data-related-view="${esc(view.id)}" data-related-id="${esc(raw.parentId)}">${esc(view.entries.get(raw.parentId).title)}</button></section>`;
      if(raw.members?.length)body+=`<section class="detail-section"><h3>指南与项目课题</h3><ul class="related-list">${raw.members.map(member=>`<li><button data-related-view="${esc(view.id)}" data-related-id="${esc(member.id)}">${esc(member.title)}</button><span>${esc(member.category)} · ${esc(member.year)} · ${esc(member.status)}${member.members?.length?` · ${esc(member.coverage)}`:""}</span></li>`).join("")}</ul></section>`;
      links=raw.evidence.map(e=>original(e.url,"来源原文")).join("");
    } else {
      body=`<article class="prose">${raw.html}</article>`;
    }
    return {title,group:view.dataset==="policies"?"战略政策":view.dataset==="applications"?item.group.join("\n"):item.group,body,links};
  }
  function paintCard(ref, scroll=0) {
    if(ref.type==="item"&&ref.view==="research"){states.get("research").selected=ref.id;highlightResearch();}
    const card=cardContent(ref);$("#detail-group").textContent=card.group;
    $("#detail-body").innerHTML=`<h2 id="detail-title" tabindex="-1">${esc(card.title)}</h2>${card.body}`;$("#detail-links").innerHTML=card.links;
    $("#copy-status").textContent="";$("#copy-link").textContent="复制条目链接";$("#back-detail").hidden=cardStack.length===0;
    detail.querySelectorAll(".prose table").forEach(table=>{const wrapper=document.createElement("div");wrapper.className="prose-table";table.before(wrapper);wrapper.append(table);});
    const headings=[...detail.querySelectorAll(".prose > h2")];
    if(headings.length>1) {
      const nav=document.createElement("nav");nav.className="chapter-nav";nav.setAttribute("aria-label","卡片章节");
      nav.innerHTML=headings.map((h,i)=>{h.id=`card-section-${i}`;h.tabIndex=-1;return `<button data-chapter="${h.id}">${esc(h.textContent)}</button>`;}).join("");headings[0].before(nav);
    }
    $("#detail-body").scrollTop=scroll;if(!scroll)$("#detail-title").focus({preventScroll:true});
  }
  function openCard(ref, trigger) {
    closeFacet();
    if(detail.open)cardStack.push({ref:currentCard,scroll:$("#detail-body").scrollTop});
    else {anchor=trigger||document.activeElement;anchor?.setAttribute("aria-expanded","true");cardStack=[];}
    currentCard=ref;paintCard(ref);
    if(!detail.open){detail.showModal();document.body.classList.add("dialog-open");}
    $("#detail-body").scrollTop=0;
    $("#detail-title").focus({preventScroll:true});
  }
  function openDocument(id,trigger) {
    const paper=D.papers.find(p=>p.note===id);
    if(paper){const view=[...views.values()].find(v=>v.kind==="papers");openCard({type:"item",view:view.id,id:paper.id},trigger);}
    else if(D.documents[id])openCard({type:"document",id},trigger);
  }
  function openSource(id,trigger) {
    const source=sources.get(id);if(!source)return;
    const view=[...views.values()].find(v=>(v.kind==="papers"||v.kind==="sources")&&v.items.some(item=>item.id===id));openCard({type:"item",view:view.id,id},trigger);
  }
  function closeCard() { detail.close(); }
  detail.addEventListener("close",()=>{if(detail.open)return;document.body.classList.remove("dialog-open");cardStack=[];currentCard=null;if(anchor?.isConnected){anchor.setAttribute("aria-expanded","false");anchor.focus({preventScroll:true});}anchor=null;});
  $("#close-detail").addEventListener("click",closeCard);
  $("#back-detail").addEventListener("click",()=>{const previous=cardStack.pop();currentCard=previous.ref;paintCard(previous.ref,previous.scroll);});
  let backdropPressed=false;
  const outside=event=>{const r=detail.getBoundingClientRect();return event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom;};
  detail.addEventListener("pointerdown",event=>{backdropPressed=event.target===detail&&outside(event);});
  detail.addEventListener("click",event=>{if(backdropPressed&&event.target===detail&&outside(event))closeCard();backdropPressed=false;});
  $("#copy-link").addEventListener("click",async()=>{const url=new URL(location.href),ref=currentCard;url.hash=ref.type==="document"?`doc/${ref.id}`:ref.type==="directory"?ref.view:`${ref.view}?item=${encodeURIComponent(ref.id)}`;try{await navigator.clipboard.writeText(url.href);$("#copy-link").textContent="已复制";$("#copy-status").textContent="条目链接已复制";}catch{$("#copy-status").textContent="复制未完成，请重试";}});

  document.addEventListener("click",event=>{
    const facet=event.target.closest("[data-facet]");if(facet){openFacet(facet);return;}
    const source=event.target.closest("[data-source]");if(source){event.preventDefault();openSource(source.dataset.source,source);return;}
    const related=event.target.closest("[data-related-id]");if(related){openCard({type:"item",view:related.dataset.relatedView,id:related.dataset.relatedId},related);return;}
    const chapter=event.target.closest("[data-chapter]");if(chapter){const target=document.getElementById(chapter.dataset.chapter);target.scrollIntoView({block:"start",behavior:"instant"});target.focus({preventScroll:true});return;}
    const link=event.target.closest('a[href^="#"]');
    if(link?.hash.startsWith("#doc/")){event.preventDefault();openDocument(link.hash.slice(5).split("?")[0],link);return;}
    if(link&&detail.contains(link)&&views.has(link.hash.slice(1))){event.preventDefault();const view=views.get(link.hash.slice(1));if(view.document)openDocument(view.document,link);else openCard({type:"directory",view:view.id},link);return;}
    const row=event.target.closest("#list-rows tr[data-entry]");if(row&&!event.target.closest("a,select,input")&&!window.getSelection().toString()){const trigger=row.querySelector("[data-open]");openCard({type:"item",view:currentView.id,id:row.dataset.entry},trigger);}
  });
  function render() {
    if(detail.open)closeCard();
    const fromNavigation=sidebar.classList.contains("is-open");
    closeNavigation();
    const [path,query=""]=location.hash.slice(1).split("?"),params=new URLSearchParams(query),docId=path.startsWith("doc/")?path.slice(4):null;
    const paper=docId?D.papers.find(p=>p.note===docId):null,docView=docId?[...views.values()].find(v=>paper?v.kind==="papers":v.document===docId||v.relatedDocuments?.includes(docId)):null;
    currentView=docView||views.get(D.config.routeAliases[path]||path)||views.values().next().value;
    if(params.has("theme"))states.get(currentView.id).filters.group=[params.get("theme")];
    renderList(currentView);
    if(fromNavigation)main.focus({preventScroll:true});
    if(docId)openDocument(docId);else if(params.has("item")&&(currentView.entries?.has(params.get("item"))||currentView.items.some(item=>item.id===params.get("item"))))openCard({type:"item",view:currentView.id,id:params.get("item")});
  }
  document.title=D.config.title;$("#site-title").textContent=D.config.title;
  $(".skip-link").addEventListener("click",event=>{event.preventDefault();$("#search").focus();});window.addEventListener("hashchange",render);render();
})();
