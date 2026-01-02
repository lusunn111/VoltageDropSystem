<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import apiDotNet from '@/api/apiDotNet'
import { ElMessage } from 'element-plus'
import { User, Lock, Phone } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const isLogin = ref(true)
const formRef = ref(null)
const loading = ref(false)

const formData = reactive({
  username: '',
  password: '',
  phone: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入电话', trigger: 'blur' },
    // Simple validation for example purposes
    { pattern: /^\d+$/, message: '请输入有效的电话号码', trigger: 'blur' }
  ]
}

const toggleMode = () => {
  isLogin.value = !isLogin.value
  formRef.value?.resetFields()
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        if (isLogin.value) {
          // Login
          const res = await apiDotNet.post('/Auth/login', {
            username: formData.username,
            password: formData.password
          })
          userStore.setLogin(res)
          ElMessage.success('登录成功')
          router.push('/')
        } else {
          // Register
          await apiDotNet.post('/Auth/register', formData)
          ElMessage.success('注册成功，请登录')
          isLogin.value = true
          // Optional: clear password but keep username
          formData.password = ''
          formData.phone = ''
        }
      } catch (error) {
        const msg = error.response?.data?.title || error.response?.data || '操作失败'
        ElMessage.error(typeof msg === 'string' ? msg : JSON.stringify(msg))
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <div class="login-header">
          <h2 style="margin-bottom: 10px;">二次压降检测仪</h2>
          <p style="font-size: 18px; font-weight: bold; color: #303133;">检定信息管理系统</p>
        </div>
      </template>
      
      <el-tabs v-model="isLogin" class="auth-tabs" stretch>
        <el-tab-pane label="登录" :name="true"></el-tab-pane>
        <el-tab-pane label="注册" :name="false"></el-tab-pane>
      </el-tabs>

      <el-form :model="formData" :rules="rules" ref="formRef" @keyup.enter="handleSubmit" class="auth-form">
        <el-form-item prop="username">
          <el-input 
            v-model="formData.username" 
            placeholder="用户名" 
            :prefix-icon="User"
            size="large"
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input 
            v-model="formData.password" 
            type="password" 
            placeholder="密码" 
            :prefix-icon="Lock"
            show-password
            size="large"
          />
        </el-form-item>

        <el-form-item prop="phone" v-if="!isLogin">
          <el-input 
            v-model="formData.phone" 
            placeholder="电话 (将用于创建检测员档案)" 
            :prefix-icon="Phone"
            size="large"
          />
        </el-form-item>

        <el-form-item>
          <el-button 
            type="primary" 
            @click="handleSubmit" 
            :loading="loading" 
            style="width: 100%" 
            size="large"
          >
            {{ isLogin ? '登录' : '注册' }}
          </el-button>
        </el-form-item>
      </el-form>
      
      <div class="toggle-link">
        <el-link type="primary" @click="toggleMode">
          {{ isLogin ? '没有账号？去注册' : '已有账号？去登录' }}
        </el-link>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #5e000c 0%, #8B0012 100%);
}

.login-card {
  width: 400px;
}

.login-header {
  text-align: center;
  margin-bottom: 20px;
}

.login-header h2 {
  margin: 0;
  color: #303133;
}

.login-header p {
  margin: 10px 0 0;
  color: #909399;
}

.auth-tabs {
  margin-bottom: 20px;
}

.auth-tabs :deep(.el-tabs__header) {
  margin-bottom: 0;
}

/* Hide the actual tabs header if we are using the link to toggle, 
   OR keep it and remove the link. Let's keep tabs as visual indicator 
   but maybe hide the header if we want clean look, 
   but actually tabs are better for UX here. 
   Wait, I implemented both tabs and link. 
   Actually, clicking tab header changes isLogin (via v-model). 
   The link at bottom is redundant but helpful. 
   Let's keep both or remove link. I'll remove the link to be cleaner 
   since tabs are obvious. */

.toggle-link {
  text-align: center;
  margin-top: 10px;
}
</style>
