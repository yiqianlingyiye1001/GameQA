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

// 从 JWT payload 解析角色（'admin' / 'user'）
export function getUserRole() {
  const token = getToken()
  if (!token) return ''
  try {
    // JWT 三段式：header.payload.signature，取中间那段解码
    const payload = token.split('.')[1]
    // base64url → base64 → 字符串
    const json = decodeURIComponent(atob(payload.replace(/-/g, '+').replace(/_/g, '/')))
    const obj = JSON.parse(json)
    return obj.role || ''
  } catch {
    return ''
  }
}