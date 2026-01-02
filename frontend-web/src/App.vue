<script setup>
import { RouterView } from 'vue-router'
</script>

<template>
  <RouterView />
</template>

<style>
:root {
  --el-color-primary: #8B0012;
  --el-color-primary-light-3: #ae4d59;
  --el-color-primary-light-5: #c58089;
  --el-color-primary-light-7: #dbb3b8;
  --el-color-primary-light-8: #e8ccd0;
  --el-color-primary-light-9: #f3e6e7;
  --el-color-primary-dark-2: #6f000e;
}

html, body {
  margin: 0;
  padding: 0;
  height: 100%;
  width: 100%;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}
#app {
  height: 100%;
  width: 100%;
}
</style>
