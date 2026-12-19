import { ref, onMounted, onUnmounted } from 'vue'

// 滚动相关：回到顶部按钮可见性 + 平滑滚动到顶部
export function useScroll(threshold = 200) {
  const showBackTop = ref(false)

  function onScroll() {
    showBackTop.value = window.scrollY > threshold
  }

  function scrollToTop() {
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }))
  onUnmounted(() => window.removeEventListener('scroll', onScroll))

  return { showBackTop, scrollToTop }
}
