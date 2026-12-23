// 简单的 JWT token 管理（独立于现有 user store）
const TOKEN_KEY = 'gqa_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function isLogin() {
  return !!getToken()
}