<script setup>
import BaseSearchTable from '@/components/BaseSearchTable.vue'

const columns = [
  { prop: 'inspectorId', label: '检测员ID', width: 120 },
  { prop: 'name', label: '姓名', width: 150 },
  { prop: 'phone', label: '电话', width: 180 }
]

const searchConfig = [
  { prop: 'name', label: '姓名' },
  { prop: 'phone', label: '电话' }
]

const formConfig = [
  { prop: 'name', label: '姓名', rules: [{ required: true, message: '请输入姓名', trigger: 'blur' }] },
  { prop: 'phone', label: '电话', rules: [{ required: true, message: '请输入电话', trigger: 'blur' }] }
]
</script>

<template>
  <BaseSearchTable
    resource="Inspectors"
    title="检测员"
    id-key="inspectorId"
    :columns="columns"
    :search-config="searchConfig"
    :form-config="formConfig"
  />
</template>
