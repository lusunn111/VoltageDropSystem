<script setup>
import { ref, onMounted } from 'vue'
import BaseSearchTable from '@/components/BaseSearchTable.vue'
import apiDotNet from '@/api/apiDotNet'

const columns = [
  { prop: 'resultId', label: '结果ID', width: 100 },
  { prop: 'experimentId', label: '实验ID', width: 100 },
  { prop: 'itemId', label: '项目ID', width: 100 },
  { prop: 'item.gear', label: '档位', width: 100, formatter: (row) => row.item?.gear },
  { prop: 'secondaryVoltage', label: '二次电压', width: 120 },
  { prop: 'passFlag', label: '是否合格', width: 100, formatter: (row) => row.passFlag === true ? '合格' : (row.passFlag === false ? '不合格' : '') },
  { prop: 'detectedTime', label: '检测时间', width: 180, formatter: (row) => row.detectedTime ? row.detectedTime.replace('T', ' ') : '' }
]

const searchConfig = ref([
  { prop: 'experimentId', label: '实验ID' },
  { prop: 'itemId', label: '项目ID' },
  { 
    prop: 'passFlag', 
    label: '是否合格', 
    type: 'select', 
    options: [{ label: '合格', value: 1 }, { label: '不合格', value: 0 }] 
  }
])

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

// Could also load options for experimentId and itemId if needed, but list might be too long.
</script>

<template>
  <BaseSearchTable
    resource="ExperimentResults"
    title="实验结果"
    id-key="resultId"
    :columns="columns"
    :search-config="searchConfig"
    :form-config="formConfig"
  />
</template>
