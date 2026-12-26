const dynamicRoutes = [
  {
    path: '/admin',
    component: () => import('@/views/admin/adminPanel.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '后台管理' },
    children: [
      {
        path: '',
        name: 'AdminHome',
        component: () => import('@/views/admin/home_admin.vue'),
      },
      {
        path: 'test',
        name: 'AdminTest',
        component: () => import('@/views/Test.vue'),
        meta: { title: '测试管理' },
      },
    ],
  },
]

export default dynamicRoutes