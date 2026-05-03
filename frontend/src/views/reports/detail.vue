<template>
  <div class="report-detail">
    <!-- 报告预览区域 -->
    <div class="report-preview" ref="reportContent">
      <!-- 报告标题 -->
      <div class="report-header">
        <h1 style="text-align: center; margin-bottom: 10px;">体检报告</h1>
        <p style="text-align: center; color: #909399;">Medical Examination Report</p>
      </div>

      <!-- 患者信息 -->
      <div class="report-section" v-if="report && report.patient">
        <h3 class="section-title">基本信息</h3>
        <el-descriptions :column="3" border size="small">
          <el-descriptions-item label="姓名">{{ report.patient.name }}</el-descriptions-item>
          <el-descriptions-item label="性别">
            {{ report.patient.gender === 'male' ? '男' : '女' }}
          </el-descriptions-item>
          <el-descriptions-item label="年龄">
            {{ calculateAge(report.patient.birth_date) }}岁
          </el-descriptions-item>
          <el-descriptions-item label="身份证号">{{ report.patient.id_card }}</el-descriptions-item>
          <el-descriptions-item label="体检日期">{{ report.exam_record?.exam_date }}</el-descriptions-item>
          <el-descriptions-item label="报告编号">{{ report.report_id }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 异常指标汇总 -->
      <div class="report-section" v-if="abnormalResults.length > 0">
        <h3 class="section-title" style="color: #f56c6c;">
          <el-icon><Warning /></el-icon>
          异常指标汇总
        </h3>
        <el-table :data="abnormalResults" size="small" style="width: 100%">
          <el-table-column prop="exam_item.name" label="检查项目" width="200" />
          <el-table-column label="结果" width="150">
            <template #default="scope">
              <span style="color: #f56c6c; font-weight: bold;">
                {{ scope.row.value }} {{ scope.row.unit }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="reference_range" label="参考范围" width="200" />
          <el-table-column label="异常类型" width="100">
            <template #default="scope">
              <el-tag type="danger" size="small">
                {{ scope.row.abnormal_type === 'high' ? '偏高' : '偏低' }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 检查结果详情 -->
      <div class="report-section" v-if="groupedResults.length > 0">
        <h3 class="section-title">检查结果</h3>
        <div v-for="group in groupedResults" :key="group.department" class="result-group">
          <h4 class="group-title">{{ group.department }}</h4>
          <el-table :data="group.results" size="small" style="width: 100%">
            <el-table-column prop="exam_item.name" label="检查项目" width="200" />
            <el-table-column label="结果" width="150">
              <template #default="scope">
                <span :style="{ color: scope.row.is_abnormal ? '#f56c6c' : '#303133', fontWeight: scope.row.is_abnormal ? 'bold' : 'normal' }">
                  {{ scope.row.value }} {{ scope.row.unit }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="reference_range" label="参考范围" width="200" />
            <el-table-column label="状态" width="80">
              <template #default="scope">
                <el-tag v-if="scope.row.is_abnormal" type="danger" size="small">异常</el-tag>
                <el-tag v-else type="success" size="small">正常</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="doctor_comment" label="医生意见" min-width="200">
              <template #default="scope">
                {{ scope.row.doctor_comment || '-' }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>

      <!-- 总体结论 -->
      <div class="report-section" v-if="report">
        <h3 class="section-title">总体结论</h3>
        <div class="conclusion-content">
          <p style="white-space: pre-wrap;">{{ report.overall_conclusion || '暂无结论' }}</p>
        </div>
      </div>

      <!-- 健康建议 -->
      <div class="report-section" v-if="report">
        <h3 class="section-title">健康建议</h3>
        <div class="advice-content">
          <p style="white-space: pre-wrap;">{{ report.health_advice || '暂无建议' }}</p>
        </div>
      </div>

      <!-- 随访建议 -->
      <div class="report-section" v-if="report && report.follow_up_suggestions">
        <h3 class="section-title">随访建议</h3>
        <div class="follow-up-content">
          <p style="white-space: pre-wrap;">{{ report.follow_up_suggestions }}</p>
        </div>
      </div>

      <!-- 医生签名 -->
      <div class="report-section" v-if="report">
        <div class="signature-section">
          <div style="display: flex; justify-content: space-between;">
            <div>
              <p>医生签名: <span style="border-bottom: 1px solid #303133; padding: 0 50px;">
                {{ report.doctor_signature || '' }}
              </span></p>
            </div>
            <div>
              <p>日期: <span style="border-bottom: 1px solid #303133; padding: 0 50px;">
                {{ report.reviewed_at || report.created_at || '' }}
              </span></p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="action-buttons">
      <el-button @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <el-button 
        v-if="report && report.status !== 'finalized'" 
        type="primary" 
        @click="handleEdit"
      >
        <el-icon><Edit /></el-icon>
        编辑报告
      </el-button>
      <el-button type="success" @click="handlePrint">
        <el-icon><Printer /></el-icon>
        打印报告
      </el-button>
    </div>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="编辑报告"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="reportFormRef"
        :model="reportForm"
        label-width="100px"
      >
        <el-form-item label="总体结论">
          <el-input
            v-model="reportForm.overall_conclusion"
            type="textarea"
            :rows="4"
            placeholder="请输入总体结论"
          />
        </el-form-item>
        <el-form-item label="健康建议">
          <el-input
            v-model="reportForm.health_advice"
            type="textarea"
            :rows="4"
            placeholder="请输入健康建议"
          />
        </el-form-item>
        <el-form-item label="随访建议">
          <el-input
            v-model="reportForm.follow_up_suggestions"
            type="textarea"
            :rows="3"
            placeholder="请输入随访建议"
          />
        </el-form-item>
        <el-form-item label="医生签名">
          <el-input
            v-model="reportForm.doctor_signature"
            placeholder="请输入医生签名"
          />
        </el-form-item>
        <el-form-item label="报告状态">
          <el-select v-model="reportForm.status" style="width: 200px">
            <el-option label="草稿" value="draft" />
            <el-option label="已审核" value="reviewed" />
            <el-option label="已定稿" value="finalized" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getReport, updateReport } from '@/api/reports'

const route = useRoute()
const router = useRouter()

const reportId = ref(route.params.id)
const report = ref(null)
const results = ref([])
const dialogVisible = ref(false)
const reportFormRef = ref(null)
const submitting = ref(false)

const reportForm = reactive({
  overall_conclusion: '',
  health_advice: '',
  follow_up_suggestions: '',
  doctor_signature: '',
  status: ''
})

const abnormalResults = computed(() => {
  return results.value.filter(r => r.is_abnormal)
})

const groupedResults = computed(() => {
  const groups = {}
  results.value.forEach(result => {
    const dept = result.exam_item?.department?.name || '其他'
    if (!groups[dept]) {
      groups[dept] = { department: dept, results: [] }
    }
    groups[dept].results.push(result)
  })
  return Object.values(groups)
})

onMounted(() => {
  loadReport()
})

async function loadReport() {
  try {
    const result = await getReport(reportId.value)
    report.value = result
    results.value = result.results || []
  } catch (error) {
    ElMessage.error('加载报告失败')
  }
}

function goBack() {
  router.back()
}

function handleEdit() {
  if (!report.value) return
  
  Object.assign(reportForm, {
    overall_conclusion: report.value.overall_conclusion || '',
    health_advice: report.value.health_advice || '',
    follow_up_suggestions: report.value.follow_up_suggestions || '',
    doctor_signature: report.value.doctor_signature || '',
    status: report.value.status
  })
  
  dialogVisible.value = true
}

async function handleSubmit() {
  submitting.value = true
  try {
    await updateReport(reportId.value, reportForm)
    ElMessage.success('保存成功')
    dialogVisible.value = false
    loadReport()
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    submitting.value = false
  }
}

function handlePrint() {
  window.print()
}

function calculateAge(birthDate) {
  if (!birthDate) return 0
  const today = new Date()
  const birth = new Date(birthDate)
  let age = today.getFullYear() - birth.getFullYear()
  const monthDiff = today.getMonth() - birth.getMonth()
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    age--
  }
  return age
}
</script>

<style scoped>
.report-preview {
  background: #fff;
  padding: 40px;
  max-width: 900px;
  margin: 0 auto;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.report-section {
  margin-bottom: 30px;
}

.section-title {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
  border-bottom: 2px solid #409EFF;
  padding-bottom: 8px;
  margin-bottom: 15px;
}

.result-group {
  margin-bottom: 20px;
}

.group-title {
  font-size: 14px;
  font-weight: bold;
  color: #606266;
  margin-bottom: 10px;
  padding-left: 10px;
  border-left: 3px solid #409EFF;
}

.conclusion-content,
.advice-content,
.follow-up-content {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 4px;
}

.signature-section {
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid #dcdfe6;
}

.action-buttons {
  position: fixed;
  bottom: 20px;
  right: 20px;
  display: flex;
  gap: 10px;
  z-index: 100;
}

@media print {
  .action-buttons {
    display: none;
  }
  
  .report-preview {
    box-shadow: none;
    padding: 20px;
  }
}
</style>
