<script setup>
import BaseInputPage from '@/components/BaseInputPage.vue'

const formConfig = [
  { prop: 'gear', label: '档位', rules: [{ required: true, message: '请输入档位', trigger: 'blur' }] },
  { prop: 'percent', label: '百分比', rules: [{ required: true, message: '请输入百分比', trigger: 'blur' }] },
  { prop: 'measuredValue', label: '标准值', rules: [{ required: true, message: '请输入标准值', trigger: 'blur' }] },
  { prop: 'lowerLimit', label: '下限', rules: [{ required: true, message: '请输入下限', trigger: 'blur' }] },
  { prop: 'upperLimit', label: '上限', rules: [{ required: true, message: '请输入上限', trigger: 'blur' }] }
]
</script>

<template>
  <BaseInputPage
    title="测试标准"
    resource="TestItems"
    :form-config="formConfig"
  />
</template>
