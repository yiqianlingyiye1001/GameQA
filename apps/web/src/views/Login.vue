<template>
  <div class="login-main">
    <div class="left-partion">

      <!-- 给宠物容器挂 ref，用来算坐标 -->
      <div class="left-pet" ref="petRef">
        <!-- 身体：动态 transform（倾斜）+ 把瞳孔偏移量用 CSS 变量传下去 -->
        <div class="left-pet1" :style="petStyle">
          <div class="left-eye"><div class="left-eye-point"></div></div>
          <div class="right-eye"><div class="right-eye-point"></div></div>
        </div>
      </div>

    </div>

    <div class="right-partion">
      <h1>欢迎回来！</h1>
      <h3>异世界的旅者</h3>

      <!-- 焦点事件统一绑在表单容器上 -->
      <div class="login-form" @focusin="onFocusIn" @focusout="onFocusOut">
        <form v-if="mode === 'pwd'" class="login-form-pwd" @submit.prevent="onPwdLogin">
          <label for="username">用户名:</label>
          <input id="username" v-model="pwd.username" type="text" autocomplete="username" required />
          <label for="password">密码:</label>
          <input id="password" v-model="pwd.password" type="password" autocomplete="current-password" required />
          <button type="submit" :disabled="loading">登录</button>
        </form>
      </div>

      <button class="login-change" type="button" @click="toggleMode">
        {{ mode === 'pwd' ? '/ 没卡 /' : '/ 卡了 /' }}
      </button>
      <router-link to="/register" class="to-register">还没有账号？去注册</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
// import { isPhone, isCode } from '@/utils/validate'

import { login } from '@/api/modules/gacha'
import { setToken } from '@/utils/jwtAuth'

const router = useRouter()
const route = useRoute()

/* ==================== 宠物动效 ==================== */
const petRef = ref(null)

const eyeX = ref(0)        // 瞳孔水平偏移（相对瞳孔自身的百分比）
const eyeY = ref(0)        // 瞳孔垂直偏移
const tilt = ref(0)        // 身体倾斜角度 deg
const focusing = ref(false) // 是否正在输入框里

const MAX_EYE = 55         // 瞳孔最大偏移量（%）
const MAX_TILT = 10        // 身体最大倾斜角（deg）

// 身体样式：旋转 + 暴露 CSS 变量给瞳孔用
const petStyle = computed(() => ({
  transform: `rotate(${tilt.value}deg)`,
  '--eye-x': `${eyeX.value}%`,
  '--eye-y': `${eyeY.value}%`
}))

let lastMouse = null

const clamp = (v, min, max) => Math.min(max, Math.max(min, v))

// 让宠物看向屏幕上某个坐标
function lookAt(clientX, clientY) {
  const el = petRef.value
  if (!el) return
  const rect = el.getBoundingClientRect()
  if (!rect.width || !rect.height) return

  const dx = clientX - (rect.left + rect.width / 2)
  const dy = clientY - (rect.top + rect.height / 2)
  const dist = Math.hypot(dx, dy) || 1

  // 眼睛：只取方向（单位向量），所以鼠标再远也只是"看向那边"
  eyeX.value = (dx / dist) * MAX_EYE
  eyeY.value = (dy / dist) * MAX_EYE

  // 身体：按水平偏移比例倾斜，越靠右越往右倒
  const ratio = clamp(dx / (rect.width * 0.8), -1, 1)
  tilt.value = ratio * MAX_TILT
}

function onMouseMove(e) {
  lastMouse = { x: e.clientX, y: e.clientY }
  if (focusing.value) return // 正在输入时锁定看向输入框
  lookAt(e.clientX, e.clientY)
}

function onFocusIn(e) {
  const t = e.target
  if (!(t instanceof HTMLElement) || !t.matches('input')) return
  focusing.value = true
  const r = t.getBoundingClientRect()
  lookAt(r.left + r.width / 2, r.top + r.height / 2)
}

function onFocusOut(e) {
  const t = e.target
  if (!(t instanceof HTMLElement) || !t.matches('input')) return
  // 焦点还在表单内部（比如从用户名切到密码）就不动
  if (e.relatedTarget && e.currentTarget.contains(e.relatedTarget)) return
  focusing.value = false
  if (lastMouse) lookAt(lastMouse.x, lastMouse.y)
  else { eyeX.value = 0; eyeY.value = 0; tilt.value = 0 }
}
/* =================================================== */

/* ==================== 登录逻辑 ==================== */
const mode = ref('pwd')
const loading = ref(false)
const countdown = ref(0)
let timer = null

const pwd = reactive({ username: '', password: '' })
// const sms = reactive({ phone: '', code: '' })

function toggleMode() {
  mode.value = mode.value === 'pwd' ? 'sms' : 'pwd'
}

