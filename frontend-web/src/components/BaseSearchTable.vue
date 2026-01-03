<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import apiDotNet from '@/api/apiDotNet'

const props = defineProps({
  resource: {
    type: String,
    required: true
  },
  title: {
    type: String,
    default: '管理'
  },
  columns: {
    type: Array,
    default: () => []
  },
  searchConfig: {
    type: Array,
    default: () => []
  },
  formConfig: {
    type: Array,
    default: () => []
  },
  idKey: {
    type: String,
    default: 'id'
  }
})

// Data
const tableData = ref([])
const loading = ref(false)
const searchForm = reactive({})
const dialogVisible = ref(false)
const isEdit = ref(false)
const dialogForm = reactive({})
const dialogFormRef = ref(null)

// Status color helper - returns { type, text }
const getStatusInfo = (value, field) => {
  const strValue = String(value).toLowerCase()

  // Pass/Fail or Qualified/Unqualified patterns
  if (strValue.includes('pass') || strValue.includes('合格') || strValue.includes('通过') || strValue === '1' || strValue === 'true') {
    return { type: 'success', text: value }
  }
  if (strValue.includes('fail') || strValue.includes('不合格') || strValue.includes('失败') || strValue === '0' || strValue === 'false') {
    return { type: 'danger', text: value }
  }
  if (strValue.includes('pending') || strValue.includes('待') || strValue.includes('检测中')) {
    return { type: 'warning', text: value }
  }
  if (strValue.includes('completed') || strValue.includes('完成') || strValue.includes('已')) {
    return { type: 'info', text: value }
  }

  // Default
  return { type: '', text: value }
}

// Initialize search form
props.searchConfig.forEach(item => {
  searchForm[item.prop] = ''
})

// Initialize dialog form
const initDialogForm = () => {
  props.formConfig.forEach(item => {
    dialogForm[item.prop] = item.defaultValue !== undefined ? item.defaultValue : ''
  })
}

const currentPage = ref(1)
const pageSize = ref(20)

// Computed for pagination
const pagedData = computed(() => {
  if (!tableData.value || !Array.isArray(tableData.value)) return []
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return tableData.value.slice(start, end)
})

const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1
}

const handleCurrentChange = (val) => {
  currentPage.value = val
}

// Fetch Data
const fetchData = async () => {
  loading.value = true
  try {
    // If search form has values, use search endpoint, otherwise get all
    const hasSearch = Object.values(searchForm).some(val => val !== '' && val !== null)
    let url = `/${props.resource}`
    let params = {}
    
    if (hasSearch) {
      url = `/${props.resource}/search`
      // Filter out empty strings and nulls
      params = Object.fromEntries(
        Object.entries(searchForm).filter(([_, v]) => v !== '' && v !== null)
      )
    }
    
    const res = await apiDotNet.get(url, { params })
    tableData.value = res
  } catch (error) {
    let errorMsg = '获取数据失败';
    if (error.response && error.response.data) {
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
    ElMessage.error(errorMsg)
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  fetchData()
}

const handleReset = () => {
  Object.keys(searchForm).forEach(key => {
    searchForm[key] = ''
  })
  fetchData()
}

// Add / Edit
const handleAdd = () => {
  isEdit.value = false
  initDialogForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(dialogForm, row)
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!dialogFormRef.value) return
  
  await dialogFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEdit.value) {
          const id = dialogForm[props.idKey]
          await apiDotNet.put(`/${props.resource}/${id}`, dialogForm)
          ElMessage.success('更新成功')
        } else {
          await apiDotNet.post(`/${props.resource}`, dialogForm)
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchData()
      } catch (error) {
        ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
        console.error(error)
      }
    }
  })
}

