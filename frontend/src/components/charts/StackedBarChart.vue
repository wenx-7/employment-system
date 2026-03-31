<!--
===================================================
堆叠柱状图组件（考公考研比等）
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

  const names = props.data.map(d => d.name)
  const govPrep = props.data.map(d => d.gov_prep || 0)
  const postPrep = props.data.map(d => d.post_prep || 0)

  chart.setOption({
    tooltip: { 
      trigger: 'axis',
      backgroundColor: 'rgba(10, 37, 64, 0.9)',
      borderColor: '#00bcd4',
      textStyle: { color: '#fff', fontSize: 13 }
    },
    legend: {
      data: ['考公', '考研'],
      textStyle: { color: '#fff' },
      top: 0
    },
    grid: { left: '10%', right: '5%', bottom: '15%', top: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: names,
      axisLabel: { 
        color: '#fff', 
        fontSize: 12,
        rotate: 45,
        fontWeight: 'bold'
      },
      axisLine: { lineStyle: { color: '#1a5276', width: 2 } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#fff', fontSize: 12 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: [
      {
        name: '考公',
        type: 'bar',
        stack: 'total',
        data: govPrep,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#00bcd4' },
            { offset: 1, color: '#4fc3f7' }
          ]),
          borderRadius: [0, 0, 0, 0]
        }
      },
      {
        name: '考研',
        type: 'bar',
        stack: 'total',
        data: postPrep,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#ff9800' },
            { offset: 1, color: '#ffb74d' }
          ]),
          borderRadius: [6, 6, 0, 0]
        }
      }
    ]
  })
}

watch(() => props.data, renderChart, { deep: true })
onMounted(renderChart)
onUnmounted(() => { chart?.dispose() })
</script>
