<template>
  <div class="home">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="header-content">
        <h1 class="logo">同花顺股票热点分析</h1>
        <nav class="nav">
          <router-link to="/" class="nav-item active">首页</router-link>
          <router-link to="/sectors" class="nav-item">板块分析</router-link>
          <router-link to="/stocks" class="nav-item">股票列表</router-link>
          <router-link to="/rankings" class="nav-item">排行榜</router-link>
          <router-link to="/smart-pick" class="nav-item">AI分析</router-link>
        </nav>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 市场概览 -->
      <div class="section market-overview">
        <h2 class="section-title">市场概览</h2>
        <div class="overview-cards">
          <div class="overview-card">
            <div class="card-label">上涨板块</div>
            <div class="card-value positive">{{ marketSummary.up_count || 0 }}</div>
          </div>
          <div class="overview-card">
            <div class="card-label">下跌板块</div>
            <div class="card-value negative">{{ marketSummary.down_count || 0 }}</div>
          </div>
          <div class="overview-card">
            <div class="card-label">总成交额</div>
            <div class="card-value">{{ formatAmount(marketSummary.total_amount) }}</div>
          </div>
          <div class="overview-card">
            <div class="card-label">更新时间</div>
            <div class="card-value time">{{ marketSummary.update_time || '--' }}</div>
          </div>
        </div>
      </div>

      <!-- 热门板块和热门股票 -->
      <div class="section-row">
        <!-- 热门板块 -->
        <div class="section hot-sectors">
          <h2 class="section-title">热门板块</h2>
          <div class="sector-list" v-if="sectors.length > 0">
            <div
              class="sector-item"
              v-for="sector in sectors"
              :key="sector.name"
              @click="goToSectors(sector.name)"
            >
              <span class="sector-name">{{ sector.name }}</span>
              <span
                class="sector-change"
                :class="sector.change_percent > 0 ? 'positive' : 'negative'"
              >
                {{ sector.change_percent > 0 ? '+' : '' }}{{ sector.change_percent }}%
              </span>
            </div>
          </div>
          <div v-else class="loading">加载中...</div>
        </div>

        <!-- 涨幅榜 -->
        <div class="section hot-stocks">
          <h2 class="section-title">涨幅榜</h2>
          <div class="stock-list" v-if="upStocks.length > 0">
            <div
              class="stock-item"
              v-for="stock in upStocks"
              :key="stock.code"
              @click="goToStock(stock.code)"
            >
              <div class="stock-info">
                <span class="stock-name">{{ stock.name }}</span>
                <span class="stock-code">{{ stock.code }}</span>
              </div>
              <span class="stock-change positive">
                +{{ stock.change_percent }}%
              </span>
            </div>
          </div>
          <div v-else class="loading">加载中...</div>
        </div>

        <!-- 跌幅榜 -->
        <div class="section decline-stocks">
          <h2 class="section-title">跌幅榜</h2>
          <div class="stock-list" v-if="downStocks.length > 0">
            <div
              class="stock-item"
              v-for="stock in downStocks"
              :key="stock.code"
              @click="goToStock(stock.code)"
            >
              <div class="stock-info">
                <span class="stock-name">{{ stock.name }}</span>
                <span class="stock-code">{{ stock.code }}</span>
              </div>
              <span class="stock-change negative">
                {{ stock.change_percent }}%
              </span>
            </div>
          </div>
          <div v-else class="loading">加载中...</div>
        </div>
      </div>

      <!-- 资金流向 -->
      <div class="section money-flow">
        <h2 class="section-title">资金流向</h2>
        <div class="flow-chart" v-if="moneyFlow.length > 0">
          <div
            class="flow-item"
            v-for="flow in moneyFlow"
            :key="flow.sector"
          >
            <span class="flow-sector">{{ flow.sector }}</span>
            <div class="flow-bar-container">
              <div
                class="flow-bar"
                :class="flow.inflow > 0 ? 'in' : 'out'"
                :style="{ width: Math.abs(flow.inflow_percent) * 5 + '%' }"
              ></div>
            </div>
            <span
              class="flow-value"
              :class="flow.inflow > 0 ? 'positive' : 'negative'"
            >
              {{ flow.inflow > 0 ? '+' : '' }}{{ flow.inflow_percent }}%
            </span>
          </div>
        </div>
        <div v-else class="loading">加载中...</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

