import { createRouter, createWebHistory } from 'vue-router'
// @ts-expect-error 静态路由由 JavaScript 模块提供，项目未包含其声明文件
import staticRoutes from './routes/static'
// @ts-expect-error 动态路由由 JavaScript 模块提供，项目未包含其声明文件
import dynamicRoutes from './routes/dynamic'

// @ts-expect-error
import { getToken,getUserRole  } from '../utils/jwtAuth'


const routes = [
  ...staticRoutes,
  ...dynamicRoutes,
  // 404 兜底（修复 B-02）
  { path: '/:pathMatch(.*)*', redirect: '/404' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})


// 全局前置守卫：基于 jwtAuth 的登录态判断
router.beforeEach((to) => {
  const isLogin = !!getToken()

  // 需要登录的页面，未登录跳登录
  if (to.meta.requiresAuth && !isLogin) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

    // 管理员角色校验
  if (Array.isArray(to.meta.roles) && isLogin) {
    const role = getUserRole()
    if (!to.meta.roles.includes(role)) {
      return { path: '/403' }
    }
  }



  // 已登录访问登录页/注册页，跳首页（可选，体验更好）
  if (isLogin && (to.path === '/login' || to.path === '/register')) {
    return { path: '/' }
  }

  return true
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 一千零一夜` : '一千零一夜'
})

export default router

