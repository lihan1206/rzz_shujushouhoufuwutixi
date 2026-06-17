<template>
  <div class="page-card">
    <div class="page-header">
      <h2>材料审核</h2>
    </div>

    <div class="filter-bar">
      <el-input v-model="keyword" placeholder="搜索项目名称" style="width:260px;" clearable @clear="loadList" @keyup.enter="loadList">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button @click="loadList">查询</el-button>
    </div>

    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="name" label="软件名称" min-width="200" show-overflow-tooltip />
      <el-table-column prop="version" label="版本号" width="90" align="center" />
      <el-table-column prop="copyright_owner" label="著作权人" width="160" />
      <el-table-column prop="category" label="类别" width="110" />
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag type="warning" size="small">待审核</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="material_count" label="材料数" width="80" align="center" />
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="openAudit(row)">审核</el-button>
          <el-button link type="primary" size="small" @click="viewHistory(row)">历史</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="perPage"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadList"
      />
    </div>

    <el-dialog v-model="auditDialogVisible" title="材料审核" width="520px" :close-on-click-modal="false">
      <div v-if="currentProject" style="margin-bottom:16px;">
        <p><strong>项目：</strong>{{ currentProject.name }} {{ currentProject.version }}</p>
        <p><strong>著作权人：</strong>{{ currentProject.copyright_owner }}</p>
        <p><strong>材料数量：</strong>{{ currentProject.material_count }} 份</p>
      </div>

      <el-divider />

      <el-form :model="auditForm" label-width="80px">
        <el-form-item label="审核结果">
          <el-radio-group v-model="auditForm.status">
            <el-radio value="approved">通过</el-radio>
            <el-radio value="needs_supplement">需补充</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审核意见">
          <el-input v-model="auditForm.comment" type="textarea" :rows="4" placeholder="请填写审核意见" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="auditDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="auditLoading" @click="submitAudit">提交审核</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="historyDialogVisible" title="审核历史" width="600px">
      <el-timeline v-if="auditHistory.length > 0">
        <el-timeline-item v-for="record in auditHistory" :key="record.id"
          :timestamp="record.audited_at" placement="top"
          :type="record.status === 'approved' ? 'success' : record.status === 'needs_supplement' ? 'warning' : 'info'">
          <p><strong>审核人：</strong>{{ record.auditor_name }}</p>
          <p><strong>结果：</strong>
            <el-tag size="small" :type="record.status === 'approved' ? 'success' : 'warning'">
              {{ record.status === 'approved' ? '通过' : record.status === 'needs_supplement' ? '需补充' : '待审核' }}
            </el-tag>
          </p>
          <p v-if="record.comment"><strong>意见：</strong>{{ record.comment }}</p>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="暂无审核记录" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { auditApi } from '../api'
import { ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = ref(20)
const keyword = ref('')
const loading = ref(false)

const auditDialogVisible = ref(false)
const auditLoading = ref(false)
const currentProject = ref(null)
const auditForm = reactive({ status: 'approved', comment: '' })

const historyDialogVisible = ref(false)
const auditHistory = ref([])

async function loadList() {
  loading.value = true
  try {
    const res = await auditApi.pending({ page: page.value, per_page: perPage.value })
    list.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (e) {}
  loading.value = false
}

function openAudit(row) {
  currentProject.value = row
  auditForm.status = 'approved'
  auditForm.comment = ''
  auditDialogVisible.value = true
}

async function submitAudit() {
  if (!currentProject.value) return
  auditLoading.value = true
  try {
    await auditApi.create(currentProject.value.id, {
      status: auditForm.status,
      comment: auditForm.comment,
    })
    ElMessage.success('审核完成')
    auditDialogVisible.value = false
    loadList()
  } catch (e) {}
  auditLoading.value = false
}

async function viewHistory(row) {
  try {
    const res = await auditApi.list(row.id)
    auditHistory.value = res.data || []
    historyDialogVisible.value = true
  } catch (e) {}
}

onMounted(loadList)
</script>
