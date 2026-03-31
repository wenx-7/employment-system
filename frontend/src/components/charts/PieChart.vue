<!--
===================================================
饼图组件（薪资分布等）
===================================================
-->
<template>
  <div ref="chartRef" :style="{ width: '100%', height: '100%' }"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const chartRef = ref(null)
let chart = null

function renderChart() {
  if (!chart) chart = echarts.init(chartRef.value)

  // 薪资中英文映射
  const salaryMap = {
    'below_4k': '4K 以下',
    '4k_6k': '4K-6K',
    '6k_10k': '6K-10K',
    '10k_以上': '10K 以上',
    'above_10k': '10K 以上'
  }

  const data = props.data.map(d => ({
    ...d,
    name: salaryMap[d.name] || d.name
  }))

  chart.setOption({
    tooltip: { 
      trigger: 'item', 
      formatter: '{b}: {c}人 ({d}%)',
      backgroundColor: 'rgba(10, 37, 64, 0.9)',
      borderColor: '#00bcd4',
      textStyle: { color: '#fff', fontSize: 13 }
    },
    color: ['#00bcd4', '#4fc3f7', '#0288d1', '#01579b', '#b2ebf2'],
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '50%'],
      label: {
        color: '#fff',
        fontSize: 12,
        fontWeight: 'bold',
        formatter: '{b}\n{d}%'
      },
      emphasis: {
        label: {
          fontSize: 14,
          fontWeight: 'bold'
        }
      },
      data: data
    }]
  })
}

watch(() => props.data, renderChart, { deep: true })
onMounted(renderChart)
onUnmounted(() => { chart?.dispose() })
</script>
