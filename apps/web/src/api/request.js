/**
 * 统一请求层（axios 实例 + 拦截器）
 * - token 来自 jwtAuth（localStorage: gqa_token）
 * - 请求拦截器注入 Authorization（Bearer token）
 * - 401 清 token 并跳登录
 */
import axios from 'axios'
import { getToken, clearToken } from '@/utils/jwtAuth'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || 'http://localhost:80/api',
  timeout: 10000,
})

// 请求拦截器：注入 JWT token + trace id
service.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    if (!config.headers['X-Trace-Id'] && crypto?.randomUUID) {
      config.headers['X-Trace-Id'] = crypto.randomUUID()
    }
    return config
  },
  (err) => Promise.reject(err),
)

function redirectLogin() {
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
    // 401：清 token 并跳登录（新后端单 token，无 refresh 轮换）
    if (status === 401) {
      clearToken()
      redirectLogin()
    }
    return Promise.reject(error)
  },
)

export default service