<script setup>
import { ref, reactive, onMounted, watch, onBeforeUnmount } from 'vue'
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
const loading = ref(false)
const formData = reactive({})
const STORAGE_KEY = `form_draft_${props.resource}`

// Get today's date in YYYY-MM-DD format
const getTodayDate = () => {
  const today = new Date()
  return today.toISOString().split('T')[0]
}

// Load draft from localStorage
const loadDraft = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      const draftData = JSON.parse(saved)
      // Only restore if saved within 24 hours
      const savedTime = draftData._timestamp || 0
      const now = Date.now()
      const hoursDiff = (now - savedTime) / (1000 * 60 * 60)

      if (hoursDiff < 24) {
        delete draftData._timestamp
        Object.assign(formData, draftData)
        ElMessage.info('已恢复上次未完成的录入')
      } else {
        localStorage.removeItem(STORAGE_KEY)
      }
    }
  } catch (e) {
    console.error('Failed to load draft:', e)
  }
}

// Save draft to localStorage
const saveDraft = () => {
  try {
    const draftData = { ...formData, _timestamp: Date.now() }
    localStorage.setItem(STORAGE_KEY, JSON.stringify(draftData))
  } catch (e) {
    console.error('Failed to save draft:', e)
  }
}

// Clear draft
const clearDraft = () => {
  localStorage.removeItem(STORAGE_KEY)
}

// Initialize form with smart defaults
props.formConfig.forEach(item => {
  if (item.defaultValue !== undefined) {
    formData[item.prop] = item.defaultValue
  } else if (item.type === 'date' && item.prop.includes('submit') || item.prop.includes('date')) {
    // Auto-fill date fields with today's date
    formData[item.prop] = getTodayDate()
  } else {
    formData[item.prop] = ''
  }
})

// Load draft on mount
onMounted(() => {
  loadDraft()

  // Auto-save draft every 30 seconds
  const autoSaveInterval = setInterval(saveDraft, 30000)

  // Keyboard shortcuts
  const handleKeydown = (e) => {
    // Ctrl+S or Cmd+S to submit
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
      e.preventDefault()
      handleSubmit()
    }
    // Escape to reset
    if (e.key === 'Escape') {
      formRef.value?.resetFields()
      clearDraft()
    }
  }

  window.addEventListener('keydown', handleKeydown)

  onBeforeUnmount(() => {
    clearInterval(autoSaveInterval)
    window.removeEventListener('keydown', handleKeydown)
  })
})

// Watch form changes and save draft
watch(formData, () => {
  saveDraft()
}, { deep: true })

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        // Filter out empty strings to avoid backend type conversion errors
        const payload = Object.fromEntries(
          Object.entries(formData).filter(([_, v]) => v !== '' && v !== null)
        )

        await apiDotNet.post(`/${props.resource}`, payload)

        ElMessage({
          message: '✓ 录入成功',
          type: 'success',
          duration: 2000
        })

        // Clear draft after successful submission
        clearDraft()
        formRef.value.resetFields()

        // Reinitialize with smart defaults
        props.formConfig.forEach(item => {
          if (item.type === 'date' && (item.prop.includes('submit') || item.prop.includes('date'))) {
            formData[item.prop] = getTodayDate()
          }
        })
      } catch (error) {
        let errorMsg = '录入失败'
        let errorDetail = ''

        if (error.response && error.response.data) {
           // Try to parse ValidationProblemDetails (standard ASP.NET Core error format)
           const data = error.response.data
           if (data.errors) {
             errorDetail = Object.values(data.errors).flat().join('; ')
           } else if (data.title) {
             errorDetail = data.title
           } else {
             errorDetail = JSON.stringify(data)
           }
        } else if (error.message) {
           errorDetail = error.message
        }

        ElMessage({
          message: errorMsg + (errorDetail ? `: ${errorDetail}` : ''),
          type: 'error',
          duration: 5000,
          showClose: true
        })
        console.error('Submit Error:', error)
      } finally {
        loading.value = false
      }
    }
  })
}

const handleReset = () => {
  formRef.value?.resetFields()
  clearDraft()
  // Reinitialize with smart defaults
  props.formConfig.forEach(item => {
    if (item.type === 'date' && (item.prop.includes('submit') || item.prop.includes('date'))) {
      formData[item.prop] = getTodayDate()
    }
  })
  ElMessage.info('表单已重置')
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
              <el-tag size="small" type="info" effect="plain">
                Ctrl+S 提交 | Esc 重置
              </el-tag>
            </div>
          </template>
          <el-form :model="formData" ref="formRef" label-width="100px" v-loading="loading" element-loading-text="正在保存...">
             <el-form-item
                v-for="item in formConfig"
                :key="item.prop"
                :label="item.label"
                :prop="item.prop"
                :rules="item.rules"
              >
                 <el-input
                   v-if="item.type === 'input' || !item.type"
                   v-model="formData[item.prop]"
                   :placeholder="item.placeholder || `请输入${item.label}`"
                 />
                 <el-date-picker
                   v-else-if="item.type === 'date'"
                   v-model="formData[item.prop]"
                   type="date"
                   value-format="YYYY-MM-DD"
                   style="width: 100%"
                   :placeholder="item.placeholder || `请选择${item.label}`"
                 />
                 <el-select v-else-if="item.type === 'select'" v-model="formData[item.prop]" style="width: 100%" :placeholder="item.placeholder || `请选择${item.label}`">
                    <el-option v-for="opt in item.options" :key="opt.value" :label="opt.label" :value="opt.value" />
                 </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleSubmit" :loading="loading">
                  {{ loading ? '保存中...' : '提交录入 (Ctrl+S)' }}
                </el-button>
                <el-button @click="handleReset" :disabled="loading">
                  重置 (Esc)
                </el-button>
              </el-form-item>
              <el-alert
                v-if="!loading"
                title="自动保存已启用"
                type="info"
                :closable="false"
                show-icon
              >
                <template #default>
                  <div style="font-size: 12px;">
                    系统将自动保存您的输入，防止数据丢失。每次修改都会实时保存。
                  </div>
                </template>
              </el-alert>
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
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.upload-area {
  padding: 20px;
  display: flex;
  justify-content: center;
}
.upload-demo {
  width: 100%;
}

/* Button hover effect */
.el-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(139, 0, 18, 0.2);
  transition: all 0.3s ease;
}
.el-button {
  transition: all 0.3s ease;
}

/* Card hover effect */
.input-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  transition: all 0.3s ease;
}
.input-card {
  transition: all 0.3s ease;
}
</style>