// Delete
const handleDelete = (row) => {
  ElMessageBox.confirm('确认删除该记录吗?', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const id = row[props.idKey]
      await apiDotNet.delete(`/${props.resource}/${id}`)
      ElMessage.success('删除成功')
      fetchData()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

const selectedRows = ref([])
const handleSelectionChange = (val) => {
  selectedRows.value = val
}

const handleBatchDelete = () => {
  ElMessageBox.confirm(`确认删除选中的 ${selectedRows.value.length} 条记录吗?`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      // Assuming backend supports batch delete or we loop
      // For now loop
      const promises = selectedRows.value.map(row => apiDotNet.delete(`/${props.resource}/${row[props.idKey]}`))
      await Promise.all(promises)
      ElMessage.success('批量删除成功')
      fetchData()
    } catch (error) {
      ElMessage.error('部分或全部删除失败')
    }
  })
}

onMounted(() => {
  fetchData()
})

defineExpose({
  fetchData
})
</script>

<template>
  <div class="base-search-table">
    <!-- Search Bar -->
    <el-card class="search-card" v-if="searchConfig.length > 0" shadow="never">
      <el-form :inline="true" :model="searchForm">
        <el-form-item v-for="item in searchConfig" :key="item.prop" :label="item.label">
           <el-input v-if="item.type === 'input' || !item.type" v-model="searchForm[item.prop]" :placeholder="item.placeholder || '请输入'" clearable />
           <el-date-picker 
             v-else-if="item.type === 'date'" 
             v-model="searchForm[item.prop]" 
             type="date" 
             value-format="YYYY-MM-DD"
             :placeholder="item.placeholder || '选择日期'" 
           />
           <el-select v-else-if="item.type === 'select'" v-model="searchForm[item.prop]" :placeholder="item.placeholder" clearable>
             <el-option v-for="opt in item.options" :key="opt.value" :label="opt.label" :value="opt.value" />
           </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Table & Toolbar -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <div class="left">
          <h3>{{ title }}列表</h3>
        </div>
        <div class="right">
          <el-button type="primary" @click="handleAdd">新增</el-button>
          <el-button type="danger" @click="handleBatchDelete" :disabled="selectedRows.length === 0">批量删除</el-button>
        </div>
      </div>
      
      <el-table
        v-loading="loading"
        :data="pagedData"
        @selection-change="handleSelectionChange"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column
          v-for="col in columns"
          :key="col.prop"
          :prop="col.prop"
          :label="col.label"
          :width="col.width"
          :formatter="col.formatter"
        >
          <template #default="scope" v-if="col.isStatus">
            <el-tag :type="getStatusInfo(scope.row[col.prop], col.prop).type" effect="dark">
              {{ getStatusInfo(scope.row[col.prop], col.prop).text }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="scope">
            <el-button size="small" type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" link @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
      <div class="pagination-container" v-if="tableData.length > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="tableData.length"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- Dialog -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑' + title : '新增' + title" width="50%">
       <el-form :model="dialogForm" ref="dialogFormRef" label-width="100px">
          <el-form-item 
            v-for="item in formConfig" 
            :key="item.prop" 
            :label="item.label" 
            :prop="item.prop"
            :rules="item.rules"
          >
             <el-input v-if="item.type === 'input' || !item.type" v-model="dialogForm[item.prop]" :disabled="isEdit && item.disabledEdit" />
             <el-date-picker 
               v-else-if="item.type === 'date'" 
               v-model="dialogForm[item.prop]" 
               type="date" 
               value-format="YYYY-MM-DD"
               style="width: 100%"
             />
             <el-select v-else-if="item.type === 'select'" v-model="dialogForm[item.prop]" style="width: 100%">
                <el-option v-for="opt in item.options" :key="opt.value" :label="opt.label" :value="opt.value" />
             </el-select>
          </el-form-item>
       </el-form>
       <template #footer>
          <span class="dialog-footer">
            <el-button @click="dialogVisible = false">取消</el-button>
            <el-button type="primary" @click="handleSubmit">确定</el-button>
          </span>
       </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.base-search-table {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.search-card {
  margin-bottom: 0;
}
.table-card {
  margin-bottom: 0;
}
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}
.toolbar h3 {
  margin: 0;
  font-weight: 500;
  color: #333;
}
</style>
