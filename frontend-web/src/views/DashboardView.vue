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
const dateRange = ref([]) // Trend
const trendGranularity = ref('day') // New: Trend Granularity
const dateRangeInspector = ref([]) // Inspector
const dateRangeRate = ref([]) // Rate
const filterForm = ref({
  manufacturer: '', // Rate (used as dummy for now, replaced by dateRangeRate in logic if needed, or both)
  inspectorId: '', // Inspector (replaced by dateRangeInspector)
  inspectorIdWorkload: '', // Workload
  manufacturerFail: '' // Fail
})

const manufacturerOptions = ref([])
const inspectorOptions = ref([])

const chartTrendRef = ref(null)
const chartRateRef = ref(null)
const chartWorkloadRef = ref(null)
const chartInspectorRef = ref(null)
const chartFailRef = ref(null)
const chartInspectorManRef = ref(null)
const chartInspectorProdRef = ref(null)

let chartTrend = null
let chartRate = null
let chartWorkload = null
let chartInspector = null
let chartFail = null
let chartInspectorMan = null
let chartInspectorProd = null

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
  // Fetch Overall KPIs (using global endpoint without params for now, or create specific KPI endpoint)
  // For simplicity, we use the main endpoint to get KPIs
  try {
    const res = await apiPython.get('/stats/dashboard')
    stats.value.total_inspections = res.total_inspections
    stats.value.pass_rate = res.pass_rate
    stats.value.inspector_workload = res.inspector_workload // Initial load
    stats.value.model_fail_stats = res.model_fail_stats // Initial load
    stats.value.summary_table = res.summary_table
    
    // Initial charts load
    updateTrendChart()
    updateWorkloadChart()
    updateInspectorChart()
    updateFailChart()
    updateRateChart()
    fetchInspectorManufacturerData()
    fetchInspectorProductData()
  } catch (error) {
    console.error(error)
  }
}

// 1. Trend Chart Fetcher
const fetchTrendData = async () => {
  try {
    const params = { granularity: trendGranularity.value }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await apiPython.get('/stats/trend', { params })
    stats.value.daily_trend = res
    updateTrendChart()
  } catch (e) { console.error(e) }
}

// 2. Inspector Chart Fetcher (Top 10)
const fetchInspectorData = async () => {
  try {
    const params = {}
    if (dateRangeInspector.value && dateRangeInspector.value.length === 2) {
        params.start_date = dateRangeInspector.value[0]
        params.end_date = dateRangeInspector.value[1]
    }
    const res = await apiPython.get('/stats/inspector', { params })
    stats.value.inspector_workload = res
    updateInspectorChart()
  } catch (e) { console.error(e) }
}

// 3. Manufacturer Rate Chart Fetcher
const fetchManufacturerData = async () => {
  try {
    const params = {}
    if (dateRangeRate.value && dateRangeRate.value.length === 2) {
        params.start_date = dateRangeRate.value[0]
        params.end_date = dateRangeRate.value[1]
    }
    if (filterForm.value.manufacturer && filterForm.value.manufacturer.length > 0) {
        params.manufacturer = Array.isArray(filterForm.value.manufacturer)
            ? filterForm.value.manufacturer.join(',')
            : filterForm.value.manufacturer
    }
    
    const res = await apiPython.get('/stats/manufacturer', { params })
    stats.value.manufacturer_pass_rate = res
    updateRateChart()
  } catch (e) { console.error(e) }
}

// 4. Workload Chart Fetcher
const fetchWorkloadData = async () => {
    try {
        const params = {}
        if (filterForm.value.inspectorIdWorkload) {
            params.inspector_id = filterForm.value.inspectorIdWorkload
        }
        const res = await apiPython.get('/stats/workload', { params })
        stats.value.monthly_workload = res
        updateWorkloadChart()
    } catch (e) { console.error(e) }
}

// 5. Fail Chart Fetcher
const fetchFailData = async () => {
    try {
        const params = {}
        if (filterForm.value.manufacturerFail && filterForm.value.manufacturerFail.length > 0) {
            // Join array to string for backend
            params.manufacturer = Array.isArray(filterForm.value.manufacturerFail) 
              ? filterForm.value.manufacturerFail.join(',') 
              : filterForm.value.manufacturerFail
        }
        const res = await apiPython.get('/stats/failure', { params })
    stats.value.model_fail_stats = res
    updateFailChart()
  } catch (e) { console.error(e) }
}

