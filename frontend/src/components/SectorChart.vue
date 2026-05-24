<template>
  <div class="sector-chart">
    <v-chart :option="chartOption" autoresize style="height: 300px" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'

use([CanvasRenderer, BarChart, GridComponent, TooltipComponent, LegendComponent])

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const chartOption = computed(() => ({
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
  grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
  xAxis: { type: 'value' },
  yAxis: { type: 'category', data: props.data.map(i => i.name) },
  series: [{
    type: 'bar',
    data: props.data.map(i => ({
      value: i.change_percent,
      itemStyle: { color: i.change_percent >= 0 ? '#f56c6c' : '#67c23a' }
    })),
    label: { show: true, position: 'right', formatter: '{c}%' }
  }]
}))
</script>