<script setup>
import BaseSearchTable from '@/components/BaseSearchTable.vue'

const columns = [
  { prop: 'deviceId', label: '设备编号', width: 120 },
  { prop: 'name', label: '设备名称', width: 150 },
  { prop: 'model', label: '型号', width: 120 },
  { prop: 'manufacturer', label: '生产厂商', width: 150 },
  { prop: 'origin', label: '产地', width: 100 },
  { prop: 'productionDate', label: '出厂日期', width: 120, formatter: (row) => row.productionDate ? row.productionDate.split('T')[0] : '' },
  { prop: 'submitDate', label: '送检日期', width: 120, formatter: (row) => row.submitDate ? row.submitDate.split('T')[0] : '' }
]

const searchConfig = [
  { prop: 'name', label: '设备名称' },
  { prop: 'model', label: '型号' },
  { prop: 'manufacturer', label: '生产厂商' },
  // Simple date range not fully supported in base component yet, using individual dates
  { prop: 'startDate', label: '开始日期', type: 'date' },
  { prop: 'endDate', label: '结束日期', type: 'date' }
]

const formConfig = [
  { prop: 'deviceId', label: '设备编号', rules: [{ required: true, message: '请输入设备编号', trigger: 'blur' }], disabledEdit: true },
  { prop: 'name', label: '设备名称', rules: [{ required: true, message: '请输入设备名称', trigger: 'blur' }] },
  { prop: 'model', label: '型号', rules: [{ required: true, message: '请输入型号', trigger: 'blur' }] },
  { prop: 'manufacturer', label: '生产厂商', rules: [{ required: true, message: '请输入生产厂商', trigger: 'blur' }] },
  { prop: 'origin', label: '产地' },
  { prop: 'productionDate', label: '出厂日期', type: 'date' },
  { prop: 'submitDate', label: '送检日期', type: 'date', rules: [{ required: true, message: '请选择送检日期', trigger: 'change' }] }
]
</script>

<template>
  <BaseSearchTable
    resource="Devices"
    title="设备"
    id-key="deviceId"
    :columns="columns"
    :search-config="searchConfig"
    :form-config="formConfig"
  />
</template>