// 6. Inspector -> Manufacturer Rate Fetcher
const fetchInspectorManufacturerData = async () => {
    try {
        const params = {}
        if (filterForm.value.inspectorIdMan) {
            params.inspector_id = filterForm.value.inspectorIdMan
        }
        const res = await apiPython.get('/stats/inspector_manufacturer', { params })
        stats.value.inspector_man_rate = res
        updateInspectorManChart()
    } catch (e) { console.error(e) }
}

// 7. Inspector -> Product Rate Fetcher
const fetchInspectorProductData = async () => {
    try {
        const params = {}
        if (filterForm.value.inspectorIdProd) {
            params.inspector_id = filterForm.value.inspectorIdProd
        }
        const res = await apiPython.get('/stats/inspector_product', { params })
        stats.value.inspector_prod_rate = res
        updateInspectorProdChart()
    } catch (e) { console.error(e) }
}

// Separated Chart Updates
const updateTrendChart = async () => {
  await nextTick()
  if (!chartTrendRef.value) return
  if (!chartTrend) chartTrend = echarts.init(chartTrendRef.value)
  
  const dates = Object.keys(stats.value.daily_trend || {})
  const counts = Object.values(stats.value.daily_trend || {})

  // Handle Empty State
  if (dates.length === 0) {
    chartTrend.setOption({
      title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } },
      xAxis: { show: false },
      yAxis: { show: false },
      series: []
    }, true)
    return
  }

  chartTrend.setOption({
    title: { text: '每日检测量趋势', show: false }, 
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: dates },
    yAxis: { type: 'value' },
    series: [{ 
      data: counts, 
      type: 'line', 
      smooth: true,
      showSymbol: true, // Show markers (dots)
      symbolSize: 8, // Adjust size
      areaStyle: { opacity: 0.3 },
      itemStyle: { color: '#8B0012' }
    }]
  }, true)
  chartTrend.resize()
}

const updateWorkloadChart = async () => {
    await nextTick()
    // Keep it static or add filter later if needed
    if (!chartWorkloadRef.value) return
    if (!chartWorkload) chartWorkload = echarts.init(chartWorkloadRef.value)

    const months = Object.keys(stats.value.monthly_workload || {})
    const workloads = Object.values(stats.value.monthly_workload || {})

    chartWorkload.setOption({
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
    chartWorkload.resize()
}

const updateInspectorChart = async () => {
  await nextTick()
  if (!chartInspectorRef.value) return
  if (!chartInspector) chartInspector = echarts.init(chartInspectorRef.value)
  const inspectors = Object.keys(stats.value.inspector_workload || {})
  const counts = Object.values(stats.value.inspector_workload || {})
  
  // Handle Empty State
  if (inspectors.length === 0) {
      chartInspector.setOption({
          title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } },
          xAxis: { show: false }, yAxis: { show: false }, series: []
      }, true) // true = merge=false (replace)
      return
  }

  chartInspector.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'value' },
    yAxis: { type: 'category', data: inspectors, inverse: true },
    series: [{
      data: counts,
      type: 'bar',
      itemStyle: { color: '#8B0012' },
      label: { show: true, position: 'right' }
    }]
  }, true)
  chartInspector.resize()
}

const updateFailChart = async () => {
  await nextTick()
  if (!chartFailRef.value) return
  if (!chartFail) chartFail = echarts.init(chartFailRef.value)
  const data = Object.entries(stats.value.model_fail_stats || {}).map(([name, value]) => ({ name, value }))
  
  if (data.length === 0) {
      chartFail.setOption({
          title: { text: '暂无故障记录', left: 'center', top: 'center', textStyle: { color: '#909399' } },
          series: []
      }, true)
      return
  }

  chartFail.setOption({
    tooltip: { trigger: 'item' },
    legend: { orient: 'vertical', left: 'left' },
    series: [{
      name: '不合格数量',
      type: 'pie',
      radius: ['40%', '70%'], // Donut
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: false, position: 'center' },
      emphasis: { label: { show: true, fontSize: 20, fontWeight: 'bold' } },
      data: data
    }]
  }, true)
  chartFail.resize()
}

