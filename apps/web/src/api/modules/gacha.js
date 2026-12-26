import request from '@/api/request'

// 抽卡：需要登录（后端 JWT 鉴权）
export const draw = (poolId, times = 1) =>
  request.post('/gacha/draw', { pool_id: poolId, times })

// 注册：inviteCode 可选
export const register = (username, password, inviteCode) =>
  request.post('/auth/register', {
    username,
    password,
    invite_code: inviteCode,   // 没有时传 undefined，后端按 None 处理
  })

// 登录：返回 { ok, token }
export const login = (username, password) =>
  request.post('/auth/login', { username, password })