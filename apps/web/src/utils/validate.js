/**
 * 前端合法性校验工具（仅做体验层校验，真正校验以服务端 DTO 为准）
 */

export const isPhone = (v) => /^1[3-9]\d{9}$/.test(v)

export const isEmail = (v) =>
  /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v || '')

export const isRequired = (v) =>
  v !== undefined && v !== null && `${v}`.trim() !== ''

export const isCode = (v) => /^\d{4,8}$/.test(v || '')

// 校验结果收集器
export function createValidator() {
  const errors = {}
  const check = (field, value, rule) => {
    if (!rule(value)) errors[field] = true
    else delete errors[field]
    return !errors[field]
  }
  return {
    check,
    errors,
    isValid: () => Object.keys(errors).length === 0,
  }
}
