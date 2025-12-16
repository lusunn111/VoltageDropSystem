<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<template>
  <el-container class="manage-layout-container">
    <el-aside width="200px" class="manage-aside">
      <el-menu 
        :default-active="activeMenu" 
        router 
        class="manage-menu"
      >
        <el-menu-item index="/manage/device">
          <span>设备管理</span>
        </el-menu-item>
        <el-menu-item index="/manage/inspector">
          <span>人员管理</span>
        </el-menu-item>
        <el-menu-item index="/manage/standard">
          <span>标准管理</span>
        </el-menu-item>
        <el-menu-item index="/manage/experiment">
          <span>实验管理</span>
        </el-menu-item>
        <el-menu-item index="/manage/result">
          <span>结果管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-main class="manage-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </el-main>
  </el-container>
</template>

<style scoped>
.manage-layout-container {
  background-color: white;
  min-height: calc(100vh - 100px); /* Adjust based on header height + padding */
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.manage-aside {
  border-right: 1px solid #dcdfe6;
}

.manage-menu {
  border-right: none;
}

.manage-main {
  padding: 20px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
