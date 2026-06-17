<template>
  <div class="page-card">
    <div class="page-header">
      <h2>提交跟踪</h2>
    </div>

    <div class="filter-bar">
      <el-input v-model="keyword" placeholder="搜索项目名称" style="width:260px;" clearable @clear="loadProjects" @keyup.enter="loadProjects">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="statusFilter" placeholder="提交状态" clearable style="width:140px;" @change="loadProjects">
        <el-option label="已提交" value="submitted" />
        <el-option label="已受理" value="accepted" />
        <el-option label="审查中" value="reviewing" />
        <el-option label="已授权" value="granted" />
        <el-option label="已驳回" value="rejected" />
      </el-select>
      <el-button @click="loadProjects">查询</el-button>
    </div>

    <el-table :data="projects" v-loading="loading" stripe>
      <el-table-column prop="name" label="软件名称" min-width="200" show-overflow-tooltip />
      <el-table-column prop="version" label="版本号" width="90" align="center" />
      <el-table-column prop="copyright_owner" label="著作权人" width="160" />
      <el-table-column label="项目状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="viewSubmissions(row)">查看记录</el-button>
          <el-button link type="primary" size="small" @click="openUpdate(row)">更新状态</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="perPage"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadProjects"
      />
    </div>

    <!-- 提交记录弹窗 -->
    <el-dialog v-model="recordDialogVisible" :title="`提交记录 - ${currentName}`" width="640px">
      <el-timeline v-if="submissionList.length > 0">
        <el-timeline-item v-for="sub in submissionList" :key="sub.id"
          :timestamp="sub.submit_time" placement="top"
          :type="subTimelineType(sub.status)">
          <div class="timeline-card">
            <p><strong>渠道：</strong>{{ channelLabel(sub.channel) }}</p>
            <p><strong>状态：</strong>
              <el-tag size="small" :type="subStatusType(sub.status)">{{ subStatusLabel(sub.status) }}</el-tag>
            </p>
            <p v-if="sub.receipt_no"><strong>受理编号：</strong>{{ sub.receipt_no }}</p>
            <p v-if="sub.remark"><strong>备注：</strong>{{ sub.remark }}</p>
            <p v-if="sub.updater_name"><strong>更新人：</strong>{{ sub.updater_name }}</p>
          </div>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="暂无提交记录" />
    </el-dialog>

    <!-- 更新状态弹窗 -->
    <el-dialog v-model="updateDialogVisible" title="更新提交状态" width="480px" :close-on-click-modal="false">
      <div v-if="submissionList.length === 0" style="padding:20px;text-align:center;color:#8c8c8c;">
        该项目暂无提交记录
      </div>
      <el-form v-else :model="updateForm" label-width="80px">
        <el-form-item label="选择记录">
          <el-select v-model="updateForm.sid" style="width:100%;">
            <el-option v-for="sub in submissionList" :key="sub.id" :label="`${sub.submit_time} - ${channelLabel(sub.channel)}`" :value="sub.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="受理编号">
          <el-input v-model="updateForm.receipt_no" placeholder="填写后更新" />
        </el-form-item>
        <el-form-item label="最新状态">
          <el-select v-model="updateForm.status" style="width:100%;">
            <el-option label="待受理" value="pending" />
            <el-option label="已受理" value="accepted" />
            <el-option label="审查中" value="reviewing" />
            <el-option label="已授权" value="granted" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="updateForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="updateDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="updateLoading" @click="submitUpdate" :disabled="submissionList.length === 0">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { projectApi, submissionApi } from '../api'
import { ElMessage } from 'element-plus'

const projects = ref([])
const total = ref(0)
const page = ref(1)
const perPage = ref(20)
const keyword = ref('')
const statusFilter = ref('')
const loading = ref(false)

const recordDialogVisible = ref(false)
const updateDialogVisible = ref(false)
const updateLoading = ref(false)
const submissionList = ref([])
const currentName = ref('')
const currentPid = ref(null)

const updateForm = reactive({ sid: null, receipt_no: '', status: 'pending', remark: '' })

const statusMap = {
  draft: '草稿', pending: '待审核', approved: '已通过', submitted: '已提交',
  accepted: '已受理', reviewing: '审查中', granted: '已授权', rejected: '已驳回',
}
const statusTypeMap = {
  draft: 'info', pending: 'warning', approved: 'success', submitted: 'primary',
  accepted: '', reviewing: 'primary', granted: 'success', rejected: 'danger',
}
function statusLabel(s) { return statusMap[s] || s }
function statusType(s) { return statusTypeMap[s] || 'info' }

const subStatusLabels = { pending: '待受理', accepted: '已受理', reviewing: '审查中', granted: '已授权', rejected: '已驳回' }
const subStatusTypes = { pending: 'warning', accepted: '', reviewing: 'primary', granted: 'success', rejected: 'danger' }
function subStatusLabel(s) { return subStatusLabels[s] || s }
function subStatusType(s) { return subStatusTypes[s] || 'info' }
function subTimelineType(s) { return s === 'granted' ? 'success' : s === 'rejected' ? 'danger' : 'primary' }
function channelLabel(c) { return { window: '窗口提交', mail: '邮寄提交', online: '网络提交' }[c] || c }

async function loadProjects() {
  loading.value = true
  try {
    const res = await projectApi.list({
      page: page.value, per_page: perPage.value,
      keyword: keyword.value, status: statusFilter.value,
    })
    projects.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (e) {}
  loading.value = false
}

async function fetchSubmissions(pid) {
  try {
    const res = await submissionApi.list(pid)
    submissionList.value = res.data || []
  } catch (e) {
    submissionList.value = []
  }
}

async function viewSubmissions(row) {
  currentName.value = row.name
  currentPid.value = row.id
  await fetchSubmissions(row.id)
  recordDialogVisible.value = true
}

async function openUpdate(row) {
  currentName.value = row.name
  currentPid.value = row.id
  await fetchSubmissions(row.id)
  if (submissionList.value.length > 0) {
    const latest = submissionList.value[0]
    updateForm.sid = latest.id
    updateForm.receipt_no = latest.receipt_no || ''
    updateForm.status = latest.status
    updateForm.remark = ''
  }
  updateDialogVisible.value = true
}

async function submitUpdate() {
  if (!updateForm.sid) {
    ElMessage.warning('请选择提交记录')
    return
  }
  updateLoading.value = true
  try {
    await submissionApi.update(updateForm.sid, {
      receipt_no: updateForm.receipt_no,
      status: updateForm.status,
      remark: updateForm.remark,
    })
    ElMessage.success('更新成功')
    updateDialogVisible.value = false
    loadProjects()
  } catch (e) {}
  updateLoading.value = false
}

onMounted(loadProjects)
</script>
