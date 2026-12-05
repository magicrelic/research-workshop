"use strict";
(() => {
  const D = window.RESEARCH_DATA;
  const main = document.querySelector("main");
  const dialog = document.querySelector("#award-dialog");
  const esc = value => String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
  const external = (url, label) => /^https?:\/\//.test(url) ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>` : "";
  const count = (items, key) => items.reduce((out, item) => (out[item[key]] = (out[item[key]] || 0) + 1, out), {});
  const themes = count(D.awards, "主题组（分析）");
  const noteCount = D.papers.filter(p => p.note).length;
  const state = {query:"",theme:"",year:"",kind:"",coverage:"",page:1,paperQuery:"",paperScope:""};
  let filteredAwards = D.awards;
  const pageSize = 20;
  document.querySelector("#site-title").textContent = D.config.title;
  document.querySelector("#cutoff").textContent = `资料截至 ${D.config.cutoff.replaceAll("-", ".")}`;

  function intro(title, text, action = "") {
    return `<div class="page-intro"><div><h1>${esc(title)}</h1><p>${esc(text)}</p></div>${action}</div>`;
  }

  function overview() {
    const topics = [
      ["科学发现与工程设计","快速预测如何进入反演与设计搜索","r01"],
      ["智能体与人机协作","长任务可靠性与协作收益的条件","r06"],
      ["世界模型与动力系统","状态、动作与误差如何影响决策","p01"],
      ["机器人与群体协同","技能组合、数据覆盖与系统约束","p05"],
      ["城市与人类行为","行为预测如何支持机制检验","p06"],
      ["地球系统与综合能源","多尺度表征与资源耦合优化","p02"]
    ];
    return `<section class="hero"><div><h1>复杂系统中的人工智能<br>研究与产业观察</h1><p>${esc(D.config.subtitle)}，围绕未来三年的科研与产品方向展开比较。</p></div><div class="hero-note"><strong>从能力变化，走向研究问题</strong><p>跨任务表征、预测与行动、系统级验证构成共同线索。以具体任务、验证条件与运行结果比较技术路线。</p></div></section>
      <div class="stat-strip">
        <a class="stat" href="#awards"><strong>${D.awards.length}</strong><span>国奖项目</span></a>
        <a class="stat" href="#papers"><strong>${D.papers.length}</strong><span>学术资料</span></a>
        <a class="stat" href="#papers?scope=notes"><strong>${noteCount}</strong><span>关键章节精读</span></a>
        <a class="stat" href="#industry"><strong>${D.industry.length}</strong><span>产业入口</span></a>
      </div>
      <div class="overview-grid"><section class="insights"><h2>跨领域研究的三项变化</h2>
        <div class="insight"><strong>共享表征与训练基础</strong><p>从单任务模型，发展到多变量、多尺度与跨任务预训练；适配方式和成本成为比较重点。</p></div>
        <div class="insight"><strong>预测进入设计、规划与执行</strong><p>模型通过快速代理、想象学习和技能组合参与任务，专业机理与优化控制共同承担作用。</p></div>
        <div class="insight"><strong>验证延伸到系统运行结果</strong><p>除单项分数外，还需比较约束满足、失败恢复、人工干预与完整任务成本。</p></div>
        <a href="#research">阅读跨领域研究综述</a></section>
      <section class="distribution"><h2>国奖样本的主题分布</h2><p class="caption">${D.awards.length} 项相关成果，覆盖 ${Object.keys(themes).length} 个分析主题组</p><div class="bars">${Object.entries(themes).sort((a,b)=>b[1]-a[1]).map(([name,n])=>`<a class="bar-link" href="#awards?theme=${encodeURIComponent(name)}"><span>${esc(name)}</span><span class="bar-track"><i style="width:${n/Math.max(...Object.values(themes))*100}%"></i></span><b>${n}</b></a>`).join("")}</div></section></div>
      <h2 class="section-title">专题阅读</h2><div class="topic-list">${topics.map(([name,description,id])=>`<section class="topic-row"><div><h3>${name}</h3><p>${description}</p></div><a href="#doc/${id}">阅读精读</a></section>`).join("")}</div>
      <div class="source-note"><strong>资料范围</strong>　国奖清单为定向收录的相关样本，主题组用于分析比较。学术资料分别注明精读范围；产业资料区分技术发布、概念验证、应用披露与运营统计。</div>`;
  }

  function select(label, id, values, value, all) {
    return `<label>${label}<select id="${id}"><option value="">${all}</option>${values.map(v=>`<option value="${esc(v)}"${value===v?" selected":""}>${esc(v)}</option>`).join("")}</select></label>`;
  }

  function awards() {
    main.innerHTML = intro("国家科技奖励检索", "检索正式项目名称、全部主要完成人、单位与技术应用资料。覆盖 2003—2025 年度的相关成果。", '<a class="button-link" href="downloads/awards.xlsx" download>下载完整 Excel</a>') +
      `<section class="filters" aria-label="国奖筛选"><label class="search-label" for="award-search">项目、人员、单位或技术关键词</label><input type="search" class="search-box" id="award-search" value="${esc(state.query)}" placeholder="例如：交通推演、高文、鹏城实验室" autocomplete="off"><div class="filter-row">`+
      select("主题组", "theme-filter", Object.keys(themes), state.theme, "全部主题")+
      select("奖励年度", "year-filter", [...new Set(D.awards.map(a=>a["奖励年度"]))].sort((a,b)=>b-a), state.year, "全部年度")+
      select("奖种", "kind-filter", [...new Set(D.awards.map(a=>a["奖种"]))], state.kind, "全部奖种")+
      select("资料覆盖", "coverage-filter", [...new Set(D.awards.map(a=>a["资料覆盖"]))], state.coverage, "全部资料")+
      `<button class="reset" id="reset-awards">重置筛选</button></div></section><div class="results-heading"><p id="award-count" role="status" aria-live="polite"></p><button id="export-awards">下载筛选 CSV</button></div><div id="award-results"></div><div class="source-note">科技进步奖保留完成单位及顺序；技术发明奖、自然科学奖的单位为完成人署名单位。<strong>主题组为分析分类。</strong>空白表示未收录可靠公开资料；规模与效益按相应发布主体披露。</div>`;
    document.querySelector("#award-search").addEventListener("input", e=>{state.query=e.target.value;state.page=1;updateAwards();});
    for(const key of ["theme","year","kind","coverage"]) document.querySelector(`#${key}-filter`).addEventListener("change", e=>{state[key]=e.target.value;state.page=1;updateAwards();});
    document.querySelector("#reset-awards").addEventListener("click", ()=>{Object.assign(state,{query:"",theme:"",year:"",kind:"",coverage:"",page:1});awards();document.querySelector("#award-search").focus();});
    document.querySelector("#export-awards").addEventListener("click", exportAwards);
    updateAwards();
  }

  function updateAwards() {
    const words=state.query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    filteredAwards=D.awards.filter(a=>
      (!state.theme || a["主题组（分析）"]===state.theme) && (!state.year || a["奖励年度"]===state.year) &&
      (!state.kind || a["奖种"]===state.kind) && (!state.coverage || a["资料覆盖"]===state.coverage) &&
      words.every(word=>Object.values(a).join(" ").toLowerCase().includes(word)));
    const pages=Math.max(1,Math.ceil(filteredAwards.length/pageSize));
    state.page=Math.min(state.page,pages);
    document.querySelector("#award-count").textContent=`找到 ${filteredAwards.length} 项 / 共 ${D.awards.length} 项`;
    const body=document.querySelector("#award-results");
    if(!filteredAwards.length){body.innerHTML='<div class="empty"><h2>没有匹配的项目</h2><p>可缩短关键词，或使用“重置筛选”查看全部项目。</p></div>';return;}
    body.innerHTML=`<div class="table-wrap"><table class="awards-table"><caption class="sr-only">筛选后的国家科技奖励项目</caption><thead><tr><th scope="col">年度</th><th scope="col">正式项目名称</th><th scope="col">主题组 / 奖种</th><th scope="col">单位</th><th scope="col">资料</th></tr></thead><tbody>${filteredAwards.slice((state.page-1)*pageSize,state.page*pageSize).map(a=>`<tr><td>${esc(a["奖励年度"])}</td><td><button class="award-name" data-award="${esc(a["序号"])}">${esc(a["正式项目名称"])}</button><span class="subtext">${esc(a["项目编号"])}　${esc(a["等级"])}</span></td><td>${esc(a["主题组（分析）"])}<span class="subtext">${esc(a["奖种"])}</span></td><td>${esc(a["第一完成单位（仅科技进步奖）"] || a["完整单位名单"].split("\n")[0].replace(/^\d+\.\s*/,""))}<span class="subtext">${esc(a["单位口径"])}</span></td><td><span class="tag ${a["资料覆盖"]==="含技术及应用资料"?"green":"gray"}">${esc(a["资料覆盖"])}</span></td></tr>`).join("")}</tbody></table></div><div class="pager"><button data-page="${state.page-1}" ${state.page===1?"disabled":""}>上一页</button><span>第 ${state.page} / ${pages} 页</span><button data-page="${state.page+1}" ${state.page===pages?"disabled":""}>下一页</button></div>`;
  }

  function exportAwards() {
    const columns=Object.keys(D.awards[0]);
    const cell=v=>'"'+String(v).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';
    const csv="\uFEFF"+[columns,...filteredAwards.map(a=>columns.map(c=>a[c]))].map(row=>row.map(cell).join(",")).join("\r\n");
    const url=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));
    const a=document.createElement("a");a.href=url;a.download="国奖筛选结果.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }

  function showAward(id) {
    const a=D.awards.find(item=>item["序号"]===id);
    if(!a)return;
    const section=(title,text,cls="")=>text?`<section class="detail-section"><h3>${esc(title)}</h3><p class="${cls}">${esc(text)}</p></section>`:"";
    const urls=text=>[...new Set(text.match(/https?:\/\/[^\s；;]+/g)||[])];
    document.querySelector("#award-detail").innerHTML=`<div class="dialog-head"><div><h2 id="award-title">${esc(a["正式项目名称"])}</h2><div class="detail-meta">${esc(a["奖励年度"])} 年度　${esc(a["奖种"])}　${esc(a["等级"])}<br>${esc(a["项目编号"])}　${esc(a["主题组（分析）"])}</div></div><button class="close" autofocus>关闭</button></div><div class="dialog-body">`+
      section("技术创新点",a["技术创新点（来源归纳）"])+section("应用及科学影响（公开披露）",a["应用及科学影响（公开披露）"])+section("证据适用范围",a["证据适用范围"],"scope")+
      `<div class="detail-grid">${section("主要完成人（正式顺序）",a["完整主要完成人（顺序）"])}${section(a["单位口径"],a["完整单位名单"])}</div>`+
      section("资料发布主体与日期",[a["技术应用资料发布主体"],a["技术应用资料日期"],a["技术应用资料类型"]].filter(Boolean).join("；"))+
      section("历史名称说明",a["历史名称说明"])+
      `<section class="detail-section"><h3>原始来源</h3>${urls(a["正式目录"]).map(url=>external(url,"正式授奖目录")).join("")}${urls(a["技术应用来源"]).map((url,i)=>external(url,`技术与应用来源 ${i+1}`)).join("")}</section>`+
      (!a["技术创新点（来源归纳）"]?'<p class="source-note">本条已收录正式授奖名录，技术应用资料尚未收录。</p>':"")+`</div>`;
    document.querySelector("#award-detail .close").addEventListener("click",()=>dialog.close());
    dialog.showModal();dialog.scrollTop=0;
  }

  function papers(params) {
    if(params.has("scope"))state.paperScope=params.get("scope");
    main.innerHTML=intro("论文与关键章节精读", `${D.papers.length} 项学术资料，围绕技术机制、实验条件与研究问题组织阅读。`)+
      `<div class="reading-scope">${noteCount} 项已形成关键章节精读；另 ${D.papers.length-noteCount} 项为摘要或正文片段。各条目保留阅读范围、发表类型和原始来源。</div><section class="filters" aria-label="论文筛选"><label class="search-label" for="paper-search">标题、主题、期刊或编号</label><input type="search" class="search-box" id="paper-search" value="${esc(state.paperQuery)}" placeholder="例如：世界模型、Nature、P01"><div class="filter-row">${select("阅读范围","paper-scope",["notes","abstracts"],state.paperScope,"全部资料")}</div></section><div class="results-heading"><p id="paper-count" role="status" aria-live="polite"></p></div><div class="paper-list" id="paper-results"></div>`;
    const selectEl=document.querySelector("#paper-scope");
    selectEl.options[1].textContent="有关键章节精读";selectEl.options[2].textContent="摘要与正文片段";
    document.querySelector("#paper-search").addEventListener("input",e=>{state.paperQuery=e.target.value;updatePapers();});
    selectEl.addEventListener("change",e=>{state.paperScope=e.target.value;updatePapers();});
    updatePapers();
  }

  function updatePapers() {
    const words=state.paperQuery.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const items=D.papers.filter(p=>(!state.paperScope || (state.paperScope==="notes"?p.note:!p.note))&&words.every(word=>Object.values(p).join(" ").toLowerCase().includes(word)));
    document.querySelector("#paper-count").textContent=`找到 ${items.length} 项 / 共 ${D.papers.length} 项`;
    document.querySelector("#paper-results").innerHTML=items.length?items.map(p=>`<article class="paper"><div class="paper-meta"><span>${esc(p.id)}</span><span>${esc(p.venue)}，${esc(p.year)}</span><span>${esc(p.type)}</span></div><h2>${p.note?`<a href="#doc/${esc(p.note)}">${esc(p.title)}</a>`:external(p.url,p.title)}</h2><span class="tag ${p.note?"green":"gray"}">${esc(p.topic)}</span><p class="reading">阅读范围：${esc(p.reading)}</p><div class="paper-actions">${p.note?`<a href="#doc/${esc(p.note)}">阅读精读</a>`:""}${external(p.url,"查看原文")}</div></article>`).join(""):'<div class="empty"><h2>没有匹配的资料</h2><p>可更换关键词，或将阅读范围设为“全部资料”。</p></div>';
  }

  function article(id, backTab, section = "") {
    const doc=D.documents[id];
    if(!doc){main.innerHTML=intro("未找到这篇资料","请从专题导航重新选择资料。");return;}
    const tab=D.config.tabs.find(t=>t.id===backTab);
    const label=tab?.label||"论文与精读";
    main.innerHTML=`<a class="back-link" href="#${esc(backTab)}">返回${esc(label)}</a><div class="doc-layout"><aside class="doc-toc" aria-label="文章目录"><h2>本页目录</h2><nav></nav></aside><div class="article-shell"><article class="prose">${doc.html}</article></div></div>`;
    const toc=main.querySelector(".doc-toc nav");
    main.querySelectorAll(".prose h2").forEach((h,i)=>{h.id="heading-"+i;h.tabIndex=-1;const a=document.createElement("a");a.href=`#doc/${id}?section=${h.id}`;a.textContent=h.textContent;toc.append(a);});
    main.querySelectorAll(".prose table").forEach(table=>{const wrap=document.createElement("div");wrap.className="prose-table";table.before(wrap);wrap.append(table);});
    if(!toc.children.length)main.querySelector(".doc-toc").hidden=true;
    if(section)requestAnimationFrame(()=>document.getElementById(section)?.scrollIntoView({block:"start"}));
  }

  function industry() {
    main.innerHTML=intro("产业技术与运营观察","比较模型平台、数据表示、专业工作流与持续运营，保留各案例的证据环境。")+
      `<details><summary>查看 ${D.industry.length} 条产业原始来源</summary><div class="industry-list">${D.industry.map(item=>`<section class="industry-item"><h3>${external(item.url,item.title)}</h3><span class="tag">${esc(item.evidence_type)}</span><p>${esc(item.date)}　${esc(item.reading)}</p></section>`).join("")}</div></details><div class="article-shell" style="margin-top:24px"><article class="prose">${D.documents.industry.html}</article></div>`;
  }

  function render() {
    if(dialog.open)dialog.close();
    const [path,query=""]=location.hash.slice(1).split("?");
    const params=new URLSearchParams(query);
    const route=path||"overview";
    let active=route;
    let docId="";
    if(route.startsWith("doc/")) {
      docId=route.slice(4);
      active=D.config.tabs.find(t=>t.document===docId)?.id||(docId==="industry"?"industry":"papers");
    }
    const counts={awards:D.awards.length,papers:D.papers.length,industry:D.industry.length};
    document.querySelector("#tabs").innerHTML=D.config.tabs.map(tab=>`<a class="tab" href="#${esc(tab.id)}"${active===tab.id?' aria-current="page"':""}>${esc(tab.label)}${counts[tab.kind]?`<small>${counts[tab.kind]}</small>`:""}</a>`).join("");
    const tab=D.config.tabs.find(t=>t.id===active);
    document.title=`${docId&&D.documents[docId]?D.documents[docId].title:tab?.label||"资料"} | ${D.config.title}`;
    if(docId)article(docId,active,params.get("section")||"");
    else if(!tab)main.innerHTML=intro("未找到这个专题","请从上方导航选择已有专题。");
    else if(tab.kind==="overview")main.innerHTML=overview();
    else if(tab.kind==="awards"){if(params.has("theme"))state.theme=params.get("theme");state.page=1;awards();}
    else if(tab.kind==="papers")papers(params);
    else if(tab.kind==="industry")industry();
    else if(tab.kind==="article")article(tab.document,tab.id);
    window.scrollTo({top:0,behavior:"instant"});
  }

  main.addEventListener("click",event=>{
    const award=event.target.closest("[data-award]");if(award)showAward(award.dataset.award);
    const page=event.target.closest("[data-page]");if(page&&!page.disabled){state.page=Number(page.dataset.page);updateAwards();document.querySelector("#award-count").scrollIntoView({block:"start"});}
  });
  document.querySelector(".skip-link").addEventListener("click",event=>{event.preventDefault();main.focus();main.scrollIntoView({block:"start"});});
  dialog.addEventListener("click",event=>{if(event.target===dialog){const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();}});
  window.addEventListener("hashchange",render);
  render();
})();
