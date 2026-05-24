<template>
  <div class="stock-detail">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="header-content">
        <h1 class="logo">同花顺股票热点分析</h1>
        <nav class="nav">
          <router-link to="/" class="nav-item">首页</router-link>
          <router-link to="/sectors" class="nav-item">板块分析</router-link>
          <router-link to="/stocks" class="nav-item">股票列表</router-link>
          <router-link to="/rankings" class="nav-item">排行榜</router-link>
          <router-link to="/smart-pick" class="nav-item">AI分析</router-link>
        </nav>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 股票基本信息 -->
      <div class="stock-header" v-if="stockData">
        <div class="stock-title">
          <h2>{{ stockData.name }}</h2>
          <span class="stock-code">{{ stockData.code }}</span>
        </div>
        <div class="stock-price">
          <span class="price">{{ stockData.price }}</span>
          <span class="change" :class="stockData.change >= 0 ? 'positive' : 'negative'">
            {{ stockData.change >= 0 ? '+' : '' }}{{ stockData.change }}
            ({{ stockData.change >= 0 ? '+' : '' }}{{ stockData.change_percent }}%)
          </span>
        </div>
      </div>

      <!-- AI分析 -->
      <div class="section ai-analysis">
        <h2 class="section-title">AI智能分析</h2>
        <div class="ai-content">
          <div v-if="loading" class="loading">AI分析中...</div>
          <div v-else-if="analysisResult" class="analysis-result">
            <div class="analysis-item">
              <span class="label">情绪判断：</span>
              <el-tag :type="getSentimentType(analysisResult.sentiment)">
                {{ getSentimentText(analysisResult.sentiment) }}
              </el-tag>
            </div>
            <div class="analysis-item">
              <span class="label">风险等级：</span>
              <el-tag :type="getRiskType(analysisResult.risk_level)">
                {{ analysisResult.risk_level }}
              </el-tag>
            </div>
            <p class="analysis-text">{{ analysisResult.analysis }}</p>
            <div class="suggestion">
              <span class="suggestion-label">投资建议：</span>
              <span class="suggestion-text">{{ analysisResult.suggestion }}</span>
            </div>
          </div>
          <el-button type="primary" @click="getAIAnalysis" :loading="loading">
            获取AI分析
          </el-button>
        </div>
      </div>

      <!-- 股票信息卡 -->
      <div class="section stock-info" v-if="stockData">
        <h2 class="section-title">基本信息</h2>
        <div class="info-grid">
          <div class="info-item">
            <span class="label">今开</span>
            <span class="value">{{ stockData.open }}</span>
          </div>
          <div class="info-item">
            <span class="label">最高</span>
            <span class="value">{{ stockData.high }}</span>
          </div>
          <div class="info-item">
            <span class="label">最低</span>
            <span class="value">{{ stockData.low }}</span>
          </div>
          <div class="info-item">
            <span class="label">昨收</span>
            <span class="value">{{ stockData.pre_close }}</span>
          </div>
          <div class="info-item">
            <span class="label">成交量</span>
            <span class="value">{{ formatVolume(stockData.volume) }}</span>
          </div>
          <div class="info-item">
            <span class="label">成交额</span>
            <span class="value">{{ formatAmount(stockData.amount) }}</span>
          </div>
          <div class="info-item">
            <span class="label">换手率</span>
            <span class="value">{{ stockData.turnover }}%</span>
          </div>
          <div class="info-item">
            <span class="label">所属板块</span>
            <span class="value">{{ stockData.sector || '未知' }}</span>
          </div>
        </div>
      </div>

      <!-- 返回按钮 -->
      <div class="back-btn">
        <el-button @click="$router.back()">返回</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const route = useRoute()

// 数据
const stockData = ref(null)
const analysisResult = ref(null)
const loading = ref(false)

// API基础URL
const API_BASE = 'http://localhost:8000/api'

// 获取股票详情
const fetchStockDetail = async () => {
  const code = route.params.code
  try {
    const res = await axios.get(`${API_BASE}/stock/${code}`)
    if (res.data.code === 0) {
      stockData.value = res.data.data
    }
  } catch (e) {
    console.error('获取股票详情失败:', e)
    ElMessage.error('获取股票详情失败')
  }
}

// 获取AI分析
const getAIAnalysis = async () => {
  loading.value = true
  try {
    const res = await axios.post(`${API_BASE}/ai-analysis`, {
      stock_code: route.params.code
    })
    if (res.data.code === 0) {
      analysisResult.value = res.data.data
      ElMessage.success('AI分析完成')
    }
  } catch (e) {
    console.error('AI分析失败:', e)
    ElMessage.error('AI分析失败')
  } finally {
    loading.value = false
  }
}

// 格式化
const formatVolume = (volume) => {
  if (volume >= 100000000) {
    return (volume / 100000000).toFixed(2) + '亿'
  }
  return (volume / 10000).toFixed(2) + '万'
}

const formatAmount = (amount) => {
  if (!amount) return '0'
  if (amount >= 100000000) {
    return (amount / 100000000).toFixed(2) + '亿'
  }
  return (amount / 10000).toFixed(2) + '万'
}

// 情绪类型
const getSentimentType = (sentiment) => {
  const map = {
    'positive': 'success',
    'negative': 'danger',
    'neutral': 'warning'
  }
  return map[sentiment] || 'info'
}

const getSentimentText = (sentiment) => {
  const map = {
    'positive': '乐观',
    'negative': '谨慎',
    'neutral': '中性'
  }
  return map[sentiment] || '未知'
}

// 风险等级
const getRiskType = (risk) => {
  const map = {
    '较低': 'success',
    '中等': 'warning',
    '较高': 'danger'
  }
  return map[risk] || 'info'
}

// 加载数据
onMounted(() => {
  fetchStockDetail()
})
</script>

<style scoped>
.stock-detail {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header {
  background: linear-gradient(135deg, #1a237e, #283593);
  color: white;
  padding: 0 20px;
}

.header-content {
  max-width: 1400px;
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

.nav-item:hover {
  color: white;
}

.main-content {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.stock-header {
  background: white;
  border-radius: 8px;
  padding: 30px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.stock-title {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 15px;
}

.stock-title h2 {
  margin: 0;
  font-size: 28px;
}

.stock-code {
  color: #999;
  font-size: 14px;
}

.stock-price .price {
  font-size: 36px;
  font-weight: 600;
  margin-right: 15px;
}

.stock-price .change {
  font-size: 18px;
  font-weight: 500;
}

.positive { color: #f56c6c; }
.negative { color: #67c23a; }

.section {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #1a237e;
  margin: 0 0 15px 0;
  padding-left: 12px;
  border-left: 4px solid #1a237e;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.info-item .label {
  font-size: 13px;
  color: #999;
}

.info-item .value {
  font-size: 16px;
  font-weight: 500;
  color: #333;
}

.ai-content {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.analysis-result {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.analysis-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.label {
  font-weight: 500;
  color: #333;
}

.analysis-text {
  line-height: 1.8;
  color: #333;
  margin: 15px 0;
}

.suggestion {
  padding: 15px;
  background: #e8f5e9;
  border-radius: 6px;
  margin-top: 15px;
}

.suggestion-label {
  font-weight: 500;
  color: #2e7d32;
}

.suggestion-text {
  color: #2e7d32;
}

.loading {
  text-align: center;
  padding: 20px;
  color: #999;
}

.back-btn {
  text-align: center;
  margin-top: 20px;
}
</style>