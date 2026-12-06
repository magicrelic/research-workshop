"use strict";
(() => {
  const D = window.RESEARCH_DATA;
  const $ = selector => document.querySelector(selector);
  const collator = new Intl.Collator("zh-CN");
  const main = $("main"), detail = $("#detail");
  const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const plain = html => {const node=document.createElement("div");node.innerHTML=html;return node.textContent;};
  const original = (url, label="原文") => /^https?:\/\//.test(url) ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>` : "";
  const withoutTitle = html => html.replace(/^<h1>.*?<\/h1>\s*/s, "");
  const sources = new Map(), researchNodes = new Map();
  const chunks = new Map(), viewLoads = new Map(), searchIndexes = new Map(), facetLoads = new Map(), loadedFacets = new Set(), hydrated = new WeakSet();
  const unpack = data => data.rows.map(row=>Object.fromEntries(data.fields.flatMap((key,i)=>row[i]===null?[]:[[key,row[i]]])));
  function loadChunk(name) {
    if(chunks.has(name))return chunks.get(name);
    const promise=new Promise((resolve,reject)=>{
      const script=document.createElement("script");let settled=false;
      const finish=async error=>{
        if(settled)return;settled=true;
        clearTimeout(timeout);script.onload=script.onerror=null;script.remove();
        if(error){chunks.delete(name);if(await window.RESEARCH_REFRESH())return;reject(error);return;}
        const payload=window.RESEARCH_CHUNKS[name];delete window.RESEARCH_CHUNKS[name];
        if(payload===undefined){chunks.delete(name);reject(Error("Missing resource: "+name));}else resolve(payload);
      };
      const timeout=setTimeout(()=>finish(Error("Resource timed out: "+name)),30000);
      script.src=`${D.dataPath}/${name}.${D.resources[name]}.js`;
      script.onload=()=>finish();script.onerror=()=>finish(Error("Unable to load: "+name));
      document.head.append(script);
    });
    chunks.set(name,promise);return promise;
  }
  async function ensureDocument(id) {
    if(!D.documents[id])D.documents[id]=await loadChunk(D.documentsIndex[id].resource);
  }
  async function programmeMode(id) {
    return views.get("programmes").entries?.get(id)?.record_kind||(await loadChunk(D.views.programmes.index))[id]||"guides";
  }
  async function ensureView(id,mode="guides") {
    const key=id==="programmes"?`${id}/${mode}`:id;
    if(viewLoads.has(key))return viewLoads.get(key);
    const promise=(async()=>{
      const tab=views.get(id),data=await loadChunk(id==="programmes"?D.views[id].modes[mode].resource:D.views[id].resource);
      if(tab.kind==="awards")D.awards=unpack(data);
      else if(tab.kind==="catalog"){
        const records=unpack(data);
        D.catalogs[tab.dataset]=id==="programmes"?[...(D.catalogs[tab.dataset]||[]),...records]:records;
        initializeView(tab,records,mode);return tab;
      }
      else if(tab.kind==="sources")D.sourceSets[tab.dataset]=unpack(data);
      else if(tab.kind==="research"){
        D.research=data.graph;
        for(const item of data.citations)sources.set(item.id,item);
        for(const item of D.research.nodes)researchNodes.set(item.id,item);
      } else D.documents[tab.document]=data;
      if(tab.kind==="sources")for(const item of D.sourceSets[tab.dataset])sources.set(item.id,item);
      initializeView(tab);return tab;
    })();
    viewLoads.set(key,promise);
    try{return await promise;}catch(error){viewLoads.delete(key);throw error;}
  }
  async function ensureCard(ref) {
    if(ref.type==="document"){await ensureDocument(ref.id);return;}
    const mode=ref.view==="programmes"&&ref.type==="item"?await programmeMode(ref.id):views.get(ref.view).mode;
    const view=await ensureView(ref.view,mode);
    if(ref.type!=="item"&&ref.type!=="engineering-record")return;
    const item=view.entries?.get(ref.id)||view.items.find(item=>item.id===ref.id);
    if(!item)throw Error("Unknown item: "+ref.id);
    if(item.raw?._detail&&!hydrated.has(item)){
      const records=await loadChunk(item.raw._detail),raw=records[item.raw._parent||ref.id];
      if(!raw)throw Error("Missing card: "+ref.id);
      item.raw=raw;hydrated.add(item);
    }
  }
  const titleCell = (item, extra="") => `<button class="item-title ${extra}" data-open="${esc(item.id)}" aria-haspopup="dialog" aria-expanded="false">${esc(item.title)}</button>`;
  const timeTypes = {year:"year",years:"year",date:"date"};
  const column = (key, label, width, filter=false, render=null) => ({key,label,width,filter:filter&&!timeTypes[key],render,type:timeTypes[key]||""});
  const publisherCell = names => names.length>3?`${esc(names.slice(0,2).join("、"))}<span class="publisher-count">等${names.length}部门</span>`:esc(names.join("、"));
  const carrierUnits = (item,title) => item.unit_groups.map(group=>`<p class="carrier-unit-group">${group.name&&group.name!==title?`<strong>${esc(group.name)}</strong><br>`:""}${esc(group.units)}</p>`).join("");
  const carrierUnitPreview = item => item.unitsCount?`<span class="carrier-units"><span class="carrier-unit-preview">${esc(item.units.join("、"))}${item.unitsCount>item.units.length?"…":""}</span><span>（${item.unitsCount}家）</span></span>`:"";
  const valuesOf = (item,key) => item[key]==null?[]:Array.isArray(item[key])?item[key]:[item[key]];
  const yearSpans = (item,key) => valuesOf(item,key).flatMap(value=>{
    const match=String(value).match(/^(\d{4})(?:[—–-](\d{4}))?$/);
    return match?[[Number(match[1]),Number(match[2]||match[1])]]:[];
  });
  const catalogRecords = items => items.flatMap(item=>[item,...catalogRecords(item.members||[])]);
  const roster = text => text.split(/\r?\n/).map(line=>line.replace(/^\s*\d+\s*[.、．]\s*/,"").trim()).filter(Boolean);
  const peopleNames = text => [...new Set(roster(text).map(name=>name.replace(/[（(][^）)]*[）)]/g,"").trim()).filter(Boolean))];
  const entityCell = (names,limit,label,total=names.length) => total?`${esc(names.slice(0,limit).join("、"))}${total>limit?"…":""}（${total}${label}）`:'<span class="muted">—</span>';
  const awardFieldLabel = field => `${field.name}（${field.codes.join("／")}）`;
  const facetPanel = $("#facet-panel");
  const views = new Map(), states = new Map();
  let currentView, currentCard=null, anchor=null, cardStack=[], navigationSequence=0, cardSequence=0;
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
  const newState=()=>({query:"",filters:{},ranges:{},sort:"default",scroll:0,selected:null});
  for(const tab of allTabs){views.set(tab.id,{...tab});states.set(tab.id,newState());}
  function initializeView(tab,records,mode) {
    let items, columns, placeholder, entries;
    if (tab.kind === "awards") {
      items=D.awards.map(raw => ({id:raw["序号"],title:raw["正式项目名称"],code:raw["原始获奖编号"],level:raw["等级"],year:raw["奖励年度"],group:raw["领域分类"],domain:raw["领域分类"].split("／")[1],domainCodes:raw["最新编号检索归类（分析）"],people:peopleNames(raw["完整主要完成人（顺序）"]),units:[...new Set(roster(raw["完整单位名单"]))],kind:raw["奖种"],peopleCount:raw._peopleCount,unitsCount:raw._unitsCount,raw,search:Object.values(raw).join(" ")}));
      columns=[column("year","年度",7,true),column("title","项目名称",33,false,item=>`${titleCell(item)}<span class="award-code">${esc(item.code)}</span>`),column("level","等级",8,true,item=>`<span class="award-level">${esc(item.level)}</span>`),column("group","领域分类",18,true,item=>`<span class="award-parent-name">${esc(item.kind)}</span>${esc(item.domain)}`),column("people","完成人",17,true,item=>entityCell(item.people,3,"人",item.peopleCount)),column("units","单位",17,true,item=>entityCell(item.units,2,"家",item.unitsCount))];
      placeholder="搜索项目、人员、单位或技术关键词";
    } else if (tab.kind === "research") {
      items=D.research.nodes.map(raw=>({...raw,group:raw.type,search:JSON.stringify(raw)+" "+raw.sources.map(id=>JSON.stringify(sources.get(id))).join(" ")}));
      columns=[];
      placeholder="搜索方向、瓶颈、研究问题或来源";
    } else if (tab.kind === "sources" && tab.dataset === "progress") {
      items=D.sourceSets.progress.map(raw=>({id:raw.id,title:raw.title,group:raw.domains,organizations:raw.organizations,summary:raw.summary,date:raw.date,raw,search:Object.values(raw).join(" ")}));
      columns=[column("group","领域",21,true,item=>item.group.map(esc).join("<br>")),column("organizations","机构",17,true,item=>`${item.organizations.slice(0,2).map(esc).join("<br>")}${item.organizations.length>2?`<br>等${item.organizations.length}家`:""}`),column("title","项目",20,false,item=>titleCell(item)),column("summary","突破进展",32,false,item=>esc(item.summary)),column("date","时间",10)];
      placeholder=tab.searchPlaceholder;
    } else if (tab.kind === "sources") {
      const industry=tab.dataset==="applications";
      items=D.sourceSets[tab.dataset].map(raw=>({id:raw.id,title:raw.title,group:industry?raw.domains:raw.category,organization:industry?raw.organization.split("、"):[],summary:raw.summary,applicationScope:industry?raw.application_scope:[],applicationPeriod:industry?raw.application_period:"",benefits:industry?raw.benefits_summary:"",scope:industry?raw.stage:raw.evidence_type,region:industry?raw.locations:raw.region,date:raw.date,raw,search:Object.values(raw).join(" ")}));
      columns=industry
        ?[column("group","领域",9,true,item=>item.group.map(esc).join("<br>")),column("organization","企业",10,true,item=>item.organization.map(esc).join("<br>")),column("title",tab.itemLabel,17,false,item=>titleCell(item)),column("summary",tab.summaryLabel,20,false,item=>`<span class="industry-conclusion">${esc(item.summary)}</span>`),column("applicationScope","应用对象与规模",20,false,item=>item.applicationScope.length?item.applicationScope.map(esc).join("<br>"):"—"),column("applicationPeriod","应用时间",8,false,item=>esc(item.applicationPeriod||"—")),column("benefits","实际效益",16,false,item=>esc(item.benefits||"—"))]
        :[column("group","领域",15,true),column("title",tab.itemLabel,23,false,item=>titleCell(item)),column("summary",tab.summaryLabel,32,false,item=>`<span class="summary-text">${esc(item.summary)}</span>`),column("scope","资料类型",18,true),column("date","资料日期",12)];
      placeholder=tab.searchPlaceholder;
    } else if (tab.kind === "catalog") {
      entries=new Map([...(tab.entries||[]),...catalogRecords(records).map(raw=>[raw.id,{...raw,group:raw.department,raw,search:JSON.stringify(raw)}])]);
      items=records.map(raw=>entries.get(raw.id));
      if(tab.dataset==="policies") {
        columns=[column("issuers","发布主体",28,true,item=>publisherCell(item.issuers)),column("title","政策要求",56,false,item=>titleCell(item)),column("date","发布日期",16)];
        placeholder="搜索政策、发布部门、年份或部署内容";
      } else if(tab.dataset==="programmes") {
        for(const item of items)item.units=item.organizations.map(organization=>organization.name);
        columns=[column("department","部门",12,true),column("year","年份",7,true),column("specialty","专项",21,true),column("title","项目",33,false,item=>`${titleCell(item)}${item.code?`<span class="award-code">${esc(item.code)}</span>`:""}`),column("units","单位",27,true,item=>entityCell(item.units,2,"家"))];
        placeholder="搜索项目、专项、承担或参与单位、编号";
      } else if(tab.dataset==="engineering") {
        items=items.filter(item=>!item._hidden);
        columns=[column("issuers","部门",16,true,item=>publisherCell(item.issuers)),column("years","年份",7,true,item=>item.years.map(esc).join("<br>")),column("programme_group","分组",23,true,item=>item._group_target?titleCell({id:item._group_target,title:item.programme_group},"engineering-parent"):esc(item.programme_group)),column("title","工程示范",25,false,item=>titleCell(item)),column("summary","主要任务",29)];
        placeholder="搜索工程、分组、年份、项目、地区、行业或单位";
      } else {
        for(const item of items)item.unitsCount=item.raw._unitsCount;
        columns=[column("department","部门",11,true),column("years","年份",7,true,item=>item.years.map(esc).join("<br>")),column("domains","领域",14,true,item=>item.domains.map(esc).join("<br>")),column("carrier_type","载体类型",17,true),column("title","重点布局方向",26,false,item=>titleCell(item)),column("units","依托单位",25,false,item=>carrierUnitPreview(item))];
        placeholder="搜索官方方向、依托单位、领域、部门、年份或类型";
      }
    } else {
      const doc=D.documents[tab.document],parts=doc.sections.length?doc.sections:[{title:doc.title,html:withoutTitle(doc.html)}];
      items=parts.map((part,i)=>({id:`section-${i+1}`,title:part.title,group:doc.title,summary:plain(part.html),raw:part,search:plain(part.html)+" "+part.title}));
      columns=[column("title","专题",30,false,item=>titleCell(item)),column("summary","内容",70,false,item=>`<span class="summary-text">${esc(item.summary)}</span>`)];
      placeholder="搜索专题标题与正文";
    }
    for(const item of items)item.search=(item.title+" "+item.search).normalize("NFKC").toLocaleLowerCase();
    if(tab.dataset!=="programmes"){Object.assign(tab,{items,entries,columns,placeholder});return;}
    tab.entries=entries;
    tab.modes||={};
    tab.modes[mode]={items,columns,placeholder,countUnit:"项",state:newState()};
    if(mode==="guides")Object.assign(tab.modes[mode],{
      columns:[column("department","部门",13,true),column("year","年份",8,true),column("specialty","专项",27,true),column("title","指南／通知",52,false,item=>`${titleCell(item)}<span class="award-code">${esc(item.category)} · ${esc(item.date)}</span>`)],
      placeholder:"搜索最新指南、通知、专项、部门或年份",countUnit:"条"
    });
    if(!tab.mode)setProgrammeMode(mode);
  }
  function setProgrammeMode(mode) {
    const programmeView=views.get("programmes"),selected=programmeView.modes[mode];
    programmeView.mode=mode;
    for(const key of ["items","columns","placeholder","countUnit"])programmeView[key]=selected[key];
    states.set("programmes",selected.state);
  }

  const dataSpec = view => view.dataset==="programmes"?D.views[view.id].modes[view.mode]:D.views[view.id];
  function prepareSearch(view) {
    const name=dataSpec(view).search,mode=view.mode;
    if(!name||!states.get(view.id).query.trim())return "ready";
    if(!searchIndexes.has(name)){
      const index={status:"loading"};searchIndexes.set(name,index);
      const items=view.items;
      loadChunk(name).then(records=>{
        for(const item of items)item.search+=" "+String(records[item.id]||"").normalize("NFKC").toLocaleLowerCase();
        index.status="ready";
      }).catch(error=>{index.status="error";console.error(error);}).then(()=>{
        if(currentView===view&&view.mode===mode&&states.get(view.id).query.trim()&&$("#list-rows"))updateRows();
      });
    }
    return searchIndexes.get(name).status;
  }
  function filtered(view,omit="") {
    const state=states.get(view.id),words=state.query.normalize("NFKC").trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const matches=item=>words.every(word=>item.search.includes(word))&&Object.entries(state.filters).every(([key,selected])=>key===omit||!selected.length||selected.some(value=>valuesOf(item,key).includes(value)))&&Object.entries(state.ranges).every(([key,[from,to]])=>key===omit||yearSpans(item,key).some(([start,end])=>end>=from&&start<=to));
    return view.items.filter(matches);
  }
  function facetLabel(col) {
    const state=states.get(currentView.id),selected=state.filters[col.key]||[],count=col.type==="year"?Number(Boolean(state.ranges[col.key])):filterSelections(col.key,selected).length;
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
  function facetControls(col) {
    $("#facet-search").hidden=Boolean(col.type);$("#facet-options").hidden=Boolean(col.type);
    $("#facet-sort").hidden=!col.type;$("#year-filter").hidden=col.type!=="year";
    syncFacetActions();
  }
  async function refreshFacetOptions() {
    const ref=activeFacet;if(!ref)return;
    const view=currentView,col=view.columns.find(col=>col.key===ref.key),resource=dataSpec(view).facets?.[ref.key];
    facetControls(col);
    if(resource&&!loadedFacets.has(resource)){
      ref.options=null;$("#facet-options").setAttribute("aria-busy","true");$("#facet-options").innerHTML='<p class="facet-empty" role="status">正在加载…</p>';positionFacet();
      if(!facetLoads.has(resource)){
        const promise=loadChunk(resource).then(records=>{
          for(const item of view.items)item[ref.key]=records[item.id];
          loadedFacets.add(resource);
        }).catch(error=>{facetLoads.delete(resource);throw error;});
        facetLoads.set(resource,promise);
      }
      try{await facetLoads.get(resource);}catch(error){
        if(activeFacet!==ref)return;
        console.error(error);$("#facet-options").removeAttribute("aria-busy");$("#facet-options").innerHTML='<p class="facet-empty" role="status">加载失败</p><button class="quiet" id="retry-facet" type="button">重试</button>';
        $("#retry-facet").addEventListener("click",refreshFacetOptions);positionFacet();return;
      }
      if(activeFacet!==ref)return;
    }
    renderFacetOptions();
  }
  function renderFacetOptions() {
    const col=currentView.columns.find(col=>col.key===activeFacet.key);
    activeFacet.options=null;$("#facet-options").removeAttribute("aria-busy");facetControls(col);
    if(col.type){if(col.type==="year")syncYearControls();positionFacet();return;}
    const {key}=activeFacet,state=states.get(currentView.id),selected=state.filters[key]||[],counts=new Map();
    for(const item of filtered(currentView,key))for(const value of new Set(valuesOf(item,key)))counts.set(value,(counts.get(value)||0)+1);
    $("#facet-title").textContent=`筛选${col.label}（${counts.size.toLocaleString("zh-CN")}）`;
    const query=$("#facet-search").value.normalize("NFKC").trim().toLocaleLowerCase();
    const kind=hierarchyKind(key);
    if(kind) {
      const tree=kind==="award"?D.awardFields.map(award=>({id:award.name,label:award.name,values:[],children:award.fields.map(field=>({id:field.id,label:awardFieldLabel(field),values:[field.id],children:[]}))})):D.applicationRegions;
      renderHierarchyOptions(tree,counts,selected,query,kind);positionFacet();return;
    }
    const options=[...new Set(currentView.items.flatMap(item=>valuesOf(item,key)))].filter(value=>(counts.has(value)||selected.includes(value))&&value.normalize("NFKC").toLocaleLowerCase().includes(query));
    if((currentView.dataset==="applications"&&key==="group")||(currentView.dataset==="carriers"&&key==="domains")) {
      const order=new Map(D.awardFields.flatMap(award=>award.fields).map((field,i)=>[field.name,i]));
      options.sort((a,b)=>order.get(a)-order.get(b));
    } else if(currentView.dataset==="progress"&&key==="group") {
      const order=currentView.domainOrder;
      options.sort((a,b)=>order.indexOf(a)-order.indexOf(b));
    } else if(currentView.dataset==="applications"&&key==="scope") {
      const order=["研发验证","推广应用","规模应用"];
      options.sort((a,b)=>order.indexOf(a)-order.indexOf(b));
    } else options.sort(key==="year"?(a,b)=>Number(b)-Number(a):(a,b)=>(counts.get(b)||0)-(counts.get(a)||0)||collator.compare(a,b));
    $("#facet-options").replaceChildren();$("#facet-options").scrollTop=0;
    activeFacet.options={values:options,counts,offset:0};
    if(options.length)appendFacetOptions();else $("#facet-options").innerHTML='<p class="facet-empty">没有匹配的选项</p>';
    positionFacet();
  }
  function appendFacetOptions() {
    const batch=activeFacet?.options;if(!batch||batch.offset>=batch.values.length)return;
    const selected=new Set(states.get(currentView.id).filters[activeFacet.key]||[]),start=batch.offset;
    const values=batch.values.slice(start,start+120);batch.offset+=values.length;
    $("#facet-options").insertAdjacentHTML("beforeend",values.map((value,i)=>`<label class="facet-option"><input type="checkbox" value="${esc(value)}" data-option-index="${start+i}"${selected.has(value)?" checked":""}><span class="facet-option-label">${esc(value)}</span><span class="facet-option-count" aria-label="${batch.counts.get(value)||0} 条记录">${batch.counts.get(value)||0}</span></label>`).join(""));
  }
  $("#facet-options").addEventListener("scroll",event=>{const box=event.currentTarget;if(box.scrollTop+box.clientHeight>=box.scrollHeight-180)appendFacetOptions();},{passive:true});
  $("#facet-options").addEventListener("focusin",event=>{if(Number(event.target.dataset.optionIndex)>=activeFacet?.options?.offset-8)appendFacetOptions();});
  function hierarchyKind(key) {
    return currentView.kind==="awards"&&key==="group"?"award":currentView.dataset==="applications"&&key==="region"?"region":"";
  }
  function awardSelections(values) {
    const selected=new Set(values);
    return D.awardFields.flatMap(award=>{
      const chosen=award.fields.filter(field=>selected.has(field.id));
      if(!chosen.length)return [];
      return chosen.length===award.fields.length
        ?[{label:award.name,values:award.fields.map(field=>field.id)}]
        :chosen.map(field=>({label:field.id,values:[field.id]}));
    });
  }
  function filterSelections(key,values) {
    const kind=hierarchyKind(key);
    return kind==="award"?awardSelections(values):kind==="region"?regionSelections(values):values.map(value=>({label:value,values:[value]}));
  }
  function regionValues(node) {
    return [...node.values,...node.children.flatMap(child=>child.values)];
  }
  function regionSelections(values) {
    const selected=new Set(values);
    return D.applicationRegions.flatMap(root=>{
      const all=regionValues(root),chosen=all.filter(value=>selected.has(value));
      if(!chosen.length)return [];
      if(chosen.length===all.length)return [{label:root.label,values:all}];
      return [...root.values.filter(value=>selected.has(value)).map(value=>({label:value===root.label?`${root.label}境内`:value,values:[value]})),...root.children.flatMap(child=>{
        const values=child.values.filter(value=>selected.has(value));
        return values.length?[{label:`${root.label} · ${child.label}`,values}]:[];
      })];
    });
  }
  function renderHierarchyOptions(tree,counts,selected,query,kind) {
    const chosen=new Set(selected);activeFacet.groups=new Map();
    const matches=text=>text.normalize("NFKC").toLocaleLowerCase().includes(query);
    const prune=(node,parentMatch=false)=>{
      const match=parentMatch||matches(node.label),children=node.children.map(child=>prune(child,match)).filter(Boolean);
      const own=node.values.filter(value=>(counts.has(value)||chosen.has(value))&&(match||matches(value)));
      const values=[...new Set([...own,...children.flatMap(child=>child.values)])];
      return values.length?{...node,children,values}:null;
    };
    const items=filtered(currentView,activeFacet.key),groups=kind==="award"?new Map(D.awardFields.map(award=>[award.name,award.fields.map(field=>field.id)])):new Map(D.applicationRegions.flatMap(root=>[[root.id,regionValues(root)],...root.children.map(child=>[child.id,child.values])]));let index=0;
    const render=(node,depth=0)=>{
      const values=new Set(node.values),count=items.filter(item=>valuesOf(item,activeFacet.key).some(value=>values.has(value))).length;
      if(!(kind==="region"&&depth===0)&&!node.children.length&&node.values.length===1)return `<label class="facet-option"><input type="checkbox" value="${esc(node.values[0])}"${chosen.has(node.values[0])?" checked":""}><span class="facet-option-label">${esc(node.label)}</span><span class="facet-option-count" aria-label="${count} 条记录">${count}</span></label>`;
      activeFacet.groups.set(node.id,groups.get(node.id));
      const open=!!query||activeFacet.expanded.has(node.id),id=`${kind}-fields-${index++}`;
      const toggle=node.children.length?`<button type="button" class="facet-${kind}-toggle" data-${kind}-expand="${esc(node.id)}" aria-label="展开或收起${esc(node.label)}" aria-expanded="${open}" aria-controls="${id}"></button>`:kind==="region"&&depth===0?'<span class="facet-region-toggle-slot" aria-hidden="true"></span>':"";
      const children=node.children.length?`<div class="facet-${kind}-children" id="${id}"${open?"":" hidden"}>${node.children.map(child=>render(child,depth+1)).join("")}</div>`:"";
      return `<section class="facet-${kind}-group" aria-label="${esc(node.label)}"><div class="facet-${kind}-heading">${toggle}<label class="facet-option facet-${kind}-parent"><input type="checkbox" data-${kind}-parent="${esc(node.id)}"><span class="facet-option-label">${esc(node.label)}</span><span class="facet-option-count" aria-label="${count} 条记录">${count}</span></label></div>${children}</section>`;
    };
    $("#facet-options").innerHTML=tree.map(node=>prune(node)).filter(Boolean).map(node=>render(node)).join("")||'<p class="facet-empty">没有匹配的选项</p>';
    syncHierarchySelection(kind);
  }
  function syncHierarchySelection(kind) {
    const selected=new Set(states.get(currentView.id).filters[activeFacet.key]||[]);
    for(const input of $("#facet-options").querySelectorAll(`input[data-${kind}-parent]`)) {
      const values=activeFacet.groups.get(input.getAttribute(`data-${kind}-parent`)),chosen=values.filter(value=>selected.has(value)).length;
      input.checked=chosen===values.length;input.indeterminate=chosen>0&&chosen<values.length;
    }
    for(const input of $("#facet-options").querySelectorAll(`input:not([data-${kind}-parent])`))input.checked=selected.has(input.value);
  }
  function openFacet(trigger) {
    if(activeFacet?.trigger===trigger){closeFacet(true);return;}
    closeFacet();activeFacet={key:trigger.dataset.facet,trigger,expanded:new Set()};trigger.setAttribute("aria-expanded","true");
    const col=currentView.columns.find(col=>col.key===activeFacet.key);
    $("#facet-title").textContent=col.type==="date"?`${col.label}排序`:`筛选${col.label}`;$("#facet-search").value="";$("#facet-search").placeholder=`搜索${col.label}`;
    facetPanel.hidden=false;refreshFacetOptions();$(col.type==="year"?"#year-from":col.type==="date"?'#facet-sort [aria-pressed="true"]':"#facet-search").focus({preventScroll:true});
  }
  $("#facet-search").addEventListener("input",refreshFacetOptions);
  $("#facet-options").addEventListener("click",event=>{
    const kind=hierarchyKind(activeFacet.key);if(!kind)return;
    const button=event.target.closest(`[data-${kind}-expand]`);if(!button)return;
    const open=button.getAttribute("aria-expanded")!=="true",group=button.getAttribute(`data-${kind}-expand`);
    button.setAttribute("aria-expanded",String(open));document.getElementById(button.getAttribute("aria-controls")).hidden=!open;
    if(open)activeFacet.expanded.add(group);else activeFacet.expanded.delete(group);positionFacet();
  });
  $("#facet-options").addEventListener("change",event=>{
    const checkbox=event.target.closest('input[type="checkbox"]');if(!checkbox)return;
    const state=states.get(currentView.id),key=activeFacet.key,selected=new Set(state.filters[key]||[]);
    const kind=hierarchyKind(key),group=kind?checkbox.getAttribute(`data-${kind}-parent`):null;
    const values=group?activeFacet.groups.get(group):[checkbox.value];
    for(const value of values)if(checkbox.checked)selected.add(value);else selected.delete(value);
    state.filters[key]=[...selected];updateRows(false);
    if(kind)syncHierarchySelection(kind);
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
    const addChip=(key,values,label,range=false)=>{
      const chip=document.createElement("button");chip.type="button";chip.className="filter-chip";chip.textContent=`${label} ×`;
      chip.dataset.key=key;if(range)chip.dataset.range="true";else chip.dataset.values=JSON.stringify(values);
      chip.setAttribute("aria-label",`移除筛选：${label}`);chips.push(chip);
    };
    for(const col of currentView.columns) {
      const selected=state.filters[col.key]||[];
      for(const group of filterSelections(col.key,selected))addChip(col.key,group.values,`${col.label}：${group.label}`);
      const range=state.ranges[col.key];
      if(range)addChip(col.key,[],`${col.label}：${range[0]===range[1]?range[0]:range.join("–")}`,true);
    }
    const reset=$("#reset-filters");$("#active-filters").replaceChildren(...chips,reset);$("#filter-summary").hidden=chips.length===0;
  }
  function renderNavigation(view) {
    const link=(tab,label=tab.label,count="",root=false)=>`<a class="navigation-link${root?" navigation-root":""}" href="#${esc(tab.id)}"${tab.id===view.id?' aria-current="page"':""}><span>${esc(label)}</span>${count?`<span class="navigation-count">${esc(count)}</span>`:""}</a>`;
    $("#topic-navigation").innerHTML=`<ul class="navigation-tree">${D.config.tabs.map(tab=>{
      if(!tab.children?.length)return `<li>${link(tab,tab.label,"",true)}</li>`;
      return `<li><h2 id="navigation-${esc(tab.id)}" class="navigation-group-title">${esc(tab.label)}</h2><ul class="navigation-children" aria-labelledby="navigation-${esc(tab.id)}">${[{...tab,label:tab.overviewLabel},...tab.children].map(child=>`<li>${link(child,child.label,tab.kind==="catalog"&&child.id!=="programmes"?`${D.views[child.id].count}${child.countUnit}`:"")}</li>`).join("")}</ul></li>`;
    }).join("")}</ul>`;
  }
  function pageHeading(view) {
    const parent=D.config.tabs.find(tab=>tab.id===(view.parent||view.id));
    const title=parent.children?.length&&view.id===parent.id?parent.overviewLabel:view.label;
    const context=parent.children?.length?`<span class="page-parent">${esc(parent.label)}</span><span class="page-divider" aria-hidden="true">/</span>`:"";
    return `<div class="page-heading">${context}<h1 id="view-title">${esc(title)}</h1></div>`;
  }
  function programmeNavigation(mode) {
    return `<nav class="programme-modes" aria-label="重点专项资料类型">${[['guides','指南与通知'],['projects','项目']].map(([key,label])=>`<a href="#programmes${key==='projects'?'?mode=projects':''}"${mode===key?' aria-current="page"':''}>${label}<span>${D.views.programmes.modes[key].count}${key==="guides"?"条":"项"}</span></a>`).join("")}</nav>`;
  }
  function showLoading(view,mode) {
    main.innerHTML=pageHeading(view)+(view.dataset==="programmes"?programmeNavigation(mode):"")+'<p class="loading" role="status">正在加载…</p>';
  }
  function renderList(view) {
    closeFacet();renderNavigation(view);researchObserver.disconnect();
    const heading=pageHeading(view),state=states.get(view.id);
    if(view.kind==="research") {
      renderResearch(view,heading);
      return;
    }
    main.innerHTML=heading+`<div class="toolbar"><label class="search-box"><span class="sr-only">检索${esc(view.label)}</span><input id="search" type="search" value="${esc(state.query)}" placeholder="${esc(view.placeholder)}" autocomplete="off"><button id="clear-search" class="quiet" aria-label="清空搜索"${state.query?"":" hidden"}>清空</button></label><p id="result-count" class="result-count" role="status" aria-live="polite"></p></div><div id="list-scroll" class="table-scroll" role="region" aria-label="${esc(view.label)}列表" tabindex="0"><table class="catalog-table ${esc(view.kind)}-table${view.dataset==="applications"?" industry-table":""}${view.dataset==="engineering"?" engineering-overview":""}"><caption class="sr-only">${esc(view.label)}完整列表</caption><colgroup>${view.columns.map(col=>`<col style="width:${col.width}%">`).join("")}</colgroup><thead><tr>${view.columns.map(col=>`<th scope="col">${filterHeader(col)}</th>`).join("")}</tr></thead><tbody id="list-rows"></tbody></table></div>`;
    if(view.dataset==="programmes")$(".toolbar").insertAdjacentHTML("beforebegin",programmeNavigation(view.mode));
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
      const key=chip.dataset.key;
      if(chip.dataset.range)delete state.ranges[key];
      else {const removed=new Set(JSON.parse(chip.dataset.values));state.filters[key]=state.filters[key].filter(value=>!removed.has(value));}
      updateRows();
      main.querySelector(`[data-facet="${key}"]`).focus({preventScroll:true});
    });
    updateRows(true,state.scroll);
    $("#list-scroll").addEventListener("scroll",event=>{state.scroll=event.target.scrollTop;positionFacet();},{passive:true});
  }
  function updateRows(refreshFacet=true,scroll=null) {
    const view=currentView,state=states.get(view.id),searchStatus=prepareSearch(view),items=filtered(view),timeCol=view.columns.find(col=>col.type);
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
    $("#result-count").textContent=searchStatus==="loading"?"正在搜索…":searchStatus==="error"?"搜索加载失败":`${items.length} / ${view.items.length} ${view.countUnit||"项"}`;
    if(searchStatus==="error"){
      const retry=document.createElement("button");retry.type="button";retry.className="quiet";retry.textContent="重试";
      retry.addEventListener("click",()=>{searchIndexes.delete(dataSpec(view).search);updateRows();});$("#result-count").append(" ",retry);
    }
    $("#clear-search").hidden=!state.query;
    main.querySelectorAll("[data-facet]").forEach(trigger=>{
      const col=view.columns.find(col=>col.key===trigger.dataset.facet),selected=Boolean(state.filters[col.key]?.length||state.ranges[col.key]);
      trigger.innerHTML=facetLabel(col);trigger.classList.toggle("active",selected||Boolean(col.type&&state.sort!=="default"));
      trigger.setAttribute("aria-label",`${col.type==="date"?"排序":"筛选"}${col.label}${col.type?`，${{default:"默认顺序",ascending:"正序",descending:"倒序"}[state.sort]}`:""}`);
    });
    syncFacetActions();
    renderFilterChips();
    renderRows(view,items,scroll);
    if(activeFacet&&refreshFacet)refreshFacetOptions();
  }

  let rowSequence=0;
  function renderRows(view,items,scroll) {
    const sequence=++rowSequence,body=$("#list-rows"),scroller=$("#list-scroll");
    let restore=scroll;
    const cancelRestore=()=>{restore=null;};
    const cleanup=()=>{scroller.removeEventListener("wheel",cancelRestore);scroller.removeEventListener("pointerdown",cancelRestore);};
    if(scroll>0){scroller.addEventListener("wheel",cancelRestore,{passive:true});scroller.addEventListener("pointerdown",cancelRestore,{passive:true});}
    body.replaceChildren();body.removeAttribute("aria-busy");body.closest("table").setAttribute("aria-rowcount",String(items.length+1));
    if(!items.length){body.innerHTML=`<tr><td colspan="${view.columns.length}" class="empty-state"><strong>没有匹配的条目</strong></td></tr>`;return;}
    let offset=0;
    body.setAttribute("aria-busy","true");
    const append=()=>{
      if(sequence!==rowSequence||!body.isConnected){cleanup();return;}
      const batch=items.slice(offset,offset+120);offset+=batch.length;
      body.insertAdjacentHTML("beforeend",batch.map(item=>`<tr data-entry="${esc(item.id)}">${view.columns.map(col=>`<td class="cell-${col.key}">${col.render?col.render(item):esc(item[col.key])}</td>`).join("")}</tr>`).join(""));
      if(restore!==null){scroller.scrollTop=restore;if(scroller.scrollTop===restore)restore=null;}
      if(offset<items.length)requestAnimationFrame(append);else {body.removeAttribute("aria-busy");cleanup();}
    };
    append();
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
  const sourceSection = (entries,page,heading="原文依据") => entries.length?`<section class="detail-section"><h3>${esc(heading)}</h3><ul>${entries.map(entry=>{
    const url=page&&/\.pdf(?:[?#]|$)/i.test(entry.url)?`${entry.url.split("#")[0]}#page=${page}`:entry.url;
    return `<li>${original(url,entry.title)}${entry.published?` · ${esc(entry.published)}`:""}${entry.locator?` · ${esc(entry.locator)}`:""}</li>`;
  }).join("")}</ul></section>`:"";
  function programmeSources(raw) {
    const headings=raw.record_kind==="guides"?["通知正文","指南附件","配套附件","组织推荐通知"]:[...new Set(raw.evidence.map(entry=>entry.content_type))];
    let body=headings.map(heading=>{
      const entries=raw.evidence.filter(entry=>entry.content_type===heading);
      if(!entries.length)return "";
      return `<section class="detail-section"><h3>${esc(heading)}</h3><ul>${entries.map(entry=>{
        const url=entry.page&&/\.pdf(?:[?#]|$)/i.test(entry.url)?`${entry.url.split("#")[0]}#page=${entry.page}`:entry.url;
        const format=/\.pdf(?:[?#]|$)/i.test(entry.url)?"PDF":/\.xls(?:[?#]|$)/i.test(entry.url)?"Excel":"";
        const metadata=[entry.source_type,entry.publisher,format,entry.access!=="公开"?entry.access:"",entry.published,entry.document_no,entry.locator].filter(Boolean);
        return `<li>${original(url,entry.title)}<p>${metadata.map(esc).join(" · ")}</p></li>`;
      }).join("")}</ul></section>`;
    }).join("");
    if(raw.guide_attachments?.length)body+=`<section class="detail-section"><h3>指南附件</h3><ul>${raw.guide_attachments.map(entry=>`<li>${entry.number?`附件${esc(entry.number)}：`:""}${esc(entry.title)}</li>`).join("")}</ul><p>${original("https://service.most.gov.cn/","国科管系统（需登录）")}</p></section>`;
    return body;
  }
  const engineeringBatchLabel = batch => batch.label.includes(batch.year)?batch.label:`${batch.year}年${batch.label}`;
  const engineeringMeta = fields => {
    const values=fields.filter(([,value])=>value);
    return values.length?`<dl class="policy-meta engineering-meta">${values.map(([label,value])=>`<div><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>`:"";
  };
  const engineeringWords = query => query.normalize("NFKC").trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const engineeringMatches = (record,words) => words.length&&words.every(word=>JSON.stringify(record).normalize("NFKC").toLocaleLowerCase().includes(word));
  async function engineeringReference(id) {
    if(views.get("engineering").entries.has(id))return {type:"item",view:"engineering",id};
    const target=(await loadChunk(D.views.engineering.index))[id];
    return target?{...target,type:target.record?"engineering-record":"item",view:"engineering",id:target.programme}:null;
  }
  function engineeringScope(raw,ref) {
    const listing=raw.listings?.find(item=>item.id===ref.id);
    if(!listing)return raw;
    const selected=new Set(listing.record_ids),batches=[];
    for(const batch of raw.batches){
      const tables=batch.tables.map(table=>({...table,record_ids:table.record_ids.filter(id=>selected.has(id))})).filter(table=>table.record_ids.length);
      const notices=batch.notices.filter(id=>selected.has(id));
      if(tables.length||notices.length)batches.push({...batch,tables,notices:listing.kind==="task"?[]:notices});
    }
    const urls=new Set([...listing.record_ids.flatMap(id=>raw.records[id].evidence),...(listing.evidence||[])].map(source=>source.url));
    return {...raw,title:listing.title,summary:listing.summary,programme_group:listing.programme_group,batches,evaluations:[],
      evidence:raw.evidence.filter(source=>urls.has(source.url))};
  }
  function engineeringSelection(raw,ref) {
    raw=engineeringScope(raw,ref);
    const words=engineeringWords(states.get("engineering").query);
    let match;
    if(!ref.batch&&!ref.evaluation&&!engineeringMatches({title:raw.title,summary:raw.summary},words)){
      for(const batch of raw.batches){
        for(const table of batch.tables){
          const id=table.record_ids.find(id=>engineeringMatches(raw.records[id],words));
          if(id){match={batch:batch.id,table:table.id,anchor:id};break;}
        }
        if(match)break;
        const notice=batch.notices.find(id=>engineeringMatches(raw.records[id],words));
        if(notice){match={batch:batch.id,anchor:notice};break;}
      }
    }
    const batch=raw.batches.find(b=>b.id===(ref.batch||match?.batch))||raw.batches.find(b=>b.tables.length)||raw.batches[0];
    const tables=batch?.tables.filter(t=>!t.related)||[];
    const table=tables.find(t=>t.id===(ref.table||match?.table))||tables[0];
    return {raw,batch,table,anchor:ref.anchor||match?.anchor,words};
  }
  function engineeringCell(record,key) {
    const value=record[key];
    if(key==="organizations")return value.map(unit=>esc(unit.name)).join("<br>");
    return Array.isArray(value)?value.map(esc).join("、"):esc(value||"");
  }
  function engineeringTable(raw,table,selection) {
    const weights={title:4,place:2,sector:2,regions:2,stage:2,organizations:4,recommending_units:4,manufacturer:3,user:3,product_type:2};
    const total=table.columns.reduce((sum,c)=>sum+(weights[c.key]||2),0);
    return `<div class="engineering-table-wrap"><table class="engineering-table"><colgroup>${table.columns.map(c=>`<col style="width:${100*(weights[c.key]||2)/total}%">`).join("")}</colgroup><thead><tr>${table.columns.map(c=>`<th scope="col">${esc(c.label)}</th>`).join("")}</tr></thead><tbody>${table.record_ids.map(id=>{
      const record=raw.records[id],match=id===selection.anchor;
      return `<tr data-engineering-row="${esc(id)}" data-engineering-index="${esc(JSON.stringify(record).normalize("NFKC").toLocaleLowerCase())}"${match?' class="engineering-match" data-engineering-highlight="true"':""}>${table.columns.map(c=>`<td>${c.key==="title"&&table.linked?`<button class="item-title" data-engineering-record="${esc(id)}">${esc(record.title)}</button>`:engineeringCell(record,c.key)}</td>`).join("")}</tr>`;
    }).join("")}</tbody></table></div>`;
  }
  function engineeringCard(parent,ref) {
    const selection=engineeringSelection(parent,ref),{raw,batch,table}=selection;
    let body=engineeringMeta([["组织部门",raw.issuers.join("、")]])+`<p>${esc(raw.summary)}</p>`;
    if(raw.framework)body+=section(raw.framework.title,raw.framework.levels.join("、"));
    if(raw.batches.length>1){
      body+=`<section class="detail-section"><h3>年度批次</h3><div class="engineering-table-wrap"><table class="engineering-table engineering-batches"><thead><tr><th scope="col">年度批次</th><th scope="col">发布事项</th><th scope="col">公布日期</th></tr></thead><tbody>${raw.batches.map(b=>`<tr${b.id===batch.id?' class="engineering-current"':""}><td><button class="item-title" data-engineering-batch="${esc(b.id)}" aria-pressed="${b.id===batch.id}">${esc(engineeringBatchLabel(b))}</button></td><td>${b.stages.map(esc).join("、")}</td><td>${b.published.map(esc).join("、")}</td></tr>`).join("")}</tbody></table></div></section>`;
      body+=engineeringMeta([["实施周期",batch.period]]);
    }else if(batch){
      body+=engineeringMeta([["年度批次",engineeringBatchLabel(batch)],["发布事项",batch.stages.join("、")],["公布日期",batch.published.join("、")],["实施周期",batch.period]]);
    }
    if(batch){
      for(const id of batch.notices){
        const notice=raw.records[id];
        body+=`<div data-engineering-row="${esc(id)}">${notice.title!==raw.title?`<h3>${esc(notice.title)}</h3>`:""}${notice.summary!==raw.summary?section("部署内容",notice.summary):""}${engineeringMeta([["实施周期",notice.period],["申报时间",notice.application_deadline]])}${section("建设目标",notice.targets)}</div>`;
      }
      if(table){
        const tables=batch.tables.filter(t=>!t.related),heading=tables.length>1?`${engineeringBatchLabel(batch)}名单`:table.label===raw.title?(table.columns.some(column=>column.label==="案例名称")?"案例名单":"项目名单"):table.label;
        body+=`<section class="detail-section engineering-roster"><h3>${esc(heading)}</h3>`;
        if(tables.length>1)body+=`<nav class="engineering-tabs" aria-label="名单对象">${tables.map(t=>`<button type="button" data-engineering-table="${esc(t.id)}" aria-pressed="${t.id===table.id}">${esc(t.label)}</button>`).join("")}</nav>`;
        body+=`<div class="engineering-tools"><input type="search" data-engineering-search placeholder="搜索本名单的项目、地区、行业或单位" aria-label="搜索本名单"><span class="engineering-count" data-engineering-count>${table.record_ids.length}项</span></div>${engineeringTable(raw,table,selection)}</section>`;
      }
      for(const related of batch.tables.filter(t=>t.related))body+=`<section class="detail-section engineering-related-roster"><h3>${esc(related.label)}</h3>${engineeringTable(raw,related,selection)}</section>`;
    }
    for(const evaluation of raw.evaluations){
      body+=`<section class="detail-section"><h3>${esc(evaluation.title)}</h3>${engineeringMeta([["评价年度",`${evaluation.year}年`],["公布日期",evaluation.published]])}<table class="engineering-table engineering-ratings"><thead><tr><th scope="col">评价等级</th><th scope="col">城市名单</th></tr></thead><tbody>${evaluation.ratings.map(rating=>{
        const match=rating.record_ids.some(id=>id===ref.anchor||engineeringMatches(raw.records[id],selection.words));
        return `<tr${match?' class="engineering-match" data-engineering-highlight="true"':""}><td>${esc(rating.grade)}级</td><td><details${match?" open":""}><summary>${rating.record_ids.length}个城市</summary><p>${rating.record_ids.map(id=>`<span data-engineering-row="${esc(id)}">${esc(raw.records[id].place)}</span>`).join("、")}</p></details></td></tr>`;
      }).join("")}</tbody></table></section>`;
    }
    body+=sourceSection(raw.evidence);
    return {title:raw.title,group:raw.programme_group||"工程示范",body};
  }
  function engineeringRecordCard(raw,ref,listing) {
    const record=raw.records[ref.record];
    const directionLabel=record.official_section==="地方数据基础设施"?"名单分项":({"实景三维数据赋能高质量发展创新应用典型案例":"应用场景","大数据产业发展试点示范":"申报方向","国家数据基础设施建设先行先试":"领域"}[raw.title]||"试点方向");
    let body=engineeringMeta([["年度",record.year],["公布日期",record.published],["文件阶段",record.stage],
      [directionLabel,record.sector],["产品类别",record.product_type],["地区",record.regions.join("、")],["实施周期",record.period]]);
    if(record.organizations.length)body+=`<section class="detail-section"><h3>单位</h3><ol>${record.organizations.map(unit=>`<li>${esc(unit.name)}（${esc(unit.role)}）</li>`).join("")}</ol></section>`;
    body+=section("任务内容",record.summary||listing?.summary)+section("建设目标",record.targets)+section("推荐单位",record.recommending_units)+sourceSection(record.evidence);
    return {title:record.title,group:raw.title,body};
  }
  function filterEngineeringTable(query) {
    const words=engineeringWords(query),rows=[...detail.querySelectorAll(".engineering-roster tbody tr")];
    let count=0;
    for(const row of rows){row.hidden=!words.every(word=>row.dataset.engineeringIndex.includes(word));if(!row.hidden)count++;}
    $("[data-engineering-count]").textContent=words.length?`${count} / ${rows.length}项`:`${rows.length}项`;
  }
  function cardContent(ref) {
    if(ref.type==="document") {
      const doc=D.documents[ref.id];return {title:doc.title,group:"专题文章",body:`<article class="prose">${withoutTitle(doc.html)}</article>`};
    }
    if(ref.type==="directory") {
      const view=views.get(ref.view);return {title:view.label,group:"关联资料",body:`<ul class="related-list">${view.items.map(item=>`<li><button data-related-view="${view.id}" data-related-id="${esc(item.id)}">${esc(item.title)}</button><span>${esc(item.group)}</span></li>`).join("")}</ul>`};
    }
    const view=views.get(ref.view),item=view.kind==="catalog"?view.entries.get(ref.id):view.items.find(i=>i.id===ref.id),raw=item.raw;
    if(view.dataset==="engineering"){
      const listing=raw.listings?.find(entry=>entry.id===ref.id);
      if(ref.type==="engineering-record"||listing?.kind==="record"){
        const card=engineeringRecordCard(raw,ref.type==="engineering-record"?ref:{...ref,record:listing.record_ids[0]},listing?.kind==="record"?listing:undefined);
        if(listing)card.group=listing.programme_group;
        return card;
      }
      return engineeringCard(raw,ref);
    }
    let title=item.title,body;
    if(view.kind==="awards") {
      const urls=text=>[...new Set(text.match(/https?:\/\/[^\s；;]+/g)||[])];
      body=`<p class="publication">${esc(item.year)} 年度　${esc(item.kind)}　${esc(raw["等级"])}　${esc(raw["原始获奖编号"])}</p>`+section("技术创新点",raw["技术创新点（来源归纳）"])+section("应用及科学影响（公开披露）",raw["应用及科学影响（公开披露）"])+`<div class="detail-grid">${section(item.code.startsWith("J-207-")?"团队主要成员（目录顺序）":"主要完成人（正式顺序）",raw["完整主要完成人（顺序）"])}${section(raw["单位口径"],raw["完整单位名单"])}</div>`+section("领域编号",item.domainCodes)+section("资料发布主体与日期",[raw["技术应用资料发布主体"],raw["技术应用资料日期"],raw["技术应用资料类型"]].filter(Boolean).join("；"))+section("历史名称说明",raw["历史名称说明"]);
      body+=sourceSection([...urls(raw["正式目录"]).map(url=>({url,title:"正式授奖目录"})),...urls(raw["技术应用来源"]).map((url,i)=>({url,title:`技术应用来源 ${i+1}`}))]);
    } else if(view.kind==="research") {
      body=item.html;
      const relations=D.research.edges.filter(edge=>edge.from===item.id||edge.to===item.id);
      body+=`<section class="detail-section"><h3>关联方向与问题</h3><ul class="related-list">${relations.map(edge=>{const related=researchNodes.get(edge.from===item.id?edge.to:edge.from);return `<li><button data-related-view="research" data-related-id="${related.id}">${esc(related.title)}</button><span>${esc(related.type)} · ${esc(edge.reason)}</span></li>`;}).join("")}</ul></section>`;
      const citations=[...new Set([...item.sources,...relations.flatMap(edge=>edge.sources)])];
      body+=`<section class="detail-section"><h3>参考文献与来源</h3><ul>${citations.map(id=>{const s=sources.get(id);return `<li>${original(s.url,s.title)}${s.venue?`，${esc(s.venue)}`:""}，${esc(s.year||s.date)}${s.pdf?` · ${original(s.pdf,s.pdf_label)}`:""}</li>`;}).join("")}</ul></section>`;
    } else if(view.kind==="sources"&&view.dataset==="progress") {
      body=`<dl class="policy-meta"><div><dt>机构</dt><dd>${raw.organizations.map(esc).join("、")}</dd></div><div><dt>时间</dt><dd>${esc(raw.date)}</dd></div></dl><article class="prose">${raw.html}</article>`;
    } else if(view.kind==="sources") {
      body=view.dataset==="applications"?`<article class="prose industry-article">${raw.html}</article>`:`<p class="publication">${esc(raw.date)}　${esc(raw.evidence_type)}</p><article class="prose">${raw.html}</article>`;
    } else if(view.kind==="catalog"&&view.dataset==="policies") {
      const fields=[["发布主体",raw.issuers.join("、")],["发布日期",raw.date],["文件类型",raw.category],["文号",raw.code]];
      body=`<dl class="policy-meta">${fields.map(([label,value])=>`<div><dt>${label}</dt><dd>${esc(value||"—")}</dd></div>`).join("")}</dl>`+section("政策要求",raw.summary||"—");
      if(raw.parentId&&view.entries.has(raw.parentId))body+=`<section class="detail-section"><h3>所属政策</h3><button class="quiet" data-related-view="${view.id}" data-related-id="${esc(raw.parentId)}">${esc(view.entries.get(raw.parentId).title)}</button></section>`;
      if(raw.members?.length)body+=`<section class="detail-section"><h3>配套部署</h3><ul class="related-list">${raw.members.map(member=>`<li><button data-related-view="${view.id}" data-related-id="${esc(member.id)}">${esc(member.title)}</button><span>${esc(member.summary)}</span></li>`).join("")}</ul></section>`;
      body+=sourceSection(raw.evidence,raw.page);
    } else if(view.kind==="catalog"&&view.dataset==="programmes"&&raw.record_kind==="guides") {
      const fields=[["部门",raw.department],["发布日期",raw.date],["计划类别",raw.programme],["专项",raw.specialty],["文件类型",raw.category],["指南条目",raw.guide_code],["通知名称",raw.notice_title],["附件获取",raw.guide_attachments?.length?raw.guide_access:""]];
      body=`<dl class="policy-meta">${fields.filter(([,value])=>value).map(([label,value])=>`<div><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>`;
      if(raw.original_text)body+=`<section class="detail-section"><h3>指南原文</h3><p>${esc(raw.original_text).replace(/\n\s*\n/g,"</p><p>")}</p></section>`;
      body+=programmeSources(raw);
    } else if(view.kind==="catalog"&&view.dataset==="programmes") {
      const fields=[["部门",raw.department],["年份",raw.year],["计划类别",raw.programme],["专项",raw.specialty],["状态",raw.status],["项目编号",raw.code],["专业管理机构",raw.managing_agency],["负责人",raw.lead],["实施周期",raw.period],["中央财政经费",raw.amount]];
      body=`<dl class="policy-meta">${fields.filter(([,value])=>value).map(([label,value])=>`<div><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>`;
      body+=`<section class="detail-section"><h3>单位</h3><ol>${raw.organizations.map(organization=>`<li>${esc(organization.name)}${organization.role?`（${esc(organization.role)}）`:""}</li>`).join("")}</ol></section>`;
      body+=programmeSources(raw);
    } else if(view.kind==="catalog"&&view.dataset==="carriers") {
      const fields=[["部门",raw.department],["年份",raw.years.join("、")],["领域",raw.domains.join("、")],["载体类型",raw.carrier_type]];
      body=`<dl class="policy-meta carrier-meta">${fields.map(([label,value])=>`<div><dt>${label}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>`;
      body+=`<section class="detail-section"><h3>批次与依托单位</h3>${raw.history.map(entry=>`<section class="carrier-history"><h4>${esc(entry.year)} · ${esc(entry.batch)} · ${esc(entry.stage)}</h4>${carrierUnits(entry,raw.title)}</section>`).join("")}</section>`;
      body+=sourceSection(raw.evidence,raw.page);
    } else if(view.kind==="catalog") {
      body=`<p class="publication">${esc(raw.department)}　${esc(raw.category)}　${esc(raw.year)}　${esc(raw.status)}</p>`+section("发文主体",raw.issuer)+section("批准或认定部门",raw.approval_department)+section("主管或省级管理单位",raw.supervising_unit)+section("所属专项",raw.programme)+section("任务与研究内容",raw.summary)+section("指南指标（摘录）",raw.indicators)+section("组织或承担单位",raw.unit)+section("共建单位",raw.co_build_units)+section("专业管理机构",raw.managing_agency)+section("负责人或公开汇报人",raw.lead)+section("专家委员会主任",raw.expert_chair)+section("公开编号",raw.code)+section("执行期或申报窗口",raw.period)+section("经费",raw.amount)+section("上下级任务关系",raw.parent)+section("申报与实施条件",raw.conditions)+sourceSection(raw.evidence,raw.page,"来源与定位");
      if(raw.parentId&&view.entries.has(raw.parentId))body+=`<section class="detail-section"><h3>所属任务</h3><button class="quiet" data-related-view="${esc(view.id)}" data-related-id="${esc(raw.parentId)}">${esc(view.entries.get(raw.parentId).title)}</button></section>`;
      if(raw.members?.length)body+=`<section class="detail-section"><h3>指南与项目课题</h3><ul class="related-list">${raw.members.map(member=>`<li><button data-related-view="${esc(view.id)}" data-related-id="${esc(member.id)}">${esc(member.title)}</button><span>${esc(member.category)} · ${esc(member.year)} · ${esc(member.status)}${member.members?.length?` · ${esc(member.coverage)}`:""}</span></li>`).join("")}</ul></section>`;
    } else {
      body=`<article class="prose">${raw.html}</article>`;
    }
    return {title,group:view.kind==="catalog"?(view.dataset==="policies"?"战略政策":view.label):["applications","progress"].includes(view.dataset)?item.group.join("\n"):item.group,body};
  }
  function paintCard(ref, scroll=0) {
    if(ref.type==="item"&&ref.view==="research"){states.get("research").selected=ref.id;highlightResearch();}
    const card=cardContent(ref);$("#detail-group").textContent=card.group;
    $("#detail-body").innerHTML=`<h2 id="detail-title" tabindex="-1">${esc(card.title)}</h2>${card.body}`;
    $("#back-detail").hidden=cardStack.length===0;
    detail.querySelectorAll(".prose table").forEach(table=>{const wrapper=document.createElement("div");wrapper.className="prose-table";table.before(wrapper);wrapper.append(table);});
    $("#detail-body").scrollTop=scroll;if(!scroll)$("#detail-title").focus({preventScroll:true});
    if(!scroll){
      const match=detail.querySelector("[data-engineering-highlight]");
      if(match)match.scrollIntoView({block:"center"});
    }
  }
  async function loadCard(ref,scroll=0) {
    const sequence=++cardSequence;
    $("#detail-group").textContent="";
    $("#detail-body").innerHTML='<h2 id="detail-title" tabindex="-1">正在加载…</h2>';
    $("#detail-body").setAttribute("aria-busy","true");
    $("#back-detail").hidden=cardStack.length===0;
    if(!detail.open){detail.showModal();document.body.classList.add("dialog-open");}
    $("#detail-title").focus({preventScroll:true});
    try {
      await ensureCard(ref);
      if(sequence!==cardSequence||!detail.open)return;
      paintCard(ref,scroll);
    } catch(error) {
      if(sequence!==cardSequence||!detail.open)return;
      console.error(error);
      $("#detail-body").innerHTML='<h2 id="detail-title" tabindex="-1">加载失败</h2><button class="quiet" id="retry-card" type="button">重试</button>';
      $("#retry-card").addEventListener("click",()=>loadCard(ref,scroll));
      $("#detail-title").focus({preventScroll:true});
    } finally {if(sequence===cardSequence)$("#detail-body").removeAttribute("aria-busy");}
  }
  function openCard(ref, trigger) {
    closeFacet();
    if(detail.open)cardStack.push({ref:currentCard,scroll:$("#detail-body").scrollTop});
    else {anchor=trigger||document.activeElement;anchor?.setAttribute("aria-expanded","true");cardStack=[];}
    currentCard=ref;loadCard(ref);
  }
  function openDocument(id,trigger) {
    const entry=D.documentsIndex[id];if(!entry)return;
    openCard({type:"document",id},trigger);
  }
  function openSource(id,trigger) {
    const view=D.sourceOwners[id];if(view)openCard({type:"item",view,id},trigger);
  }
  function closeCard() {++cardSequence;detail.close();}
  detail.addEventListener("close",()=>{if(detail.open)return;++cardSequence;document.body.classList.remove("dialog-open");cardStack=[];currentCard=null;if(anchor?.isConnected){anchor.setAttribute("aria-expanded","false");anchor.focus({preventScroll:true});}anchor=null;});
  $("#close-detail").addEventListener("click",closeCard);
  $("#back-detail").addEventListener("click",()=>{const previous=cardStack.pop();currentCard=previous.ref;loadCard(previous.ref,previous.scroll);});
  let backdropPressed=false;
  const outside=event=>{const r=detail.getBoundingClientRect();return event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom;};
  detail.addEventListener("pointerdown",event=>{backdropPressed=event.target===detail&&outside(event);});
  detail.addEventListener("click",event=>{if(backdropPressed&&event.target===detail&&outside(event))closeCard();backdropPressed=false;});

  detail.addEventListener("input",event=>{if(event.target.matches("[data-engineering-search]"))filterEngineeringTable(event.target.value);});
  document.addEventListener("click",event=>{
    const engineeringRecord=event.target.closest("[data-engineering-record]");
    if(engineeringRecord){openCard({type:"engineering-record",view:"engineering",id:currentCard.id,record:engineeringRecord.dataset.engineeringRecord},engineeringRecord);return;}
    const engineeringChoice=event.target.closest("[data-engineering-batch],[data-engineering-table]");
    if(engineeringChoice){
      const key=engineeringChoice.hasAttribute("data-engineering-batch")?"batch":"table",value=engineeringChoice.dataset[key==="batch"?"engineeringBatch":"engineeringTable"];
      currentCard={type:"item",view:"engineering",id:currentCard.id,...(key==="table"?{batch:engineeringSelection(views.get("engineering").entries.get(currentCard.id).raw,currentCard).batch.id}:{}),[key]:value};
      paintCard(currentCard,$("#detail-body").scrollTop);detail.querySelector(`[data-engineering-${key}="${value}"]`)?.focus({preventScroll:true});return;
    }
    const facet=event.target.closest("[data-facet]");if(facet){openFacet(facet);return;}
    const source=event.target.closest("[data-source]");if(source){event.preventDefault();openSource(source.dataset.source,source);return;}
    const related=event.target.closest("[data-related-id]");if(related){openCard({type:"item",view:related.dataset.relatedView,id:related.dataset.relatedId},related);return;}
    const link=event.target.closest('a[href^="#"]');
    if(link?.hash.startsWith("#doc/")){event.preventDefault();openDocument(link.hash.slice(5).split("?")[0],link);return;}
    if(link&&detail.contains(link)&&views.has(link.hash.slice(1))){event.preventDefault();const view=views.get(link.hash.slice(1));if(view.document)openDocument(view.document,link);else openCard({type:"directory",view:view.id},link);return;}
    const opener=event.target.closest("#list-rows [data-open]");
    if(opener&&!window.getSelection().toString()){openCard({type:"item",view:currentView.id,id:opener.dataset.open},opener);return;}
    const row=event.target.closest("#list-rows tr[data-entry]");if(row&&!event.target.closest("a,select,input")&&!window.getSelection().toString()){const trigger=row.querySelector(".cell-title [data-open]");openCard({type:"item",view:currentView.id,id:row.dataset.entry},trigger);}
  });
  async function render() {
    const sequence=++navigationSequence;
    if(detail.open)closeCard();
    closeFacet();researchObserver.disconnect();
    const fromNavigation=sidebar.classList.contains("is-open");
    closeNavigation();
    const [path,query=""]=location.hash.slice(1).split("?"),params=new URLSearchParams(query),docId=path.startsWith("doc/")?path.slice(4):null;
    currentView=views.get(D.routes[path])||views.values().next().value;
    const view=currentView;
    renderNavigation(view);
    let mode=view.dataset==="programmes"?(params.get("mode")==="projects"?"projects":"guides"):undefined;
    if(view.dataset==="programmes"?!view.modes?.[mode]:!view.items)showLoading(view,mode);
    main.setAttribute("aria-busy","true");
    try {
      if(view.dataset==="programmes"&&params.has("item")){
        mode=await programmeMode(params.get("item"));
        if(sequence!==navigationSequence)return;
        if(!view.modes?.[mode])showLoading(view,mode);
      }
      await ensureView(view.id,mode);
      if(sequence!==navigationSequence)return;
      if(view.dataset==="programmes")setProgrammeMode(mode);
      if(params.has("theme"))states.get(view.id).filters.group=[params.get("theme")];
      const engineeringRef=view.dataset==="engineering"&&params.has("item")?await engineeringReference(params.get("item")):null;
      if(sequence!==navigationSequence)return;
      renderList(view);
      if(fromNavigation)main.focus({preventScroll:true});
      if(docId)openDocument(docId);else if(engineeringRef)openCard(engineeringRef);else if(params.has("item")&&(view.entries?.has(params.get("item"))||view.items.some(item=>item.id===params.get("item"))))openCard({type:"item",view:view.id,id:params.get("item")});
    } catch(error) {
      if(sequence!==navigationSequence)return;
      console.error(error);
      showLoading(view,mode);$("main .loading").textContent="加载失败";
      main.insertAdjacentHTML("beforeend",'<button class="quiet" id="retry-view" type="button">重试</button>');
      $("#retry-view").addEventListener("click",render);
    } finally {if(sequence===navigationSequence)main.removeAttribute("aria-busy");}
  }
  document.title=D.config.title;$("#site-title").textContent=D.config.title;
  $(".skip-link").addEventListener("click",event=>{event.preventDefault();($("#search")||main).focus();});window.addEventListener("hashchange",render);render();
})();
