<template>
  <div>
    <div class="page-card">
      <div class="page-header">
        <h2>数据统计</h2>
        <div style="display:flex;gap:8px;">
          <el-select v-model="year" style="width:120px;" @change="loadMonthly">
            <el-option v-for="y in yearOptions" :key="y" :label="`${y}年`" :value="y" />
          </el-select>
          <el-button type="success" @click="exportReport">
            <el-icon><Download /></el-icon> 导出报表
          </el-button>
        </div>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
        <div>
          <h3 style="font-size:15px;color:#1a2332;margin-bottom:12px;">月度申请趋势</h3>
          <div ref="monthlyChartRef" class="chart-wrap"></div>
        </div>
        <div>
          <h3 style="font-size:15px;color:#1a2332;margin-bottom:12px;">提交渠道分布</h3>
          <div ref="channelChartRef" class="chart-wrap"></div>
        </div>
      </div>
    </div>

    <div class="page-card" style="margin-top:16px;">
      <div class="page-header">
        <h2>状态分布明细</h2>
      </div>
      <div ref="statusBarRef" class="chart-wrap" style="height:300px;"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { statisticsApi, documentApi } from '../api'
import { ElMessage } from 'element-plus'

const now = new Date()
const year = ref(now.getFullYear())
const yearOptions = []
for (let y = now.getFullYear(); y >= now.getFullYear() - 5; y--) {
  yearOptions.push(y)
}

const monthlyChartRef = ref(null)
const channelChartRef = ref(null)
const statusBarRef = ref(null)
let monthlyChart = null
let channelChart = null
let statusBarChart = null

const statusLabels = {
  draft: '草稿', pending: '待审核', approved: '已通过',
  submitted: '已提交', accepted: '已受理', reviewing: '审查中',
  granted: '已授权', rejected: '已驳回',
}
const statusColors = {
  draft: '#94a3b8', pending: '#f59e0b', approved: '#10b981',
  submitted: '#2563eb', accepted: '#06b6d4', reviewing: '#8b5cf6',
  granted: '#22c55e', rejected: '#ef4444',
}

const channelLabels = { window: '窗口提交', mail: '邮寄提交', online: '网络提交' }
const channelColors = { window: '#2563eb', mail: '#f59e0b', online: '#10b981' }

async function loadAll() {
  await Promise.all([loadMonthly(), loadChannel(), loadStatusBar()])
}

async function loadMonthly() {
  try {
    const res = await statisticsApi.monthly({ year: year.value })
    renderMonthly(res.data || [])
  } catch (e) {}
}

async function loadChannel() {
  try {
    const res = await statisticsApi.channelDistribution()
    renderChannel(res.data || [])
  } catch (e) {}
}

async function loadStatusBar() {
  try {
    const res = await statisticsApi.statusDistribution()
    renderStatusBar(res.data || [])
  } catch (e) {}
}

function renderMonthly(data) {
  if (!monthlyChartRef.value) return
  monthlyChart = echarts.init(monthlyChartRef.value)
  monthlyChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: {
      type: 'category',
      data: data.map(d => `${d.month}月`),
      axisLabel: { color: '#8c8c8c' },
    },
    yAxis: { type: 'value', minInterval: 1, axisLabel: { color: '#8c8c8c' } },
    series: [{
      type: 'bar',
      data: data.map(d => d.count),
      barWidth: 24,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#3b82f6' },
          { offset: 1, color: '#1d4ed8' },
        ]),
        borderRadius: [4, 4, 0, 0],
      },
    }],
  })
}

function renderChannel(data) {
  if (!channelChartRef.value) return
  channelChart = echarts.init(channelChartRef.value)
  channelChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 10, textStyle: { color: '#606266' } },
    series: [{
      type: 'pie',
      radius: ['35%', '60%'],
      center: ['50%', '45%'],
      label: { show: true, formatter: '{b}\n{d}%' },
      data: data.map(d => ({
        name: channelLabels[d.channel] || d.channel,
        value: d.count,
        itemStyle: { color: channelColors[d.channel] || '#94a3b8' },
      })),
    }],
  })
}

function renderStatusBar(data) {
  if (!statusBarRef.value) return
  statusBarChart = echarts.init(statusBarRef.value)
  statusBarChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 80, right: 20, top: 10, bottom: 20 },
    xAxis: { type: 'value', minInterval: 1, axisLabel: { color: '#8c8c8c' } },
    yAxis: {
      type: 'category',
      data: data.map(d => statusLabels[d.status] || d.status),
      axisLabel: { color: '#606266' },
    },
    series: [{
      type: 'bar',
      data: data.map(d => ({
        value: d.count,
        itemStyle: { color: statusColors[d.status] || '#94a3b8' },
      })),
      barWidth: 18,
      itemStyle: { borderRadius: [0, 4, 4, 0] },
    }],
  })
}

async function exportReport() {
  try {
    const res = await documentApi.exportReport()
    const url = URL.createObjectURL(new Blob([res.data]))
    const a = document.createElement('a')
    a.href = url
    a.download = '项目统计报表.xlsx'
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('报表导出成功')
  } catch (e) {}
}

function handleResize() {
  monthlyChart?.resize()
  channelChart?.resize()
  statusBarChart?.resize()
}

onMounted(() => {
  loadAll()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  monthlyChart?.dispose()
  channelChart?.dispose()
  statusBarChart?.dispose()
})
</script>
