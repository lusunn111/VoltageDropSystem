<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import apiPython from '@/api/apiPython'
import { ElMessage } from 'element-plus'

const stats = ref({
  total_inspections_this_month: 0,
  manufacturer_pass_rate: {},
  daily_trend: {}
})

const loading = ref(false)
const chartTrendRef = ref(null)
const chartRateRef = ref(null)
let chartTrend = null
let chartRate = null

const fetchStats = async () => {
  loading.value = true
  try {
    const res = await apiPython.get('/stats/dashboard')
    stats.value = res
    updateCharts()
  } catch (error) {
    ElMessage.error('获取统计数据失败，请确保Python服务已启动')
    console.error(error)
  } finally {
    loading.value = false
  }
}

const updateCharts = async () => {
  await nextTick()
  
  // Trend Chart
  if (chartTrendRef.value) {
    if (!chartTrend) chartTrend = echarts.init(chartTrendRef.value)
    
    const dates = Object.keys(stats.value.daily_trend)
    const counts = Object.values(stats.value.daily_trend)
    
    chartTrend.setOption({
      title: { text: '每日检测趋势 (近7天)' },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: dates },
      yAxis: { type: 'value' },
      series: [{ data: counts, type: 'line', smooth: true }]
    })
  }
  
  // Rate Chart
  if (chartRateRef.value) {
    if (!chartRate) chartRate = echarts.init(chartRateRef.value)
    
    const manufacturers = Object.keys(stats.value.manufacturer_pass_rate)
    const rates = Object.values(stats.value.manufacturer_pass_rate)
    
    chartRate.setOption({
      title: { text: '厂商合格率 (%)' },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: manufacturers, axisLabel: { interval: 0, rotate: 30 } },
      yAxis: { type: 'value', max: 100 },
      series: [{ 
        data: rates, 
        type: 'bar',
        itemStyle: {
          color: (params) => {
            return params.value < 90 ? '#E6A23C' : '#67C23A'
          }
        }
      }]
    })
  }
}

// Window resize handler
const handleResize = () => {
  chartTrend && chartTrend.resize()
  chartRate && chartRate.resize()
}

onMounted(() => {
  fetchStats()
  window.addEventListener('resize', handleResize)
})
</script>

<template>
  <div class="dashboard-container" v-loading="loading">
    <!-- Header Controls (Visual only for now as backend doesn't support params) -->
    <el-card class="control-card">
      <div class="controls">
        <span class="label">统计概览</span>
        <el-button type="primary" @click="fetchStats">刷新数据</el-button>
      </div>
    </el-card>

    <!-- Key Indicators -->
    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>本月检测总量</span>
            </div>
          </template>
          <div class="stat-value">{{ stats.total_inspections_this_month }}</div>
        </el-card>
      </el-col>
      <!-- Placeholder for another stat if needed -->
    </el-row>

    <!-- Charts -->
    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <el-card shadow="hover">
          <div ref="chartTrendRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <div ref="chartRateRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.dashboard-container {
  padding: 0;
}
.control-card {
  margin-bottom: 20px;
}
.controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.label {
  font-size: 18px;
  font-weight: bold;
}
.mt-20 {
  margin-top: 20px;
}
.stat-value {
  font-size: 36px;
  font-weight: bold;
  color: #409EFF;
  text-align: center;
  padding: 10px 0;
}
</style>
