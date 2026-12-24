(() => {
  const graph = document.querySelector('.net-map')
  const items = [...graph.querySelectorAll('[data-module],[data-parts]')]
  const modules = new Map(items.filter(el => el.dataset.module).map(el => [el.dataset.module, el]))
  const index = new Map(items.map(el => [el, new Set()]))
  for (const example of items.filter(el => el.dataset.parts)) {
    for (const key of example.dataset.parts.split(' ')) {
      const node = modules.get(key)
      index.get(example).add(node)
      index.get(node).add(example)
    }
  }

  const info = graph.querySelector('.da-note')
  const initial = [...info.childNodes]
  const svg = graph.querySelector('.ng-links')
  const car = graph.querySelector('.ng-car')
  let pinned = null

  // Place the two lower ends inside the vehicle even when the year grid resizes.
  // A bend at the top identifies the participating cloud, if disclosed.
  function drawLinks() {
    const {width, height, left} = svg.getBoundingClientRect()
    const inset = (width - car.offsetWidth) / 2 + 9
    const target = graph.querySelector('.ng-cloud .ng-line .hit')
    const dest = target?.getBoundingClientRect()
    for (const line of svg.querySelectorAll('g')) {
      const up = line.dataset.direction === 'up'
      const active = modules.get(line.dataset.direction).classList.contains('hit')
      line.classList.toggle('active', active)
      const x = up ? inset : width - inset
      const top = active && dest ? dest.left - left + dest.width / 2 + (up ? -8 : 8) : x
      const elbow = up ? 11 : 15
      const base = up ? 8 : height - 8
      const tip = up ? 0 : height
      const end = up ? top : x
      line.querySelector('path').setAttribute('d', 'M' + top + (up ? ' 7 V' : ' 0 V') + elbow + ' H' + x + ' V' + (up ? height : base))
      line.querySelector('polygon').setAttribute('points', [end-5,base,end,tip,end+5,base].join(' '))
    }
  }
  new ResizeObserver(drawLinks).observe(svg)
  function show(el) {
    graph.classList.toggle('tracing', !!el)
    for (const item of items) item.classList.toggle('hit', !!el && (item === el || index.get(el).has(item)))
    drawLinks()
    if (!el) {
      info.replaceChildren(...initial)
      return
    }
    const {name, route, explain} = el.dataset
    const head = document.createElement('div')
    const title = document.createElement('b')
    const line = document.createElement('strong')
    const copy = document.createElement('span')
    title.textContent = name || el.textContent
    line.textContent = route || ('关联 ' + index.get(el).size + ' 个案例')
    head.append(title, line)
    copy.textContent = explain
    if (route) copy.append(' ', el.querySelector('template').content.cloneNode(true))
    info.replaceChildren(head, copy)
  }
  function pin(item) {
    pinned?.setAttribute('aria-pressed', 'false')
    pinned = item
    pinned?.setAttribute('aria-pressed', 'true')
    show(item)
  }
  for (const item of items) {
    const preview = () => { if (!pinned) show(item) }
    const leave = () => { if (!pinned) show(null) }
    item.addEventListener('pointerenter', preview)
    item.addEventListener('pointerleave', leave)
    item.addEventListener('focus', preview)
    item.addEventListener('blur', leave)
    item.addEventListener('click', () => pin(item === pinned ? null : item))
  }
  graph.querySelector('.da-reset').addEventListener('click', () => pin(null))
  graph.addEventListener('keydown', e => { if (e.key === 'Escape') pin(null) })
})()
