<template>
  <el-table :data="stocks" stripe style="width: 100%" @row-click="handleRowClick">
    <el-table-column prop="code" label="代码" width="80" />
    <el-table-column prop="name" label="名称" width="100" />
    <el-table-column label="价格" width="100">
      <template #default="{ row }">{{ row.price.toFixed(2) }}</template>
    </el-table-column>
    <el-table-column label="涨跌" width="100">
      <template #default="{ row }">
        <span :class="row.change >= 0 ? 'positive' : 'negative'">{{ row.change.toFixed(2) }}</span>
      </template>
    </el-table-column>
    <el-table-column label="涨幅" width="100">
      <template #default="{ row }">
        <span :class="row.change_percent >= 0 ? 'positive' : 'negative'">{{ row.change_percent.toFixed(2) }}%</span>
      </template>
    </el-table-column>
    <el-table-column label="成交量" width="120">
      <template #default="{ row }">{{ formatVolume(row.volume) }}</template>
    </el-table-column>
    <el-table-column label="成交额" width="120">
      <template #default="{ row }">{{ formatAmount(row.amount) }}</template>
    </el-table-column>
    <el-table-column prop="turnover" label="换手率" width="80">
      <template #default="{ row }">{{ row.turnover.toFixed(1) }}%</template>
    </el-table-column>
  </el-table>
</template>

<script setup>
defineProps({ stocks: { type: Array, default: () => [] } })
const emit = defineEmits(['row-click'])

const formatVolume = (v) => v >= 100000000 ? (v/100000000).toFixed(2) + '亿' : (v/10000).toFixed(0) + '万'
const formatAmount = (v) => v >= 100000000 ? (v/100000000).toFixed(2) + '亿' : (v/10000).toFixed(0) + '万'
const handleRowClick = (row) => emit('row-click', row)
</script>

<style scoped>
.positive { color: #f56c6c; }
.negative { color: #67c23a; }
</style>