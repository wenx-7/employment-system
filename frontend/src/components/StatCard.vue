<template>
  <el-card class="stat-card">
    <div class="content">
      <div class="icon" :style="{ backgroundColor: iconBg }">
        <el-icon :size="24"><component :is="icon" /></el-icon>
      </div>
      <div class="info">
        <p class="label">{{ label }}</p>
        <p class="value">{{ value }}</p>
      </div>
    </div>
  </el-card>
</template>

<script setup>
defineProps({
  label: { type: String, default: '' },
  value: { type: [String, Number], default: '' },
  icon: { type: String, default: 'DataAnalysis' },
  iconBg: { type: String, default: '#409EFF' }
})
</script>

<style scoped>
.stat-card { margin-bottom: 20px; }
.content { display: flex; align-items: center; gap: 15px; }
.icon {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}
.info { flex: 1; }
.label { font-size: 14px; color: #666; }
.value { font-size: 24px; font-weight: bold; color: #333; margin-top: 5px; }
</style>
