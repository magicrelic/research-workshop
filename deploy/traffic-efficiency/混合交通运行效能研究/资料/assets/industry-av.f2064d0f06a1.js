(() => {
  const nav = document.querySelector('.av-rail')
  const links = [...nav.querySelectorAll('a[href^="#"]')]
  const topics = links.map(a => document.querySelector(a.hash))
  let current = -1
  const update = () => {
    const edge = nav.getBoundingClientRect().bottom + 40
    const i = Math.max(0,topics.findLastIndex(topic => topic.getBoundingClientRect().top <= edge))
    if (i !== current) {
      if (current >= 0) links[current].removeAttribute('aria-current')
      links[i].setAttribute('aria-current','location')
      current = i
    }
  }
  addEventListener('scroll',update,{ passive:true })
  addEventListener('resize',update)
  update()
})()
