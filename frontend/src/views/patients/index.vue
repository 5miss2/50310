<template>
  <div class="patients-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>患者管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增患者
          </el-button>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="搜索">
          <el-input
            v-model="searchForm.search"
            placeholder="姓名/体检编号/身份证号/手机号"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="patients" style="width: 100%" v-loading="loading">
        <el-table-column prop="patient_id" label="体检编号" width="140" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="gender" label="性别" width="80">
          <template #default="scope">
            {{ scope.row.gender === 'male' ? '男' : '女' }}
          </template>
        </el-table-column>
        <el-table-column prop="birth_date" label="出生日期" width="120" />
        <el-table-column prop="id_card" label="身份证号" width="200">
          <template #default="scope">
            {{ scope.row.id_card ? maskIdCard(scope.row.id_card) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" width="130">
          <template #default="scope">
            {{ scope.row.phone ? maskPhone(scope.row.phone) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="登记时间" width="170">
          <template #default="scope">
            {{ scope.row.created_at || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">
              详情
            </el-button>
            <el-button type="success" link @click="handleEdit(scope.row)">
              编辑
            </el-button>
            <el-button type="primary" link @click="handleHistory(scope.row)">
              历史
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
        @size-change="loadPatients"
        @current-change="loadPatients"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 新增/编辑患者对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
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
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="血型">
              <el-select v-model="patientForm.blood_type" placeholder="请选择血型" style="width: 100%" clearable>
                <el-option label="A型" value="A" />
                <el-option label="B型" value="B" />
                <el-option label="AB型" value="AB" />
                <el-option label="O型" value="O" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="婚姻状况">
              <el-select v-model="patientForm.marital_status" placeholder="请选择" style="width: 100%" clearable>
                <el-option label="未婚" value="single" />
                <el-option label="已婚" value="married" />
                <el-option label="离异" value="divorced" />
                <el-option label="丧偶" value="widowed" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="职业">
          <el-input v-model="patientForm.occupation" placeholder="请输入职业" />
        </el-form-item>
        <el-form-item label="住址">
          <el-input v-model="patientForm.address" placeholder="请输入住址" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="紧急联系人">
              <el-input v-model="patientForm.emergency_contact" placeholder="请输入紧急联系人" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="紧急联系电话">
              <el-input v-model="patientForm.emergency_phone" placeholder="请输入紧急联系电话" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="既往病史">
          <el-input
            v-model="patientForm.medical_history"
            type="textarea"
            :rows="2"
            placeholder="请输入既往病史"
          />
        </el-form-item>
        <el-form-item label="过敏史">
          <el-input
            v-model="patientForm.allergic_history"
            type="textarea"
            :rows="2"
            placeholder="请输入过敏史"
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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPatients, createPatient, updatePatient } from '@/api/patients'

const router = useRouter()

const loading = ref(false)
const submitting = ref(false)
const patients = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const patientFormRef = ref(null)

const searchForm = reactive({
  search: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const patientForm = reactive({
  id: null,
  name: '',
  gender: '',
  birth_date: '',
  id_card: '',
  phone: '',
  email: '',
  blood_type: '',
  marital_status: '',
  occupation: '',
  address: '',
  emergency_contact: '',
  emergency_phone: '',
  medical_history: '',
  allergic_history: ''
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

const dialogTitle = ref('新增患者')

onMounted(() => {
  loadPatients()
})

async function loadPatients() {
  loading.value = true
  try {
    const result = await getPatients({
      page: pagination.page,
      per_page: pagination.perPage,
      search: searchForm.search
    })
    patients.value = result.patients || []
    pagination.total = result.total || 0
  } catch (error) {
    ElMessage.error('加载患者列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.page = 1
  loadPatients()
}

function handleReset() {
  searchForm.search = ''
  pagination.page = 1
  loadPatients()
}

function handleAdd() {
  isEdit.value = false
  dialogTitle.value = '新增患者'
  resetPatientForm()
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true
  dialogTitle.value = '编辑患者'
  Object.assign(patientForm, {
    id: row.id,
    name: row.name,
    gender: row.gender,
    birth_date: row.birth_date,
    id_card: row.id_card,
    phone: row.phone || '',
    email: row.email || '',
    blood_type: row.blood_type || '',
    marital_status: row.marital_status || '',
    occupation: row.occupation || '',
    address: row.address || '',
    emergency_contact: row.emergency_contact || '',
    emergency_phone: row.emergency_phone || '',
    medical_history: row.medical_history || '',
    allergic_history: row.allergic_history || ''
  })
  dialogVisible.value = true
}

function handleView(row) {
  router.push(`/patients/${row.id}`)
}

function handleHistory(row) {
  router.push(`/patients/${row.id}`)
}

function resetPatientForm() {
  Object.assign(patientForm, {
    id: null,
    name: '',
    gender: '',
    birth_date: '',
    id_card: '',
    phone: '',
    email: '',
    blood_type: '',
    marital_status: '',
    occupation: '',
    address: '',
    emergency_contact: '',
    emergency_phone: '',
    medical_history: '',
    allergic_history: ''
  })
}

async function handleSubmit() {
  const valid = await patientFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await updatePatient(patientForm.id, patientForm)
      ElMessage.success('更新成功')
    } else {
      await createPatient(patientForm)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadPatients()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '操作失败')
  } finally {
    submitting.value = false
  }
}

function maskIdCard(idCard) {
  if (!idCard) return '-'
  return idCard.replace(/(\d{6})\d{8,11}(\d{3}|\d{3}[Xx])/, '$1********$2')
}

function maskPhone(phone) {
  if (!phone) return '-'
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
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
