<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.patients }}</div>
              <div class="stat-label">患者总数</div>
            </div>
            <div class="stat-icon patients">
              <el-icon :size="40"><User /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.todayExams }}</div>
              <div class="stat-label">今日体检</div>
            </div>
            <div class="stat-icon exams">
              <el-icon :size="40"><List /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.abnormal }}</div>
              <div class="stat-label">异常指标</div>
            </div>
            <div class="stat-icon abnormal">
              <el-icon :size="40"><Warning /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.reports }}</div>
              <div class="stat-label">报告总数</div>
            </div>
            <div class="stat-icon reports">
              <el-icon :size="40"><Document /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近体检记录</span>
          </template>
          <el-table :data="recentExams" style="width: 100%">
            <el-table-column prop="record_id" label="体检编号" width="140" />
            <el-table-column prop="patient_name" label="患者姓名" width="100" />
            <el-table-column prop="exam_date" label="体检日期" width="120">
              <template #default="scope">
                {{ scope.row.exam_date || '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)">
                  {{ getStatusText(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button type="primary" link @click="viewExam(scope.row)">
                  查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近报告</span>
          </template>
          <el-table :data="recentReports" style="width: 100%">
            <el-table-column prop="report_id" label="报告编号" width="140" />
            <el-table-column prop="patient_name" label="患者姓名" width="100" />
            <el-table-column prop="created_at" label="生成时间" width="160">
              <template #default="scope">
                {{ scope.row.created_at || '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="getReportStatusType(scope.row.status)">
                  {{ getReportStatusText(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button type="primary" link @click="viewReport(scope.row)">
                  查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="4">
              <div class="quick-action" @click="goToPatients">
                <el-icon :size="40" color="#409EFF"><UserPlus /></el-icon>
                <div class="action-text">新增患者</div>
              </div>
            </el-col>
            <el-col :span="4">
              <div class="quick-action" @click="goToExams">
                <el-icon :size="40" color="#67C23A"><Edit /></el-icon>
                <div class="action-text">录入结果</div>
              </div>
            </el-col>
            <el-col :span="4">
              <div class="quick-action" @click="goToReports">
                <el-icon :size="40" color="#E6A23C"><DocumentAdd /></el-icon>
                <div class="action-text">生成报告</div>
              </div>
            </el-col>
            <el-col :span="4">
              <div class="quick-action">
                <el-icon :size="40" color="#909399"><DataAnalysis /></el-icon>
                <div class="action-text">数据统计</div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getPatients } from '@/api/patients'
import { getExamRecords } from '@/api/exams'
import { getReports } from '@/api/reports'

const router = useRouter()

const stats = ref({
  patients: 0,
  todayExams: 0,
  abnormal: 0,
  reports: 0
})

const recentExams = ref([])
const recentReports = ref([])

onMounted(() => {
  loadData()
})

async function loadData() {
  try {
    // 加载患者统计
    const patientsResult = await getPatients({ per_page: 1 })
    stats.value.patients = patientsResult.total || 0

    // 加载体检记录
    const examsResult = await getExamRecords({ per_page: 5 })
    recentExams.value = (examsResult.records || []).map(item => ({
      ...item,
      patient_name: item.patient?.name || '-'
    }))

    // 加载报告
    const reportsResult = await getReports({ per_page: 5 })
    stats.value.reports = reportsResult.total || 0
    recentReports.value = (reportsResult.reports || []).map(item => ({
      ...item,
      patient_name: item.patient?.name || '-'
    }))
  } catch (error) {
    console.error('加载数据失败:', error)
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

function getReportStatusType(status) {
  const types = {
    draft: 'info',
    reviewed: 'warning',
    finalized: 'success'
  }
  return types[status] || 'info'
}

function getReportStatusText(status) {
  const texts = {
    draft: '草稿',
    reviewed: '已审核',
    finalized: '已定稿'
  }
  return texts[status] || status
}

function viewExam(row) {
  router.push(`/exams/records/${row.id}`)
}

function viewReport(row) {
  router.push(`/reports/${row.id}`)
}

function goToPatients() {
  router.push('/patients')
}

function goToExams() {
  router.push('/exams')
}

function goToReports() {
  router.push('/reports')
}
</script>

<style scoped>
.stat-card {
  cursor: pointer;
}

.stat-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.stat-icon {
  width: 80px;
  height: 80px;
  border-radius: 10px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.stat-icon.patients {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.stat-icon.exams {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
}

.stat-icon.abnormal {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: #fff;
}

.stat-icon.reports {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: #fff;
}

.quick-action {
  text-align: center;
  padding: 20px;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.3s;
}

.quick-action:hover {
  background-color: #f5f7fa;
}

.action-text {
  margin-top: 10px;
  color: #606266;
  font-size: 14px;
}
</style>
