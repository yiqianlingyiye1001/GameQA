<template>
  <div class="test-page">
    <h1>测试管理</h1>

    <div class="toolbar">
      <button @click="doRun" :disabled="loading" class="run-btn">
        {{ loading ? '执行中...' : '▶ 执行回归' }}
      </button>
      <button @click="doRefresh" :disabled="loading" class="refresh-btn">刷新报告</button>
    </div>

    <p v-if="error" class="error">{{ error }}</p>

    <!-- 统计卡片 -->
    <div v-if="report" class="stats">
      <div class="stat-card total">
        <div class="num">{{ report.total }}</div>
        <div class="label">总数</div>
      </div>
      <div class="stat-card passed">
        <div class="num">{{ report.passed }}</div>
        <div class="label">通过</div>
      </div>
      <div class="stat-card failed">
        <div class="num">{{ report.failed }}</div>
        <div class="label">失败</div>
      </div>
      <div class="stat-card rate">
        <div class="num">{{ report.pass_rate }}%</div>
        <div class="label">通过率</div>
      </div>
    </div>

    <!-- 失败用例列表 -->
    <div v-if="report && report.failed_cases && report.failed_cases.length" class="fail-box">
      <h2>失败用例（{{ report.failed_cases.length }}）</h2>
      <div v-for="(c, i) in report.failed_cases" :key="i" class="fail-item">
        <div class="fail-name">{{ c.name }}</div>
        <div class="fail-msg">{{ c.message }}</div>
      </div>
    </div>
    <p v-else-if="report && report.total > 0" class="success">🎉 全部通过</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { runTests, getReport } from '@/api/modules/test'

const loading = ref(false)
const report = ref(null)
const error = ref('')

async function doRun() {
  loading.value = true
  error.value = ''
  try {
    report.value = await runTests()
  } catch (e) {
    error.value = e.response?.data?.detail || '执行失败'
  } finally {
    loading.value = false
  }
}

async function doRefresh() {
  error.value = ''
  try {
    report.value = await getReport()
  } catch (e) {
    error.value = e.response?.data?.detail || '获取报告失败'
  }
}

onMounted(doRefresh)
</script>

<style scoped>
.test-page {
  max-width: 700px;
  margin: 40px auto;
  padding: 20px;
  font-family: sans-serif;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.run-btn,
.refresh-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 16px;
}

.run-btn {
  background: #6c5ce7;
  color: #fff;
}

.run-btn:disabled {
  background: #888;
  cursor: not-allowed;
}

.refresh-btn {
  background: #636e72;
  color: #fff;
}

.error {
  color: #e74c3c;
}

.stats {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  flex: 1;
  background: #1e1e2f;
  color: #eee;
  padding: 20px;
  border-radius: 12px;
  text-align: center;
}

.num {
  font-size: 32px;
  font-weight: bold;
}

.label {
  color: #b2bec3;
  margin-top: 4px;
}

.total .num {
  color: #74b9ff;
}

.passed .num {
  color: #00b894;
}

.failed .num {
  color: #e74c3c;
}

.rate .num {
  color: #fdcb6e;
}

.fail-box {
  background: #2d2d3f;
  border-radius: 12px;
  padding: 16px;
}

.fail-item {
  background: #1e1e2f;
  padding: 12px;
  margin: 8px 0;
  border-radius: 8px;
  border-left: 4px solid #e74c3c;
}

.fail-name {
  color: #ff7675;
  font-weight: bold;
}

.fail-msg {
  color: #b2bec3;
  margin-top: 4px;
  font-size: 13px;
  word-break: break-all;
}

.success {
  color: #00b894;
  font-size: 18px;
}
</style>