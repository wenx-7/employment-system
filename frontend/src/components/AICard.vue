<!--
===================================================
AI 分析报告卡片
---------------------------------------------------
作用：展示 AI 生成的就业分析报告，支持刷新
实现：接收 report 文本，格式化展示
===================================================
-->
<template>
  <div class="ai-card">
    <div v-if="loading" class="text-center py-4">
      <div class="spinner-border spinner-border-sm text-info"></div>
      <p class="mt-2 small text-muted">AI 正在分析就业数据...</p>
    </div>

    <div v-else-if="report" class="ai-content">
      <pre class="report-text">{{ report }}</pre>
    </div>

    <div v-else class="text-center py-4 text-muted">
      <p>暂无分析报告</p>
    </div>

    <button class="btn btn-sm btn-outline-info mt-2 w-100"
            @click="$emit('refresh')" :disabled="loading">
      {{ loading ? '分析中...' : '重新分析' }}
    </button>
  </div>
</template>

<script setup>
defineProps({
  report: { type: String, default: '' },
  loading: { type: Boolean, default: false }
})
defineEmits(['refresh'])
</script>

<style scoped>
.ai-card { height: 100%; display: flex; flex-direction: column; }
.ai-content {
  flex: 1;
  overflow-y: auto;
  max-height: 280px;
}
.report-text {
  white-space: pre-wrap;
  font-size: 0.8rem;
  line-height: 1.6;
  color: #b0bec5;
  font-family: inherit;
  margin: 0;
}
</style>
