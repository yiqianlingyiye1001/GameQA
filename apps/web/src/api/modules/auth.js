import request from '@/api/request'

// 账密登录：返回 { access, refresh, user:{user_id,username,role_id} }
export const login = (username, password) =>
  request.post('/auth/login', { username, password })

// 短信注册/登录：返回 { code, insertId }（开发态直接回显 code 作为初始密码）
export const sendSmsCode = (phone) =>
  request.post('/auth/login/getShortMs', { phone })

// 双令牌刷新：返回 { access, refresh }
export const refreshToken = (refreshToken) =>
  request.post('/auth/refresh', { refreshToken })

// 退出登录（需鉴权）
export const logout = () => request.post('/auth/logout')

// 获取当前用户登录设备列表（需鉴权）
export const getSessions = () => request.get('/auth/sessions')

// 踢掉指定设备（需鉴权）
export const revokeSession = (jti) => request.delete(`/auth/sessions/${jti}`)
