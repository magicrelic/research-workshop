(() => {
  const jump = document.querySelector('.case-jump')
  for (const part of document.querySelectorAll('.study-part')) {
    const group = document.createElement('optgroup')
    group.label = part.getAttribute('aria-label') + '案例'
    const items = part.querySelectorAll('.casefiles > :is(.profile,.topic,.e-analysis,.e-records)')
    items.forEach((item, i) => {
      const label = item.querySelector('h3,h4').textContent
      if (!item.id) item.id = part.querySelector('.trend').id + '-case-' + (i+1)
      const title = item.querySelector(':scope > header')?.textContent.trim()
      group.append(new Option(title ? title + '　' + label : label, item.id))
    })
    jump.append(group)
  }
  jump.addEventListener('change', () => {
    if (!jump.value) return
    const target = document.getElementById(jump.value)
    location.hash = target.id
    target.tabIndex = -1
    target.focus({preventScroll:true})
    target.scrollIntoView()
    jump.selectedIndex = 0
  })
})()
