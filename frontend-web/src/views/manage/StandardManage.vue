<script setup>
import BaseSearchTable from '@/components/BaseSearchTable.vue'

const columns = [
  { prop: 'itemId', label: '项目ID', width: 100 },
  { prop: 'gear', label: '档位', width: 120 },
  { prop: 'percent', label: '百分比', width: 100 },
  { prop: 'measuredValue', label: '标准值', width: 100 },
  { prop: 'lowerLimit', label: '下限', width: 100 },
  { prop: 'upperLimit', label: '上限', width: 100 }
]

const searchConfig = [
  { prop: 'gear', label: '档位' },
  { prop: 'percent', label: '百分比', type: 'input' }, // Use input for number for now
  { prop: 'measuredValue', label: '标准值', type: 'input' }
]

const formConfig = [
  { prop: 'gear', label: '档位', rules: [{ required: true, message: '请输入档位', trigger: 'blur' }] },
  { prop: 'percent', label: '百分比', rules: [{ required: true, message: '请输入百分比', trigger: 'blur' }] },
  { prop: 'measuredValue', label: '标准值', rules: [{ required: true, message: '请输入标准值', trigger: 'blur' }] },
  { prop: 'lowerLimit', label: '下限', rules: [{ required: true, message: '请输入下限', trigger: 'blur' }] },
  { prop: 'upperLimit', label: '上限', rules: [{ required: true, message: '请输入上限', trigger: 'blur' }] }
]
</script>

<template>
  <BaseSearchTable
    resource="TestItems"
    title="测试标准"
    id-key="itemId"
    :columns="columns"
    :search-config="searchConfig"
    :form-config="formConfig"
  />
</template>
