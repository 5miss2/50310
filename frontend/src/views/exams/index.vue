<template>
  <div class="exams-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>体检管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新建体检
          </el-button>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable style="width: 120px">
            <el-option label="待开始" value="pending" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
            <el-option label="已报告" value="reported" />
          </el-select>
        </el-form-item>
        <el-form-item label="搜索">
          <el-input
            v-model="searchForm.search"
            placeholder="体检编号/患者姓名"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="examRecords" style="width: 100%" v-loading="loading">
        <el-table-column prop="record_id" label="体检编号" width="140" />
        <el-table-column label="患者信息" width="200">
          <template #default="scope">
            <div>
              <div>{{ scope.row.patient?.name || '-' }}</div>
              <div style="color: #909399; font-size: 12px;">
                {{ scope.row.patient?.gender === 'male' ? '男' : '女' }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="exam_date" label="体检日期" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_price" label="总费用" width="100">
          <template #default="scope">
            ¥{{ scope.row.total_price || 0 }}
          </template>
        </el-table-column>
        <el-table-column prop="payment_status" label="支付状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.payment_status === 'paid' ? 'success' : 'warning'">
              {{ scope.row.payment_status === 'paid' ? '已支付' : '未支付' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">
              详情
            </el-button>
            <el-button 
              v-if="scope.row.status !== 'reported'" 
              type="success" 
              link 
              @click="handleInput(scope.row)"
            >
              录入结果
            </el-button>
            <el-button 
              v-if="scope.row.status === 'completed'" 
              type="warning" 
              link 
              @click="handleGenerateReport(scope.row)"
            >
              生成报告
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.perPage"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadExamRecords"
        @current-change="loadExamRecords"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 新建体检对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="新建体检"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="examFormRef"
        :model="examForm"
        :rules="examRules"
        label-width="100px"
      >
        <el-form-item label="选择患者" prop="patient_id">
          <el-select
            v-model="examForm.patient_id"
            filterable
            placeholder="请输入患者姓名搜索"
            style="width: 100%"
          >
            <el-option
              v-for="patient in patientOptions"
              :key="patient.id"
              :label="`${patient.name} (${patient.patient_id})`"
              :value="patient.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="体检日期">
          <el-date-picker
            v-model="examForm.exam_date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="examForm.notes"
            type="textarea"
            :rows="2"
            placeholder="请输入备注"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getExamRecords, createExamRecord, updateExamStatus } from '@/api/exams'
import { getPatients, createExamRecord as createExamRecordFromPatient } from '@/api/patients'
import { generateReport } from '@/api/reports'

const router = useRouter()

const loading = ref(false)
const submitting = ref(false)
const examRecords = ref([])
const dialogVisible = ref(false)
const examFormRef = ref(null)
const patientOptions = ref([])

const searchForm = reactive({
  status: '',
  search: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const examForm = reactive({
  patient_id: null,
  exam_date: '',
  notes: ''
})

const examRules = {
  patient_id: [{ required: true, message: '请选择患者', trigger: 'change' }]
}

onMounted(() => {
  loadExamRecords()
  loadPatients()
})

async function loadExamRecords() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.perPage
    }
    if (searchForm.status) {
      params.status = searchForm.status
    }
    if (searchForm.search) {
      params.search = searchForm.search
    }
    
    const result = await getExamRecords(params)
    examRecords.value = result.records || []
    pagination.total = result.total || 0
  } catch (error) {
    ElMessage.error('加载体检记录失败')
  } finally {
    loading.value = false
  }
}

async function loadPatients() {
  try {
    const result = await getPatients({ per_page: 100 })
    patientOptions.value = result.patients || []
  } catch (error) {
    console.error('加载患者列表失败:', error)
  }
}

function handleSearch() {
  pagination.page = 1
  loadExamRecords()
}

function handleReset() {
  searchForm.status = ''
  searchForm.search = ''
  pagination.page = 1
  loadExamRecords()
}

function handleAdd() {
  examForm.patient_id = null
  examForm.exam_date = ''
  examForm.notes = ''
  dialogVisible.value = true
}

function handleView(row) {
  router.push(`/exams/records/${row.id}`)
}

function handleInput(row) {
  router.push(`/exams/records/${row.id}`)
}

async function handleGenerateReport(row) {
  try {
    await ElMessageBox.confirm('确定要生成报告吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const result = await generateReport(row.id)
    ElMessage.success('报告生成成功')
    router.push(`/reports/${result.report.id}`)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('生成报告失败')
    }
  }
}

async function handleSubmit() {
  const valid = await examFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    const result = await createExamRecord(examForm)
    ElMessage.success('创建成功')
    dialogVisible.value = false
    loadExamRecords()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '创建失败')
  } finally {
    submitting.value = false
  }
}

function getStatusType(status) {
  const types = {
    pending: 'info',
    in_progress: 'warning',
    completed: 'success',
    reported: 'primary'
  }
  return types[status] || 'info'
}

function getStatusText(status) {
  const texts = {
    pending: '待开始',
    in_progress: '进行中',
    completed: '已完成',
    reported: '已报告'
  }
  return texts[status] || status
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}
</style>
