<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import apiPython from '@/api/apiPython'
import { ElMessage } from 'element-plus'

const stats = ref({
  total_inspections: 0,
  pass_rate: 0,
  manufacturer_pass_rate: {},
  daily_trend: {},
  monthly_workload: {}
})

const loading = ref(false)
const dateRange = ref([]) // [startDate, endDate]

const chartTrendRef = ref(null)
const chartRateRef = ref(null)
const chartWorkloadRef = ref(null)
let chartTrend = null
let chartRate = null
let chartWorkload = null

const fetchStats = async () => {
  loading.value = true
  try {
    let params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }

    const res = await apiPython.get('/stats/dashboard', { params })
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
  
  // 1. Daily Trend Chart
  if (chartTrendRef.value) {
    if (!chartTrend) chartTrend = echarts.init(chartTrendRef.value)
    
    const dates = Object.keys(stats.value.daily_trend)
    const counts = Object.values(stats.value.daily_trend)
    
    chartTrend.setOption({
      title: { text: '每日检测量趋势' },
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'category', data: dates },
      yAxis: { type: 'value' },
      series: [{ 
        data: counts, 
        type: 'line', 
        smooth: true,
        areaStyle: { opacity: 0.3 },
        itemStyle: { color: '#409EFF' }
      }]
    })
  }
  
  // 2. Manufacturer Pass Rate Chart
  if (chartRateRef.value) {
    if (!chartRate) chartRate = echarts.init(chartRateRef.value)
    
    const manufacturers = Object.keys(stats.value.manufacturer_pass_rate)
    const rates = Object.values(stats.value.manufacturer_pass_rate)
    
    chartRate.setOption({
      title: { text: '厂商合格率 (%)' },
      tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'category', data: manufacturers, axisLabel: { interval: 0, rotate: 30 } },
      yAxis: { type: 'value', max: 100 },
      series: [{ 
        data: rates, 
        type: 'bar',
        label: { show: true, position: 'top', formatter: '{c}%' },
        itemStyle: {
          color: (params) => {
            return params.value < 90 ? '#E6A23C' : '#67C23A'
          }
        }
      }]
    })
  }

  // 3. Monthly Workload Chart
  if (chartWorkloadRef.value) {
    if (!chartWorkload) chartWorkload = echarts.init(chartWorkloadRef.value)

    const months = Object.keys(stats.value.monthly_workload)
    const workloads = Object.values(stats.value.monthly_workload)

    chartWorkload.setOption({
      title: { text: '月度检测工作量' },
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'category', data: months },
      yAxis: { type: 'value' },
      series: [{
        data: workloads,
        type: 'bar',
        itemStyle: { color: '#909399' }
      }]
    })
  }
}

// Window resize handler
const handleResize = () => {
  chartTrend && chartTrend.resize()
  chartRate && chartRate.resize()
  chartWorkload && chartWorkload.resize()
}

onMounted(() => {
  fetchStats()
  window.addEventListener('resize', handleResize)
})

watch(dateRange, () => {
  fetchStats()
})
</script>

<template>
  <div class="dashboard-container" v-loading="loading">
    <!-- Header Controls -->
    <el-card class="control-card" shadow="never">
      <div class="controls">
        <div class="left">
          <span class="label">统计概览</span>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="margin-left: 20px; width: 300px;"
            @change="fetchStats"
          />
        </div>
        <el-button type="primary" @click="fetchStats">刷新数据</el-button>
      </div>
    </el-card>

    <!-- Key Indicators -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="12">
        <el-card shadow="hover" class="stat-card">
          <template #header>
            <div class="card-header">
              <span>总检测量 (筛选范围内)</span>
              <el-tag type="info">Total</el-tag>
            </div>
          </template>
          <div class="stat-value">{{ stats.total_inspections }} <span class="unit">次</span></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="stat-card">
          <template #header>
            <div class="card-header">
              <span>整体合格率</span>
              <el-tag :type="stats.pass_rate >= 90 ? 'success' : 'warning'">Rate</el-tag>
            </div>
          </template>
          <div class="stat-value" :class="{'text-warning': stats.pass_rate < 90}">
            {{ stats.pass_rate }} <span class="unit">%</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 1 -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="16">
        <el-card shadow="hover">
          <div ref="chartTrendRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div ref="chartWorkloadRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 2 -->
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card shadow="hover">
          <div ref="chartRateRef" style="height: 400px;"></div>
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
  color: #303133;
}
.mb-20 {
  margin-bottom: 20px;
}
.stat-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.stat-value {
  font-size: 36px;
  font-weight: bold;
  color: #409EFF;
  text-align: center;
  padding: 10px 0;
}
.stat-value .unit {
  font-size: 16px;
  color: #909399;
  font-weight: normal;
}
.text-warning {
  color: #E6A23C;
}
</style>
