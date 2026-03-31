<!--
===================================================
中国地图热力图组件
---------------------------------------------------
作用：展示毕业生在各省份的就业分布
实现：加载 china.json 地图数据 + ECharts map 类型图表
调用：Dashboard.vue 传入 province 数据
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

// 初始化地图
async function initChart() {
  // 加载中国地图 GeoJSON 数据
  try {
    const response = await fetch('/china.json')
    const geoJson = await response.json()
    echarts.registerMap('china', geoJson)

    chart = echarts.init(chartRef.value, null, {
      renderer: 'canvas',
      devicePixelRatio: window.devicePixelRatio || 1
    })
    updateChart()
  } catch (error) {
    console.error('地图加载失败:', error)
    // 如果地图数据加载失败，使用备用方案
    chart = echarts.init(chartRef.value)
    chart.setOption({
      title: {
        text: '地图数据加载中...',
        left: 'center',
        top: 'center',
        textStyle: { color: '#aaa', fontSize: 14 }
      }
    })
  }
}

// 更新图表数据
function updateChart() {
  if (!chart) return

  // 确保数据有效，过滤掉 value 为 NaN 或 null 的项
  const validData = props.data.filter(d => d.name && d.value !== null && !isNaN(d.value))
  
  // 如果没有有效数据，显示提示
  if (validData.length === 0) {
    chart.setOption({
      title: {
        text: '暂无地图数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#aaa', fontSize: 16 }
      },
      series: []
    })
    return
  }

  const maxValue = Math.max(...validData.map(d => d.value), 1)

  chart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}人'
    },
    visualMap: {
      min: 0,
      max: maxValue,
      left: '20',
      bottom: '50',
      text: ['高', '低'],
      textStyle: { color: '#fff', fontSize: 14 },
      inRange: {
        color: ['#0d2137', '#1a5276', '#2980b9', '#00bcd4', '#4fc3f7']
      }
    },
    series: [{
      type: 'map',
      map: 'china',
      roam: true,     // 允许缩放和平移
      zoom: 1.1,
      label: {
        show: true,
        fontSize: 10,
        color: '#fff'
      },
      emphasis: {
        label: { color: '#fff', fontSize: 14, fontWeight: 'bold' },
        itemStyle: { areaColor: '#00bcd4' }
      },
      itemStyle: {
        borderColor: '#1a5276',
        borderWidth: 1
      },
      data: validData
    }]
  })
}

watch(() => props.data, updateChart, { deep: true })

onMounted(initChart)
onUnmounted(() => { chart?.dispose() })
</script>