// 数据
const sectors = ref([])
const upStocks = ref([])
const downStocks = ref([])
const moneyFlow = ref([])
const marketSummary = ref({})

// API基础URL
const API_BASE = 'http://localhost:8000/api'

// 获取热门板块
const fetchSectors = async () => {
  try {
    const res = await axios.get(`${API_BASE}/sectors`)
    if (res.data.code === 0) {
      sectors.value = res.data.data.slice(0, 8)
    }
  } catch (e) {
    console.error('获取板块失败:', e)
  }
}

// 获取涨幅榜
const fetchUpStocks = async () => {
  try {
    const res = await axios.get(`${API_BASE}/rankings?type=up&limit=10`)
    if (res.data.code === 0) {
      upStocks.value = res.data.data
    }
  } catch (e) {
    console.error('获取涨幅榜失败:', e)
  }
}

// 获取跌幅榜
const fetchDownStocks = async () => {
  try {
    const res = await axios.get(`${API_BASE}/rankings?type=down&limit=10`)
    if (res.data.code === 0) {
      downStocks.value = res.data.data
    }
  } catch (e) {
    console.error('获取跌幅榜失败:', e)
  }
}

// 获取资金流向
const fetchMoneyFlow = async () => {
  try {
    const res = await axios.get(`${API_BASE}/money-flow`)
    if (res.data.code === 0) {
      moneyFlow.value = res.data.data
    }
  } catch (e) {
    console.error('获取资金流向失败:', e)
  }
}

// 格式化金额
const formatAmount = (amount) => {
  if (!amount) return '0'
  if (amount >= 100000000) {
    return (amount / 100000000).toFixed(2) + '亿'
  }
  return (amount / 10000).toFixed(2) + '万'
}

// 跳转
const goToStock = (code) => {
  router.push(`/stock/${code}`)
}

const goToSectors = (name) => {
  router.push({ path: '/sectors', query: { name } })
}

// 加载数据
onMounted(() => {
  fetchSectors()
  fetchUpStocks()
  fetchDownStocks()
  fetchMoneyFlow()
})
</script>

<style scoped>
.home {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header {
  background: linear-gradient(135deg, #1a237e, #283593);
  color: white;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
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
  padding: 8px 0;
  border-bottom: 2px solid transparent;
  transition: all 0.3s;
}

.nav-item:hover,
.nav-item.active {
  color: white;
  border-bottom-color: #fff;
}

.main-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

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

.section-row {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 20px;
}

/* 市场概览 */
.overview-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.overview-card {
  text-align: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.card-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.card-value {
  font-size: 28px;
  font-weight: 600;
  color: #1a237e;
}

.card-value.positive { color: #f56c6c; }
.card-value.negative { color: #67c23a; }
.card-value.time {
  font-size: 14px;
  color: #999;
}

/* 板块列表 */
.sector-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sector-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 15px;
  background: #f8f9fa;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.sector-item:hover {
  background: #e8eaf6;
  transform: translateX(4px);
}

.sector-name {
  font-size: 14px;
  color: #333;
}

.sector-change {
  font-weight: 600;
  font-size: 14px;
}

/* 股票列表 */
.stock-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stock-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 15px;
  background: #f8f9fa;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.stock-item:hover {
  background: #e8eaf6;
  transform: translateX(4px);
}

.stock-info {
  display: flex;
  flex-direction: column;
}

.stock-name {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.stock-code {
  font-size: 12px;
  color: #999;
}

.stock-change {
  font-weight: 600;
  font-size: 14px;
}

/* 资金流向 */
.flow-chart {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.flow-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.flow-sector {
  width: 100px;
  font-size: 14px;
  color: #333;
}

.flow-bar-container {
  flex: 1;
  height: 20px;
  background: #f0f0f0;
  border-radius: 10px;
  overflow: hidden;
}

.flow-bar {
  height: 100%;
  border-radius: 10px;
  transition: width 0.3s;
}

.flow-bar.in {
  background: linear-gradient(90deg, #f56c6c, #e94343);
}

.flow-bar.out {
  background: linear-gradient(90deg, #67c23a, #4cae4c);
}

.flow-value {
  width: 60px;
  text-align: right;
  font-weight: 600;
  font-size: 14px;
}

.positive { color: #f56c6c; }
.negative { color: #67c23a; }

.loading {
  text-align: center;
  padding: 40px;
  color: #999;
}
</style>