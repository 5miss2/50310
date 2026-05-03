<template>
  <div class="report-compare">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>历年体检数据对比</span>
          <el-button @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
        </div>
      </template>

      <!-- 患者信息 -->
      <div class="patient-info" v-if="patient">
        <el-descriptions :column="4" border size="small">
          <el-descriptions-item label="姓名">{{ patient.name }}</el-descriptions-item>
          <el-descriptions-item label="性别">
            {{ patient.gender === 'male' ? '男' : '女' }}
          </el-descriptions-item>
          <el-descriptions-item label="年龄">
            {{ calculateAge(patient.birth_date) }}岁
          </el-descriptions-item>
          <el-descriptions-item label="体检次数">
            {{ exams.length }}次
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 选择要对比的体检记录 -->
      <div class="compare-selection" style="margin-top: 20px;">
        <h4 style="margin-bottom: 10px;">选择要对比的体检记录 (可多选):</h4>
        <el-checkbox-group v-model="selectedExamIds" @change="handleSelectionChange">
          <el-checkbox
            v-for="exam in exams"
            :key="exam.exam_record.id"
            :label="exam.exam_record.id"
            style="margin-right: 20px; margin-bottom: 10px;"
          >
            {{ exam.exam_record.exam_date }} ({{ exam.exam_record.record_id }})
          </el-checkbox>
        </el-checkbox-group>
      </div>
    </el-card>

    <!-- 对比结果 -->
    <el-card style="margin-top: 20px;" v-if="selectedExams.length > 0">
      <template #header>
        <span>对比结果</span>
      </template>

      <!-- 异常指标对比 -->
      <div class="compare-section" v-if="abnormalCompare.length > 0">
        <h3 class="section-title" style="color: #f56c6c;">
          <el-icon><Warning /></el-icon>
          异常指标对比
        </h3>
        <el-table :data="abnormalCompare" border style="width: 100%">
          <el-table-column prop="itemName" label="检查项目" width="150" fixed />
          <el-table-column
            v-for="exam in selectedExams"
            :key="exam.exam_record.id"
            :label="exam.exam_record.exam_date"
            width="150"
          >
            <template #default="scope">
              <div v-if="scope.row.values[exam.exam_record.id]">
                <span 
                  :style="{ 
                    color: scope.row.values[exam.exam_record.id].is_abnormal ? '#f56c6c' : '#303133',
                    fontWeight: scope.row.values[exam.exam_record.id].is_abnormal ? 'bold' : 'normal'
                  }"
                >
                  {{ scope.row.values[exam.exam_record.id].value }}
                </span>
                <div style="font-size: 12px; color: #909399;">
                  参考: {{ scope.row.values[exam.exam_record.id].reference_range }}
                </div>
              </div>
              <span v-else style="color: #c0c4cc;">-</span>
            </template>
          </el-table-column>
          <el-table-column label="趋势分析" width="150">
            <template #default="scope">
              <el-tag :type="getTrendType(scope.row.trend)" size="small">
                {{ getTrendText(scope.row.trend) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 所有指标对比 -->
      <div class="compare-section" style="margin-top: 30px;">
        <h3 class="section-title">所有指标对比</h3>
        <el-table :data="allCompare" border style="width: 100%" max-height="500">
          <el-table-column prop="itemName" label="检查项目" width="150" fixed />
          <el-table-column
            v-for="exam in selectedExams"
            :key="exam.exam_record.id"
            :label="exam.exam_record.exam_date"
            width="150"
          >
            <template #default="scope">
              <div v-if="scope.row.values[exam.exam_record.id]">
                <span 
                  :style="{ 
                    color: scope.row.values[exam.exam_record.id].is_abnormal ? '#f56c6c' : '#303133',
                    fontWeight: scope.row.values[exam.exam_record.id].is_abnormal ? 'bold' : 'normal'
                  }"
                >
                  {{ scope.row.values[exam.exam_record.id].value }}
                  {{ scope.row.values[exam.exam_record.id].unit }}
                </span>
                <div v-if="scope.row.values[exam.exam_record.id].is_abnormal" style="font-size: 12px; color: #f56c6c;">
                  参考: {{ scope.row.values[exam.exam_record.id].reference_range }}
                </div>
              </div>
              <span v-else style="color: #c0c4cc;">-</span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <div v-else-if="exams.length > 0" style="text-align: center; padding: 40px; color: #909399;">
      请选择要对比的体检记录
    </div>
    <div v-else style="text-align: center; padding: 40px; color: #909399;">
      暂无体检记录可对比
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { compareReports } from '@/api/reports'

const route = useRoute()
const router = useRouter()

const patientId = ref(route.params.patientId)
const patient = ref(null)
const exams = ref([])
const selectedExamIds = ref([])

const selectedExams = computed(() => {
  return exams.value.filter(exam => selectedExamIds.value.includes(exam.exam_record.id))
})

const abnormalCompare = computed(() => {
  if (selectedExams.value.length === 0) return []
  
  const itemMap = {}
  
  selectedExams.value.forEach(exam => {
    exam.results?.forEach(result => {
      if (result.is_abnormal) {
        const itemName = result.exam_item?.name || '未知项目'
        if (!itemMap[itemName]) {
          itemMap[itemName] = {
            itemName,
            values: {},
            trend: 'stable'
          }
        }
        itemMap[itemName].values[exam.exam_record.id] = {
          value: result.value,
          unit: result.unit,
          reference_range: result.reference_range,
          is_abnormal: result.is_abnormal,
          numeric_value: result.numeric_value
        }
      }
    })
  })
  
  // 计算趋势
  Object.values(itemMap).forEach(item => {
    const values = Object.values(item.values)
      .filter(v => v.numeric_value !== null)
      .sort((a, b) => {
        // 按时间排序需要获取对应的exam日期，这里简化处理
        return 0
      })
    
    if (values.length >= 2) {
      const first = values[0].numeric_value
      const last = values[values.length - 1].numeric_value
      if (last > first) {
        item.trend = 'rising'
      } else if (last < first) {
        item.trend = 'falling'
      } else {
        item.trend = 'stable'
      }
    }
  })
  
  return Object.values(itemMap)
})

const allCompare = computed(() => {
  if (selectedExams.value.length === 0) return []
  
  const itemMap = {}
  
  selectedExams.value.forEach(exam => {
    exam.results?.forEach(result => {
      const itemName = result.exam_item?.name || '未知项目'
      if (!itemMap[itemName]) {
        itemMap[itemName] = {
          itemName,
          values: {}
        }
      }
      itemMap[itemName].values[exam.exam_record.id] = {
        value: result.value,
        unit: result.unit,
        reference_range: result.reference_range,
        is_abnormal: result.is_abnormal,
        numeric_value: result.numeric_value
      }
    })
  })
  
  return Object.values(itemMap)
})

onMounted(() => {
  loadCompareData()
})

async function loadCompareData() {
  try {
    const result = await compareReports(patientId.value)
    patient.value = result.patient
    exams.value = result.exams || []
    
    // 默认选择最近两次
    if (exams.value.length >= 2) {
      selectedExamIds.value = [
        exams.value[exams.value.length - 1].exam_record.id,
        exams.value[exams.value.length - 2].exam_record.id
      ]
    } else if (exams.value.length === 1) {
      selectedExamIds.value = [exams.value[0].exam_record.id]
    }
  } catch (error) {
    ElMessage.error('加载对比数据失败')
  }
}

function goBack() {
  router.back()
}

function handleSelectionChange() {
  // 选择变化时自动更新对比数据
}

function getTrendType(trend) {
  const types = {
    rising: 'danger',
    falling: 'warning',
    stable: 'info'
  }
  return types[trend] || 'info'
}

function getTrendText(trend) {
  const texts = {
    rising: '上升',
    falling: '下降',
    stable: '稳定'
  }
  return texts[trend] || '稳定'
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
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.patient-info {
  margin-bottom: 20px;
}

.compare-selection {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
}

.section-title {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
  border-bottom: 2px solid #409EFF;
  padding-bottom: 8px;
  margin-bottom: 15px;
}
</style>
