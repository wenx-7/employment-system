<!--
===================================================
折线图组件（就业趋势）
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

  chart.setOption({
    tooltip: { 
      trigger: 'axis',
      backgroundColor: 'rgba(10, 37, 64, 0.9)',
      borderColor: '#00bcd4',
      textStyle: { color: '#fff', fontSize: 13 }
    },
    grid: { left: '12%', right: '5%', bottom: '15%', top: '10%' },
    xAxis: {
      type: 'category',
      data: props.data.map(d => d.month),
      axisLabel: { 
        color: '#fff', 
        fontSize: 12,
        fontWeight: 'bold'
      },
      axisLine: { lineStyle: { color: '#1a5276', width: 2 } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#fff', fontSize: 12 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: [{
      type: 'line',
      data: props.data.map(d => d.value),
      smooth: true,
      lineStyle: { color: '#00bcd4', width: 3 },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0,188,212,0.5)' },
          { offset: 1, color: 'rgba(0,188,212,0)' }
        ])
      },
      itemStyle: { 
        color: '#00bcd4',
        borderWidth: 2
      }
    }]
  })
}

watch(() => props.data, renderChart, { deep: true })
onMounted(renderChart)
onUnmounted(() => { chart?.dispose() })
</script>
