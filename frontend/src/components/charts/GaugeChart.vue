<!--
===================================================
仪表盘组件（就业率中心展示）
===================================================
-->
<template>
  <div ref="chartRef" :style="{ width: '100%', height: '100%' }"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  value: { type: Number, default: 0 }
})

const chartRef = ref(null)
let chart = null

function renderChart() {
  if (!chart) chart = echarts.init(chartRef.value)

  chart.setOption({
    series: [{
      type: 'gauge',
      radius: '90%',
      startAngle: 210,
      endAngle: -30,
      min: 0,
      max: 100,
      axisLine: {
        lineStyle: {
          width: 20,
          color: [
            [0.6, '#e74c3c'],
            [0.8, '#f39c12'],
            [0.9, '#00bcd4'],
            [1, '#2ecc71']
          ],
          shadowColor: 'rgba(0, 188, 212, 0.3)',
          shadowBlur: 10
        }
      },
      pointer: {
        length: '65%',
        width: 8,
        itemStyle: { 
          color: '#00bcd4',
          shadowColor: 'rgba(0, 188, 212, 0.5)',
          shadowBlur: 10
        }
      },
      axisTick: { show: false },
      splitLine: { 
        length: 15, 
        lineStyle: { 
          color: '#fff', 
          width: 2 
        } 
      },
      axisLabel: { 
        color: '#fff', 
        fontSize: 14,
        fontWeight: 'bold',
        distance: 25 
      },
      detail: {
        fontSize: 40,
        fontWeight: 'bold',
        color: '#00bcd4',
        formatter: '{value}%',
        offsetCenter: [0, '80%'],
        textShadowColor: 'rgba(0, 188, 212, 0.5)',
        textShadowBlur: 10
      },
      data: [{ value: props.value }]
    }]
  })
}

watch(() => props.value, renderChart, { deep: true })
onMounted(renderChart)
onUnmounted(() => { chart?.dispose() })
</script>
