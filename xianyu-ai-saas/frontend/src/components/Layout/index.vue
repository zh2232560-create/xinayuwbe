<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo">
        <el-icon :size="28" color="#409eff"><ChatDotSquare /></el-icon>
        <span v-show="!isCollapse" class="logo-text">闲鱼智能客服</span>
      </div>
      <el-menu
        :default-active="route.path"
        :collapse="isCollapse"
        :router="true"
        background-color="#001529"
        text-color="#ffffffad"
        active-text-color="#fff"
      >
        <SidebarMenu :menus="menus" />
      </el-menu>
    </el-aside>

    <el-container>
      <!-- 顶部栏 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="isCollapse = !isCollapse" :size="20">
            <Fold v-if="!isCollapse" /><Expand v-else />
          </el-icon>
          <el-breadcrumb>
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="route.meta.title">{{ route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" icon="UserFilled" />
              <span class="username">{{ userStore.userInfo?.email || '用户' }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="tenant">租户信息</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 主体 -->
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/modules/user'
import SidebarMenu from './SidebarMenu.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapse = ref(false)

const menus = [
  { path: '/dashboard', name: '工作台', icon: 'Odometer' },
  {
    name: '商品管理', icon: 'Goods', children: [
      { path: '/product/list', name: '商品列表' },
      { path: '/product/add', name: '添加商品' },
      { path: '/product/batch', name: '批量上架' },
    ],
  },
  {
    name: '智能回复', icon: 'ChatDotSquare', children: [
      { path: '/chat/list', name: '会话列表' },
      { path: '/chat/quick-reply', name: '快捷回复' },
      { path: '/chat/auto-reply', name: '自动回复' },
    ],
  },
  {
    name: '智能发货', icon: 'Van', children: [
      { path: '/delivery/orders', name: '订单列表' },
      { path: '/delivery/rule', name: '发货规则' },
      { path: '/delivery/batch', name: '批量发货' },
    ],
  },
  {
    name: '系统设置', icon: 'Setting', children: [
      { path: '/settings/account', name: '闲鱼账号' },
      { path: '/settings/ai', name: 'AI配置' },
      { path: '/settings/notification', name: '通知设置' },
    ],
  },
]

function handleCommand(command) {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout-container { height: 100vh; }
.layout-aside { background: #001529; overflow-y: auto; }
.logo {
  height: 60px; display: flex; align-items: center;
  justify-content: center; gap: 8px; border-bottom: 1px solid rgba(255,255,255,0.1);
}
.logo-text { color: #fff; font-size: 16px; font-weight: bold; white-space: nowrap; }
.layout-header {
  display: flex; align-items: center; justify-content: space-between;
  background: #fff; border-bottom: 1px solid #eee; padding: 0 20px; height: 60px;
}
.header-left { display: flex; align-items: center; gap: 16px; }
.collapse-btn { cursor: pointer; }
.header-right { display: flex; align-items: center; }
.user-info { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.username { font-size: 14px; }
.layout-main { background: #f5f7fa; padding: 20px; }
</style>