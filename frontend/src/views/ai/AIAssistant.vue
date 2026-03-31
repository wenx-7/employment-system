<!--
===================================================
AI 智能分析页面
---------------------------------------------------
作用：展示完整 AI 报告 + 支持自由对话提问
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4"> AI 智能就业分析助手</h4>

      <div class="row">
        <!-- 左侧：AI 分析报告 -->
        <div class="col-md-7">
          <div class="card">
            <div class="card-header d-flex justify-content-between">
              <span> AI 就业分析报告</span>
              <button class="btn btn-sm btn-primary"
                      @click="generateReport" :disabled="reportLoading">
                {{ reportLoading ? '生成中...' : '生成报告' }}
              </button>
            </div>
            <div class="card-body">
              <pre v-if="report" class="report-content">{{ report }}</pre>
              <p v-else class="text-muted">点击"生成报告"按钮开始 AI 分析</p>
            </div>
          </div>
        </div>

        <!-- 右侧：AI 对话 -->
        <div class="col-md-5">
          <div class="card" style="height: 600px;">
            <div class="card-header"> AI 问答</div>
            <div class="card-body chat-body" ref="chatBody">
              <div v-for="(msg, i) in messages" :key="i"
                   :class="['chat-msg', msg.role]">
                <div class="msg-bubble">{{ msg.content }}</div>
              </div>
            </div>
            <div class="card-footer">
              <div class="input-group">
                <input v-model="question" class="form-control"
                       placeholder="输入就业相关问题..."
                       @keyup.enter="askQuestion" />
                <button class="btn btn-primary" @click="askQuestion"
                        :disabled="chatLoading">
                  {{ chatLoading ? '...' : '发送' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { generateReport as genReport, aiChat } from '@/api/ai'

const report = ref('')
const reportLoading = ref(false)
const question = ref('')
const chatLoading = ref(false)
const messages = ref([
  { role: 'assistant', content: '您好！我是就业数据分析 AI 助手，请问有什么可以帮您？' }
])
const chatBody = ref(null)

async function generateReport() {
  reportLoading.value = true
  try {
    const res = await genReport()
    if (res.success) {
      report.value = res.data.ai_report
    }
  } catch (e) {
    report.value = '报告生成失败，请重试。'
  } finally {
    reportLoading.value = false
  }
}

async function askQuestion() {
  if (!question.value.trim()) return

  const q = question.value.trim()
  messages.value.push({ role: 'user', content: q })
  question.value = ''
  chatLoading.value = true

  await nextTick()
  chatBody.value?.scrollTo(0, chatBody.value.scrollHeight)

  try {
    const res = await aiChat(q)
    messages.value.push({
      role: 'assistant',
      content: res.success ? res.data.answer : '回答获取失败'
    })
  } catch (e) {
    messages.value.push({ role: 'assistant', content: '网络异常，请重试。' })
  } finally {
    chatLoading.value = false
    await nextTick()
    chatBody.value?.scrollTo(0, chatBody.value.scrollHeight)
  }
}
</script>

<style scoped>
.report-content {
  white-space: pre-wrap;
  font-family: inherit;
  line-height: 1.8;
  max-height: 500px;
  overflow-y: auto;
}
.chat-body {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
}
.chat-msg { margin-bottom: 0.8rem; }
.chat-msg.user { text-align: right; }
.msg-bubble {
  display: inline-block;
  padding: 0.5rem 1rem;
  border-radius: 12px;
  max-width: 80%;
  font-size: 0.9rem;
}
.user .msg-bubble { background: #e3f2fd; }
.assistant .msg-bubble { background: #f5f5f5; }
</style>
