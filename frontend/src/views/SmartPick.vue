<template>
  <div class="smart-pick">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="header-content">
        <h1 class="logo">同花顺股票热点分析</h1>
        <nav class="nav">
          <router-link to="/" class="nav-item">首页</router-link>
          <router-link to="/sectors" class="nav-item">板块分析</router-link>
          <router-link to="/stocks" class="nav-item">股票列表</router-link>
          <router-link to="/rankings" class="nav-item">排行榜</router-link>
          <router-link to="/smart-pick" class="nav-item active">AI分析</router-link>
        </nav>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <div class="section">
        <h2 class="section-title">AI智能分析</h2>
        <p class="description">输入股票代码或板块名称，获取AI智能分析</p>

        <!-- 分析表单 -->
        <div class="analysis-form">
          <el-radio-group v-model="analysisType">
            <el-radio label="stock">股票分析</el-radio>
            <el-radio label="sector">板块分析</el-radio>
          </el-radio-group>

          <el-input
            v-if="analysisType === 'stock'"
            v-model="stockCode"
            placeholder="请输入股票代码（如：688256）"
            class="search-input"
            @keyup.enter="doAnalysis"
          >
            <template #prepend>股票代码</template>
          </el-input>

          <el-input
            v-else
            v-model="sectorName"
            placeholder="请输入板块名称（如：人工智能）"
            class="search-input"
            @keyup.enter="doAnalysis"
          >
            <template #prepend>板块名称</template>
          </el-input>

          <el-button type="primary" @click="doAnalysis" :loading="loading">
            开始分析
          </el-button>
        </div>

        <!-- 分析结果 -->
        <div v-if="analysisResult" class="analysis-result">
          <div class="result-header">
            <h3>{{ analysisType === 'stock' ? '股票分析' : '板块分析' }}结果</h3>
            <span class="result-time">{{ analysisResult.timestamp }}</span>
          </div>

          <div class="result-tags">
            <el-tag :type="getSentimentType(analysisResult.sentiment)">
              情绪：{{ getSentimentText(analysisResult.sentiment) }}
            </el-tag>
            <el-tag :type="getRiskType(analysisResult.risk_level)">
              风险：{{ analysisResult.risk_level }}
            </el-tag>
          </div>

          <div class="result-content">
            <h4>分析报告</h4>
            <p>{{ analysisResult.analysis }}</p>
          </div>

          <div class="result-suggestion">
            <h4>投资建议</h4>
            <p>{{ analysisResult.suggestion }}</p>
          </div>
        </div>

        <!-- 示例按钮 -->
        <div class="example-btns" v-if="!analysisResult">
          <p class="example-label">试试以下示例：</p>
          <div class="examples">
            <el-button
              v-for="ex in examples"
              :key="ex.value"
              @click="useExample(ex)"
              type="primary"
              plain
            >
              {{ ex.label }}
            </el-button>
          </div>
        </div>
      </div>

      <!-- 市场报告 -->
      <div class="section market-report">
        <h2 class="section-title">市场综合报告</h2>
        <el-button type="primary" @click="getMarketReport" :loading="reportLoading">
          生成今日市场报告
        </el-button>

        <div v-if="marketReport" class="report-content">
          <pre>{{ marketReport }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 状态
const analysisType = ref('stock')
const stockCode = ref('')
const sectorName = ref('')
const loading = ref(false)
const analysisResult = ref(null)
const reportLoading = ref(false)
const marketReport = ref(null)

// API
const API_BASE = 'http://localhost:8000/api'

// 示例
const examples = [
  { type: 'stock', label: '分析 寒武纪(688256)', value: '688256', name: '寒武纪' },
  { type: 'stock', label: '分析 中芯国际(688981)', value: '688981', name: '中芯国际' },
  { type: 'sector', label: '分析 人工智能板块', value: '人工智能', name: '人工智能' },
  { type: 'sector', label: '分析 半导体板块', value: '半导体', name: '半导体' },
]

// 执行分析
const doAnalysis = async () => {
  const target = analysisType.value === 'stock' ? stockCode.value : sectorName.value

  if (!target) {
    ElMessage.warning('请输入要分析的内容')
    return
  }

  loading.value = true
  try {
    const params = analysisType.value === 'stock'
      ? { stock_code: target }
      : { sector: target }

    const res = await axios.post(`${API_BASE}/ai-analysis`, params)

    if (res.data.code === 0) {
      analysisResult.value = res.data.data
      ElMessage.success('分析完成')
    } else {
      ElMessage.error('分析失败')
    }
  } catch (e) {
    console.error('分析失败:', e)
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}

// 使用示例
const useExample = (ex) => {
  analysisType.value = ex.type
  if (ex.type === 'stock') {
    stockCode.value = ex.value
  } else {
    sectorName.value = ex.value
  }
  doAnalysis()
}

// 获取市场报告
const getMarketReport = async () => {
  reportLoading.value = true
  try {
    const res = await axios.get(`${API_BASE}/market-report`)
    if (res.data.code === 0) {
      marketReport.value = res.data.data.report
      ElMessage.success('报告生成成功')
    }
  } catch (e) {
    console.error('获取报告失败:', e)
    ElMessage.error('获取报告失败')
  } finally {
    reportLoading.value = false
  }
}

// 辅助函数
const getSentimentType = (sentiment) => {
  const map = { 'positive': 'success', 'negative': 'danger', 'neutral': 'warning' }
  return map[sentiment] || 'info'
}

const getSentimentText = (sentiment) => {
  const map = { 'positive': '乐观', 'negative': '谨慎', 'neutral': '中性' }
  return map[sentiment] || '未知'
}

const getRiskType = (risk) => {
  const map = { '较低': 'success', '中等': 'warning', '较高': 'danger' }
  return map[risk] || 'info'
}
</script>

<style scoped>
.smart-pick {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header {
  background: linear-gradient(135deg, #1a237e, #283593);
  color: white;
  padding: 0 20px;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

.logo {
  font-size: 22px;
  font-weight: 600;
  margin: 0;
}

.nav {
  display: flex;
  gap: 30px;
}

.nav-item {
  color: rgba(255,255,255,0.8);
  text-decoration: none;
  font-size: 15px;
}

.nav-item:hover,
.nav-item.active {
  color: white;
  border-bottom: 2px solid white;
  padding-bottom: 4px;
}

.main-content {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.section {
  background: white;
  border-radius: 8px;
  padding: 30px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #1a237e;
  margin: 0 0 10px 0;
}

.description {
  color: #666;
  margin-bottom: 25px;
}

.analysis-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
  max-width: 500px;
}

.search-input {
  margin-top: 10px;
}

.analysis-result {
  margin-top: 30px;
  padding: 25px;
  background: #f8f9fa;
  border-radius: 8px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.result-header h3 {
  margin: 0;
  color: #1a237e;
}

.result-time {
  font-size: 13px;
  color: #999;
}

.result-tags {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.result-content,
.result-suggestion {
  margin-bottom: 20px;
}

.result-content h4,
.result-suggestion h4 {
  margin: 0 0 10px 0;
  color: #333;
}

.result-content p,
.result-suggestion p {
  margin: 0;
  line-height: 1.8;
  color: #333;
}

.result-suggestion {
  padding: 15px;
  background: #e8f5e9;
  border-radius: 6px;
}

.example-btns {
  margin-top: 25px;
}

.example-label {
  color: #999;
  margin-bottom: 10px;
}

.examples {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.market-report {
  margin-top: 20px;
}

.report-content {
  margin-top: 20px;
}

.report-content pre {
  background: #f5f5f5;
  padding: 20px;
  border-radius: 8px;
  white-space: pre-wrap;
  line-height: 1.8;
  font-family: inherit;
}
</style>