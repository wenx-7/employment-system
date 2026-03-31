<!--
===================================================
柱状图组件（行业分布等）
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

  // 行业中英文映射
  const industryMap = {
    'it': 'IT/互联网',
    'education_ind': '教育培训',
    'finance': '金融',
    'manufacture': '制造业',
    'government': '政府机关',
    'medical': '医疗健康',
    'construction': '建筑工程',
    'media': '传媒文化',
    'trade': '商贸零售',
    'agriculture': '农林牧渔'
  }

  const names = props.data.map(d => industryMap[d.name] || d.name)
  const values = props.data.map(d => d.value)

  chart.setOption({
    tooltip: { 
      trigger: 'axis',
      backgroundColor: 'rgba(10, 37, 64, 0.9)',
      borderColor: '#00bcd4',
      textStyle: { color: '#fff', fontSize: 13 }
    },
    grid: { left: '10%', right: '5%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: names,
      axisLabel: { 
        color: '#fff', 
        fontSize: 13,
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
    series: [{
      type: 'bar',
      data: values,
      barWidth: '60%',
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#00bcd4' },
          { offset: 0.5, color: '#4fc3f7' },
          { offset: 1, color: '#0a2540' }
        ]),
        borderRadius: [6, 6, 0, 0]
      }
    }]
  })
}

watch(() => props.data, renderChart, { deep: true })
onMounted(renderChart)
onUnmounted(() => { chart?.dispose() })
</script>
