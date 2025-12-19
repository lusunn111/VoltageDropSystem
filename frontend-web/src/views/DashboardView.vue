<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import apiPython from '@/api/apiPython'
import apiDotNet from '@/api/apiDotNet'
import { ElMessage } from 'element-plus'
import { 
  DataLine, Check, User, Warning, Filter, List, Refresh 
} from '@element-plus/icons-vue'

const stats = ref({
  total_inspections: 0,
  pass_rate: 0,
  manufacturer_pass_rate: {},
  daily_trend: {},
  monthly_workload: {},
  summary_table: []
})

const loading = ref(false)
const dateRange = ref([]) // [startDate, endDate]
const filterForm = ref({
  manufacturer: '',
  inspectorId: ''
})

const manufacturerOptions = ref([])
const inspectorOptions = ref([])

const chartTrendRef = ref(null)
const chartRateRef = ref(null)
const chartWorkloadRef = ref(null)
let chartTrend = null
let chartRate = null
let chartWorkload = null

// Load filters
const loadFilters = async () => {
  try {
    const [devicesRes, inspectorsRes] = await Promise.all([
      apiDotNet.get('/Devices'),
      apiDotNet.get('/Inspectors')
    ])
    
    // Extract unique manufacturers
    const manufacturers = [...new Set(devicesRes.map(d => d.manufacturer).filter(Boolean))]
    manufacturerOptions.value = manufacturers.map(m => ({ label: m, value: m }))
    
    inspectorOptions.value = inspectorsRes.map(i => ({ label: i.name, value: i.inspectorId }))
  } catch (e) {
    console.error('Failed to load filters', e)
  }
}

