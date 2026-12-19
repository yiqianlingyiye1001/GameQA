<template>
  <div class="register-main">
    <div class="register-card">
      <h1>加入一千零一夜</h1>
      <p class="sub">用手机号注册，验证码即为初始密码</p>
      <form class="register-form" @submit.prevent="onRegister">
        <label for="phone">手机号</label>
        <input id="phone" v-model="phone" type="tel" placeholder="156********" />
        <label for="code">验证码</label>
        <div class="code-row">
          <input id="code" v-model="code" placeholder="收到的验证码" />
          <button type="button" :disabled="countdown > 0" @click="sendCode">
            {{ countdown > 0 ? `${countdown}s` : '获取验证码' }}
          </button>
        </div>
        <button type="submit" :disabled="loading">注册并登录</button>
      </form>
      <router-link to="/login" class="to-login">已有账号？去登录</router-link>
    </div>
  </div>
</template>
<script setup>
import { ref, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/index'
import { isPhone, isCode } from '@/utils/validate'

const userStore = useUserStore()
const router = useRouter()

const phone = ref('')
const code = ref('')
const loading = ref(false)
const countdown = ref(0)
let timer = null

async function sendCode() {
  if (!isPhone(phone.value)) {
    alert('请输入正确的手机号')
    return
  }
  try {
    // 后端会建号并返回初始验证码
    const res = await userStore.sendSms(phone.value)
    if (res?.code) alert(`验证码已发送：${res.code}`)
    startCountdown()
  } catch (e) {
    alert(e.message || '发送失败')
  }
}

async function onRegister() {
  if (!isPhone(phone.value)) {
    alert('请输入正确的手机号')
    return
  }
  if (!isCode(code.value)) {
    alert('请输入正确的验证码')
    return
  }
  loading.value = true
  try {
    // 获取验证码时已建号，密码即验证码；直接用 手机号+验证码 登录
    await userStore.login(phone.value, code.value)
    router.replace('/')
  } catch (e) {
    alert(e.message || '注册失败')
  } finally {
    loading.value = false
  }
}

// 设置按钮状态
function startCountdown() {
  countdown.value = 60
  timer = setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0) clearInterval(timer)
  }, 1000)
}

onUnmounted(() => timer && clearInterval(timer))
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.register-main {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}

.register-card {
  width: 420px;
  max-width: 90%;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 20px;
  padding: 40px 32px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  align-items: center;
}

.register-card h1 {
  font-size: 26px;
  color: #1a1a1a;
}

.sub {
  margin: 8px 0 24px;
  color: #888;
  font-size: 14px;
}

.register-form {
  width: 100%;
  display: flex;
  flex-direction: column;
}

.register-form label {
  align-self: flex-start;
  margin: 10px 0 5px 4px;
  font-weight: 600;
  color: #333;
}

.register-form input {
  width: 100%;
  border-radius: 8px;
  height: 40px;
  border: 1px solid #e0e0e0;
  padding: 0 12px;
}

.code-row {
  display: flex;
  gap: 8px;
}

.code-row input {
  flex: 1;
}

.code-row button {
  white-space: nowrap;
  border: none;
  border-radius: 8px;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
  padding: 0 14px;
  cursor: pointer;
}

.code-row button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.register-form>button[type='submit'] {
  margin-top: 22px;
  height: 44px;
  border: none;
  border-radius: 8px;
  background: #4a90e2;
  color: #fff;
  font-size: 16px;
  cursor: pointer;
}

.register-form>button[type='submit']:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.to-login {
  margin-top: 16px;
  font-size: 14px;
  color: #4a90e2;
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
  /* 卡片本身已经流式很好，主要补上顶部留白，避开固定导航栏 */
  .register-main {
    padding: calc(72px + env(safe-area-inset-top, 0px)) 12px 24px;
  }
  .register-card {
    width: 100%;
    max-width: 100%;
    padding: 24px 18px;
  }
  .register-card h1 {
    font-size: 22px;
    text-align: center;
  }
  .sub {
    text-align: center;
  }
  .register-form input {
    /* 防止 iOS 聚焦输入框时自动放大页面 */
    font-size: 16px;
  }
  .code-row button {
    padding: 0 12px;
    font-size: 13px;
  }
}
</style>
