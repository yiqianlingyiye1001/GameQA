import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/modules/auth'
import { storage } from '@/utils/storage'

// 解码 JWT 得到 exp（秒），用于前端过期判断（服务端为唯一信任源）
function decodeExp(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    return payload.exp ? payload.exp * 1000 : 0
  } catch {
    return 0
  }
}

// 后端角色：1 游客 / 2 编辑 / 3 管理员
const ADMIN_ROLE = 3

export const useUserStore = defineStore('user', () => {
  // 获取双token
  const accessToken = ref(storage.get('accessToken', ''))
  const refreshToken = ref(storage.get('refreshToken', ''))
  const user = ref(storage.get('user', null)) // { user_id, username, role_id }

  const isLogin = computed(() => !!accessToken.value)
  const tokenExpiresAt = computed(() =>
    accessToken.value ? decodeExp(accessToken.value) : 0,
  )
  
  // 提前 5s 视为过期，避免临界请求失败
  const isExpired = computed(() =>
    tokenExpiresAt.value ? Date.now() >= tokenExpiresAt.value - 5000 : false,
  )

  const userId = computed(() => user.value?.user_id ?? '')
  const username = computed(() => user.value?.username ?? '')
  const roleId = computed(() => user.value?.role_id ?? 0)
  const isAdmin = computed(() => roleId.value === ADMIN_ROLE)

  function persist() {
    storage.set('accessToken', accessToken.value)
    storage.set('refreshToken', refreshToken.value)
    storage.set('user', user.value)
  }

  function setAuth({ access, refresh, user: u }) {
    accessToken.value = access
    refreshToken.value = refresh
    user.value = u
    persist()
  }

  // 账密登录
  async function login(username_, password_) {
    const data = await authApi.login(username_, password_)
    setAuth(data)
    return data
  }

  // 短信注册/登录：先用手机号获取验证码（后端建号并返回初始密码），再用 手机号+验证码 登录
  async function registerBySms(phone, code) {
    await authApi.sendSmsCode(phone) // 触发建号
    const data = await authApi.login(phone, code)
    setAuth(data)
    return data
  }

  async function sendSms(phone) {
    return authApi.sendSmsCode(phone)
  }

  // 双令牌刷新
  async function refresh() {
    const data = await authApi.refreshToken(refreshToken.value)
    accessToken.value = data.access
    refreshToken.value = data.refresh
    // 重新设置双令牌
    persist()
    return data
  }

  // 路由守卫/静默刷新用：成功返回 true，失败登出返回 false
  async function tryRefresh() {
    if (!refreshToken.value) return false
    try {
      await refresh()
      return true
    } catch {
      logout()
      return false
    }
  }

  // 防止并发 401 反复触发登出请求（递归/重入保护）
  let isLoggingOut = false
  async function logout() {
    // 关键：必须在登出请求“真正发出（携带 token）”之后，再清理本地状态。
    // axios 请求拦截器是微任务，会在 logout() 同步代码跑完后才执行；
    // 若先清空 accessToken，拦截器读到空值 → 请求不带 Authorization → 必 401。
    if (!isLoggingOut) {
      isLoggingOut = true
      try {
        await authApi.logout() // 等待期间 token 仍有效，拦截器会正确附带
      } catch {
        // 服务端通知失败也无妨，本地照常清理
      } finally {
        isLoggingOut = false
      }
    }
    accessToken.value = ''
    refreshToken.value = ''
    user.value = null
    storage.clear()
  }

  return {
    accessToken,
    refreshToken,
    user,
    isLogin,
    isExpired,
    userId,
    username,
    roleId,
    isAdmin,
    login,
    registerBySms,
    sendSms,
    refresh,
    tryRefresh,
    logout,
    setAuth,
  }
})
