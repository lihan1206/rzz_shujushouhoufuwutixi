<template>
  <div class="page-card">
    <div class="page-header">
      <h2>操作日志</h2>
    </div>

    <div class="filter-bar">
      <el-input v-model="keyword" placeholder="搜索用户名/操作对象" style="width:260px;" clearable @clear="loadList" @keyup.enter="loadList">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="actionFilter" placeholder="操作类型" clearable style="width:140px;" @change="loadList">
        <el-option label="登录" value="登录" />
        <el-option label="登出" value="登出" />
        <el-option label="创建项目" value="创建项目" />
        <el-option label="编辑项目" value="编辑项目" />
        <el-option label="删除项目" value="删除项目" />
        <el-option label="上传材料" value="上传材料" />
        <el-option label="删除材料" value="删除材料" />
        <el-option label="生成文档" value="生成文档" />
        <el-option label="审核项目" value="审核项目" />
        <el-option label="提交申请" value="提交申请" />
        <el-option label="创建用户" value="创建用户" />
        <el-option label="编辑用户" value="编辑用户" />
        <el-option label="修改密码" value="修改密码" />
      </el-select>
      <el-button @click="loadList">查询</el-button>
    </div>

    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="username" label="操作人" width="120" />
      <el-table-column prop="action" label="操作类型" width="120" />
      <el-table-column prop="target" label="操作对象" min-width="200" show-overflow-tooltip />
      <el-table-column prop="detail" label="详情" min-width="200" show-overflow-tooltip />
      <el-table-column prop="ip" label="IP地址" width="140" />
      <el-table-column prop="created_at" label="操作时间" width="170" align="center" />
    </el-table>

    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="perPage"
        :total="total"
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @size-change="loadList"
        @current-change="loadList"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { userApi } from '../../api'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = ref(20)
const keyword = ref('')
const actionFilter = ref('')
const loading = ref(false)

async function loadList() {
  loading.value = true
  try {
    const res = await userApi.logs({
      page: page.value,
      per_page: perPage.value,
      keyword: keyword.value,
      action: actionFilter.value,
    })
    list.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (e) {}
  loading.value = false
}

onMounted(loadList)
</script>
