const button = document.querySelector('.menu');
const contents = document.querySelector('#contents');
const mobile = window.matchMedia('(max-width: 760px)');
const currentPage = contents.querySelector('[aria-current="page"]');
if (currentPage && !mobile.matches) {
  const currentBox = currentPage.getBoundingClientRect();
  const contentsBox = contents.getBoundingClientRect();
  if (currentBox.bottom > contentsBox.bottom - 16) {
    contents.scrollTop += currentBox.bottom - contentsBox.bottom + 16;
  }
}

function setMenu(open) {
  button.setAttribute('aria-expanded', String(open));
  contents.classList.toggle('open', open);
}
button.addEventListener('click', () => setMenu(button.getAttribute('aria-expanded') === 'false'));
contents.addEventListener('click', event => {
  if (event.target.closest('a') && mobile.matches) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && contents.classList.contains('open')) {
    setMenu(false);
    button.focus();
  }
});
mobile.addEventListener('change', () => setMenu(false));

document.querySelectorAll('[data-map-viewer]').forEach(viewer => {
  const toggle = viewer.querySelector('[data-map-fullscreen]');
  const dialog = document.createElement('dialog');
  dialog.className = 'map-dialog';
  dialog.setAttribute('aria-label', '研发地图');
  document.body.append(dialog);
  let placeholder;
  toggle.addEventListener('click', () => {
    if (dialog.open) { dialog.close(); return; }
    placeholder = document.createElement('div');
    placeholder.style.height = viewer.offsetHeight + 'px';
    viewer.replaceWith(placeholder);
    dialog.append(viewer);
    dialog.showModal();
    document.body.classList.add('diagram-open');
    toggle.textContent = '退出全屏';
    toggle.setAttribute('aria-pressed', 'true');
    toggle.focus();
  });
  dialog.addEventListener('close', () => {
    placeholder.replaceWith(viewer);
    document.body.classList.remove('diagram-open');
    toggle.textContent = '全屏查看';
    toggle.setAttribute('aria-pressed', 'false');
    toggle.focus({preventScroll: true});
  });
});

