<template>
  <!-- 樱花层 -->
  <div class="sakura-container" ref="sakuraContainer"></div>

  <!-- 顶部导航 -->
  <AppHeader :visible="isHeaderVisible" />

  <main class="main">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </main>

  <!-- 回到顶部 -->
  <aside class="back-top" v-show="showBackTop" @click="scrollToTop">
    <div><h2><b>返</b></h2></div>
  </aside>

  <AppFooter />
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import { useSakura } from '@/composables/useSakura'
import { useScroll } from '@/composables/useScroll'

const route = useRoute()

// 樱花容器
// 樱花生命周期控制，从函数中导出
const sakuraContainer = ref(null)
const { start: startSakura, stop: stopSakura } = useSakura([
  '/images/sakuras/1.png',
  '/images/sakuras/2.png',
  '/images/sakuras/3.png',
  '/images/sakuras/4.png',
  '/images/sakuras/5.png',
])

// 顶部导航栏
// 设置显隐条件
const { showBackTop, scrollToTop } = useScroll(200)

const isHeaderVisible = ref(true)
let lastScrollY = 0
function onScroll() {
  const y = window.scrollY
  if (y > lastScrollY && y > 80) isHeaderVisible.value = false
  else isHeaderVisible.value = true
  lastScrollY = y
}

// 仅首页/关于页展示樱花（修复 B-07：watch 在 setup 作用域内，随组件卸载自动停止）
// 樱花应用
function applySakura(path) {
  if (path === '/' || path === '/about') startSakura(sakuraContainer.value)
  else stopSakura()
}
//监听路径 
watch(() => route.path, applySakura)

// 动态监听
onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
  applySakura(route.path)
})
// 销毁监听
onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
})
</script>

<style>
* {
  box-sizing: border-box;
}
html, body {
  max-width: 100%;
  overflow-x: hidden;   /* 已有 html 的 overflow-x，这里再补 body */
}
/* 全局（非 scoped）：body 背景与字体 */
body {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  background-image: url('/background.jpg');
  background-size: cover;
  background-repeat: no-repeat;
  background-attachment: fixed;
  line-height: 1.25;
  font-family: 'toxical', cursive, sans-serif;
}
a {
  text-decoration: none;
  color: black;
}
/* 樱花花瓣（动态创建，需用全局样式） */
/* 容器布局 */
.sakura-container {
  position: fixed;
  /* 用 100% 而非 100vw：100vw 在出现滚动条时会超出可视区，导致移动端横向溢出 */
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  overflow: hidden;
  pointer-events: none;
  z-index: 0;
}
/* 单个樱花配置 */
.sakura-petal {
  position: absolute;
  opacity: 1;
  background-size: contain;
  background-repeat: no-repeat;
  z-index: -100;
  pointer-events: none;
  animation: sakura-float linear 1;
}
@keyframes sakura-float {
  0% {
    transform: translateY(0) translateX(0) rotate(0deg);
    opacity: 0.8;
  }
  100% {
    transform: translateY(100vh) translateX(var(--random-x, 0px)) rotate(360deg);
    opacity: 0;
  }
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* ===== 移动端适配 ===== */
/* 兜底：避免任何固定宽度元素把页面撑出横向滚动条。
   只作用于 html，若同时给 html 和 body 设置，body 会变成独立的滚动容器，
   在 iOS Safari 上可能引起滚动异常，进而影响首页依赖 window.scrollY 的标题动画。 */
html {
  overflow-x: hidden;
}
@media (max-width: 800px) {
  /* iOS Safari 对 background-attachment: fixed 支持不好（会拉伸/错位），移动端降级为普通滚动背景 */
  body {
    background-attachment: scroll;
    background-position: center center;
    /* 移动端长文换行更友好 */
    -webkit-text-size-adjust: 100%;
  }
}
/* 非 Safari（如 iOS 上的微信 WebView）同样降级 */
@supports (-webkit-touch-callout: none) {
  body {
    background-attachment: scroll;
  }
}
</style>

<style scoped>
.main {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;          /* 固定 100%，不随内容变宽 */
  max-width: 100%;      /* 不超视口 */
  overflow-x: hidden;   /* 兜底：内部溢出不撑出横向滚动 */
  min-height: 60vh;
}
.back-top {
  position: fixed;
  display: flex;
  align-items: center;
  justify-content: center;
  top: 80%;
  transform: translateY(-50%);
  right: 50px;
  width: 50px;
  height: 50px;
  background: rgba(247, 247, 247, 0.85);
  box-shadow: -4px 0 10px rgba(249, 10, 10, 0.15);
  border-radius: 100%;
  pointer-events: auto;
  z-index: 99;
  cursor: pointer;
  transition: all 0.3s ease;
}
.back-top:hover {
  background: rgba(247, 247, 247, 1);
  box-shadow: -4px 0 15px rgba(249, 10, 10, 0.3);
  transform: translateY(-70%) scale(1.2);
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
  .main {
    width: 100%;
    min-height: 70vh;
  }
  /* 回到顶部：贴住右下角，避开拇指区与浏览器底部工具栏 */
  .back-top {
    top: auto;
    bottom: 24px;
    right: 16px;
    transform: none;
    width: 44px;
    height: 44px;
  }
  /* 触屏无 hover，防止 hover 态被"粘住" */
  .back-top:hover {
    transform: none;
  }
}
</style>
