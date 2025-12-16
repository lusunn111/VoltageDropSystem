<script setup>
import BaseInputPage from '@/components/BaseInputPage.vue'

const formConfig = [
  { prop: 'deviceId', label: '设备编号', rules: [{ required: true, message: '请输入设备编号', trigger: 'blur' }] },
  { prop: 'name', label: '设备名称', rules: [{ required: true, message: '请输入设备名称', trigger: 'blur' }] },
  { prop: 'model', label: '型号', rules: [{ required: true, message: '请输入型号', trigger: 'blur' }] },
  { prop: 'manufacturer', label: '生产厂商', rules: [{ required: true, message: '请输入生产厂商', trigger: 'blur' }] },
  { prop: 'origin', label: '产地' },
  { prop: 'productionDate', label: '出厂日期', type: 'date' },
  { prop: 'submitDate', label: '送检日期', type: 'date', rules: [{ required: true, message: '请选择送检日期', trigger: 'change' }] }
]
</script>

<template>
  <BaseInputPage
    title="设备信息"
    resource="Devices"
    :form-config="formConfig"
  />
</template>
