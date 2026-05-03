<template>
  <div class="patient-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>患者详情</span>
          <div>
            <el-button @click="goBack">
              <el-icon><ArrowLeft /></el-icon>
              返回
            </el-button>
            <el-button type="primary" @click="handleEdit">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="3" border v-if="patient">
        <el-descriptions-item label="体检编号">{{ patient.patient_id }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ patient.name }}</el-descriptions-item>
        <el-descriptions-item label="性别">
          {{ patient.gender === 'male' ? '男' : '女' }}
        </el-descriptions-item>
        <el-descriptions-item label="出生日期">{{ patient.birth_date }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ patient.id_card }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ patient.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ patient.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="血型">{{ patient.blood_type || '-' }}</el-descriptions-item>
        <el-descriptions-item label="婚姻状况">
          {{ getMaritalStatusText(patient.marital_status) }}
        </el-descriptions-item>
        <el-descriptions-item label="职业">{{ patient.occupation || '-' }}</el-descriptions-item>
        <el-descriptions-item label="住址" :span="2">{{ patient.address || '-' }}</el-descriptions-item>
        <el-descriptions-item label="紧急联系人">{{ patient.emergency_contact || '-' }}</el-descriptions-item>
        <el-descriptions-item label="紧急联系电话">{{ patient.emergency_phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="登记时间">{{ patient.created_at }}</el-descriptions-item>
        <el-descriptions-item label="既往病史" :span="3">{{ patient.medical_history || '-' }}</el-descriptions-item>
        <el-descriptions-item label="过敏史" :span="3">{{ patient.allergic_history || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>体检历史</span>
          <el-button type="primary" @click="handleNewExam">
            <el-icon><Plus /></el-icon>
            新建体检
          </el-button>
        </div>
      </template>

      <el-table :data="examHistory" style="width: 100%" v-loading="loading">
        <el-table-column prop="record_id" label="体检编号" width="140" />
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
        <el-table-column label="异常指标" width="100">
          <template #default="scope">
            <el-tag v-if="scope.row.abnormal_results?.length > 0" type="danger">
              {{ scope.row.abnormal_results.length }}项
            </el-tag>
            <span v-else>无</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button type="primary" link @click="viewExam(scope.row)">
              详情
            </el-button>
            <el-button type="success" link @click="compareWithHistory(scope.row)">
              对比
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="编辑患者"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="patientFormRef"
        :model="patientForm"
        :rules="patientRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="patientForm.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-select v-model="patientForm.gender" placeholder="请选择性别" style="width: 100%">
                <el-option label="男" value="male" />
                <el-option label="女" value="female" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="出生日期" prop="birth_date">
              <el-date-picker
                v-model="patientForm.birth_date"
                type="date"
                placeholder="选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="身份证号" prop="id_card">
              <el-input v-model="patientForm.id_card" placeholder="请输入身份证号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="手机号">
              <el-input v-model="patientForm.phone" placeholder="请输入手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱">
              <el-input v-model="patientForm.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getPatient, getPatientHistory, updatePatient, createExamRecord } from '@/api/patients'
import { getExamRecord } from '@/api/exams'

const route = useRoute()
const router = useRouter()

const patientId = ref(route.params.id)
const patient = ref(null)
const examHistory = ref([])
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const patientFormRef = ref(null)

const patientForm = reactive({
  name: '',
  gender: '',
  birth_date: '',
  id_card: '',
  phone: '',
  email: ''
})

const patientRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  birth_date: [{ required: true, message: '请选择出生日期', trigger: 'change' }],
  id_card: [
    { required: true, message: '请输入身份证号', trigger: 'blur' },
    { pattern: /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/, message: '身份证号格式不正确', trigger: 'blur' }
  ]
}

onMounted(() => {
  loadPatientDetail()
})

async function loadPatientDetail() {
  loading.value = true
  try {
    const [patientResult, historyResult] = await Promise.all([
      getPatient(patientId.value),
      getPatientHistory(patientId.value)
    ])
    patient.value = patientResult
    examHistory.value = historyResult.exam_history || []
  } catch (error) {
    ElMessage.error('加载患者详情失败')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}

function handleEdit() {
  if (!patient.value) return
  
  Object.assign(patientForm, {
    name: patient.value.name,
    gender: patient.value.gender,
    birth_date: patient.value.birth_date,
    id_card: patient.value.id_card,
    phone: patient.value.phone || '',
    email: patient.value.email || ''
  })
  
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await patientFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await updatePatient(patientId.value, patientForm)
    ElMessage.success('更新成功')
    dialogVisible.value = false
    loadPatientDetail()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '更新失败')
  } finally {
    submitting.value = false
  }
}

async function handleNewExam() {
  try {
    const result = await createExamRecord({
      patient_id: patientId.value
    })
    ElMessage.success('体检记录创建成功')
    router.push(`/exams/records/${result.record.id}`)
  } catch (error) {
    ElMessage.error('创建体检记录失败')
  }
}

function viewExam(row) {
  router.push(`/exams/records/${row.id}`)
}

function compareWithHistory(row) {
  router.push(`/compare/${patientId.value}`)
}

function getMaritalStatusText(status) {
  const texts = {
    single: '未婚',
    married: '已婚',
    divorced: '离异',
    widowed: '丧偶'
  }
  return texts[status] || '-'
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
</style>
