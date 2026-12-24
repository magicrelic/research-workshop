(() => {
  const rail = document.querySelector('.net-rail')
  const links = [...rail.querySelectorAll('a[href^="#"]')]
  const topics = links.map(link => document.querySelector(link.hash))
  let current = -1
  function markTopic() {
    const edge = rail.getBoundingClientRect().bottom + 40
    const active = Math.max(0, topics.findLastIndex(topic => topic.getBoundingClientRect().top < edge))
    if (active === current) return
    if (current >= 0) links[current].removeAttribute('aria-current')
    links[active].setAttribute('aria-current', 'location')
    current = active
  }
  addEventListener('scroll', markTopic, {passive: true})
  addEventListener('resize', markTopic)
  markTopic()

  const normalize = s => s.toLowerCase().replace(/[\s·.，,－-]/g, '').replace(/合流|合入/g,'汇入').replace(/并线|变道/g,'换道')
  for (const box of document.querySelectorAll('.e-records')) {
    const input = box.querySelector('input')
    const select = box.querySelector('select')
    const output = box.querySelector('output')
    const scroller = box.querySelector('.e-scroll')
    const rows = [...box.querySelectorAll('tbody tr')].map(row => ({
      row, category: row.dataset.kind, text: normalize(row.dataset.kind + ' ' + row.textContent)
    }))
    function filter() {
      const words = input.value.trim().split(/\s+/).map(normalize)
      let shown = 0
      for (const {row, category, text} of rows) {
        const ok = (!select.value || category === select.value) && words.every(word => text.includes(word))
        row.hidden = !ok
        if (ok) shown++
      }
      scroller.scrollTop = 0
      output.value = shown + ' 条'
      box.querySelector('.e-empty').hidden = shown !== 0
    }
    input.addEventListener('input', filter)
    select.addEventListener('change', filter)
    if (input.value || select.value) filter()
  }
})()
