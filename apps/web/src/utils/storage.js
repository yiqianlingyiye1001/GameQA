/**
 * 带命名空间 + JSON 序列化的本地存储封装。
 * 仅清理本项目（soj: 前缀）的键，避免误清其他数据。
 */

const PREFIX = 'soj:'

function read(key) {
  try {
    const raw = localStorage.getItem(PREFIX + key)
    return raw == null ? null : JSON.parse(raw)
  } catch {
    return null
  }
}

function write(key, val) {
  try {
    localStorage.setItem(PREFIX + key, JSON.stringify(val))
  } catch {
    /* 忽略写入异常（隐私模式 / 配额） */
  }
}

export const storage = {
  get: (key, fallback = null) => {
    const v = read(key)
    return v == null ? fallback : v
  },
  set: (key, val) => write(key, val),
  remove: (key) => localStorage.removeItem(PREFIX + key),
  // 仅清除本项目命名空间下的键，不触碰其他
  clear: () => {
    const keys = []
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i)
      if (k && k.startsWith(PREFIX)) keys.push(k)
    }
    keys.forEach((k) => localStorage.removeItem(k))
  },
}
