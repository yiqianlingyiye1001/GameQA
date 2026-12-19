// 动态路由：嵌套布局与需鉴权/角色的后台
const dynamicRoutes = [
 
  {
    path: '/admin',
    component: () => import('@/views/admin/adminPanel.vue'),
    meta: { requiresAuth: true, roles: [3], title: '后台管理' },
    children: [
      {
        path: '',
        name: 'AdminHome',
        component: () => import('@/views/admin/home_admin.vue'),
      },
      {
        path: 'adminBlog',
        name: 'AdminBlog',
        component: () => import('@/views/admin/blog_admin.vue'),
      },
    ],
  },
]

export default dynamicRoutes
