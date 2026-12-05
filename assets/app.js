"use strict";
(() => {
  const D = window.RESEARCH_DATA;
  const $ = selector => document.querySelector(selector);
  const main = $("main"), detail = $("#detail");
  const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const plain = html => {const node=document.createElement("div");node.innerHTML=html;return node.textContent;};
  const original = (url, label="原文") => /^https?:\/\//.test(url) ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>` : "";
  const withoutTitle = html => html.replace(/^<h1>.*?<\/h1>\s*/s, "");
  const noteCount = D.papers.filter(p => p.note).length;
  const sources = new Map([...D.papers, ...D.industry].map(item => [item.id, item]));
  const titleCell = (item, extra="") => `<button class="item-title ${extra}" data-open="${esc(item.id)}" aria-haspopup="dialog" aria-expanded="false">${esc(item.title)}</button>${item.subtitle?`<span class="subtitle">${esc(item.subtitle)}</span>`:""}`;
  const column = (key, label, width, filter=false, render=null) => ({key,label,width,filter,render});
  const valuesOf = (item,key) => Array.isArray(item[key])?item[key]:[item[key]];
  const catalogRecords = items => items.flatMap(item=>[item,...catalogRecords(item.members||[])]);
  const taskCounts = items => {
    const counts={guide:0,project:0,task:0,subtask:0};
    for(const item of catalogRecords(items)) {
      if(item.category.includes("指南任务"))counts.guide++;
      if(item.category==="项目")counts.project++;
      if(item.category==="课题")counts.task++;
      if(item.category==="子课题")counts.subtask++;
    }
    return counts;
  };
  const roster = text => text.split(/\r?\n/).map(line=>line.replace(/^\s*\d+\s*[.、．]\s*/,"").trim()).filter(Boolean);
  const peopleNames = text => [...new Set(roster(text).map(name=>name.replace(/[（(][^）)]*[）)]/g,"").trim()).filter(Boolean))];
  const entityCell = (names,limit,label) => names.length?`${esc(names.slice(0,limit).join("、"))}${names.length>limit?"…":""}<span class="subtitle">共 ${names.length} ${label}</span>`:'<span class="muted">未列示</span>';
  const facetPanel = $("#facet-panel");
  const views = new Map(), states = new Map();
  let currentView, currentCard=null, anchor=null, cardStack=[];
  let activeFacet=null;

  const allTabs=D.config.tabs.flatMap(tab=>[tab,...(tab.children||[]).map(child=>({...child,parent:tab.id}))]);
  for (const tab of allTabs) {
    let items, columns, hint, placeholder, entries, actions="";
    if (tab.kind === "awards") {
      items=D.awards.map(raw => ({id:raw["序号"],title:raw["正式项目名称"],subtitle:`${raw["项目编号"]}　${raw["等级"]}`,year:raw["奖励年度"],group:raw["主题组（分析）"],people:peopleNames(raw["完整主要完成人（顺序）"]),units:[...new Set(roster(raw["完整单位名单"]))],kind:raw["奖种"],raw,search:Object.values(raw).join(" ")}));
      columns=[column("year","年度",7,true),column("title","正式项目名称",29,false,item=>titleCell(item)),column("group","主题组",15,true),column("people","完成人",18,true,item=>entityCell(item.people,3,"人")),column("units","单位",19,true,item=>entityCell(item.units,2,"家")),column("kind","奖种",12,true)];
      hint="完成人按公示姓名统计，同名未作身份消歧。单位涵盖全部完成或署名单位，署名顺序不代表授奖排名；主题组为分析分类。";
      placeholder="搜索项目、人员、单位或技术关键词";
      actions='<a class="quiet action-link" href="downloads/awards.xlsx" download>完整 Excel</a><button class="quiet" id="export-results">筛选 CSV</button>';
    } else if (tab.kind === "research") {
      items=D.research.map(raw=>({...raw,group:raw.type,search:JSON.stringify(raw)}));
      columns=[column("group","类型",11,true),column("title","研究主题",24,false,item=>titleCell(item)),column("summary","能力变化 / 可能贡献",25),column("question","研究问题 / 首要验证",27),column("evidence","证据入口",13,false,item=>sourceButtons(item.sources)||`<span class="muted">${esc(item.evidence)}</span>`)];
      hint="9 条研究主线与 8 个待验证的研究问题；相关论文和产业资料可在卡片内继续展开。";
      placeholder="搜索研究主线、能力变化、研究问题或资料编号";
      actions='<button class="quiet" data-document="research">完整研究综述</button>';
    } else if (tab.kind === "papers") {
      items=D.papers.map(raw=>({id:raw.id,title:raw.title,subtitle:raw.note?D.documents[raw.note].title:"",group:raw.topic,publication:raw.venue,year:String(raw.year),scope:raw.note?"关键章节精读":"摘要与正文片段",raw,search:Object.values(raw).join(" ")+" "+(raw.note?plain(D.documents[raw.note].html):"")}));
      columns=[column("group","研究主题",14,true),column("title","论文题名",38,false,item=>titleCell(item,"paper-title")),column("publication","期刊 / 类型",18,true,item=>`${esc(item.publication)}<span class="subtitle">${esc(item.raw.type)}</span>`),column("year","年份",8,true),column("scope","阅读范围",22,true,item=>`${esc(item.scope)}<span class="subtitle">${esc(item.raw.reading)}</span>`)];
      hint=`${D.papers.length} 项学术资料，其中 ${noteCount} 项有关键章节精读，另 ${D.papers.length-noteCount} 项为摘要或正文片段。`;
      placeholder="搜索论文、主题、期刊、编号或精读正文";
    } else if (tab.kind === "industry") {
      items=D.industry.map(raw=>({id:raw.id,title:raw.title,group:raw.category,summary:raw.summary,scope:raw.evidence_type,date:raw.date,raw,search:Object.values(raw).join(" ")+" "+plain(raw.html)}));
      columns=[column("group","领域",15,true),column("title","企业 / 技术与案例",23,false,item=>titleCell(item)),column("summary","技术与应用观察",32,false,item=>`<span class="summary-text">${esc(item.summary)}</span>`),column("scope","证据类型",18,true),column("date","资料日期",12)];
      hint="分别使用企业技术发布、概念验证、供应商披露与运营统计，不直接合并为性能或经营排名。";
      placeholder="搜索企业、模型、应用、证据类型或观察正文";
      actions='<button class="quiet" data-document="industry">完整产业比较</button>';
    } else if (tab.kind === "catalog") {
      entries=new Map(catalogRecords(D.catalogs[tab.dataset]).map(raw=>[raw.id,{...raw,group:raw.department,subtitle:raw.programme||raw.location||"",raw,search:JSON.stringify(raw)}]));
      items=D.catalogs[tab.dataset].map(raw=>entries.get(raw.id));
      if(tab.dataset==="policies") {
        columns=[column("tier","发布层级",12,true),column("topics","国家 / 中央 / 部门",19,true,item=>esc(item.department)),column("title","政策与部署",40,false,item=>titleCell(item)),column("coverage","配套任务",17),column("date","发布日期",12)];
      } else if(tab.dataset==="programmes") {
        columns=[column("topics","部门 / 关联领域",13,true,item=>esc(item.department)),column("types","包含任务类型",12,true,item=>esc(item.category)),column("title","专项与任务",29,false,item=>titleCell(item)),column("coverage","关联指南与项目课题",23),column("years","年度",9,true,item=>esc(item.years.join("、"))),column("status","状态",14,true)];
      } else {
        columns=[column("department","领域 / 部门",13,true),column("category","载体类型",13,true),column("title","科研载体名称",29,false,item=>titleCell(item)),column("unit","依托 / 建设单位",21,false,item=>`<span class="summary-text">${esc(item.unit)}</span>`),column("year","年度",8,true),column("status","建设状态",16,true)];
      }
      hint=tab.scope;placeholder="搜索名称、专项、课题、单位、负责人、编号或任务内容";
      actions=`<button class="quiet" data-document="${esc(tab.document)}">${esc(tab.overviewButton)}</button>`;
      if(tab.download)actions+=`<a class="quiet action-link" href="downloads/strategy/${esc(tab.download)}" download>完整 CSV</a>`;
    } else {
      const doc=D.documents[tab.document],parts=doc.sections.length?doc.sections:[{title:doc.title,html:withoutTitle(doc.html)}];
      items=parts.map((part,i)=>({id:`section-${i+1}`,title:part.title,group:doc.title,summary:plain(part.html),raw:part,search:plain(part.html)+" "+part.title}));
      columns=[column("title","专题",30,false,item=>titleCell(item)),column("summary","内容",70,false,item=>`<span class="summary-text">${esc(item.summary)}</span>`)];
      hint=doc.title;placeholder="搜索专题标题与正文";actions=`<button class="quiet" data-document="${esc(tab.document)}">完整文章</button>`;
    }
    for(const item of items)item.search=(item.title+" "+item.search).normalize("NFKC").toLocaleLowerCase();
    views.set(tab.id,{...tab,items,entries,columns,hint,placeholder,actions});states.set(tab.id,{query:"",filters:{},scroll:0});
  }

  function sourceButtons(ids) {
    return ids.map(id=>`<button class="source-button" data-source="${esc(id)}" aria-haspopup="dialog">${esc(id)}</button>`).join("");
  }
  function filtered(view,omit="") {
    const state=states.get(view.id),words=state.query.normalize("NFKC").trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    return view.items.filter(item=>words.every(word=>item.search.includes(word))&&Object.entries(state.filters).every(([key,selected])=>key===omit||!selected.length||selected.some(value=>valuesOf(item,key).includes(value))));
  }
  function facetLabel(col,selected) {return `${esc(col.label)}${selected.length?`<span class="facet-selection-count">${selected.length}</span>`:""}`;}
  function filterHeader(view,col) {
    if(!col.filter)return esc(col.label);
    const selected=states.get(view.id).filters[col.key]||[];
    if(view.kind==="awards"||view.kind==="catalog")return `<button class="column-facet${selected.length?" active":""}" data-facet="${col.key}" aria-label="筛选${esc(col.label)}" aria-haspopup="dialog" aria-expanded="false">${facetLabel(col,selected)}</button>`;
    const values=[...new Set(view.items.map(item=>item[col.key]))];
    if(col.key==="year")values.sort((a,b)=>Number(b)-Number(a));
    return `<label class="sr-only" for="filter-${col.key}">筛选${esc(col.label)}</label><select class="column-select${selected.length?" active":""}" id="filter-${col.key}" data-filter="${col.key}"><option value="">${esc(col.label)}</option>${values.map(value=>`<option value="${esc(value)}"${selected.includes(value)?" selected":""}>${esc(value)}</option>`).join("")}</select>`;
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
  function renderFacetOptions() {
    const {key}=activeFacet,state=states.get(currentView.id),selected=state.filters[key]||[],counts=new Map();
    for(const item of filtered(currentView,key))for(const value of new Set(valuesOf(item,key)))counts.set(value,(counts.get(value)||0)+1);
    const query=$("#facet-search").value.normalize("NFKC").trim().toLocaleLowerCase();
    const options=[...new Set(currentView.items.flatMap(item=>valuesOf(item,key)))].filter(value=>(counts.has(value)||selected.includes(value))&&value.normalize("NFKC").toLocaleLowerCase().includes(query));
    options.sort(key==="year"?(a,b)=>Number(b)-Number(a):(a,b)=>(counts.get(b)||0)-(counts.get(a)||0)||a.localeCompare(b,"zh-CN"));
    $("#facet-options").innerHTML=options.length?options.map(value=>`<label class="facet-option"><input type="checkbox" value="${esc(value)}"${selected.includes(value)?" checked":""}><span class="facet-option-label">${esc(value)}</span><span class="facet-option-count" aria-label="${counts.get(value)||0} 条记录">${counts.get(value)||0}</span></label>`).join(""):'<p class="facet-empty">没有匹配的选项</p>';
    $("#facet-status").textContent=`${options.length} 个选项，已选 ${selected.length} 项`;
    positionFacet();
  }
  function openFacet(trigger) {
    if(activeFacet?.trigger===trigger){closeFacet(true);return;}
    closeFacet();activeFacet={key:trigger.dataset.facet,trigger};trigger.setAttribute("aria-expanded","true");
    const col=currentView.columns.find(col=>col.key===activeFacet.key);
    $("#facet-title").textContent=`筛选${col.label}`;$("#facet-search").value="";$("#facet-search").placeholder=`搜索${col.label}`;
    $(".facet-help").textContent=currentView.dataset==="programmes"?"右侧为匹配的专项或任务组数，包含其下设任务；同列多选满足任一项。":`右侧为${currentView.kind==="awards"?"项目":"条目"}数；同列多选满足任一项。`;
    facetPanel.hidden=false;renderFacetOptions();$("#facet-search").focus({preventScroll:true});
  }
  $("#facet-search").addEventListener("input",renderFacetOptions);
  $("#facet-options").addEventListener("change",event=>{
    const checkbox=event.target.closest('input[type="checkbox"]');if(!checkbox)return;
    const state=states.get(currentView.id),key=activeFacet.key,selected=new Set(state.filters[key]||[]);
    if(checkbox.checked)selected.add(checkbox.value);else selected.delete(checkbox.value);
    state.filters[key]=[...selected];updateRows(false);
    $("#facet-status").textContent=`${$("#facet-options").querySelectorAll("input").length} 个选项，已选 ${selected.size} 项`;
  });
  $("#facet-clear").addEventListener("click",()=>{states.get(currentView.id).filters[activeFacet.key]=[];updateRows();});
  $("#facet-close").addEventListener("click",()=>closeFacet(true));
  document.addEventListener("pointerdown",event=>{if(activeFacet&&!facetPanel.contains(event.target)&&!event.target.closest("[data-facet]"))closeFacet();});
  document.addEventListener("keydown",event=>{if(activeFacet&&event.key==="Escape"){event.preventDefault();closeFacet(true);}});
  window.addEventListener("resize",positionFacet);
  function renderFilterChips() {
    const filters=states.get(currentView.id).filters,chips=[];
    for(const col of currentView.columns.filter(col=>col.filter))for(const value of filters[col.key]||[]) {
      const label=`${col.label}：${value}`,chip=document.createElement("button");
      chip.type="button";chip.className="filter-chip";chip.textContent=`${label} ×`;
      chip.dataset.key=col.key;chip.dataset.value=value;chip.setAttribute("aria-label",`移除筛选：${label}`);chips.push(chip);
    }
    $("#active-filters").replaceChildren(...chips);$("#filter-summary").hidden=chips.length===0;
  }
  function renderList(view) {
    closeFacet();
    const state=states.get(view.id);
    main.innerHTML=`<h1 class="sr-only">${esc(view.label)}</h1><div class="toolbar"><label class="search-box"><span class="sr-only">检索${esc(view.label)}</span><input id="search" type="search" value="${esc(state.query)}" placeholder="${esc(view.placeholder)}" autocomplete="off"><button id="clear-search" class="quiet" aria-label="清空搜索"${state.query?"":" hidden"}>清空</button></label><p id="result-count" class="result-count" role="status" aria-live="polite"></p><div class="toolbar-actions"><button class="quiet" id="reset-filters">重置筛选</button>${view.actions}</div></div><div id="list-scroll" class="table-scroll" role="region" aria-label="${esc(view.label)}列表" tabindex="0"><table class="catalog-table ${esc(view.kind)}-table"><caption class="sr-only">${esc(view.label)}完整列表</caption><colgroup>${view.columns.map(col=>`<col style="width:${col.width}%">`).join("")}</colgroup><thead><tr>${view.columns.map(col=>`<th scope="col">${filterHeader(view,col)}</th>`).join("")}</tr></thead><tbody id="list-rows"></tbody></table></div><p class="list-note">${esc(view.hint)}</p>`;
    const summary=document.createElement("div");summary.id="filter-summary";summary.className="filter-summary";summary.hidden=true;
    summary.innerHTML='<div id="active-filters" role="group" aria-label="已选筛选条件"></div><button id="clear-filters" class="quiet" type="button">清除筛选</button>';
    $("#list-scroll").before(summary);
    const parent=D.config.tabs.find(tab=>tab.id===(view.parent||view.id));
    if(parent.children?.length) {
      const nav=document.createElement("nav");nav.className="subtabs";nav.setAttribute("aria-label",`${parent.label}内容`);
      nav.innerHTML=[{id:parent.id,label:parent.overviewLabel},...parent.children].map(tab=>`<a class="subtab" href="#${tab.id}"${tab.id===view.id?' aria-current="page"':""}>${esc(tab.label)}${parent.kind==="catalog"?`<small>${views.get(tab.id).items.length}${esc(views.get(tab.id).countUnit)}</small>`:""}</a>`).join("");
      main.prepend(nav);
    }
    $("#search").addEventListener("input",event=>{state.query=event.target.value;updateRows();});
    $("#clear-search").addEventListener("click",()=>{state.query="";$("#search").value="";updateRows();$("#search").focus();});
    main.querySelectorAll("[data-filter]").forEach(select=>select.addEventListener("change",()=>{state.filters[select.dataset.filter]=select.value?[select.value]:[];select.classList.toggle("active",Boolean(select.value));updateRows();}));
    const resetFilters=()=>{state.query="";state.filters={};state.scroll=0;renderList(view);$("#search").focus({preventScroll:true});};
    for(const id of ["reset-filters","clear-filters"])document.getElementById(id).addEventListener("click",resetFilters);
    $("#active-filters").addEventListener("click",event=>{
      const chip=event.target.closest(".filter-chip");if(!chip)return;
      const key=chip.dataset.key;state.filters[key]=state.filters[key].filter(value=>value!==chip.dataset.value);updateRows();
      main.querySelector(`[data-facet="${key}"],[data-filter="${key}"]`).focus({preventScroll:true});
    });
    $("#export-results")?.addEventListener("click",exportAwards);
    updateRows();$("#list-scroll").scrollTop=state.scroll;
    $("#list-scroll").addEventListener("scroll",event=>{state.scroll=event.target.scrollTop;positionFacet();},{passive:true});
  }
  function updateRows(refreshFacet=true) {
    const view=currentView,items=filtered(view);
    $("#result-count").textContent=`${items.length} / ${view.items.length} ${view.countUnit||"项"}`;$("#clear-search").hidden=!states.get(view.id).query;
    if(view.kind==="awards") {
      const people=new Set(items.flatMap(item=>item.people)),units=new Set(items.flatMap(item=>item.units));
      $("#result-count").innerHTML+=`<span class="participant-count">${people.size.toLocaleString("zh-CN")} 名完成人 · ${units.size.toLocaleString("zh-CN")} 家单位</span>`;
    }
    main.querySelectorAll("[data-facet]").forEach(trigger=>{const col=view.columns.find(col=>col.key===trigger.dataset.facet),selected=states.get(view.id).filters[col.key]||[];trigger.innerHTML=facetLabel(col,selected);trigger.classList.toggle("active",selected.length>0);});
    main.querySelectorAll("[data-filter]").forEach(select=>{const selected=states.get(view.id).filters[select.dataset.filter]||[];select.value=selected[0]||"";select.classList.toggle("active",selected.length>0);});
    renderFilterChips();
    if(view.kind==="catalog"&&view.dataset==="programmes") {
      const counts=taskCounts(items);
      $("#result-count").innerHTML+=`<span class="participant-count">${counts.guide} 个指南 · ${counts.project} 个项目 · ${counts.task} 个课题 · ${counts.subtask} 个子课题</span>`;
    }
    $("#list-rows").innerHTML=items.length?items.map(item=>`<tr data-entry="${esc(item.id)}">${view.columns.map(col=>`<td class="cell-${col.key}">${col.render?col.render(item):esc(item[col.key])}</td>`).join("")}</tr>`).join(""):`<tr><td colspan="${view.columns.length}" class="empty-state"><strong>没有匹配的条目</strong><p>可更换关键词，或使用“重置筛选”查看全部资料。</p></td></tr>`;
    if(activeFacet&&refreshFacet)renderFacetOptions();
  }
  function exportAwards() {
    const columns=Object.keys(D.awards[0]),cell=value=>'"'+String(value).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';
    const rows=filtered(currentView).map(item=>columns.map(key=>item.raw[key]));
    const csv="\uFEFF"+[columns,...rows].map(row=>row.map(cell).join(",")).join("\r\n");
    const url=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"})),a=document.createElement("a");
    a.href=url;a.download="国奖筛选结果.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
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
      body=`<p class="publication">${esc(item.year)} 年度　${esc(item.kind)}　${esc(raw["等级"])}　${esc(raw["项目编号"])}</p>`+section("技术创新点",raw["技术创新点（来源归纳）"])+section("应用及科学影响（公开披露）",raw["应用及科学影响（公开披露）"])+(raw["证据适用范围"]?`<p class="scope-note">${esc(raw["证据适用范围"])}</p>`:"")+`<div class="detail-grid">${section("主要完成人（正式顺序）",raw["完整主要完成人（顺序）"])}${section(raw["单位口径"],raw["完整单位名单"])}</div>`+section("资料发布主体与日期",[raw["技术应用资料发布主体"],raw["技术应用资料日期"],raw["技术应用资料类型"]].filter(Boolean).join("；"))+section("历史名称说明",raw["历史名称说明"]);
      if(!raw["技术创新点（来源归纳）"])body+='<p class="scope-note">本条已收录正式授奖名录，技术应用资料尚未收录。</p>';
      links=urls(raw["正式目录"]).map(url=>original(url,"正式授奖目录")).join("")+urls(raw["技术应用来源"]).map((url,i)=>original(url,`技术应用来源 ${i+1}`)).join("");
    } else if(view.kind==="papers") {
      const doc=raw.note?D.documents[raw.note]:null;title=doc?.title||item.title;
      body=(doc?`<p class="english-title">${esc(item.title)}</p>`:"")+`<p class="publication">${esc(raw.id)}　${esc(raw.venue)}，${esc(raw.year)}　${esc(raw.type)}</p><p class="scope-note">阅读范围：${esc(raw.reading)}</p>`+(doc?`<article class="prose">${withoutTitle(doc.html)}</article>`:section("研究主题",raw.topic));
      links=original(raw.url,"论文原文");
    } else if(view.kind==="research") {
      body=item.html;
      if(item.sources.length)body+=`<section class="detail-section"><h3>相关论文与产业资料</h3><ul class="related-list">${item.sources.map(id=>{const s=sources.get(id);return `<li><button data-source="${id}">${id}　${esc(s.title)}</button><span>${esc(s.topic||s.evidence_type)}</span></li>`;}).join("")}</ul></section>`;
      links='<button class="quiet" data-document="research">完整研究综述</button>';
    } else if(view.kind==="industry") {
      body=`<p class="publication">${esc(raw.date)}　${esc(raw.evidence_type)}</p><article class="prose">${raw.html}</article>`;links=original(raw.url,"官方原文");
    } else if(view.kind==="catalog") {
      body=`<p class="publication">${esc(raw.department)}　${esc(raw.category)}　${esc(raw.year)}　${esc(raw.status)}</p>`+section("所属专项",raw.programme)+section("任务与研究内容",raw.summary)+section("指南指标（摘录）",raw.indicators)+section("组织或承担单位",raw.unit)+section("负责人或公开汇报人",raw.lead)+section("公开编号",raw.code)+section("年度口径",raw.year_basis)+section("执行期或申报窗口",raw.period)+section("经费及口径",raw.amount)+section("上下级任务关系",raw.parent)+section("申报与实施条件",raw.conditions)+(raw.note?`<p class="scope-note">${esc(raw.note)}</p>`:"")+`<section class="detail-section"><h3>来源与定位</h3><ul>${raw.evidence.map(e=>`<li>${original(e.url,e.title)}${e.published?` · ${esc(e.published)}`:""}${e.locator?` · ${esc(e.locator)}`:""}</li>`).join("")}</ul></section>`;
      if(raw.document)body+=`<button class="quiet" data-document="${esc(raw.document)}">相关战略解读</button>`;
      if(raw.parentId&&view.entries.has(raw.parentId))body+=`<section class="detail-section"><h3>所属任务</h3><button class="quiet" data-related-view="${esc(view.id)}" data-related-id="${esc(raw.parentId)}">${esc(view.entries.get(raw.parentId).title)}</button></section>`;
      if(raw.parentCarrier&&view.entries.has(raw.parentCarrier))body+=`<section class="detail-section"><h3>上级科研载体</h3><button class="quiet" data-related-view="${esc(view.id)}" data-related-id="${esc(raw.parentCarrier)}">${esc(view.entries.get(raw.parentCarrier).title)}</button></section>`;
      if(raw.members?.length)body+=`<section class="detail-section"><h3>${view.dataset==="policies"?"配套部署与公开案例":"指南与项目课题"}</h3><ul class="related-list">${raw.members.map(member=>`<li><button data-related-view="${esc(view.id)}" data-related-id="${esc(member.id)}">${esc(member.title)}</button><span>${esc(member.category)} · ${esc(member.year)} · ${esc(member.status)}${member.members?.length?` · ${esc(member.coverage)}`:""}</span></li>`).join("")}</ul></section>`;
      links=raw.evidence.map(e=>original(e.url,"来源原文")).join("");
      if(raw.download)links+=`<a class="quiet action-link" href="${esc(raw.download)}" download>原文与附件资料包</a>`;
    } else {
      body=`<article class="prose">${raw.html}</article>`;links=`<button class="quiet" data-document="${esc(view.document)}">完整文章</button>`;
    }
    return {title,group:item.group,body,links};
  }
  function paintCard(ref, scroll=0) {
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
    $("#detail-title").focus({preventScroll:true});
  }
  function openDocument(id,trigger) {
    const paper=D.papers.find(p=>p.note===id);
    if(paper){const view=[...views.values()].find(v=>v.kind==="papers");openCard({type:"item",view:view.id,id:paper.id},trigger);}
    else if(D.documents[id])openCard({type:"document",id},trigger);
  }
  function openSource(id,trigger) {
    const source=sources.get(id);if(!source)return;
    const kind=D.papers.includes(source)?"papers":"industry",view=[...views.values()].find(v=>v.kind===kind);openCard({type:"item",view:view.id,id},trigger);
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
    const doc=event.target.closest("[data-document]");if(doc){event.preventDefault();openDocument(doc.dataset.document,doc);return;}
    const related=event.target.closest("[data-related-id]");if(related){openCard({type:"item",view:related.dataset.relatedView,id:related.dataset.relatedId},related);return;}
    const chapter=event.target.closest("[data-chapter]");if(chapter){const target=document.getElementById(chapter.dataset.chapter);target.scrollIntoView({block:"start",behavior:"instant"});target.focus({preventScroll:true});return;}
    const link=event.target.closest('a[href^="#"]');
    if(link?.hash.startsWith("#doc/")){event.preventDefault();openDocument(link.hash.slice(5).split("?")[0],link);return;}
    if(link&&detail.contains(link)&&views.has(link.hash.slice(1))){event.preventDefault();const view=views.get(link.hash.slice(1));if(view.document)openDocument(view.document,link);else openCard({type:"directory",view:view.id},link);return;}
    const row=event.target.closest("#list-rows tr[data-entry]");if(row&&!event.target.closest("a,select,input")&&!window.getSelection().toString()){const trigger=row.querySelector("[data-open]");openCard({type:"item",view:currentView.id,id:row.dataset.entry},trigger);}
  });
  function render() {
    if(detail.open)closeCard();
    const [path,query=""]=location.hash.slice(1).split("?"),params=new URLSearchParams(query),docId=path.startsWith("doc/")?path.slice(4):null;
    const paper=docId?D.papers.find(p=>p.note===docId):null,docView=docId?[...views.values()].find(v=>paper?v.kind==="papers":v.document===docId||v.relatedDocuments?.includes(docId)):null;
    currentView=docView||views.get(D.config.routeAliases[path]||path)||views.values().next().value;
    if(params.has("theme"))states.get(currentView.id).filters.group=[params.get("theme")];
    if(params.get("scope")==="notes")states.get(currentView.id).filters.scope=["关键章节精读"];
    $("#tabs").innerHTML=D.config.tabs.map(tab=>`<a class="tab" href="#${tab.id}"${tab.id===(currentView.parent||currentView.id)?' aria-current="page"':""}>${esc(tab.label)}</a>`).join("");
    document.title=`${currentView.label} | ${D.config.title}`;renderList(currentView);
    if(docId)openDocument(docId);else if(params.has("item")&&(currentView.entries?.has(params.get("item"))||currentView.items.some(item=>item.id===params.get("item"))))openCard({type:"item",view:currentView.id,id:params.get("item")});
  }
  $("#site-title").textContent=D.config.title;$("#cutoff").textContent=`资料截至 ${D.config.cutoff.replaceAll("-", ".")}`;
  $(".skip-link").addEventListener("click",event=>{event.preventDefault();$("#search").focus();});window.addEventListener("hashchange",render);render();
})();
