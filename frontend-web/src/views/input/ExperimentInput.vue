<script setup>
import { ref, onMounted } from 'vue'
import BaseInputPage from '@/components/BaseInputPage.vue'
import apiDotNet from '@/api/apiDotNet'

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
  <BaseInputPage
    title="实验信息"
    resource="Experiments"
    :form-config="formConfig"
  />
</template>
