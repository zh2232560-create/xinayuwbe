<template>
  <template v-for="menu in menus" :key="menu.path || menu.name">
    <!-- 有子菜单 -->
    <el-sub-menu v-if="menu.children" :index="menu.path || menu.name">
      <template #title>
        <el-icon v-if="menu.icon"><component :is="menu.icon" /></el-icon>
        <span>{{ menu.name }}</span>
      </template>
      <SidebarMenu :menus="menu.children" />
    </el-sub-menu>
    <!-- 无子菜单 -->
    <el-menu-item v-else :index="menu.path">
      <el-icon v-if="menu.icon"><component :is="menu.icon" /></el-icon>
      <template #title>{{ menu.name }}</template>
    </el-menu-item>
  </template>
</template>

<script setup>
defineProps({ menus: { type: Array, required: true } })
</script>