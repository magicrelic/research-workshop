(() => {
  const map = document.querySelector('.drive-map')
  const features = [...map.querySelectorAll('[data-module]')]
  const cases = [...map.querySelectorAll('[data-parts]')]
  const info = map.querySelector('.da-note')
  const initial = [...info.childNodes]
  const matches = (item, feature) => item.dataset.parts.split(' ').includes(feature.dataset.module)
  let pinned = null

  function show(item) {
    const module = item?.dataset.module
    map.classList.toggle('tracing', !!item)
    map.classList.toggle('by-system', !!item && !module)
    let count = 0
    for (const feature of features) {
      feature.classList.toggle('hit', !!item && (module ? item === feature : matches(item, feature)))
    }
    for (const example of cases) {
      const active = !!item && (module ? matches(example, item) : item === example)
      if (active) count++
      example.classList.toggle('hit', active)
    }
    if (!item) {
      info.replaceChildren(...initial)
      return
    }
    const label = document.createElement('b')
    label.textContent = module ? (item.querySelector('strong') || item).textContent + ' · ' + count + ' 条相关记录' : item.dataset.name
    const text = document.createElement('span')
    text.textContent = item.dataset.explain
    if (!module) text.append(' ', item.querySelector('template').content.cloneNode(true))
    info.replaceChildren(label, text)
  }
  function pin(item) {
    pinned?.setAttribute('aria-pressed', 'false')
    pinned = item
    pinned?.setAttribute('aria-pressed', 'true')
    show(pinned)
  }

  for (const item of [...features, ...cases]) {
    const preview = () => { if (!pinned) show(item) }
    const restore = () => { if (!pinned) show(null) }
    item.addEventListener('pointerenter', preview)
    item.addEventListener('pointerleave', restore)
    item.addEventListener('focus', preview)
    item.addEventListener('blur', restore)
    item.addEventListener('click', () => pin(item === pinned ? null : item))
  }
  map.querySelector('.da-reset').addEventListener('click', () => pin(null))
  map.addEventListener('keydown', event => {
    if (event.key === 'Escape') pin(null)
  })
})()