document.querySelectorAll('[data-scenario-switcher]').forEach(switcher => {
  const tabs = [...switcher.querySelectorAll('[role="tab"]')];
  const panels = [...switcher.querySelectorAll('.scenario-panel')];
  const toolbar = switcher.querySelector('.scenario-toolbar');
  const visions = [...toolbar.querySelectorAll('.scenario-vision')];
  const canvases = panels.map(panel => panel.querySelector('.scenario-canvas'));
  const expandButton = switcher.querySelector('[data-viewer-action="expand"]');
  const dialog = document.createElement('dialog');
  dialog.className = 'scenario-dialog';
  dialog.setAttribute('aria-label', document.querySelector('h1').textContent + '场景图');
  document.body.append(dialog);
  let selected = 0;
  let zoom = 1;
  let placeholder;
  let opener;
  const technicalPoints = [...switcher.querySelectorAll('[data-tech-id]')];
  const technicalTip = document.createElement('div');
  technicalTip.className = 'tech-tooltip';
  technicalTip.id = 'diagram-tech-tooltip';
  technicalTip.setAttribute('role', 'tooltip');
  technicalTip.hidden = true;
  switcher.append(technicalTip);
  let activePoint;
  let hideTipTimer;

  function hideTechnicalTip() {
    clearTimeout(hideTipTimer);
    technicalTip.hidden = true;
    activePoint?.removeAttribute('aria-describedby');
    activePoint = null;
  }

  function showTechnicalTip(point) {
    clearTimeout(hideTipTimer);
    activePoint?.removeAttribute('aria-describedby');
    activePoint = point;
    technicalTip.replaceChildren();
    const label = document.createElement('p');
    label.className = 'tech-tooltip-label';
    const code = document.createElement('span');
    code.className = 'tech-tooltip-code';
    const number = '①②③④⑤⑥⑦⑧'.indexOf(point.dataset.techCode);
    code.textContent = number < 0 ? point.dataset.techCode : String(number + 1);
    const category = document.createElement('span');
    if (point.dataset.research) {
      category.className = 'research-type-tags';
      point.dataset.techCategory.split(' ').forEach(name => {
        const tag = document.createElement('span');
        tag.className = 'research-type-tag';
        tag.textContent = name;
        category.append(tag);
      });
    } else {
      category.textContent = point.dataset.techCategory;
    }
    label.append(code, category);
    const heading = document.createElement('h3');
    heading.textContent = point.dataset.originalTitle;
    technicalTip.append(label, heading);
    if (point.dataset.research) {
      const research = JSON.parse(point.dataset.research);
      const details = document.createElement('dl');
      details.className = 'research-details';
      for (const [key, name] of [['change', '场景变化'], ['outcome', '研发产出'], ['breakthrough', '关键突破']]) {
        if (!research[key]) continue;
        const term = document.createElement('dt');
        term.textContent = name;
        const description = document.createElement('dd');
        description.textContent = research[key];
        details.append(term, description);
      }
      const term = document.createElement('dt');
      term.textContent = '关键技术';
      const description = document.createElement('dd');
      description.className = 'research-technologies';
      research.technologies.forEach(technology => {
        const link = document.createElement('a');
        link.href = 'research-map-complete.html#' + technology.id;
        link.textContent = technology.id + ' ' + technology.name;
        description.append(link);
      });
      details.append(term, description);
      technicalTip.append(details);
    } else {
      const conditionTags = document.createElement('div');
      conditionTags.className = 'tech-condition-badges';
      conditionTags.setAttribute('aria-label', '变革条件');
      point.dataset.techConditions.split(' ').forEach(condition => {
        const tag = document.createElement('span');
        tag.className = 'tech-condition-tag';
        tag.dataset.condition = condition;
        tag.textContent = condition;
        conditionTags.append(tag);
      });
      technicalTip.append(conditionTags);
      point.dataset.explanation.split('\n').forEach(text => {
        const paragraph = document.createElement('p');
        paragraph.textContent = text;
        technicalTip.append(paragraph);
      });
    }
    const accent = getComputedStyle(point.dataset.research ? point : (tabs[selected] || expandButton)).color;
    technicalTip.style.borderTopColor = accent;
    technicalTip.style.setProperty('--tooltip-accent', accent);
    technicalTip.hidden = false;
    point.setAttribute('aria-describedby', technicalTip.id);
    const anchor = point.getBoundingClientRect();
    const below = window.innerHeight - anchor.bottom - 22;
    const above = anchor.top - 22;
    const placeBelow = below >= Math.min(320, window.innerHeight - 24) || below >= above;
    technicalTip.style.maxHeight = Math.min(520, window.innerHeight - 24,
      Math.max(120, placeBelow ? below : above)) + 'px';
    const box = technicalTip.getBoundingClientRect();
    const left = Math.min(Math.max(12, anchor.left), window.innerWidth - box.width - 12);
    const top = placeBelow ? anchor.bottom + 10 : Math.max(12, anchor.top - box.height - 10);
    technicalTip.style.left = left + 'px';
    technicalTip.style.top = top + 'px';
  }

  function scheduleTipHide() {
    hideTipTimer = setTimeout(hideTechnicalTip, 180);
  }

  technicalPoints.forEach(point => {
    if (point instanceof SVGElement) {
      const title = point.querySelector('title');
      point.dataset.originalTitle = title.textContent;
      point.dataset.explanation = point.querySelector('desc').textContent;
      title.remove();
    }
    point.addEventListener('pointerenter', () => showTechnicalTip(point));
    point.addEventListener('pointerleave', scheduleTipHide);
    point.addEventListener('focus', () => showTechnicalTip(point));
    point.addEventListener('blur', scheduleTipHide);
    point.addEventListener('pointerdown', event => event.stopPropagation());
    point.addEventListener('click', event => {
      event.preventDefault();
      event.stopPropagation();
      showTechnicalTip(point);
    });
    point.addEventListener('keydown', event => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      event.stopPropagation();
      showTechnicalTip(point);
    });
  });
  technicalTip.addEventListener('pointerenter', () => clearTimeout(hideTipTimer));
  technicalTip.addEventListener('pointerleave', scheduleTipHide);
  switcher.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || technicalTip.hidden) return;
    event.preventDefault();
    event.stopPropagation();
    hideTechnicalTip();
  });
  window.addEventListener('scroll', event => {
    if (!technicalTip.contains(event.target)) hideTechnicalTip();
  }, true);

  function render(point) {
    const canvas = canvases[selected];
    const link = canvas.querySelector('.figure-link');
    const image = link.querySelector('img, svg');
    const box = canvas.getBoundingClientRect();
    if (!box.width || !box.height) return;
    const before = link.getBoundingClientRect();
    const focus = point || {x:box.left + canvas.clientWidth / 2, y:box.top + canvas.clientHeight / 2};
    const fraction = {x:(focus.x - before.left) / before.width, y:(focus.y - before.top) / before.height};
    const width = Number(image.getAttribute('width'));
    const height = Number(image.getAttribute('height'));
    const fit = Math.min((box.width - 8) / width, (box.height - 8) / height);
    const drawnWidth = width * fit * zoom;
    const drawnHeight = height * fit * zoom;
    link.style.width = drawnWidth + 'px';
    link.style.height = drawnHeight + 'px';
    link.style.marginTop = Math.max(0, (canvas.clientHeight - drawnHeight) / 2) + 'px';
    if (zoom === 1) {
      canvas.scrollLeft = 0;
      canvas.scrollTop = 0;
    } else if (before.width && before.height) {
      const after = link.getBoundingClientRect();
      canvas.scrollLeft += after.left + fraction.x * drawnWidth - focus.x;
      canvas.scrollTop += after.top + fraction.y * drawnHeight - focus.y;
    }
    canvas.classList.toggle('is-zoomed', zoom > 1);
  }

  function setHeight() {
    const mast = document.querySelector('.mast').getBoundingClientRect();
    switcher.style.setProperty('--mast-height', mast.height + 'px');
    const canvas = canvases[selected];
    const image = canvas.querySelector('img, svg');
    const width = Number(image.getAttribute('width'));
    const height = Number(image.getAttribute('height'));
    const available = Math.max(180, innerHeight - (dialog.open ? 0 : mast.height) - toolbar.offsetHeight - 24);
    const natural = (canvas.clientWidth - 8) * height / width + 8;
    canvas.style.height = (dialog.open ? available : Math.min(available, natural)) + 'px';
    render();
  }

  function setZoom(value, point) {
    hideTechnicalTip();
    zoom = Math.max(1, Math.min(3, value));
    render(point);
  }

  function select(index, scrollToPanel = true) {
    selected = index;
    tabs.forEach((tab, i) => {
      tab.setAttribute('aria-selected', String(i === index));
      tab.tabIndex = i === index ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    visions.forEach((vision, i) => { vision.hidden = i !== index; });
    hideTechnicalTip();
    zoom = 1;
    setHeight();
    if (scrollToPanel && !dialog.open) {
      const panel = panels[selected].getBoundingClientRect();
      const canvas = canvases[selected].getBoundingClientRect();
      const top = document.querySelector('.mast').offsetHeight + toolbar.offsetHeight;
      if (panel.top < top || canvas.top > innerHeight - 120) {
        window.scrollTo({top:scrollY + panel.top - top - 12, behavior:'instant'});
      }
    }
  }

  function expand() {
    hideTechnicalTip();
    if (dialog.open) {
      dialog.close();
      return;
    }
    opener = document.activeElement;
    placeholder = document.createElement('div');
    placeholder.style.height = (toolbar.offsetHeight + panels[selected].offsetHeight) + 'px';
    switcher.replaceWith(placeholder);
    dialog.append(switcher);
    document.body.classList.add('diagram-open');
    dialog.showModal();
    expandButton.textContent = '退出全屏';
    expandButton.setAttribute('aria-pressed', 'true');
    zoom = 1;
    setHeight();
    (tabs[selected] || expandButton).focus();
  }

  dialog.addEventListener('close', () => {
    hideTechnicalTip();
    placeholder.replaceWith(switcher);
    document.body.classList.remove('diagram-open');
    expandButton.textContent = '全屏看图';
    expandButton.setAttribute('aria-pressed', 'false');
    zoom = 1;
    setHeight();
    opener.focus({preventScroll:true});
  });
  expandButton.addEventListener('click', expand);
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => select(index));
    tab.addEventListener('keydown', event => {
      const next = {ArrowRight:(index+1)%tabs.length, ArrowLeft:(index+tabs.length-1)%tabs.length, Home:0, End:tabs.length-1}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      select(next);
      tabs[next].focus();
    });
  });

  canvases.forEach(canvas => {
    let drag;
    let dragged = false;
    const image = canvas.querySelector('img, svg');
    image.draggable = false;
    image.addEventListener('load', () => render());
    canvas.addEventListener('pointerdown', event => {
      if (zoom === 1 || event.button !== 0) return;
      drag = {x:event.clientX, y:event.clientY, left:canvas.scrollLeft, top:canvas.scrollTop};
      dragged = false;
      canvas.setPointerCapture(event.pointerId);
      canvas.classList.add('is-panning');
    });
    canvas.addEventListener('pointermove', event => {
      if (!drag) return;
      const dx = event.clientX - drag.x;
      const dy = event.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 4) dragged = true;
      canvas.scrollLeft = drag.left - dx;
      canvas.scrollTop = drag.top - dy;
    });
    function finishDrag(event) {
      drag = null;
      canvas.classList.remove('is-panning');
      if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId);
      setTimeout(() => { dragged = false; }, 0);
    }
    canvas.addEventListener('pointerup', finishDrag);
    canvas.addEventListener('pointercancel', finishDrag);
    canvas.addEventListener('click', event => {
      if (dragged) {
        event.preventDefault();
        return;
      }
      const figure = event.target.closest('.figure-link');
      if (!figure) return;
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
        if (figure.dataset.source) window.open(figure.dataset.source, '_blank', 'noopener');
        return;
      }
      event.preventDefault();
      if (!dialog.open) expand();
      else setZoom(zoom === 1 ? 1.5 : 1, {x:event.clientX, y:event.clientY});
    });
    new ResizeObserver(() => render()).observe(canvas);
  });
  window.addEventListener('resize', setHeight);
  document.fonts.ready.then(setHeight);
  select(tabs.length ? tabs.findIndex(tab => tab.getAttribute('aria-selected') === 'true') : 0, false);
  setHeight();
});