const updateRateChart = async () => {
    await nextTick()
    if (!chartRateRef.value) return
    if (!chartRate) chartRate = echarts.init(chartRateRef.value)

    const rawData = stats.value.manufacturer_pass_rate || {}
    const isMultiSeries = Object.values(rawData).some(v => typeof v === 'object')

    if (isMultiSeries) {
        // Line Chart for Trends
        // rawData: { 'ManA': {'2023-01': 90, ...}, ... }
        const seriesNames = Object.keys(rawData)
        // Collect all dates
        const allDates = new Set()
        seriesNames.forEach(name => {
             Object.keys(rawData[name]).forEach(d => allDates.add(d))
        })
        const dates = Array.from(allDates).sort()

        const series = seriesNames.map(name => {
             const data = dates.map(d => rawData[name][d] || 0)
             return {
                 name: name,
                 type: 'line',
                 smooth: true,
                 data: data
             }
        })

        chartRate.setOption({
            tooltip: { trigger: 'axis' },
            legend: { data: seriesNames, bottom: 0 },
            grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
            xAxis: { type: 'category', data: dates, boundaryGap: false },
            yAxis: { type: 'value', max: 100 },
            series: series
        }, true) // Merge = true (replace old option structure if switching types)
    } else {
        // Bar Chart for Overall
        const manufacturers = Object.keys(rawData)
        const rates = Object.values(rawData)
        chartRate.setOption({
          tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
          legend: { show: false },
          grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
          xAxis: { type: 'category', data: manufacturers, axisLabel: { interval: 0, rotate: 30 }, boundaryGap: true },
          yAxis: { type: 'value', max: 100 },
          series: [{ 
            data: rates, 
            type: 'bar',
            itemStyle: { color: (p) => p.value < 90 ? '#E6A23C' : '#8B0012' }
          }]
        }, true)
    }
    chartRate.resize()
}

const updateInspectorManChart = async () => {
    await nextTick()
    if (!chartInspectorManRef.value) return
    if (!chartInspectorMan) chartInspectorMan = echarts.init(chartInspectorManRef.value)
    const data = Object.entries(stats.value.inspector_man_rate || {}).map(([name, value]) => ({ name, value }))
    
    if (data.length === 0) {
         chartInspectorMan.setOption({ title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }, series: [] }, true)
         return
    }

    chartInspectorMan.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}% 合格' },
        legend: { orient: 'vertical', left: 'left' },
        series: [{
            name: '厂商合格率',
            type: 'pie',
            radius: '50%',
            data: data,
            label: { formatter: '{b}: {c}%' }
        }]
    }, true)
    chartInspectorMan.resize()
}

const updateInspectorProdChart = async () => {
    await nextTick()
    if (!chartInspectorProdRef.value) return
    if (!chartInspectorProd) chartInspectorProd = echarts.init(chartInspectorProdRef.value)
    const data = Object.entries(stats.value.inspector_prod_rate || {}).map(([name, value]) => ({ name, value }))
    
    if (data.length === 0) {
         chartInspectorProd.setOption({ title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }, series: [] }, true)
         return
    }

    chartInspectorProd.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}% 合格' },
        legend: { orient: 'vertical', left: 'left' },
        series: [{
            name: '产品合格率',
            type: 'pie',
            radius: '50%',
            data: data,
            label: { formatter: '{b}: {c}%' }
        }]
    }, true)
    chartInspectorProd.resize()
}

// Override original single updateCharts
const updateCharts = () => { /* no-op, replaced by specific updaters */ }

onMounted(() => {
  loadFilters()
  fetchStats() // Load all initial data
  window.addEventListener('resize', handleResize)
})


