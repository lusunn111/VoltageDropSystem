<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

const activeTab = ref('device')

const handleTabClick = (tab) => {
  router.push(`/input/${tab.paneName}`)
}

const updateActiveTab = () => {
  const path = route.path
  const parts = path.split('/')
  if (parts.length > 2 && parts[1] === 'input') {
    activeTab.value = parts[2]
  }
}

watch(() => route.path, updateActiveTab)
onMounted(updateActiveTab)
</script>

<template>
  <div class="input-layout-container">
    <el-card class="tab-card" :body-style="{ padding: '10px 20px' }">
      <el-tabs v-model="activeTab" @tab-click="handleTabClick">
        <el-tab-pane label="设备录入" name="device"></el-tab-pane>
        <el-tab-pane label="检测员录入" name="inspector"></el-tab-pane>
        <el-tab-pane label="测试标准录入" name="standard"></el-tab-pane>
        <el-tab-pane label="实验信息录入" name="experiment"></el-tab-pane>
        <el-tab-pane label="实验结果录入" name="result"></el-tab-pane>
      </el-tabs>
    </el-card>
    
    <div class="content-area">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </div>
  </div>
</template>

<style scoped>
.input-layout-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.tab-card {
  margin-bottom: 0;
}
.content-area {
  min-height: 500px;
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
