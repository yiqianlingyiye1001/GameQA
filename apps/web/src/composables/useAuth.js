import { computed } from 'vue'
import { useUserStore } from '@/stores/user'

// 角色 -> 权限码（仅用于前端 UI 展示优化，服务端 RBAC 为唯一信任源）
const ROLE_PERMS = {
  1: [], // 游客
  2: ['article:add', 'article:update', 'comment:audit'], // 编辑
  3: [
    'article:add',
    'article:update',
    'article:delete',
    'comment:audit',
    'category:add',
    'category:update',
    'category:delete',
    'user:list',
    'user:role:update',
  ], // 管理员
}

export function useAuth() {
  const user = useUserStore()
  const permissions = computed(() => ROLE_PERMS[user.roleId] || [])

  function hasPermission(code) {
    if (!code) return true
    return permissions.value.includes(code)
  }

  return { user, permissions, hasPermission }
}
