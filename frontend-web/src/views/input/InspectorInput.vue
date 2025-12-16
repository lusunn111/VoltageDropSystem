<script setup>
import BaseInputPage from '@/components/BaseInputPage.vue'

const formConfig = [
  { prop: 'name', label: '姓名', rules: [{ required: true, message: '请输入姓名', trigger: 'blur' }] },
  { prop: 'phone', label: '电话', rules: [{ required: true, message: '请输入电话', trigger: 'blur' }] }
]
</script>

<template>
  <BaseInputPage
    title="检测员信息"
    resource="Inspectors"
    :form-config="formConfig"
  />
</template>
