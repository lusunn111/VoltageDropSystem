<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import apiDotNet from '@/api/apiDotNet'
import apiPython from '@/api/apiPython'
import { Download } from '@element-plus/icons-vue'

const tableData = ref([])
const loading = ref(false)
const searchForm = ref({
  deviceId: '',
  startDate: '',
  endDate: ''
})
const deviceOptions = ref([])

const loadDevices = async () => {
  try {
    const res = await apiDotNet.get('/Devices')
    deviceOptions.value = res.map(d => ({ label: d.name, value: d.deviceId }))
  } catch (e) {
    console.error(e)
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    // Reuse Experiment Search logic
    const params = { ...searchForm.value }
    // Clean empty params
    Object.keys(params).forEach(key => !params[key] && delete params[key])
    
    let url = '/Experiments'
    if (Object.keys(params).length > 0) {
      url = '/Experiments/search'
    }
    
    const res = await apiDotNet.get(url, { params })
    tableData.value = res
  } catch (e) {
    let errorMsg = '获取列表失败';
    if (e.response && e.response.data) {
       const data = e.response.data;
       if (data.errors) {
         errorMsg += ': ' + Object.values(data.errors).flat().join('; ');
       } else if (data.title) {
         errorMsg += ': ' + data.title;
       } else {
         errorMsg += ': ' + JSON.stringify(data);
       }
    } else {
       errorMsg += ': ' + e.message;
    }
    ElMessage.error(errorMsg)
  } finally {
    loading.value = false
  }
}

const handleDownload = async (row) => {
  try {
    ElMessage.info('正在生成报告...')
    // Use responseType 'blob' to handle binary data
    const response = await apiPython.get(`/report/download/${row.experimentId}`, {
      responseType: 'blob',
      headers: {
        'Accept': 'application/pdf'
      }
    })
    
    // Create blob link to download
    const blob = new Blob([response], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `report_${row.experimentId}.pdf`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('下载成功')
  } catch (e) {
    ElMessage.error('下载失败')
    console.error(e)
  }
}

onMounted(() => {
  loadDevices()
  fetchData()
})
</script>

<template>
  <div class="report-container">
    <el-card shadow="never" class="mb-20">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备">
          <el-select v-model="searchForm.deviceId" placeholder="选择设备" clearable filterable>
            <el-option v-for="item in deviceOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
           <el-date-picker v-model="searchForm.startDate" type="date" value-format="YYYY-MM-DD" placeholder="开始日期" />
        </el-form-item>
        <el-form-item label="结束日期">
           <el-date-picker v-model="searchForm.endDate" type="date" value-format="YYYY-MM-DD" placeholder="结束日期" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never">
      <el-table v-loading="loading" :data="tableData" stripe border style="width: 100%">
        <el-table-column prop="experimentId" label="实验ID" width="100" />
        <el-table-column prop="device.name" label="设备名称" width="150" />
        <el-table-column prop="inspector.name" label="检测员" width="120" />
        <el-table-column prop="experimentTime" label="检测时间" width="180">
          <template #default="scope">
            {{ scope.row.experimentTime?.replace('T', ' ') }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="center">
          <template #default="scope">
            <el-button type="primary" size="small" :icon="Download" @click="handleDownload(scope.row)">
              下载报告
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.mb-20 {
  margin-bottom: 20px;
}
</style>