const roadmapPage = document.querySelector('.research-map-page');
if (roadmapPage) {
  function revealRoadmapNode(hash) {
    if (!/^#T[1-7][0-9]{2}$/.test(hash)) return;
    const target = document.getElementById(hash.slice(1));
    const details = target && target.closest('details[data-roadmap-node]');
    if (!details) return;
    details.open = true;
    requestAnimationFrame(() => details.scrollIntoView({block: 'start'}));
  }
  roadmapPage.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#T"]');
    if (link) revealRoadmapNode(link.hash);
  });
  window.addEventListener('hashchange', () => revealRoadmapNode(location.hash));
  revealRoadmapNode(location.hash);
}


if (document.querySelector('main.research-map')) {
  const priorHeadings = new Map([
    ['251-完整技术地图', 'research-map-complete.html'],
    ['252-交通垂域大模型驱动自主交通服务', 'research-map-model.html'],
    ['253-近期及中远期重点攻关地图', 'research-map.html'],
    ['254-重点研发方向的业务触达', 'research-map-applications.html'],
    ['255-指标到技术的支撑链', 'part-two-indicators.html']
  ]);
  function followLegacyMapLink() {
    const fragment = location.hash.slice(1);
    if (!fragment) return;
    let name;
    try {
      name = decodeURIComponent(fragment);
    } catch {
      return;
    }
    const node = /^T[1-7][0-9]{2}$/.test(name);
    const page = node ? 'research-map-complete.html' : priorHeadings.get(name);
    if (!page) return;
    if (page === 'research-map.html') {
      window.scrollTo(0, 0);
      return;
    }
    const url = new URL(page, location.href);
    url.search = location.search;
    if (node) url.hash = name;
    location.replace(url.href);
  }
  window.addEventListener('hashchange', followLegacyMapLink);
  followLegacyMapLink();
}


function followResearchBookmark() {
  const page = document.querySelector('main');
  if (!page) return;
  const hash = location.hash;
  const metric = /^#M[1-8]$/.test(hash);
  const technology = /^#K(?:0[1-9]|1[0-9]|2[0-6])$/.test(hash);
  if (page.classList.contains('scenario-technologies') && technology) {
    const details = document.getElementById(hash.slice(1));
    if (details) {
      details.open = true;
      requestAnimationFrame(() => details.scrollIntoView({block: 'start'}));
    }
  } else if ((page.classList.contains('part-two-overview') && metric) ||
             (page.classList.contains('business-scene') && technology)) {
    const target = new URL(metric ? 'part-two-indicators.html' : 'scenario-technologies.html', location.href);
    target.search = location.search;
    if (technology) target.hash = hash;
    location.replace(target.href);
  }
}
window.addEventListener('hashchange', followResearchBookmark);
followResearchBookmark();