// Window resize handler
const handleResize = () => {
  chartTrend && chartTrend.resize()
  chartRate && chartRate.resize()
  chartWorkload && chartWorkload.resize()
  chartInspector && chartInspector.resize()
  chartFail && chartFail.resize()
  chartInspectorMan && chartInspectorMan.resize()
  chartInspectorProd && chartInspectorProd.resize()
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
        <h2><el-icon style="vertical-align: -3px; margin-right: 10px"><Monitor /></el-icon>检测数据驾驶舱</h2>
        <p>实时监控检测业务运行状态，助力质量管理决策</p>
      </div>
    </div>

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
          <template #header>
            <div class="card-header">
              <span>每日检测趋势</span>
              <div class="card-actions">
                 <el-radio-group v-model="trendGranularity" size="small" @change="fetchTrendData" style="margin-right: 15px;">
                    <el-radio-button label="day">日</el-radio-button>
                    <el-radio-button label="month">月</el-radio-button>
                 </el-radio-group>
                 <el-date-picker
                    v-model="dateRange"
                    type="daterange"
                    range-separator="-"
                    start-placeholder="开始"
                    end-placeholder="结束"
                    value-format="YYYY-MM-DD"
                    size="small"
                    style="width: 240px"
                    @change="fetchStats"
                  />
              </div>
            </div>
          </template>
          <div ref="chartTrendRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>月度工作量</span>
              <div class="card-actions">
                 <el-select 
                    v-model="filterForm.inspectorIdWorkload" 
                    placeholder="筛选检测员" 
                    clearable 
                    filterable
                    size="small"
                    style="width: 120px"
                    @change="fetchWorkloadData"
                  >
                    <el-option v-for="item in inspectorOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
            </div>
          </template>
          <div ref="chartWorkloadRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 2: Inspector & Failures -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>检测员排名 (Top 10)</span>
              <div class="card-actions">
                 <el-date-picker
                    v-model="dateRangeInspector"
                    type="daterange"
                    range-separator="-"
                    start-placeholder="开始"
                    end-placeholder="结束"
                    value-format="YYYY-MM-DD"
                    size="small"
                    style="width: 240px"
                    @change="fetchInspectorData"
                  />
              </div>
            </div>
          </template>
          <div ref="chartInspectorRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>故障型号分析</span>
              <div class="card-actions">
                 <el-select 
                    v-model="filterForm.manufacturerFail" 
                    placeholder="筛选厂商(多选)" 
                    clearable 
                    multiple
                    collapse-tags
                    filterable
                    size="small"
                    style="width: 200px"
                    @change="fetchFailData"
                  >
                    <el-option v-for="item in manufacturerOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
            </div>
          </template>
          <div ref="chartFailRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 3: Pass Rate -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="24">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>厂商合格率分析</span>
              <div class="card-actions">
                 <div style="display: flex; gap: 10px;">
                   <el-date-picker
                      v-model="dateRangeRate"
                      type="daterange"
                      range-separator="-"
                      start-placeholder="开始"
                      end-placeholder="结束"
                      value-format="YYYY-MM-DD"
                      size="small"
                      style="width: 240px"
                      @change="fetchManufacturerData"
                    />
                    <!-- Re-add multi-select for manufacturer rate -->
                    <el-select 
                      v-model="filterForm.manufacturer" 
                      placeholder="筛选厂商(多选)" 
                      clearable 
                      multiple
                      collapse-tags
                      filterable
                      size="small"
                      style="width: 200px"
                      @change="fetchManufacturerData"
                    >
                      <el-option v-for="item in manufacturerOptions" :key="item.value" :label="item.label" :value="item.value" />
                    </el-select>
                 </div>
              </div>
            </div>
          </template>
          <div ref="chartRateRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts Row 4: Inspector Deep Dive -->
    <el-row :gutter="20" class="mb-20">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>员工-厂商合格率分析</span>
              <div class="card-actions">
                 <el-select 
                    v-model="filterForm.inspectorIdMan" 
                    placeholder="选择员工" 
                    filterable
                    size="small"
                    style="width: 150px"
                    @change="fetchInspectorManufacturerData"
                  >
                    <el-option v-for="item in inspectorOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
            </div>
          </template>
          <div ref="chartInspectorManRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>员工-产品合格率分析</span>
              <div class="card-actions">
                 <el-select 
                    v-model="filterForm.inspectorIdProd" 
                    placeholder="选择员工" 
                    filterable
                    size="small"
                    style="width: 150px"
                    @change="fetchInspectorProductData"
                  >
                    <el-option v-for="item in inspectorOptions" :key="item.value" :label="item.label" :value="item.value" />
                  </el-select>
              </div>
            </div>
          </template>
          <div ref="chartInspectorProdRef" style="height: 300px;"></div>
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
              <el-button type="primary" :icon="Refresh" @click="fetchStats" size="small" circle style="margin-left: auto"></el-button>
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
  background: linear-gradient(135deg, #8B0012 0%, #BF1E2E 100%);
  color: white;
  padding: 25px 40px;
  border-radius: 0 0 12px 12px;
  margin-bottom: 25px;
  box-shadow: 0 4px 20px rgba(139, 0, 18, 0.3);
}
.banner-content h2 {
  margin: 0 0 10px 0;
  font-size: 28px;
  font-weight: 600;
  letter-spacing: 1px;
}
.banner-content p {
  margin: 0;
  opacity: 0.95;
  font-size: 15px;
  font-weight: 300;
}

.mb-20 {
  margin-bottom: 20px;
  padding: 0 20px;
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
.blue-card .stat-icon { background: linear-gradient(135deg, #8B0012, #BF1E2E); }
.green-card .stat-icon { background: linear-gradient(135deg, #42e695, #3bb2b8); }
.orange-card .stat-icon { background: linear-gradient(135deg, #f09819, #edde5d); }
.red-card .stat-icon { background: linear-gradient(135deg, #ff416c, #ff4b2b); }

.chart-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between; /* Align title and actions */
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
