import { onUnmounted } from 'vue'

// 樱花特效：在指定容器内生成飘落花瓣（DOM + CSS 动画），返回 start/stop 以便正确清理
const PETAL_CLASS = 'sakura-petal'
// const LIFETIME = 12000

export function useSakura(images = []) {
  let container = null
  let timer = null
  const petals = []

  function spawn() {
    if (!container) return
    // 基础样式
    const p = document.createElement('div')
    p.className = PETAL_CLASS
    p.style.left = `${Math.random() * 100}%`
    p.style.width = `${Math.random() * 15 + 15}px`
    p.style.height = `${Math.random() * 15 + 15}px`
    p.style.setProperty('--random-x', `${(Math.random() - 0.5) * 100}px`)

    // 单次播放，时长 8~14s；CSS 里 animation-iteration-count 改成 1
    const duration = 8 + Math.random() * 6
    p.style.animationDuration = `${duration}s`

    if (images.length) {
      const i = Math.floor(Math.random() * images.length)
      p.style.backgroundImage = `url(${images[i]})`
    }

    p.addEventListener(
      'animationend',
      () => {
        p.remove();
        const idx = petals.indexOf(p);
        if (idx > -1) petals.splice(idx, 1);
      },
      { once: true }
    )

    container.appendChild(p)
    petals.push(p)

    // 17个/s
    // 性能消耗相差很小，但是animationed管理起来更干净
    // setTimeout(() => {
    //   p.remove()
    //   const idx = petals.indexOf(p)
    //   if (idx > -1) petals.splice(idx, 1)
    // }, LIFETIME)
  }

  function start(el) {
    stop()
    container = el
    spawn()
    timer = setInterval(spawn, 700)
  }

  function stop() {
    if (timer) clearInterval(timer)
    timer = null
    petals.forEach((p) => p.remove())
    petals.length = 0
    container = null
  }

  onUnmounted(stop)

  return { start, stop }
}
