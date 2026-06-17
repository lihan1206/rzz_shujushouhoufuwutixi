<template>
  <div>
    <div class="stat-cards">
      <div class="stat-card">
        <div class="icon-wrap" style="background:linear-gradient(135deg,#2563eb,#1d4ed8);">
          <el-icon><Folder /></el-icon>
        </div>
        <div class="stat-info">
          <h3>{{ stats.total || 0 }}</h3>
          <p>项目总数</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="icon-wrap" style="background:linear-gradient(135deg,#f59e0b,#d97706);">
          <el-icon><Edit /></el-icon>
        </div>
        <div class="stat-info">
          <h3>{{ stats.draft || 0 }}</h3>
          <p>草稿中</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="icon-wrap" style="background:linear-gradient(135deg,#8b5cf6,#7c3aed);">
          <el-icon><Clock /></el-icon>
        </div>
        <div class="stat-info">
          <h3>{{ stats.pending || 0 }}</h3>
          <p>待审核</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="icon-wrap" style="background:linear-gradient(135deg,#10b981,#059669);">
          <el-icon><CircleCheck /></el-icon>
        </div>
        <div class="stat-info">
          <h3>{{ stats.granted || 0 }}</h3>
          <p>已授权</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="icon-wrap" style="background:linear-gradient(135deg,#06b6d4,#0891b2);">
          <el-icon><Promotion /></el-icon>
        </div>
        <div class="stat-info">
          <h3>{{ stats.submitted || 0 }}</h3>
          <p>已提交</p>
        </div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
      <div class="page-card">
        <div class="page-header">
          <h2>申请趋势（近30天）</h2>
        </div>
        <div ref="trendChartRef" class="chart-wrap"></div>
      </div>
      <div class="page-card">
        <div class="page-header">
          <h2>状态分布</h2>
        </div>
        <div ref="pieChartRef" class="chart-wrap"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { statisticsApi } from '../api'

const stats = ref({})
const trendChartRef = ref(null)
const pieChartRef = ref(null)
let trendChart = null
let pieChart = null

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

async function loadData() {
  try {
    const [overviewRes, trendRes, distRes] = await Promise.all([
      statisticsApi.overview(),
      statisticsApi.trend(),
      statisticsApi.statusDistribution(),
    ])
    stats.value = overviewRes.data || {}
    renderTrend(trendRes.data || [])
    renderPie(distRes.data || [])
  } catch (e) {}
}

function renderTrend(data) {
  if (!trendChartRef.value) return
  trendChart = echarts.init(trendChartRef.value)
  trendChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: {
      type: 'category',
      data: data.map(d => d.date.substring(5)),
      axisLabel: { fontSize: 11, color: '#8c8c8c' },
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      axisLabel: { fontSize: 11, color: '#8c8c8c' },
    },
    series: [{
      type: 'line',
      data: data.map(d => d.count),
      smooth: true,
      lineStyle: { color: '#2563eb', width: 2 },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(37,99,235,0.25)' },
          { offset: 1, color: 'rgba(37,99,235,0.02)' },
        ])
      },
      itemStyle: { color: '#2563eb' },
    }],
  })
}

function renderPie(data) {
  if (!pieChartRef.value) return
  pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 10, textStyle: { fontSize: 12, color: '#606266' } },
    series: [{
      type: 'pie',
      radius: ['40%', '65%'],
      center: ['50%', '45%'],
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: data.map(d => ({
        name: statusLabels[d.status] || d.status,
        value: d.count,
        itemStyle: { color: statusColors[d.status] || '#94a3b8' },
      })),
    }],
  })
}

function handleResize() {
  trendChart?.resize()
  pieChart?.resize()
}

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  pieChart?.dispose()
})
</script>
