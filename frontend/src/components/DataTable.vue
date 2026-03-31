<template>
  <el-card class="data-table">
    <el-table :data="data" stripe style="width: 100%">
      <slot>
        <!-- 默认插槽，可自定义列 -->
      </slot>
    </el-table>
  </el-card>
</template>

<script setup>
defineProps({
  data: { type: Array, default: () => [] }
})
</script>

<style scoped>
.data-table { margin-bottom: 20px; }
</style>
