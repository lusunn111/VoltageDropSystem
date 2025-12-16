<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import apiDotNet from '@/api/apiDotNet'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  resource: {
    type: String,
    required: true
  },
  formConfig: {
    type: Array,
    default: () => []
  }
})

const formRef = ref(null)
const formData = reactive({})

// Initialize form
props.formConfig.forEach(item => {
  formData[item.prop] = item.defaultValue !== undefined ? item.defaultValue : ''
})

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // Filter out empty strings to avoid backend type conversion errors
        const payload = Object.fromEntries(
          Object.entries(formData).filter(([_, v]) => v !== '' && v !== null)
        )
        await apiDotNet.post(`/${props.resource}`, payload)
        ElMessage.success('录入成功')
        formRef.value.resetFields()
      } catch (error) {
        let errorMsg = '录入失败';
        if (error.response && error.response.data) {
           // Try to parse ValidationProblemDetails (standard ASP.NET Core error format)
           const data = error.response.data;
           if (data.errors) {
             errorMsg += ': ' + Object.values(data.errors).flat().join('; ');
           } else if (data.title) {
             errorMsg += ': ' + data.title;
           } else {
             errorMsg += ': ' + JSON.stringify(data);
           }
        } else {
           errorMsg += ': ' + error.message;
        }
        ElMessage.error(errorMsg);
        console.error('Submit Error:', error);
      }
    }
  })
}

// Hardcoded for local env
const uploadUrl = 'http://localhost:8000/import/data'

const handleUploadSuccess = (res) => {
  ElMessage.success(res.message || '导入成功')
}
const handleUploadError = (err) => {
  let msg = '导入失败'
  try {
     msg = JSON.parse(err.message).message
  } catch (e) {}
  ElMessage.error(msg)
}
</script>

<template>
  <div class="base-input-page">
    <el-row :gutter="20">
      <!-- Left: Manual Input -->
      <el-col :span="12">
        <el-card class="input-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>{{ title }} - 手动录入</span>
            </div>
          </template>
          <el-form :model="formData" ref="formRef" label-width="100px">
             <el-form-item 
                v-for="item in formConfig" 
                :key="item.prop" 
                :label="item.label" 
                :prop="item.prop"
                :rules="item.rules"
              >
                 <el-input v-if="item.type === 'input' || !item.type" v-model="formData[item.prop]" :placeholder="item.placeholder" />
                 <el-date-picker 
                   v-else-if="item.type === 'date'" 
                   v-model="formData[item.prop]" 
                   type="date" 
                   value-format="YYYY-MM-DD"
                   style="width: 100%"
                   :placeholder="item.placeholder"
                 />
                 <el-select v-else-if="item.type === 'select'" v-model="formData[item.prop]" style="width: 100%" :placeholder="item.placeholder">
                    <el-option v-for="opt in item.options" :key="opt.value" :label="opt.label" :value="opt.value" />
                 </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleSubmit">提交录入</el-button>
                <el-button @click="formRef.resetFields()">重置</el-button>
              </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- Right: Bulk Import -->
      <el-col :span="12">
        <el-card class="import-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>批量导入 (Excel/CSV)</span>
            </div>
          </template>
          <div class="upload-area">
            <el-upload
              class="upload-demo"
              drag
              :action="uploadUrl"
              :on-success="handleUploadSuccess"
              :on-error="handleUploadError"
              :show-file-list="false"
              name="file"
            >
              <el-icon class="el-icon--upload"><upload-filled /></el-icon>
              <div class="el-upload__text">
                将文件拖到此处，或 <em>点击上传</em>
              </div>
              <template #tip>
                <div class="el-upload__tip">
                  <p>请上传符合格式的 Excel (.xlsx, .xls) 或 CSV 文件。</p>
                  <p>支持中文表头自动识别，例如：设备编号、设备名称、型号...</p>
                </div>
              </template>
            </el-upload>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.base-input-page {
  padding: 0;
}
.card-header {
  font-weight: bold;
}
.upload-area {
  padding: 20px;
  display: flex;
  justify-content: center;
}
.upload-demo {
  width: 100%;
}
</style>
