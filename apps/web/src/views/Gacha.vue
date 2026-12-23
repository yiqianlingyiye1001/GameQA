<template>
  <div class="gacha-page">
    <h1>命运纠缠</h1>

    <!-- 未登录：登录/注册 -->
    <div v-if="!loggedIn" class="auth-box">
      <input v-model="username" placeholder="用户名" />
      <input v-model="password" type="password" placeholder="密码" @keyup.enter="doLogin" />
      <div class="btn-row">
        <button @click="doLogin">登录</button>
        <button @click="doRegister">注册</button>
      </div>
      <p v-if="msg" class="msg">{{ msg }}</p>
    </div>

    <!-- 已登录：抽卡 -->
    <div v-else class="draw-box">
      <p class="welcome">欢迎，{{ username }} <button @click="doLogout">退出</button></p>

      <!-- 卡池选择 -->
      <div class="pool-row">
        <label>
          <input type="radio" value="character" v-model="poolId" /> 角色池
        </label>
        <label>
          <input type="radio" value="weapon" v-model="poolId" /> 武器池
        </label>
        <label>
          <input type="radio" value="standard" v-model="poolId" /> 常驻池
        </label>
      </div>

      <div class="btn-row">
        <button @click="doDraw(1)" :disabled="drawing">单抽</button>
        <button @click="doDraw(10)" :disabled="drawing">十连</button>
      </div>
      <p v-if="msg" class="msg">{{ msg }}</p>

      <!-- 抽卡结果 -->
      <div v-if="result" class="result-box">
        <h3>抽卡结果</h3>
        <ul class="result-list">
          <li v-for="(r, i) in result.results" :key="i" :class="'star-' + r.star">
            {{ r.star }}★ {{ r.name }} {{ r.is_up ? '(UP)' : '' }}
          </li>
        </ul>
        <p class="pity">
          5★保底: {{ result.pity5 }}/90 &nbsp;|&nbsp; 4★保底: {{ result.pity4 }}/10
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { draw, login, register } from '@/api/modules/gacha'
import { getToken, setToken, clearToken } from '@/utils/jwtAuth'

const username = ref('')
const password = ref('')
const poolId = ref('character')
const msg = ref('')
const result = ref(null)
const loggedIn = ref(!!getToken())
const drawing = ref(false)

async function doLogin() {
  try {
    const data = await login(username.value, password.value)
    setToken(data.token)
    loggedIn.value = true
    msg.value = ''
  } catch (e) {
    msg.value = e.response?.data?.detail || '登录失败'
  }
}

async function doRegister() {
  try {
    await register(username.value, password.value)
    msg.value = '注册成功，正在登录...'
    await doLogin()
  } catch (e) {
    msg.value = e.response?.data?.detail || '注册失败'
  }
}

async function doDraw(times) {
  drawing.value = true
  msg.value = ''
  try {
    result.value = await draw(poolId.value, times)
  } catch (e) {
    msg.value = e.response?.data?.detail || '抽卡失败'
  } finally {
    drawing.value = false
  }
}

function doLogout() {
  clearToken()
  loggedIn.value = false
  result.value = null
  username.value = ''
  password.value = ''
}
</script>

<style scoped>
.gacha-page {
  max-width: 600px;
  margin: 40px auto;
  padding: 20px;
  font-family: sans-serif;
}

.auth-box,
.draw-box {
  background: #1e1e2f;
  color: #eee;
  padding: 24px;
  border-radius: 12px;
}

input {
  display: block;
  width: 100%;
  padding: 10px;
  margin: 8px 0;
  border-radius: 6px;
  border: 1px solid #444;
  background: #12121c;
  color: #eee;
}

.btn-row {
  display: flex;
  gap: 10px;
  margin: 12px 0;
}

button {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 6px;
  background: #6c5ce7;
  color: #fff;
  cursor: pointer;
}

button:disabled {
  background: #444;
  cursor: not-allowed;
}

.welcome {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.welcome button {
  flex: none;
  background: #e74c3c;
}

.pool-row {
  margin: 16px 0;
  display: flex;
  gap: 16px;
}

.pool-row label {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
}

.msg {
  color: #ff7675;
  margin-top: 8px;
}

.result-box {
  margin-top: 16px;
}

.result-list {
  list-style: none;
  padding: 0;
}

.result-list li {
  padding: 8px 12px;
  margin: 4px 0;
  border-radius: 6px;
  background: #2d2d3f;
}

.star-3 {
  border-left: 4px solid #636e72;
}

.star-4 {
  border-left: 4px solid #a29bfe;
}

.star-5 {
  border-left: 4px solid #fdcb6e;
  font-weight: bold;
}

.pity {
  color: #b2bec3;
  margin-top: 8px;
}
</style>