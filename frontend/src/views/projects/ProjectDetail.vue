<template>
  <div v-loading="loading">
    <div class="page-card" v-if="project">
      <div class="page-header">
        <h2>{{ project.name }} <el-tag :type="statusType(project.status)" size="small" style="margin-left:8px;">{{ statusLabel(project.status) }}</el-tag></h2>
        <div>
          <el-button @click="$router.push('/projects')">
            <el-icon><Back /></el-icon> 返回列表
          </el-button>
          <el-button type="primary" v-if="project.status === 'draft' || project.status === 'approved'" @click="submitForReview">
            {{ project.status === 'draft' ? '提交审核' : '提交申请' }}
          </el-button>
        </div>
      </div>

      <el-descriptions :column="3" border>
        <el-descriptions-item label="软件名称">{{ project.name }}</el-descriptions-item>
        <el-descriptions-item label="版本号">{{ project.version }}</el-descriptions-item>
        <el-descriptions-item label="著作权人">{{ project.copyright_owner }}</el-descriptions-item>
        <el-descriptions-item label="软件类别">{{ project.category }}</el-descriptions-item>
        <el-descriptions-item label="开发语言">{{ project.dev_language }}</el-descriptions-item>
        <el-descriptions-item label="运行环境">{{ project.run_env }}</el-descriptions-item>
        <el-descriptions-item label="开发开始日期">{{ project.dev_start_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="开发完成日期">{{ project.dev_end_date }}</el-descriptions-item>
        <el-descriptions-item label="首次发表日期">{{ project.first_publish_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="软件简介" :span="3">{{ project.brief || '-' }}</el-descriptions-item>
        <el-descriptions-item label="功能描述" :span="3">{{ project.func_desc || '-' }}</el-descriptions-item>
      </el-descriptions>
    </div>

    <!-- 材料管理 -->
    <div class="page-card" style="margin-top:16px;">
      <div class="page-header">
        <h2>材料管理</h2>
        <div>
          <el-upload
            :action="`/api/materials/upload/${projectId}`"
            :with-credentials="true"
            :show-file-list="false"
            :on-success="onUploadSuccess"
            :on-error="onUploadError"
            :before-upload="beforeUpload"
          >
            <el-button type="primary"><el-icon><Upload /></el-icon> 上传材料</el-button>
          </el-upload>
        </div>
      </div>

      <el-alert v-if="checkResult && !checkResult.complete" type="warning" :closable="false" style="margin-bottom:16px;">
        <template #title>材料不完整，缺少：{{ checkResult.missing.join('、') }}</template>
      </el-alert>

      <el-table :data="materials" stripe>
        <el-table-column prop="original_name" label="文件名" min-width="200" show-overflow-tooltip />
        <el-table-column label="类型" width="120" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="fileTypeTag(row.file_type)">{{ fileTypeLabel(row.file_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="大小" width="100" align="center">
          <template #default="{ row }">{{ formatSize(row.file_size) }}</template>
        </el-table-column>
        <el-table-column prop="upload_time" label="上传时间" width="170" align="center" />
        <el-table-column label="操作" width="140">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="downloadMaterial(row)">下载</el-button>
            <el-popconfirm title="确定删除此文件？" @confirm="deleteMaterial(row.id)">
              <template #reference>
                <el-button link type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 文档生成 -->
    <div class="page-card" style="margin-top:16px;">
      <div class="page-header">
        <h2>文档生成</h2>
        <div style="display:flex;gap:8px;">
          <el-button @click="generateDoc('application_form')">生成申请表</el-button>
          <el-button @click="generateDoc('software_manual')">生成说明书</el-button>
          <el-button @click="generateDoc('user_guide')">生成用户手册</el-button>
          <el-button type="success" @click="packAll">
            <el-icon><Download /></el-icon> 一键打包
          </el-button>
        </div>
      </div>

      <el-table :data="generatedDocs" stripe>
        <el-table-column prop="filename" label="文件名" min-width="260" show-overflow-tooltip />
        <el-table-column label="大小" width="100" align="center">
          <template #default="{ row }">{{ formatSize(row.size) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="downloadGenerated(row.filename)">下载</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 提交记录 -->
    <div class="page-card" style="margin-top:16px;">
      <div class="page-header">
        <h2>提交记录</h2>
        <el-button type="primary" @click="submitDialogVisible = true" v-if="project && project.status === 'approved'">
          <el-icon><Promotion /></el-icon> 新建提交
        </el-button>
      </div>
      <el-timeline v-if="submissions.length > 0">
        <el-timeline-item v-for="sub in submissions" :key="sub.id" :timestamp="sub.submit_time" placement="top"
          :type="sub.status === 'granted' ? 'success' : sub.status === 'rejected' ? 'danger' : 'primary'">
          <div class="timeline-card">
            <p><strong>渠道：</strong>{{ channelLabel(sub.channel) }}</p>
            <p><strong>状态：</strong>
              <el-tag size="small" :type="subStatusType(sub.status)">{{ subStatusLabel(sub.status) }}</el-tag>
            </p>
            <p v-if="sub.receipt_no"><strong>受理编号：</strong>{{ sub.receipt_no }}</p>
            <p v-if="sub.remark"><strong>备注：</strong>{{ sub.remark }}</p>
          </div>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="暂无提交记录" />
    </div>

    <!-- 新建提交弹窗 -->
    <el-dialog v-model="submitDialogVisible" title="新建提交记录" width="480px">
      <el-form :model="submitForm" label-width="80px">
        <el-form-item label="提交渠道">
          <el-select v-model="submitForm.channel" style="width:100%;">
            <el-option label="窗口提交" value="window" />
            <el-option label="邮寄提交" value="mail" />
            <el-option label="网络提交" value="online" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="submitForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="submitDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="createSubmission">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { projectApi, materialApi, documentApi, submissionApi } from '../../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const projectId = route.params.id
const loading = ref(false)
const project = ref(null)
const materials = ref([])
const generatedDocs = ref([])
const submissions = ref([])
const checkResult = ref(null)
const submitDialogVisible = ref(false)
const submitForm = reactive({ channel: 'online', remark: '' })

const fileTypeLabels = { source: '源码包', manual: '说明文档', screenshot: '界面截图', other: '其他' }
const fileTypeTags = { source: '', manual: 'success', screenshot: 'warning', other: 'info' }
function fileTypeLabel(t) { return fileTypeLabels[t] || t }
function fileTypeTag(t) { return fileTypeTags[t] || 'info' }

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

function channelLabel(c) {
  return { window: '窗口提交', mail: '邮寄提交', online: '网络提交' }[c] || c
}

function formatSize(bytes) {
  if (!bytes) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  let i = 0
  let size = bytes
  while (size >= 1024 && i < units.length - 1) { size /= 1024; i++ }
  return size.toFixed(i > 0 ? 1 : 0) + ' ' + units[i]
}

async function loadProject() {
  loading.value = true
  try {
    const res = await projectApi.get(projectId)
    project.value = res.data
  } catch (e) {}
  loading.value = false
}

async function loadMaterials() {
  try {
    const [matRes, checkRes] = await Promise.all([
      materialApi.list(projectId),
      materialApi.check(projectId),
    ])
    materials.value = matRes.data || []
    checkResult.value = checkRes.data
  } catch (e) {}
}

async function loadGenerated() {
  try {
    const res = await documentApi.list(projectId)
    generatedDocs.value = res.data || []
  } catch (e) {}
}

async function loadSubmissions() {
  try {
    const res = await submissionApi.list(projectId)
    submissions.value = res.data || []
  } catch (e) {}
}

function onUploadSuccess() {
  ElMessage.success('上传成功')
  loadMaterials()
}

function onUploadError() {
  ElMessage.error('上传失败')
}

function beforeUpload(file) {
  if (file.size > 100 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过100MB')
    return false
  }
  return true
}

async function downloadMaterial(row) {
  try {
    const res = await materialApi.download(row.id)
    const url = URL.createObjectURL(new Blob([res.data]))
    const a = document.createElement('a')
    a.href = url
    a.download = row.original_name
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {}
}

async function deleteMaterial(id) {
  try {
    await materialApi.remove(id)
    ElMessage.success('已删除')
    loadMaterials()
  } catch (e) {}
}

async function generateDoc(docType) {
  try {
    await documentApi.generate(projectId, { doc_type: docType })
    ElMessage.success('文档生成成功')
    loadGenerated()
  } catch (e) {}
}

async function downloadGenerated(filename) {
  try {
    const res = await documentApi.download(projectId, filename)
    const url = URL.createObjectURL(new Blob([res.data]))
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {}
}

async function packAll() {
  try {
    const res = await documentApi.pack(projectId)
    const url = URL.createObjectURL(new Blob([res.data]))
    const a = document.createElement('a')
    a.href = url
    a.download = `${project.value.name}_申请材料.zip`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('打包完成')
  } catch (e) {}
}

async function submitForReview() {
  try {
    if (project.value.status === 'draft') {
      await projectApi.update(projectId, { status: 'pending' })
      ElMessage.success('已提交审核')
    }
    loadProject()
  } catch (e) {}
}

async function createSubmission() {
  try {
    await submissionApi.create(projectId, submitForm)
    ElMessage.success('提交记录已创建')
    submitDialogVisible.value = false
    loadProject()
    loadSubmissions()
  } catch (e) {}
}

onMounted(() => {
  loadProject()
  loadMaterials()
  loadGenerated()
  loadSubmissions()
})
</script>
