<template>
  <div class="reports-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>报告管理</span>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable style="width: 120px">
            <el-option label="草稿" value="draft" />
            <el-option label="已审核" value="reviewed" />
            <el-option label="已定稿" value="finalized" />
          </el-select>
        </el-form-item>
        <el-form-item label="搜索">
          <el-input
            v-model="searchForm.search"
            placeholder="报告编号/患者姓名"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="reports" style="width: 100%" v-loading="loading">
        <el-table-column prop="report_id" label="报告编号" width="140" />
        <el-table-column label="患者信息" width="200">
          <template #default="scope">
            <div>
              <div>{{ scope.row.patient?.name || '-' }}</div>
              <div style="color: #909399; font-size: 12px;">
                体检日期: {{ scope.row.exam_record?.exam_date || '-' }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="异常指标" width="120">
          <template #default="scope">
            <el-tag v-if="scope.row.abnormal_count > 0" type="danger">
              {{ scope.row.abnormal_count }}项
            </el-tag>
            <span v-else>无</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="生成时间" width="170" />
        <el-table-column prop="reviewed_at" label="审核时间" width="170">
          <template #default="scope">
            {{ scope.row.reviewed_at || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">
              查看
            </el-button>
            <el-button 
              v-if="scope.row.status !== 'finalized'" 
              type="success" 
              link 
              @click="handleEdit(scope.row)"
            >
              编辑
            </el-button>
            <el-button 
              v-if="scope.row.status === 'draft'" 
              type="warning" 
              link 
              @click="handleReview(scope.row)"
            >
              审核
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
        @size-change="loadReports"
        @current-change="loadReports"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getReports, updateReport } from '@/api/reports'

const router = useRouter()

const loading = ref(false)
const reports = ref([])

const searchForm = reactive({
  status: '',
  search: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

onMounted(() => {
  loadReports()
})

async function loadReports() {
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
    
    const result = await getReports(params)
    reports.value = (result.reports || []).map(report => ({
      ...report,
      abnormal_count: report.abnormal_results?.length || 0
    }))
    pagination.total = result.total || 0
  } catch (error) {
    ElMessage.error('加载报告列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.page = 1
  loadReports()
}

function handleReset() {
  searchForm.status = ''
  searchForm.search = ''
  pagination.page = 1
  loadReports()
}

function handleView(row) {
  router.push(`/reports/${row.id}`)
}

function handleEdit(row) {
  router.push(`/reports/${row.id}`)
}

async function handleReview(row) {
  try {
    await ElMessageBox.confirm('确定要审核该报告吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await updateReport(row.id, { status: 'reviewed' })
    ElMessage.success('审核成功')
    loadReports()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('审核失败')
    }
  }
}

function getStatusType(status) {
  const types = {
    draft: 'info',
    reviewed: 'warning',
    finalized: 'success'
  }
  return types[status] || 'info'
}

function getStatusText(status) {
  const texts = {
    draft: '草稿',
    reviewed: '已审核',
    finalized: '已定稿'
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
