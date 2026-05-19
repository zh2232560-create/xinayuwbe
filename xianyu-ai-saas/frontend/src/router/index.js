import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/modules/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login/index.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/',
    component: () => import('@/components/Layout/index.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard/index.vue'),
        meta: { title: '工作台', icon: 'Odometer' },
      },
      {
        path: 'product',
        name: 'Product',
        redirect: '/product/list',
        children: [
          { path: 'list', name: 'ProductList', component: () => import('@/views/Product/ProductList.vue'), meta: { title: '商品列表' } },
          { path: 'add', name: 'ProductAdd', component: () => import('@/views/Product/ProductAdd.vue'), meta: { title: '添加商品' } },
          { path: 'edit/:id', name: 'ProductEdit', component: () => import('@/views/Product/ProductEdit.vue'), meta: { title: '编辑商品' } },
          { path: 'batch', name: 'BatchUpload', component: () => import('@/views/Product/BatchUpload.vue'), meta: { title: '批量上架' } },
          { path: 'template', name: 'ProductTemplate', component: () => import('@/views/Product/Template.vue'), meta: { title: '商品模板' } },
        ],
        meta: { title: '商品管理', icon: 'Goods' },
      },
      {
        path: 'chat',
        name: 'Chat',
        redirect: '/chat/list',
        children: [
          { path: 'list', name: 'ChatList', component: () => import('@/views/Chat/ChatList.vue'), meta: { title: '会话列表' } },
          { path: 'window/:id', name: 'ChatWindow', component: () => import('@/views/Chat/ChatWindow.vue'), meta: { title: '聊天窗口' } },
          { path: 'quick-reply', name: 'QuickReply', component: () => import('@/views/Chat/QuickReply.vue'), meta: { title: '快捷回复' } },
          { path: 'auto-reply', name: 'AutoReply', component: () => import('@/views/Chat/AutoReply.vue'), meta: { title: '自动回复规则' } },
          { path: 'history', name: 'ChatHistory', component: () => import('@/views/Chat/ChatHistory.vue'), meta: { title: '聊天记录' } },
        ],
        meta: { title: '智能回复', icon: 'ChatDotSquare' },
      },
      {
        path: 'delivery',
        name: 'Delivery',
        redirect: '/delivery/orders',
        children: [
          { path: 'orders', name: 'OrderList', component: () => import('@/views/Delivery/OrderList.vue'), meta: { title: '订单列表' } },
          { path: 'rule', name: 'DeliveryRule', component: () => import('@/views/Delivery/DeliveryRule.vue'), meta: { title: '发货规则' } },
          { path: 'logistics', name: 'LogisticsTrack', component: () => import('@/views/Delivery/LogisticsTrack.vue'), meta: { title: '物流追踪' } },
          { path: 'batch', name: 'BatchDelivery', component: () => import('@/views/Delivery/BatchDelivery.vue'), meta: { title: '批量发货' } },
        ],
        meta: { title: '智能发货', icon: 'Van' },
      },
      {
        path: 'settings',
        name: 'Settings',
        redirect: '/settings/account',
        children: [
          { path: 'account', name: 'AccountSettings', component: () => import('@/views/Settings/Account.vue'), meta: { title: '闲鱼账号' } },
          { path: 'ai', name: 'AIConfig', component: () => import('@/views/Settings/AIConfig.vue'), meta: { title: 'AI配置' } },
          { path: 'notification', name: 'NotificationSettings', component: () => import('@/views/Settings/Notification.vue'), meta: { title: '通知设置' } },
        ],
        meta: { title: '系统设置', icon: 'Setting' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (to.meta.requiresAuth !== false && !userStore.token) {
    next('/login')
  } else {
    next()
  }
})

export default router