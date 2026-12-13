const button = document.querySelector('.menu');
const contents = document.querySelector('#contents');
const mobile = window.matchMedia('(max-width: 760px)');
const evidenceLink = contents.querySelector('a[href="research-map-complete.html#研究依据"]');
if (evidenceLink && location.pathname.endsWith('/research-map-complete.html')) {
  const listLink = contents.querySelector('a[href="research-map-complete.html"]');
  function highlightSection() {
    const evidence = location.hash === evidenceLink.hash;
    (evidence ? listLink : evidenceLink).removeAttribute('aria-current');
    (evidence ? evidenceLink : listLink).setAttribute('aria-current', 'page');
  }
  highlightSection();
  window.addEventListener('hashchange', highlightSection);
}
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

document.querySelectorAll('[data-scenario-switcher]').forEach((switcher, index) => {
  const technicalPoints = [...switcher.querySelectorAll('[data-tech-id]')];
  const technicalTip = document.createElement('div');
  technicalTip.className = 'tech-tooltip';
  technicalTip.id = index === 0 ? 'diagram-tech-tooltip' : 'diagram-tech-tooltip-' + (index + 1);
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

  function alignTechnicalTip(y) {
    if (activePoint?.dataset.researchPrimary) {
      const margin = 12;
      technicalTip.style.maxHeight = (window.innerHeight - 2 * margin) + 'px';
      const height = technicalTip.offsetHeight;
      const top = Math.min(y - height / 2, window.innerHeight - height - margin);
      technicalTip.style.top = Math.max(margin, top) + 'px';
      return;
    }
    technicalTip.style.top = y + 'px';
    technicalTip.style.maxHeight = Math.max(0, Math.min(520, window.innerHeight - y - 12)) + 'px';
  }

  function showTechnicalTip(point, pointerY) {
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
      const fields = [
        ['stage', '阶段'], ['change', '场景变化'], ['need', '新增需求'],
        ['problem', '技术问题'], ['technologies', '关键技术'], ['outcome', '研发产出']
      ];
      for (const [key, name] of fields) {
        if (!research[key]) continue;
        const term = document.createElement('dt');
        term.textContent = name;
        const description = document.createElement('dd');
        if (key === 'technologies') {
          description.className = 'research-technologies';
          for (const technology of research.technologies) {
            const link = document.createElement('a');
            link.href = 'research-map-complete.html#' + technology.id;
            link.textContent = technology.id + ' ' + technology.name;
            description.append(link);
          }
        } else {
          description.textContent = research[key];
        }
        if (point.dataset.researchPrimary && key === 'technologies') {
          details.prepend(term, description);
        } else {
          details.append(term, description);
        }
      }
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
    const accent = getComputedStyle(point.dataset.research ? point : switcher).color;
    technicalTip.style.borderTopColor = accent;
    technicalTip.style.setProperty('--tooltip-accent', accent);
    technicalTip.hidden = false;
    point.setAttribute('aria-describedby', technicalTip.id);
    const anchor = point.getBoundingClientRect();
    if (point.dataset.research) {
      alignTechnicalTip(pointerY ?? anchor.top + anchor.height / 2);
      const width = technicalTip.offsetWidth;
      const right = anchor.right + 8;
      const left = right + width <= window.innerWidth - 12 ? right : anchor.left - width - 8;
      technicalTip.style.left = Math.max(12, left) + 'px';
      technicalTip.scrollTop = 0;
      return;
    }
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
    point.addEventListener('pointerenter', event => showTechnicalTip(point, event.clientY));
    if (point.dataset.research) {
      point.addEventListener('pointermove', event => {
        if (activePoint === point) alignTechnicalTip(event.clientY);
      });
    }
    point.addEventListener('pointerleave', scheduleTipHide);
    point.addEventListener('focus', () => showTechnicalTip(point));
    point.addEventListener('blur', scheduleTipHide);
    point.addEventListener('click', event => {
      event.preventDefault();
      event.stopPropagation();
      showTechnicalTip(point, event.detail ? event.clientY : undefined);
    });
    point.addEventListener('keydown', event => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      event.stopPropagation();
      showTechnicalTip(point);
      if (point.dataset.research) technicalTip.querySelector('a')?.focus();
    });
  });
  technicalTip.addEventListener('focusin', () => clearTimeout(hideTipTimer));
  technicalTip.addEventListener('focusout', event => {
    if (!technicalTip.contains(event.relatedTarget)) scheduleTipHide();
  });
  technicalTip.addEventListener('pointerenter', () => clearTimeout(hideTipTimer));
  technicalTip.addEventListener('pointerleave', scheduleTipHide);
  switcher.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || technicalTip.hidden) return;
    event.preventDefault();
    event.stopPropagation();
    if (technicalTip.contains(document.activeElement)) activePoint?.focus({preventScroll:true});
    hideTechnicalTip();
  });
  window.addEventListener('scroll', event => {
    if (!technicalTip.contains(event.target)) hideTechnicalTip();
  }, true);

  window.addEventListener('resize', hideTechnicalTip);
});

const priorMapHeadings = new Map([
  ['251-完整技术地图', 'research-map-complete.html'],
  ['252-交通垂域大模型驱动自主交通服务', 'research-map-model.html'],
  ['253-近期及中远期重点攻关地图', 'research-map.html'],
  ['254-重点研发方向的业务触达', 'research-map-applications.html'],
  ['255-指标到技术的支撑链', 'part-two-indicators.html']
]);

function followResearchBookmark() {
  if (!location.hash) return;
  const page = document.querySelector('main');
  if (!page) return;
  let id;
  try {
    id = decodeURIComponent(location.hash.slice(1));
  } catch {
    return;
  }
  if (document.getElementById(id)) return;
  let destination;
  let fragment = '';
  const roadmap = page.classList.contains('research-map-page');
  const scene = page.classList.contains('business-scene') || page.classList.contains('scenario-technologies');
  if ((roadmap || scene) && /^(?:[PFTR]0[1-4]|C0[1-8]|L0[1-5]|[NB](?:0[1-9]|1[0-9]|20))$/.test(id)) {
    destination = 'research-map-complete.html';
    fragment = id;
  } else if (page.classList.contains('research-map') && priorMapHeadings.has(id)) {
    destination = priorMapHeadings.get(id);
  } else if (roadmap && /^T[1-7][0-9]{2}$/.test(id)) {
    destination = 'research-map-complete.html';
  } else if (scene && /^K(?:0[1-9]|1[0-9]|2[0-6])$/.test(id)) {
    destination = 'scenario-technologies.html';
  } else if (page.classList.contains('part-two-overview') && /^M[1-8]$/.test(id)) {
    destination = 'part-two-indicators.html';
  } else {
    return;
  }
  const target = new URL(destination, location.href);
  target.search = location.search;
  target.hash = fragment;
  if (target.href !== location.href) location.replace(target.href);
}
window.addEventListener('hashchange', followResearchBookmark);
followResearchBookmark();
