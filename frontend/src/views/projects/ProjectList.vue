<template>
  <div class="page-card">
    <div class="page-header">
      <h2>项目管理</h2>
      <el-button type="primary" @click="openDialog()">
        <el-icon><Plus /></el-icon> 新增项目
      </el-button>
    </div>

    <div class="filter-bar">
      <el-input v-model="keyword" placeholder="搜索项目名称/著作权人" style="width:260px;" clearable @clear="loadList" @keyup.enter="loadList">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="statusFilter" placeholder="状态筛选" clearable style="width:140px;" @change="loadList">
        <el-option label="草稿" value="draft" />
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="已提交" value="submitted" />
        <el-option label="已受理" value="accepted" />
        <el-option label="已授权" value="granted" />
        <el-option label="已驳回" value="rejected" />
      </el-select>
      <el-button @click="loadList">查询</el-button>
    </div>

    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="name" label="软件名称" min-width="180" show-overflow-tooltip />
      <el-table-column prop="version" label="版本号" width="90" align="center" />
      <el-table-column prop="copyright_owner" label="著作权人" width="160" show-overflow-tooltip />
      <el-table-column prop="category" label="类别" width="110" />
      <el-table-column prop="dev_end_date" label="开发完成日期" width="130" align="center" />
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="material_count" label="材料数" width="80" align="center" />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="$router.push(`/projects/${row.id}`)">详情</el-button>
          <el-button link type="primary" size="small" @click="openDialog(row)">编辑</el-button>
          <el-popconfirm title="确定删除此项目？" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button link type="danger" size="small">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="perPage"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="loadList"
        @current-change="loadList"
      />
    </div>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑项目' : '新增项目'" width="680px" :close-on-click-modal="false">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="软件名称" prop="name">
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="版本号" prop="version">
              <el-input v-model="form.version" placeholder="如 V1.0" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="著作权人" prop="copyright_owner">
              <el-input v-model="form.copyright_owner" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="软件类别" prop="category">
              <el-select v-model="form.category" style="width:100%;">
                <el-option label="应用软件" value="应用软件" />
                <el-option label="系统软件" value="系统软件" />
                <el-option label="支撑软件" value="支撑软件" />
                <el-option label="嵌入式软件" value="嵌入式软件" />
                <el-option label="中间件" value="中间件" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="开发语言" prop="dev_language">
              <el-input v-model="form.dev_language" placeholder="如 Python、Java" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="运行环境" prop="run_env">
              <el-input v-model="form.run_env" placeholder="如 Windows 10" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="开发开始日期">
              <el-date-picker v-model="form.dev_start_date" type="date" value-format="YYYY-MM-DD" style="width:100%;" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="开发完成日期" prop="dev_end_date">
              <el-date-picker v-model="form.dev_end_date" type="date" value-format="YYYY-MM-DD" style="width:100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="首次发表日期">
              <el-date-picker v-model="form.first_publish_date" type="date" value-format="YYYY-MM-DD" style="width:100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="软件简介" prop="brief">
          <el-input v-model="form.brief" type="textarea" :rows="3" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="功能描述">
          <el-input v-model="form.func_desc" type="textarea" :rows="4" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { projectApi } from '../../api'
import { ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = ref(20)
const keyword = ref('')
const statusFilter = ref('')
const loading = ref(false)

const dialogVisible = ref(false)
const submitLoading = ref(false)
const editId = ref(null)
const formRef = ref(null)

const defaultForm = {
  name: '', version: '', copyright_owner: '', category: '',
  dev_language: '', run_env: '', dev_start_date: '', dev_end_date: '',
  first_publish_date: '', brief: '', func_desc: '',
}
const form = reactive({ ...defaultForm })

const rules = {
  name: [{ required: true, message: '请输入软件名称', trigger: 'blur' }],
  version: [{ required: true, message: '请输入版本号', trigger: 'blur' }],
  copyright_owner: [{ required: true, message: '请输入著作权人', trigger: 'blur' }],
  category: [{ required: true, message: '请选择软件类别', trigger: 'change' }],
  dev_language: [{ required: true, message: '请输入开发语言', trigger: 'blur' }],
  run_env: [{ required: true, message: '请输入运行环境', trigger: 'blur' }],
  dev_end_date: [{ required: true, message: '请选择开发完成日期', trigger: 'change' }],
  brief: [{ required: true, message: '请输入软件简介', trigger: 'blur' }],
}

const statusMap = {
  draft: '草稿', pending: '待审核', approved: '已通过',
  submitted: '已提交', accepted: '已受理', reviewing: '审查中',
  granted: '已授权', rejected: '已驳回',
}
const statusTypeMap = {
  draft: 'info', pending: 'warning', approved: 'success',
  submitted: 'primary', accepted: '', reviewing: 'primary',
  granted: 'success', rejected: 'danger',
}

function statusLabel(s) { return statusMap[s] || s }
function statusType(s) { return statusTypeMap[s] || 'info' }

async function loadList() {
  loading.value = true
  try {
    const res = await projectApi.list({
      page: page.value, per_page: perPage.value,
      keyword: keyword.value, status: statusFilter.value,
    })
    list.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (e) {}
  loading.value = false
}

function openDialog(row) {
  if (row) {
    editId.value = row.id
    Object.keys(defaultForm).forEach(k => { form[k] = row[k] || '' })
  } else {
    editId.value = null
    Object.keys(defaultForm).forEach(k => { form[k] = '' })
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    if (editId.value) {
      await projectApi.update(editId.value, { ...form })
      ElMessage.success('项目更新成功')
    } else {
      await projectApi.create({ ...form })
      ElMessage.success('项目创建成功')
    }
    dialogVisible.value = false
    loadList()
  } catch (e) {}
  submitLoading.value = false
}

async function handleDelete(id) {
  try {
    await projectApi.remove(id)
    ElMessage.success('项目已删除')
    loadList()
  } catch (e) {}
}

onMounted(loadList)
</script>
