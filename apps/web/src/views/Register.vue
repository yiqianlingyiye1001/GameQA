<template>
  <div class="register-main">
    <div class="register-card">
      <h1>加入一千零一夜</h1>
      <p class="sub">设置用户名密码，填写推荐码可成为管理员</p>
      <form class="register-form" @submit.prevent="onRegister">
        <label for="username">用户名</label>
        <input id="username" v-model="username" type="text" placeholder="3-30个字符" required />

        <label for="password">密码</label>
        <input id="password" v-model="password" type="password" placeholder="至少6位" required />

        <label for="invite">推荐码（可选）</label>
        <input id="invite" v-model="inviteCode" type="text" placeholder="没有可留空" />

        <button type="submit" :disabled="loading">注册</button>
      </form>
      <router-link to="/login" class="to-login">已有账号？去登录</router-link>
    </div>
  </div>
</template>
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '@/api/modules/gacha'

const router = useRouter()
const username = ref('')
const password = ref('')
const inviteCode = ref('')
const loading = ref(false)

async function onRegister() {
  if (!username.value.trim() || password.value.length < 6) {
    alert('请输入用户名和至少6位密码')
    return
  }
  loading.value = true
  try {
    // 推荐码为空时传 undefined，后端按 None 处理
    const code = inviteCode.value.trim() || undefined
    await register(username.value.trim(), password.value, code)
    alert('注册成功，请登录')
    router.replace('/login')
  } catch (e) {
    alert(e.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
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
