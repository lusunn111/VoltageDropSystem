<script setup>
import { ref, onMounted } from 'vue'
import BaseInputPage from '@/components/BaseInputPage.vue'

const formConfig = ref([
  { prop: 'experimentId', label: '实验ID', rules: [{ required: true, message: '请输入实验ID', trigger: 'blur' }] },
  { prop: 'itemId', label: '项目ID', rules: [{ required: true, message: '请输入项目ID', trigger: 'blur' }] },
  { prop: 'secondaryVoltage', label: '二次电压', rules: [{ required: true, message: '请输入电压', trigger: 'blur' }] },
  { 
    prop: 'passFlag', 
    label: '是否合格', 
    type: 'select', 
    options: [{ label: '合格', value: true }, { label: '不合格', value: false }],
    rules: [{ required: true, message: '请选择结果', trigger: 'change' }] 
  },
  { prop: 'detectedTime', label: '检测时间', type: 'date' }
])
</script>

<template>
  <BaseInputPage
    title="实验结果"
    resource="ExperimentResults"
    :form-config="formConfig"
  />
</template>
