<template>
  <div class="pagination-container">
    <div class="pagination-left">
      <span class="page-text">每页显示</span>
      <select v-model="localSize" @change="handleSizeChange" class="page-size-select">
        <option v-for="size in pageSizes" :key="size" :value="size">
          {{ size }}条
        </option>
      </select>
      <span class="page-text">条</span>
    </div>

    <div class="pagination-right">
      <button 
        class="page-btn" 
        :disabled="currentPage === 1"
        @click="handlePageChange(currentPage - 1)"
      >
        上一页
      </button>
      
      <div class="page-numbers">
        <template v-for="page in visiblePages" :key="page">
          <button
            v-if="page !== '...'"
            class="page-btn"
            :class="{ active: page === currentPage }"
            @click="handlePageChange(page)"
          >
            {{ page }}
          </button>
          <span v-else class="page-ellipsis">...</span>
        </template>
      </div>

      <button 
        class="page-btn" 
        :disabled="currentPage === totalPages"
        @click="handlePageChange(currentPage + 1)"
      >
        下一页
      </button>

      <span class="page-info">
        共 {{ total }} 条，第 {{ currentPage }} / {{ totalPages }} 页
      </span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  currentPage: {
    type: Number,
    default: 1
  },
  pageSize: {
    type: Number,
    default: 20
  },
  total: {
    type: Number,
    default: 0
  },
  pageSizes: {
    type: Array,
    default: () => [10, 20, 50, 100, 200]
  }
})

const emit = defineEmits(['update:currentPage', 'update:pageSize', 'change'])

const localSize = computed({
  get: () => props.pageSize,
  set: (val) => emit('update:pageSize', val)
})

const localPage = computed({
  get: () => props.currentPage,
  set: (val) => emit('update:currentPage', val)
})

const totalPages = computed(() => Math.ceil(props.total / props.pageSize))

const visiblePages = computed(() => {
  const pages = []
  const total = totalPages.value
  const current = props.currentPage
  
  if (total <= 7) {
    for (let i = 1; i <= total; i++) {
      pages.push(i)
    }
  } else {
    if (current <= 4) {
      for (let i = 1; i <= 5; i++) pages.push(i)
      pages.push('...')
      pages.push(total)
    } else if (current >= total - 3) {
      pages.push(1)
      pages.push('...')
      for (let i = total - 4; i <= total; i++) pages.push(i)
    } else {
      pages.push(1)
      pages.push('...')
      for (let i = current - 1; i <= current + 1; i++) pages.push(i)
      pages.push('...')
      pages.push(total)
    }
  }
  
  return pages
})

function handleSizeChange() {
  const newSize = localSize.value
  emit('change', { page: 1, size: newSize })
}

function handlePageChange(page) {
  if (page < 1 || page > totalPages.value) return
  if (page === props.currentPage) return
  // 先触发 change 事件，让父组件更新数据
  emit('change', { page, size: props.pageSize })
  // 再更新 localPage，触发 v-model 更新
  emit('update:currentPage', page)
}
</script>

<style scoped>
.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  border-top: 1px solid #e8eaec;
  margin-top: 16px;
}

.pagination-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.pagination-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-text {
  font-size: 14px;
  color: #666;
}

.page-size-select {
  padding: 4px 8px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
}

.page-btn {
  min-width: 32px;
  height: 32px;
  padding: 0 8px;
  border: 1px solid #d9d9d9;
  background: white;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.page-btn:hover:not(:disabled) {
  border-color: #1890ff;
  color: #1890ff;
}

.page-btn.active {
  background: #1890ff;
  border-color: #1890ff;
  color: white;
}

.page-btn:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.page-numbers {
  display: flex;
  gap: 8px;
  align-items: center;
}

.page-ellipsis {
  color: #999;
}

.page-info {
  font-size: 14px;
  color: #666;
}
</style>
