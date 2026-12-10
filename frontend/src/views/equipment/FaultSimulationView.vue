<template>
  <div class="fault-sim">
    <header class="fault-hero">
      <div class="hero-icon">
        <el-icon><Warning /></el-icon>
      </div>
      <div class="hero-main">
        <h1 class="hero-title">设备故障</h1>
        <p class="hero-desc">
          手动模拟 MES 采集设备故障码，调用本机设备故障入站 Webhook，联调「采集 → 维修管理 AI 诊断 → 企业微信告警」链路
        </p>
      </div>
      <div class="hero-status">
        <el-tag :type="status.reachable ? 'success' : 'danger'" effect="dark">
          {{ status.reachable ? 'Webhook 已连接' : 'Webhook 未连接' }}
        </el-tag>
        <el-button text :icon="Refresh" :loading="statusLoading" @click="loadStatus">刷新</el-button>
      </div>
    </header>

    <el-alert
      v-if="!statusLoading && !status.reachable"
      type="warning"
      :closable="false"
      show-icon
      class="fault-alert"
    >
      <template #title>Webhook 暂不可用</template>
      <div class="alert-text">
        {{ status.detail || '请先启动设备故障入站服务（pythonProject_dingtai，默认 127.0.0.1:8000）' }}
      </div>
      <div class="alert-text">
        地址 {{ status.webhook || '-' }}；入站 token
        {{ status.token_configured ? '已就绪' : '未生成' }}
      </div>
    </el-alert>

    <div class="fault-grid">
      <el-card shadow="never" class="fault-card">
        <template #header>
          <div class="card-head">
            <span class="card-title">模拟故障采集</span>
            <span class="card-sub">人工填报即等同 MES 推送一条故障事件</span>
          </div>
        </template>

        <el-form ref="formRef" :model="form" :rules="rules" label-width="88px">
          <el-form-item label="设备" prop="equipment_code">
            <el-select
              v-model="form.equipment_code"
              filterable
              allow-create
              default-first-option
              placeholder="选择台账设备，或直接输入设备编号"
              style="width: 100%"
              @change="onEquipmentChange"
            >
              <el-option
                v-for="eq in equipmentOptions"
                :key="eq.equipment_code"
                :label="`${eq.name || eq.equipment_code}（${eq.equipment_code}）`"
                :value="eq.equipment_code"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="设备名称">
            <el-input v-model="form.equipment_name" placeholder="可留空，选择台账设备会自动带出" />
          </el-form-item>
          <el-form-item label="故障码" prop="fault_code">
            <el-input v-model="form.fault_code" placeholder="如 E1042 / SERVO-OL" maxlength="64" />
          </el-form-item>
          <el-form-item label="严重度">
            <el-radio-group v-model="form.severity">
              <el-radio-button value="critical">critical</el-radio-button>
              <el-radio-button value="high">high</el-radio-button>
              <el-radio-button value="medium">medium</el-radio-button>
              <el-radio-button value="low">low</el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="发生时间">
            <el-date-picker
              v-model="form.occurred_at"
              type="datetime"
              placeholder="留空则取当前时间"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="产线">
            <el-input v-model="form.line_code" placeholder="可选，如 L1" maxlength="64" />
          </el-form-item>
          <el-form-item label="工位">
            <el-input v-model="form.station_code" placeholder="可选，如 ST03" maxlength="64" />
          </el-form-item>
          <el-form-item label="故障描述">
            <el-input
              v-model="form.message"
              type="textarea"
              :rows="3"
              placeholder="可选，例如：主轴过载停机，现场有异响"
              maxlength="500"
              show-word-limit
            />
          </el-form-item>
          <el-form-item label="事件ID">
            <el-input
              v-model="form.event_id"
              placeholder="留空自动生成；重试幂等测试可手填同一个"
              maxlength="120"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :icon="Promotion" :loading="submitting" @click="handleSubmit">
              模拟采集并上报
            </el-button>
            <el-button :icon="Plus" @click="addCollected">加入采集清单</el-button>
            <el-button @click="resetForm">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <el-card shadow="never" class="fault-card">
        <template #header>
          <div class="card-head">
            <span class="card-title">上报结果</span>
            <span class="card-sub">快 ACK 后后台异步分析</span>
          </div>
        </template>

        <el-empty v-if="!result" description="尚未上报，填写左侧表单后提交" :image-size="72" />

        <template v-else>
          <div class="result-line">
            <el-tag v-if="result.ok && result.upstream && result.upstream.duplicate" type="warning" effect="dark">
              重复投递（幂等）
            </el-tag>
            <el-tag v-else-if="result.ok" type="success" effect="dark">已受理</el-tag>
            <el-tag v-else type="danger" effect="dark">未受理</el-tag>
            <span v-if="result.upstream_status" class="result-meta">
              HTTP {{ result.upstream_status }}
            </span>
          </div>

          <p v-if="result.ok" class="result-text">
            事件 {{ result.upstream.event_id || result.request.event_id }} 当前状态
            <strong>{{ statusLabel(result.upstream.status) }}</strong>。分析完成后可在下方
            「最近故障事件」查看推送结果。
          </p>
          <p v-else class="result-text danger">{{ result.detail || upstreamDetail(result) }}</p>

          <el-collapse class="result-json">
            <el-collapse-item title="请求报文" name="req">
              <pre>{{ pretty(result.request) }}</pre>
            </el-collapse-item>
            <el-collapse-item v-if="result.upstream" title="Webhook 响应" name="res">
              <pre>{{ pretty(result.upstream) }}</pre>
            </el-collapse-item>
          </el-collapse>
        </template>
      </el-card>
    </div>

    <el-card shadow="never" class="fault-card collect-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">采集清单</span>
          <span class="card-sub">
            共 {{ collectItems.length }} 条 · 同设备同故障码只保留最新一条，测排队请用不同故障码或设备
          </span>
          <el-button text :disabled="!collectItems.length" @click="clearCollected">清空</el-button>
        </div>
      </template>

      <el-empty
        v-if="!collectItems.length"
        description="填写左侧表单后点「加入采集清单」，可连续录入多条，再逐条上报"
        :image-size="60"
      />
      <el-table v-else :data="collectItems" border size="small">
        <el-table-column label="设备" min-width="150">
          <template #default="{ row }">
            {{ row.equipment_code }}
            <span v-if="row.equipment_name" class="eq-name">{{ row.equipment_name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="fault_code" label="故障码" width="110" />
        <el-table-column prop="severity" label="严重度" width="90" />
        <el-table-column label="描述" min-width="160">
          <template #default="{ row }">{{ row.message || '-' }}</template>
        </el-table-column>
        <el-table-column label="事件ID" min-width="210">
          <template #default="{ row }">
            <span class="item-id">{{ row.submittedId || row.event_id || '上报时自动生成' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag v-if="row.error" type="danger" size="small" :title="row.error">失败</el-tag>
            <el-tag v-else-if="row.submitting" type="warning" size="small">上报中</el-tag>
            <el-tag v-else-if="!row.submittedId" type="info" size="small">待上报</el-tag>
            <el-tag v-else :type="statusTagType(rowStatus(row))" size="small">
              {{ statusLabel(rowStatus(row)) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="128" align="center">
          <template #default="{ row, $index }">
            <el-button
              link
              type="primary"
              size="small"
              :loading="row.submitting"
              :disabled="Boolean(row.submittedId) && !row.error"
              @click="submitItem(row)"
            >
              上报
            </el-button>
            <el-button link type="danger" size="small" @click="removeItem($index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card shadow="never" class="fault-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">最近故障事件</span>
          <span class="card-sub">
            共 {{ status.events ? status.events.length : 0 }} 条（本机账本，最新在前）
          </span>
          <el-button text :icon="Refresh" :loading="statusLoading" @click="loadStatus">刷新</el-button>
        </div>
      </template>

      <el-table v-loading="statusLoading" :data="status.events || []" border size="small">
        <el-table-column label="发生时间" min-width="150">
          <template #default="{ row }">{{ formatTime(row.occurred_at) }}</template>
        </el-table-column>
        <el-table-column label="设备" min-width="150">
          <template #default="{ row }">
            {{ row.equipment_code }}
            <span v-if="row.equipment_name" class="eq-name">{{ row.equipment_name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="fault_code" label="故障码" width="120" />
        <el-table-column prop="severity" label="严重度" width="90" />
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="说明" min-width="180">
          <template #default="{ row }">{{ eventNote(row) }}</template>
        </el-table-column>
        <el-table-column label="AI 诊断" width="92" align="center">
          <template #default="{ row }">
            <el-button v-if="hasDiagnosis(row)" link type="primary" size="small" @click="showDiagnosis(row)">
              查看
            </el-button>
            <span v-else class="diag-empty">-</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="diagnoseDialogVisible" title="AI 诊断（维修管理）" width="720px">
      <div v-if="diagnoseMeta" class="diag-meta">
        设备 {{ diagnoseMeta.equipment_code }}
        <span v-if="diagnoseMeta.equipment_name">（{{ diagnoseMeta.equipment_name }}）</span>
        · 故障码 {{ diagnoseMeta.fault_code }} · {{ formatTime(diagnoseMeta.occurred_at) }}
      </div>
      <div v-if="diagnoseHtml" class="diag-body" v-html="diagnoseHtml" />
      <template #footer>
        <el-button type="primary" @click="diagnoseDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, reactive, ref } from 'vue'
import { Promotion, Plus, Refresh, Warning } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { fetchEquipmentList } from '../../api/equipment'
import { fetchFaultAlarmStatus, simulateFaultAlarm } from '../../api/equipmentFaultAlarm'
import { renderMarkdownLite } from '../../utils/markdownLite'

const STATUS_LABEL = {
  queued: '排队中',
  analyzing: '分析中',
  analyzed: '已分析',
  pushing: '推送中',
  pushed: '已推送',
  failed: '失败',
  suppressed: '已抑制',
}
const REASON_LABEL = {
  below_min_severity: '低于推送门槛',
  cooldown: '同设备同故障码冷却中',
}

const formRef = ref(null)
const submitting = ref(false)
const statusLoading = ref(false)
const equipmentOptions = ref([])
const collectItems = ref([])
const result = ref(null)
const diagnoseDialogVisible = ref(false)
const diagnoseHtml = ref('')
const diagnoseMeta = ref(null)
const status = ref({
  reachable: false,
  webhook: '',
  detail: '',
  token_configured: false,
  events: [],
})

const PENDING_STATUS = new Set(['queued', 'analyzing', 'analyzed', 'pushing'])
let pollTimer = null
const pendingIds = new Set()

const form = reactive({
  equipment_code: '',
  equipment_name: '',
  fault_code: 'E1042',
  severity: 'high',
  occurred_at: null,
  line_code: '',
  station_code: '',
  message: '',
  event_id: '',
})

const rules = {
  equipment_code: [{ required: true, message: '请选择或输入设备编号', trigger: 'change' }],
  fault_code: [{ required: true, message: '请填写故障码', trigger: 'blur' }],
}

function statusLabel(value) {
  return STATUS_LABEL[value] || value || '-'
}

function statusTagType(value) {
  if (value === 'pushed') return 'success'
  if (value === 'failed') return 'danger'
  if (value === 'suppressed') return 'info'
  if (value === 'analyzing' || value === 'pushing') return 'warning'
  return ''
}

function eventNote(row) {
  if (row.error && row.error.code) {
    return `${row.error.code}：${row.error.message || ''}`
  }
  if (row.status_reason) {
    return REASON_LABEL[row.status_reason] || row.status_reason
  }
  return ''
}

function hasDiagnosis(row) {
  return Boolean((row.diagnosis && row.diagnosis.markdown) || row.summary)
}

function showDiagnosis(row) {
  diagnoseMeta.value = row
  diagnoseHtml.value = renderMarkdownLite((row.diagnosis && row.diagnosis.markdown) || row.summary || '')
  diagnoseDialogVisible.value = true
}

function formatTime(value) {
  if (!value) return '-'
  return String(value).replace('T', ' ').replace(/\.\d+Z?$/, '').replace(/Z$/, '')
}

function pretty(value) {
  try {
    return JSON.stringify(value, null, 2)
  } catch {
    return String(value)
  }
}

function upstreamDetail(res) {
  const data = res && res.upstream
  if (!data) return res && res.error ? '上报失败' : ''
  if (data.detail) return data.detail
  if (data.code) return `Webhook 返回 ${data.code}`
  return ''
}

function onEquipmentChange(code) {
  const match = equipmentOptions.value.find((eq) => eq.equipment_code === code)
  if (match && !form.equipment_name) {
    form.equipment_name = match.name || ''
  }
}

function resetForm() {
  form.equipment_code = ''
  form.equipment_name = ''
  form.fault_code = 'E1042'
  form.severity = 'high'
  form.occurred_at = null
  form.line_code = ''
  form.station_code = ''
  form.message = ''
  form.event_id = ''
  result.value = null
  if (formRef.value) formRef.value.clearValidate()
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
  pendingIds.clear()
}

function startPolling(eventId) {
  const id = String(eventId || '')
  if (id) pendingIds.add(id)
  if (pollTimer) return
  let ticks = 0
  pollTimer = setInterval(async () => {
    ticks += 1
    await loadStatus(true)
    const events = status.value.events || []
    for (const pending of [...pendingIds]) {
      const target = events.find((e) => e.event_id === pending)
      if (target && !PENDING_STATUS.has(target.status)) pendingIds.delete(pending)
    }
    if (!pendingIds.size || ticks >= 60) stopPolling()
  }, 2000)
}

function rowStatus(row) {
  if (!row.submittedId) return ''
  const event = (status.value.events || []).find((e) => e.event_id === row.submittedId)
  return event ? event.status : 'queued'
}

async function loadStatus(silent = false) {
  if (!silent) statusLoading.value = true
  try {
    status.value = await fetchFaultAlarmStatus()
  } catch (err) {
    if (silent) return
    status.value = {
      ...status.value,
      reachable: false,
      detail: err.message || '读取 Webhook 状态失败',
      events: [],
    }
  } finally {
    if (!silent) statusLoading.value = false
  }
}

async function loadEquipmentOptions() {
  try {
    const data = await fetchEquipmentList({ page: 1, pageSize: 200 })
    equipmentOptions.value = data.items || []
  } catch {
    equipmentOptions.value = []
  }
}

function buildPayload(source) {
  const payload = {
    equipment_code: String(source.equipment_code || '').trim(),
    equipment_name: String(source.equipment_name || '').trim(),
    fault_code: String(source.fault_code || '').trim(),
    severity: source.severity || 'high',
    line_code: String(source.line_code || '').trim(),
    station_code: String(source.station_code || '').trim(),
    message: String(source.message || '').trim(),
  }
  const eventId = String(source.event_id || '').trim()
  if (eventId) payload.event_id = eventId
  if (source.occurred_at) {
    const time = source.occurred_at instanceof Date ? source.occurred_at : new Date(source.occurred_at)
    if (!Number.isNaN(time.getTime())) payload.occurred_at = time.toISOString()
  }
  return payload
}

async function addCollected() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  collectItems.value.push({
    ...buildPayload(form),
    submittedId: '',
    submitting: false,
    error: '',
  })
  ElMessage.success(`已加入采集清单（${collectItems.value.length} 条）`)
}

function removeItem(index) {
  collectItems.value.splice(index, 1)
}

function clearCollected() {
  collectItems.value = []
}

async function submitItem(row) {
  if (row.submitting) return
  row.submitting = true
  row.error = ''
  try {
    const res = await simulateFaultAlarm(buildPayload(row))
    result.value = res
    if (res.ok) {
      row.submittedId = (res.upstream && res.upstream.event_id) || row.submittedId || row.event_id || ''
      if (res.upstream && res.upstream.duplicate) {
        ElMessage.success('重复投递已命中幂等，未重复推送')
      } else {
        ElMessage.success(`事件 ${row.submittedId || ''} 已受理，后台分析中`)
        if (row.submittedId) startPolling(row.submittedId)
      }
    } else {
      row.error = res.detail || upstreamDetail(res) || '上报失败'
      ElMessage.error(row.error)
    }
    await loadStatus(true)
  } catch (err) {
    row.error = err.message || '上报失败'
    ElMessage.error(row.error)
  } finally {
    row.submitting = false
  }
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  const payload = buildPayload(form)

  submitting.value = true
  try {
    const res = await simulateFaultAlarm(payload)
    result.value = res
    if (res.ok) {
      if (res.upstream && res.upstream.duplicate) {
        ElMessage.success('重复投递已命中幂等，未重复推送')
      } else {
        ElMessage.success('MES 故障事件已受理，后台分析中')
        startPolling((res.upstream && res.upstream.event_id) || payload.event_id || '')
      }
    } else {
      ElMessage.error(res.detail || upstreamDetail(res) || '上报失败')
    }
    await loadStatus(true)
  } catch (err) {
    ElMessage.error(err.message || '上报失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadStatus()
  loadEquipmentOptions()
})

onUnmounted(stopPolling)
</script>

<style scoped>
.fault-sim {
  padding: 16px 20px 32px;
}
.fault-hero {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
  padding: 16px 20px;
  border-radius: 12px;
  background: linear-gradient(120deg, #fff4e8, #fff9f2);
  border: 1px solid #f6d7b0;
  margin-bottom: 14px;
}
.hero-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 46px;
  border-radius: 12px;
  background: #f59e0b;
  color: #fff;
  font-size: 24px;
  flex-shrink: 0;
}
.hero-main {
  flex: 1 1 200px;
  min-width: 160px;
}
.hero-title {
  margin: 0;
  font-size: 20px;
  color: #7c3f06;
}
.hero-desc {
  margin: 4px 0 0;
  font-size: 13px;
  color: #946233;
}
.hero-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}
.fault-alert {
  margin-bottom: 14px;
}
.alert-text {
  font-size: 12px;
  line-height: 1.6;
}
.fault-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr);
  gap: 14px;
  margin-bottom: 14px;
}
.fault-card {
  border-radius: 12px;
}
.card-head {
  display: flex;
  align-items: baseline;
  gap: 10px;
}
.card-title {
  font-size: 15px;
  font-weight: 600;
}
.card-sub {
  font-size: 12px;
  color: #8a8f99;
}
.result-line {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}
.result-meta {
  font-size: 12px;
  color: #8a8f99;
}
.result-text {
  margin: 0 0 10px;
  font-size: 13px;
  line-height: 1.7;
}
.result-text.danger {
  color: #c0392b;
}
.result-json pre {
  margin: 0;
  padding: 10px;
  border-radius: 8px;
  background: #f6f7f9;
  font-size: 12px;
  line-height: 1.5;
  overflow: auto;
  max-height: 260px;
}
.eq-name {
  margin-left: 6px;
  color: #8a8f99;
  font-size: 12px;
}
.collect-card {
  margin-bottom: 14px;
}
.item-id {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
  color: #4b5563;
}
.diag-empty {
  color: #b5b9c0;
}
.diag-meta {
  margin-bottom: 10px;
  font-size: 12px;
  color: #6b7280;
}
.diag-body {
  margin: 0;
  padding: 12px 14px;
  max-height: 60vh;
  overflow: auto;
  border-radius: 8px;
  background: #f6f7f9;
  font-size: 13px;
  line-height: 1.7;
  word-break: break-word;
}
.diag-body :deep(h3),
.diag-body :deep(h4),
.diag-body :deep(h5) {
  margin: 12px 0 6px;
  font-size: 14px;
}
.diag-body :deep(p) {
  margin: 0 0 8px;
}
.diag-body :deep(ol),
.diag-body :deep(ul) {
  margin: 0 0 8px;
  padding-left: 20px;
}
.diag-body :deep(li) {
  margin: 2px 0;
}
.diag-body :deep(strong) {
  color: #1f2328;
}
.diag-body :deep(table) {
  border-collapse: collapse;
  margin: 8px 0;
  width: 100%;
}
.diag-body :deep(th),
.diag-body :deep(td) {
  border: 1px solid #e2e4e8;
  padding: 4px 8px;
  text-align: left;
}
@media (max-width: 1100px) {
  .fault-grid {
    grid-template-columns: 1fr;
  }
}
</style>