async function onPwdLogin() {
  if (!pwd.username.trim() || !pwd.password) {
    alert('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    const data = await login(pwd.username.trim(), pwd.password)
    setToken(data.token)                       // 存到 gqa_token
    router.replace(route.query.redirect || '/')
  } catch (e) {
    alert(e.response?.data?.detail || e.message || '登录失败')
  } finally {
    loading.value = false
  }
}
onMounted(() => {
  window.addEventListener('mousemove', onMouseMove, { passive: true })
})

onUnmounted(() => {
  window.removeEventListener('mousemove', onMouseMove)
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
.login-main {
  display: flex;
  flex-direction: row;
  justify-content: center;
  align-items: center;
  height: 100vh;
  width: 100%;
}
.left-partion {
  width: 40%;
  height: 70%;
  padding: 20px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  border-right: 1px solid rgba(255, 255, 255, 0.8);
}

/* ---------- 宠物舞台 ---------- */
.left-pet {
  position: relative;
  background-color: rgba(12, 12, 12, 0.8);
  width: 100%;
  height: 80%;
  margin-bottom: 10%;
  border-radius: 20px;
  overflow: hidden;
  /* 让宠物贴底居中，比原来的 margin 大法稳得多 */
  display: flex;
  justify-content: center;
  align-items: flex-end;
}

/* ---------- 宠物身体 ---------- */
.left-pet1 {
  position: relative;
  background-color: rgba(0, 255, 64, 0.8);
  width: 40%;
  height: 65%;
  border-radius: 50% 50% 0 0 / 35% 35% 0 0;
  /* 关键：以底部中心为轴旋转，像不倒翁一样 */
  transform-origin: 50% 100%;
  transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
  will-change: transform;
  backface-visibility: hidden;
}

/* ---------- 眼睛（绝对定位，位置可控） ---------- */
.left-eye,
.right-eye {
  position: absolute;
  top: 26%;
  width: 24%;
  aspect-ratio: 1 / 0.85;
  background-color: rgba(255, 255, 255, 0.95);
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
}
.left-eye {
  left: 18%;
}
.right-eye {
  right: 18%;
}

/* ---------- 瞳孔（靠 CSS 变量移动） ---------- */
.left-eye-point,
.right-eye-point {
  width: 44%;
  aspect-ratio: 1;
  background-color: rgba(0, 0, 0, 0.85);
  border-radius: 50%;
  transform: translate(var(--eye-x, 0%), var(--eye-y, 0%));
  transition: transform 0.1s ease-out;
  will-change: transform;
}

/* ---------- 右侧表单 ---------- */
.right-partion {
  width: 40%;
  height: 70%;
  background-color: rgba(255, 255, 255, 0.8);
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 2px;
}
.login-form {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 80%;
}
.login-form-pwd,
.login-form-sms {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 80%;
}
.code-row {
  width: 100%;
  display: flex;
  margin: 0;
}
.code-row input {
  flex: 1;
}
.code-row button {
  margin-bottom: 20px;
}
.right-partion h1 {
  margin-bottom: 20px;
}
.right-partion h3 {
  color: aliceblue;
  margin-bottom: 20px;
}
.login-form label {
  align-self: flex-start;
  margin: 10px 0 5px 10px;
}
.login-form input {
  width: 100%;
  border-radius: 5px;
  height: 30px;
  border: 1px solid rgba(0, 0, 0, 0.8);
  padding: 5px;
  margin: auto 0;
}
.login-form button {
  margin-top: 20px;
  margin-left: 1%;
  padding: 10px 20px;
  border: none;
  border-radius: 5px;
  background-color: rgba(0, 0, 0, 0.8);
  color: white;
  font-size: 16px;
  cursor: pointer;
}
.login-change {
  padding: 5%;
  border: none;
  cursor: pointer;
  background-color: rgba(255, 255, 255, 0);
}
.to-register {
  margin-top: 8px;
  font-size: 14px;
  color: #4a90e2;
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
  /* 桌面端左右分栏，窄屏堆叠；顶部留出固定导航栏的空间 */
  .login-main {
    flex-direction: column;
    height: auto;
    min-height: 100vh;
    padding: calc(72px + env(safe-area-inset-top, 0px)) 16px 24px;
    gap: 20px;
  }
  .left-partion {
    width: 100%;
    height: auto;
    padding: 0;
    border-right: none;
  }
  /* 宠物舞台在移动端给固定高度，避免百分比高度塌陷 */
  .left-pet {
    width: 70%;
    max-width: 220px;
    height: 180px;
    margin-bottom: 0;
  }
  .right-partion {
    width: 100%;
    height: auto;
    padding: 24px 16px;
  }
  .login-form {
    width: 100%;
  }
  .login-form-pwd {
    width: 100%;
  }
  .login-form input {
    height: 44px;
    /* iOS 聚焦时若字号小于 16px 会自动放大整页，这里显式声明 */
    font-size: 16px;
  }
  .login-form button {
    width: 100%;
    margin-top: 18px;
    margin-left: 0;
    padding: 12px 20px;
  }
}
</style>