/**
 * 统一请求层（axios 实例 + 拦截器）
 * - baseURL 走 import.meta.env.VITE_API_BASE，默认 /api（由 vite proxy 转发到后端 3000）
 * - 请求拦截器注入 Authorization（access token）与 X-Trace-Id
 * - 响应拦截器拆壳：后端统一 { code:0, msg, data }，成功直接返回 data
 * - 401 自动用 refreshToken 续期（双令牌轮换），续期失败则登出跳登录
 */
import axios from 'axios'
import { useUserStore } from '@/stores/user'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '/api',
  timeout: 10000,
})

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    const user = useUserStore()
    if (user.accessToken) {
      config.headers.Authorization = `Bearer ${user.accessToken}`
    }
    if (!config.headers['X-Trace-Id'] && crypto?.randomUUID) {
      config.headers['X-Trace-Id'] = crypto.randomUUID()
    }
    return config
  },
  (err) => Promise.reject(err),
)

// 401 续期相关状态
let isRefreshing = false
let subscribers = []

function subscribeTokenRefresh(cb) {
  subscribers.push(cb)
}
function onRefreshed() {
  subscribers.forEach((cb) => cb())
  subscribers = []
}


function clearAuth() {
  accessToken.value = ''
  refreshToken.value = ''
  user.value = null
  storage.clear()
}
function logout() {
  authApi.logout().catch(() => { })
  clearAuth()
}


async function redirectLogin() {
  // 不在请求层动态 import 路由（避免与 main.js 的静态引入冲突、触发打包告警），
  // 直接用 location 跳转，强制刷新到登录页即可。
  const redirect = window.location.pathname + window.location.search
  const target =
    redirect && redirect !== '/login'
      ? `/login?redirect=${encodeURIComponent(redirect)}`
      : '/login'
  window.location.replace(target)
}


// 响应拦截器
service.interceptors.response.use(
  (response) => {
    const body = response.data
    // 统一响应格式：{ code, msg, data }
    if (body && typeof body === 'object' && 'code' in body) {
      if (body.code === 0) return body.data
      const err = new Error(body.msg || '请求失败')
      err.code = body.code
      err.body = body
      return Promise.reject(err)
    }
    return body
  },
  async (error) => {
    const status = error.response?.status
    const original = error.config

    if (status === 401 && original && !original._retry) {
      original._retry = true
      const user = useUserStore()

      if (!user.refreshToken) {
        // 将clear与logout解耦
        user.clearAuth();
        await redirectLogin()
        return Promise.reject(error)
      }

      if (!isRefreshing) {
        isRefreshing = true
        try {
          await user.refresh()
          isRefreshing = false
          onRefreshed()
        } catch (e) {
          isRefreshing = false
          subscribers = []
          user.clearAuth()
          await redirectLogin()
          return Promise.reject(e)
        }
      }

      return new Promise((resolve) => {
        subscribeTokenRefresh(() => {
          original.headers.Authorization = `Bearer ${user.accessToken}`
          resolve(service(original))
        })
      })
    }

    return Promise.reject(error)
  },
)

export default service
