<script setup>
import { ref, onMounted } from 'vue'
import BaseSearchTable from '@/components/BaseSearchTable.vue'
import apiDotNet from '@/api/apiDotNet'

const columns = [
  { prop: 'experimentId', label: '实验ID', width: 100 },
  { prop: 'experimentTime', label: '检测时间', width: 180, formatter: (row) => row.experimentTime ? row.experimentTime.replace('T', ' ') : '' },
  { prop: 'deviceId', label: '设备编号', width: 120 },
  { prop: 'device.name', label: '设备名称', width: 150, formatter: (row) => row.device?.name },
  { prop: 'inspector.name', label: '检测员', width: 120, formatter: (row) => row.inspector?.name }
]

const searchConfig = ref([
  { prop: 'experimentId', label: '实验ID' },
  { prop: 'deviceId', label: '设备编号' },
  { prop: 'inspectorId', label: '检测员ID' }, // Should be select, but for search input is okay
  { prop: 'startDate', label: '开始日期', type: 'date' },
  { prop: 'endDate', label: '结束日期', type: 'date' }
])

const formConfig = ref([
  { 
    prop: 'deviceId', 
    label: '设备', 
    type: 'select', 
    options: [], 
    rules: [{ required: true, message: '请选择设备', trigger: 'change' }] 
  },
  { 
    prop: 'inspectorId', 
    label: '检测员', 
    type: 'select', 
    options: [], 
    rules: [{ required: true, message: '请选择检测员', trigger: 'change' }] 
  },
  { 
    prop: 'experimentTime', 
    label: '检测时间', 
    type: 'date', 
    rules: [{ required: true, message: '请选择时间', trigger: 'change' }] 
  }
])

const loadOptions = async () => {
  try {
    const devices = await apiDotNet.get('/Devices')
    const inspectors = await apiDotNet.get('/Inspectors')
    
    const deviceOptions = devices.map(d => ({ label: `${d.name} (${d.deviceId})`, value: d.deviceId }))
    const inspectorOptions = inspectors.map(i => ({ label: i.name, value: i.inspectorId }))
    
    formConfig.value[0].options = deviceOptions
    formConfig.value[1].options = inspectorOptions
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  loadOptions()
})
</script>

<template>
  <BaseSearchTable
    resource="Experiments"
    title="实验记录"
    id-key="experimentId"
    :columns="columns"
    :search-config="searchConfig"
    :form-config="formConfig"
  />
</template>
