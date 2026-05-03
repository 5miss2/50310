<template>
  <div class="exam-record-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>体检记录详情</span>
          <div>
            <el-button @click="goBack">
              <el-icon><ArrowLeft /></el-icon>
              返回
            </el-button>
            <el-button 
              v-if="examRecord && examRecord.status !== 'reported'"
              type="success" 
              @click="handleAddItems"
            >
              <el-icon><Plus /></el-icon>
              添加检查项目
            </el-button>
            <el-button 
              v-if="examRecord && examRecord.status !== 'reported'"
              type="primary" 
              @click="handleStartExam"
              :disabled="examRecord?.status === 'in_progress'"
            >
              开始体检
            </el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="3" border v-if="examRecord">
        <el-descriptions-item label="体检编号">{{ examRecord.record_id }}</el-descriptions-item>
        <el-descriptions-item label="体检日期">{{ examRecord.exam_date }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(examRecord.status)">
            {{ getStatusText(examRecord.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="患者姓名">{{ examRecord.patient?.name }}</el-descriptions-item>
        <el-descriptions-item label="性别">
          {{ examRecord.patient?.gender === 'male' ? '男' : '女' }}
        </el-descriptions-item>
        <el-descriptions-item label="总费用">¥{{ examRecord.total_price || 0 }}</el-descriptions-item>
        <el-descriptions-item label="支付状态">
          <el-tag :type="examRecord.payment_status === 'paid' ? 'success' : 'warning'">
            {{ examRecord.payment_status === 'paid' ? '已支付' : '未支付' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ examRecord.created_at }}</el-descriptions-item>
        <el-descriptions-item label="备注">{{ examRecord.notes || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 检查结果录入区域 -->
    <el-card style="margin-top: 20px;" v-if="examRecord">
      <template #header>
        <div class="card-header">
          <span>检查结果</span>
          <div>
            <el-button 
              type="success" 
              @click="saveAllResults"
              :disabled="examRecord.status !== 'in_progress'"
            >
              保存所有结果
            </el-button>
          </div>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane 
          v-for="group in groupedResults" 
          :key="group.department" 
          :label="`${group.department} (${group.results.length})`"
        >
          <el-table :data="group.results" style="width: 100%">
            <el-table-column prop="exam_item.name" label="检查项目" width="200" />
            <el-table-column label="结果" width="250">
              <template #default="scope">
                <el-input
                  v-model="scope.row.value"
                  placeholder="请输入结果"
                  :disabled="examRecord.status !== 'in_progress'"
                  @blur="handleResultChange(scope.row)"
                >
                  <template #append>
                    {{ scope.row.unit || scope.row.exam_item?.unit }}
                  </template>
                </el-input>
              </template>
            </el-table-column>
            <el-table-column prop="reference_range" label="参考范围" width="200">
              <template #default="scope">
                <span>{{ scope.row.reference_range || '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="scope">
                <el-tag 
                  v-if="scope.row.is_abnormal" 
                  type="danger"
                >
                  异常
                </el-tag>
                <el-tag 
                  v-else-if="scope.row.status === 'completed'" 
                  type="success"
                >
                  正常
                </el-tag>
                <el-tag v-else type="info">
                  待录入
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="doctor_comment" label="医生意见" min-width="200">
              <template #default="scope">
                <el-input
                  v-model="scope.row.doctor_comment"
                  type="textarea"
                  :rows="2"
                  placeholder="请输入医生意见"
                  :disabled="examRecord.status !== 'in_progress'"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>

      <div v-if="groupedResults.length === 0" style="text-align: center; padding: 40px; color: #909399;">
        暂无检查项目
      </div>
    </el-card>

    <!-- 异常结果汇总 -->
    <el-card style="margin-top: 20px;" v-if="abnormalResults.length > 0">
      <template #header>
        <span style="color: #f56c6c;">
          <el-icon><Warning /></el-icon>
          异常结果汇总 ({{ abnormalResults.length }}项)
        </span>
      </template>
      <el-table :data="abnormalResults" style="width: 100%">
        <el-table-column prop="exam_item.name" label="检查项目" width="200" />
        <el-table-column label="结果" width="200">
          <template #default="scope">
            <span style="color: #f56c6c; font-weight: bold;">
              {{ scope.row.value }} {{ scope.row.unit || scope.row.exam_item?.unit }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="reference_range" label="参考范围" width="200" />
        <el-table-column prop="abnormal_type" label="异常类型" width="100">
          <template #default="scope">
            <el-tag type="danger">
              {{ scope.row.abnormal_type === 'high' ? '偏高' : '偏低' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加检查项目对话框 -->
    <el-dialog
      v-model="addItemsDialogVisible"
      title="添加检查项目"
      width="800px"
    >
      <div class="search-bar">
        <el-input
          v-model="itemSearchKeyword"
          placeholder="搜索检查项目名称"
          clearable
          style="width: 300px; margin-right: 10px;"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="searchExamItems">搜索</el-button>
      </div>
      
      <el-table
        :data="filteredExamItems"
        style="width: 100%; margin-top: 20px;"
        @selection-change="handleItemSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="name" label="项目名称" width="200" />
        <el-table-column prop="code" label="项目编码" width="120" />
        <el-table-column prop="department_name" label="所属科室" width="120" />
        <el-table-column prop="unit" label="单位" width="100" />
        <el-table-column prop="reference_range_display" label="参考范围" min-width="200" />
      </el-table>
      
      <div v-if="availableExamItems.length === 0" style="text-align: center; padding: 40px; color: #909399;">
        所有检查项目都已添加
      </div>
      
      <template #footer>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>已选择 {{ selectedItemIds.length }} 项</span>
          <div>
            <el-button @click="addItemsDialogVisible = false">取消</el-button>
            <el-button 
              type="primary" 
              :disabled="selectedItemIds.length === 0"
              :loading="addingItems"
              @click="handleAddSelectedItems"
            >
              添加选中项目
            </el-button>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getExamRecord, updateExamResult, updateExamStatus, getExamItems, addItemsToRecord } from '@/api/exams'
import { generateReport } from '@/api/reports'

const route = useRoute()
const router = useRouter()

const recordId = ref(route.params.id)
const examRecord = ref(null)
const activeTab = ref('')
const loading = ref(false)

const results = ref([])

// 添加检查项目相关的变量
const addItemsDialogVisible = ref(false)
const allExamItems = ref([])
const itemSearchKeyword = ref('')
const selectedItemIds = ref([])
const addingItems = ref(false)

const groupedResults = computed(() => {
  const groups = {}
  results.value.forEach(result => {
    const dept = result.exam_item?.department?.name || '其他'
    if (!groups[dept]) {
      groups[dept] = { department: dept, results: [] }
    }
    groups[dept].results.push(result)
  })
  
  const grouped = Object.values(groups)
  if (grouped.length > 0 && !activeTab.value) {
    activeTab.value = grouped[0].department
  }
  return grouped
})

const abnormalResults = computed(() => {
  return results.value.filter(r => r.is_abnormal)
})

// 计算可用的检查项目（排除已添加的）
const availableExamItems = computed(() => {
  const existingItemIds = results.value.map(r => r.exam_item_id)
  return allExamItems.value.filter(item => !existingItemIds.includes(item.id))
})

// 过滤后的检查项目（搜索过滤）
const filteredExamItems = computed(() => {
  if (!itemSearchKeyword.value) {
    return availableExamItems.value
  }
  const keyword = itemSearchKeyword.value.toLowerCase()
  return availableExamItems.value.filter(item => 
    item.name.toLowerCase().includes(keyword) || 
    item.code.toLowerCase().includes(keyword)
  )
})

onMounted(() => {
  loadExamRecord()
  loadAllExamItems()
})

async function loadExamRecord() {
  loading.value = true
  try {
    const result = await getExamRecord(recordId.value)
    examRecord.value = result
    results.value = result.results || []
  } catch (error) {
    ElMessage.error('加载体检记录失败')
  } finally {
    loading.value = false
  }
}

async function loadAllExamItems() {
  try {
    const items = await getExamItems()
    // 为每个项目添加参考范围显示
    allExamItems.value = items.map(item => ({
      ...item,
      department_name: item.department?.name || '未知科室',
      reference_range_display: item.reference_range || '-'
    }))
  } catch (error) {
    console.error('加载检查项目失败:', error)
  }
}

function goBack() {
  router.back()
}

function handleAddItems() {
  itemSearchKeyword.value = ''
  selectedItemIds.value = []
  addItemsDialogVisible.value = true
}

function searchExamItems() {
  // 搜索逻辑已在computed中处理
}

function handleItemSelectionChange(selection) {
  selectedItemIds.value = selection.map(item => item.id)
}

async function handleAddSelectedItems() {
  if (selectedItemIds.value.length === 0) {
    ElMessage.warning('请选择要添加的检查项目')
    return
  }
  
  addingItems.value = true
  try {
    const result = await addItemsToRecord(recordId.value, selectedItemIds.value)
    ElMessage.success(result.message || '添加成功')
    addItemsDialogVisible.value = false
    loadExamRecord()
  } catch (error) {
    ElMessage.error('添加失败')
  } finally {
    addingItems.value = false
  }
}

async function handleStartExam() {
  if (examRecord.value.status === 'pending') {
    try {
      await updateExamStatus(recordId.value, 'in_progress')
      examRecord.value.status = 'in_progress'
      ElMessage.success('已开始体检')
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }
}

async function handleResultChange(result) {
  if (!result.value) return
  
  try {
    await updateExamResult(result.id, {
      value: result.value,
      status: 'completed'
    })
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

async function saveAllResults() {
  try {
    const pendingResults = results.value.filter(r => r.status !== 'completed' && r.value)
    
    for (const result of pendingResults) {
      await updateExamResult(result.id, {
        value: result.value,
        doctor_comment: result.doctor_comment,
        status: 'completed'
      })
    }
    
    // 检查是否所有结果都已完成
    const allCompleted = results.value.every(r => r.status === 'completed')
    
    if (allCompleted) {
      await ElMessageBox.confirm(
        '所有检查项目已完成，是否更新体检状态为已完成？',
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      await updateExamStatus(recordId.value, 'completed')
      examRecord.value.status = 'completed'
      
      ElMessage.success('体检已完成')
    } else {
      ElMessage.success('保存成功')
    }
    
    loadExamRecord()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('保存失败')
    }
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
</style>
