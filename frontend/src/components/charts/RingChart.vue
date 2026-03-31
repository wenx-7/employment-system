<!--
===================================================
环形图组件（专业匹配度）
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
      type: 'pie',
      radius: ['50%', '80%'],
      label: { show: false },
      data: [
        {
          value: props.value,
          itemStyle: { 
            color: '#00bcd4',
            shadowColor: 'rgba(0, 188, 212, 0.5)',
            shadowBlur: 10
          }
        },
        {
          value: 100 - props.value,
          itemStyle: { color: 'rgba(255,255,255,0.05)' }
        }
      ]
    }],
    graphic: [{
      type: 'text',
      left: 'center',
      top: 'center',
      style: {
        text: `${props.value}%`,
        fontSize: 28,
        fontWeight: 'bold',
        fill: '#00bcd4'
      }
    }]
  })
}

watch(() => props.value, renderChart)
onMounted(renderChart)
onUnmounted(() => { chart?.dispose() })
</script>
