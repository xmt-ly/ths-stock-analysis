import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import StockDetail from '../views/StockDetail.vue'
import SmartPick from '../views/SmartPick.vue'

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/stock/:code', name: 'StockDetail', component: StockDetail },
  { path: '/smart-pick', name: 'SmartPick', component: SmartPick },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router