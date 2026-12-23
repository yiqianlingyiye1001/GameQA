import { createRouter, createWebHistory } from 'vue-router'
// @ts-expect-error 用户 Store 由 JavaScript 模块提供，项目未包含其声明文件
import { useUserStore } from '../stores/user'
// @ts-expect-error 静态路由由 JavaScript 模块提供，项目未包含其声明文件
import staticRoutes from './routes/static'
// @ts-expect-error 动态路由由 JavaScript 模块提供，项目未包含其声明文件
import dynamicRoutes from './routes/dynamic'

const routes = [
  ...staticRoutes,
  ...dynamicRoutes,
  // 404 兜底（修复 B-02）
  { path: '/:pathMatch(.*)*', redirect: '/404' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  // 路由切换回到顶部（修复 B-18）
  scrollBehavior: () => ({ top: 0 }),
})

// 全局前置守卫：鉴权 + 角色 + 静默刷新（修复 B-01）
router.beforeEach(async (to) => {
  const user = useUserStore()

  if (to.meta.requiresAuth) {
    // token 缺失或即将过期 → 尝试用 refreshToken 续期
    if (!user.isLogin || user.isExpired) {
      const refreshed = await user.tryRefresh()
      if (!refreshed || !user.isLogin) {
        return { path: '/login', query: { redirect: to.fullPath } }
      }
    }
    // 角色校验（前端仅 UI 优化，服务端 RBAC 为唯一信任源）
    if (Array.isArray(to.meta.roles) && !to.meta.roles.includes(user.roleId)) {
      return { path: '/403' }
    }
  }
  return true
})

// 动态标题（修复 B-19）
router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 一千零一夜` : '一千零一夜'
})

export default router


// const router = createRouter({
//   history: createWebHistory(import.meta.env.BASE_URL),
//   routes: [],
// })