const fetchStats = async () => {
  loading.value = true
  try {
    let params = { ...filterForm.value }
    // Clean empty params
    Object.keys(params).forEach(key => !params[key] && delete params[key])

    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    // Rename inspectorId to inspector_id for python backend
    if (params.inspectorId) {
      params.inspector_id = params.inspectorId
      delete params.inspectorId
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
  
  // 4. Inspector Workload Chart
  if (chartInspectorRef.value) {
    if (!chartInspector) chartInspector = echarts.init(chartInspectorRef.value)
    
    const inspectors = Object.keys(stats.value.inspector_workload || {})
    const counts = Object.values(stats.value.inspector_workload || {})
    
    chartInspector.setOption({
      title: { text: '检测员工作量排名 (Top 10)' },
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'value' },
      yAxis: { type: 'category', data: inspectors },
      series: [{
        data: counts,
        type: 'bar',
        itemStyle: { color: '#67C23A' },
        label: { show: true, position: 'right' }
      }]
    })
  }

  // 5. Failure Analysis (Pie Chart)
  if (chartFailRef.value) {
    if (!chartFail) chartFail = echarts.init(chartFailRef.value)
    
    const data = Object.entries(stats.value.model_fail_stats || {}).map(([name, value]) => ({ name, value }))
    
    chartFail.setOption({
      title: { text: '故障设备型号分析 (Top 5)', left: 'center' },
      tooltip: { trigger: 'item' },
      legend: { orient: 'vertical', left: 'left' },
      series: [{
        name: '不合格数量',
        type: 'pie',
        radius: '50%',
        data: data,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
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
  chartWorkload && chartWorkload.resize()
  chartInspector && chartInspector.resize()
  chartFail && chartFail.resize()
}

onMounted(() => {
  loadFilters()
  fetchStats()
  window.addEventListener('resize', handleResize)
})

watch(dateRange, () => {
  fetchStats()
})
</script>

<template>
  <div class="dashboard-container" v-loading="loading">
    <!-- Welcome Banner -->
    <div class="welcome-banner">
      <div class="banner-content">
        <h2>整体看板</h2>
        <p>实时监控检测业务运行状态，助力质量管理决策</p>
      </div>
    </div>

    <!-- Header Controls -->
    <el-card class="control-card" shadow="hover">
      <div class="controls">
        <div class="left-controls">
          <span class="label"><el-icon><Filter /></el-icon> 数据筛选:</span>
          
          <!-- Date Filter -->
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            class="filter-item"
            @change="fetchStats"
          />

          <!-- Manufacturer Filter -->
          <el-select 
            v-model="filterForm.manufacturer" 
            placeholder="全部厂商" 
            clearable 
            filterable
            class="filter-item"
            @change="fetchStats"
          >
            <el-option v-for="item in manufacturerOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>

          <!-- Inspector Filter -->
          <el-select 
            v-model="filterForm.inspectorId" 
            placeholder="全部检测员" 
            clearable 
            filterable
            class="filter-item"
            @change="fetchStats"
          >
            <el-option v-for="item in inspectorOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </div>
        <el-button type="primary" :icon="Refresh" @click="fetchStats" round>刷新数据</el-button>
      </div>
    </el-card>

    <!-- Key Indicators -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card blue-card">
          <div class="stat-icon"><el-icon><DataLine /></el-icon></div>
          <div class="stat-content">
            <div class="stat-label">总检测量</div>
            <div class="stat-value">{{ stats.total_inspections }} <span class="unit">次</span></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card green-card">
          <div class="stat-icon"><el-icon><Check /></el-icon></div>
          <div class="stat-content">
            <div class="stat-label">整体合格率</div>
            <div class="stat-value">{{ stats.pass_rate }} <span class="unit">%</span></div>
          </div>
        </el-card>
      </el-col>
       <el-col :span="6">
        <el-card shadow="hover" class="stat-card orange-card">
          <div class="stat-icon"><el-icon><User /></el-icon></div>
          <div class="stat-content">
            <div class="stat-label">活跃检测员</div>
            <div class="stat-value">{{ Object.keys(stats.inspector_workload || {}).length }} <span class="unit">人</span></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card red-card">
          <div class="stat-icon"><el-icon><Warning /></el-icon></div>
          <div class="stat-content">
            <div class="stat-label">故障型号数</div>
            <div class="stat-value">{{ Object.keys(stats.model_fail_stats || {}).length }} <span class="unit">个</span></div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 1: Trend & Workload -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="16">
        <el-card shadow="hover" class="chart-card">
          <div ref="chartTrendRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="chart-card">
          <div ref="chartWorkloadRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 2: Inspector & Failures -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <div ref="chartInspectorRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <div ref="chartFailRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 3: Pass Rate -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="24">
        <el-card shadow="hover" class="chart-card">
          <div ref="chartRateRef" style="height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Summary Table Row -->
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span><el-icon><List /></el-icon> 厂商统计详表 (联表查询结果)</span>
            </div>
          </template>
          <el-table :data="stats.summary_table" stripe style="width: 100%" :header-cell-style="{background:'#f5f7fa'}">
            <el-table-column prop="manufacturer" label="生产厂商" min-width="150" />
            <el-table-column prop="total_count" label="总检测数" sortable align="center" />
            <el-table-column prop="pass_count" label="合格数" sortable align="center" />
            <el-table-column prop="fail_count" label="不合格数" sortable align="center">
               <template #default="scope">
                <span :class="{'text-danger': scope.row.fail_count > 0}">{{ scope.row.fail_count }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="pass_rate" label="合格率" sortable align="center">
              <template #default="scope">
                <el-progress 
                  :percentage="scope.row.pass_rate" 
                  :status="scope.row.pass_rate >= 90 ? 'success' : 'exception'"
                  :stroke-width="15"
                  :text-inside="true"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.dashboard-container {
  padding: 0;
  background-color: #f0f2f5;
  min-height: calc(100vh - 84px); /* Adjust based on layout header */
}

/* Welcome Banner */
.welcome-banner {
  background: linear-gradient(135deg, #409EFF 0%, #3a8ee6 100%);
  color: white;
  padding: 20px 30px;
  border-radius: 0 0 8px 8px;
  margin-bottom: 20px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.banner-content h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
}
.banner-content p {
  margin: 0;
  opacity: 0.9;
  font-size: 14px;
}

.control-card {
  margin: 0 20px 20px 20px;
  border-radius: 8px;
}
.controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
}
.left-controls {
  display: flex;
  align-items: center;
  gap: 15px;
  flex-wrap: wrap;
}
.filter-item {
  width: 180px;
}
.label {
  font-size: 16px;
  font-weight: bold;
  color: #606266;
  display: flex;
  align-items: center;
  gap: 5px;
}

.mb-20 {
  margin-bottom: 20px;
  padding: 0 20px; /* Add padding to rows to match container margin */
}

/* Stat Cards */
.stat-card {
  border-radius: 8px;
  transition: all 0.3s;
  border: none;
}
.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 16px rgba(0,0,0,0.1);
}
.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 30px;
  margin-right: 20px;
  color: white;
}
.stat-content {
  flex: 1;
}
.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 5px;
}
.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}
.unit {
  font-size: 14px;
  font-weight: normal;
  color: #909399;
  margin-left: 4px;
}

/* Card Colors */
.blue-card .stat-icon { background: linear-gradient(135deg, #36d1dc, #5b86e5); }
.green-card .stat-icon { background: linear-gradient(135deg, #42e695, #3bb2b8); }
.orange-card .stat-icon { background: linear-gradient(135deg, #f09819, #edde5d); }
.red-card .stat-icon { background: linear-gradient(135deg, #ff416c, #ff4b2b); }

.chart-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  align-items: center;
  font-weight: bold;
  font-size: 16px;
}
.card-header .el-icon {
  margin-right: 8px;
}

.text-danger {
  color: #F56C6C;
  font-weight: bold;
}
</style>
