<!-- cch-20261216-report-center-equipment-downtime-list-page -->
<template>
  <div class="equipment-downtime-page">
    <el-card shadow="never" class="search-card">
      <el-form :model="filters" inline class="search-form">
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            clearable
            style="width: 260px"
          />
        </el-form-item>
        <el-form-item label="车间">
          <el-select
            v-model="filters.workshop"
            placeholder="全部"
            clearable
            filterable
            style="width: 150px"
            @change="handleWorkshopChange"
          >
            <el-option v-for="w in filterOptions.workshops" :key="w" :label="w" :value="w" />
          </el-select>
        </el-form-item>
        <el-form-item label="设备">
          <el-select
            v-model="filters.equipmentId"
            placeholder="全部"
            clearable
            filterable
            style="width: 220px"
          >
            <el-option
              v-for="eq in filteredEquipmentOptions"
              :key="eq.id"
              :label="`${eq.name}（${eq.equipment_code}）`"
              :value="eq.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="停机原因">
          <el-select
            v-model="filters.downtimeReason"
            placeholder="全部"
            clearable
            filterable
            style="width: 150px"
          >
            <el-option
              v-for="reason in filterOptions.downtimeReasons"
              :key="reason"
              :label="reason"
              :value="reason"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="table-card">
      <div class="table-toolbar">
        <div class="toolbar-left">
          <span class="table-title">停机报表</span>
          <el-tag size="small" type="info">运行日志停机明细</el-tag>
        </div>
        <div class="toolbar-right">
          <span class="sum-text">共 {{ total }} 条</span>
        </div>
      </div>

      <el-empty v-if="!loading && total === 0" description="暂无符合筛选条件的停机记录" />

      <el-table
        v-else
        v-loading="loading"
        :data="items"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="equipment_code" label="设备编码" width="120" />
        <el-table-column prop="equipment_name" label="设备名称" min-width="130" />
        <el-table-column prop="workshop" label="车间/产线" min-width="110">
          <template #default="{ row }">{{ row.workshop || '—' }}</template>
        </el-table-column>
        <el-table-column label="停机开始" width="170">
          <template #default="{ row }">{{ formatDateTime(row.start_at) }}</template>
        </el-table-column>
        <el-table-column label="停机结束" width="170">
          <template #default="{ row }">{{ row.end_at ? formatDateTime(row.end_at) : '—' }}</template>
        </el-table-column>
        <el-table-column prop="duration_hours" label="停机时长(h)" width="120" align="right">
          <template #default="{ row }">{{ formatHours(row.duration_hours) }}</template>
        </el-table-column>
        <el-table-column prop="downtime_reason" label="停机原因" min-width="120">
          <template #default="{ row }">{{ row.downtime_reason || '—' }}</template>
        </el-table-column>
      </el-table>

      <div v-if="total > 0" class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @size-change="loadReport"
          @current-change="loadReport"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
/** 报表中心 · 停机报表列表页（equipment_runtime_logs 停机明细） */
defineOptions({ name: 'EquipmentDowntimeReportView' })

import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  fetchEquipmentDowntimeFilters,
  fetchEquipmentDowntimeReport,
} from '../../api/reports/equipmentDowntime.js'

function defaultDateRange() {
  const end = new Date()
  const start = new Date()
  start.setDate(end.getDate() - 6)
  const fmt = (d) => {
    const y = d.getFullYear()
    const m = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    return `${y}-${m}-${day}`
  }
  return [fmt(start), fmt(end)]
}

const loading = ref(false)
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const dateRange = ref(defaultDateRange())
const filterOptions = reactive({
  workshops: [],
  downtimeReasons: [],
  equipment: [],
})

const filters = reactive({
  workshop: '',
  equipmentId: null,
  downtimeReason: '',
})

const dateFrom = computed(() => (dateRange.value && dateRange.value[0]) || '')
const dateTo = computed(() => (dateRange.value && dateRange.value[1]) || '')

const filteredEquipmentOptions = computed(() => {
  let list = filterOptions.equipment || []
  if (filters.workshop) {
    list = list.filter((eq) => eq.workshop === filters.workshop)
  }
  return list
})

function formatHours(value) {
  const n = Number(value)
  if (Number.isNaN(n)) return '—'
  return n.toFixed(2)
}

function formatDateTime(value) {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return String(value)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const h = String(d.getHours()).padStart(2, '0')
  const min = String(d.getMinutes()).padStart(2, '0')
  return `${y}-${m}-${day} ${h}:${min}`
}

function buildQueryParams() {
  return {
    page: page.value,
    pageSize: pageSize.value,
    dateFrom: dateFrom.value || undefined,
    dateTo: dateTo.value || undefined,
    workshop: filters.workshop || undefined,
    equipmentId: filters.equipmentId || undefined,
    downtimeReason: filters.downtimeReason || undefined,
  }
}

async function loadFilters() {
  try {
    const resp = await fetchEquipmentDowntimeFilters()
    filterOptions.workshops = resp.workshops || []
    filterOptions.downtimeReasons = resp.downtime_reasons || []
    filterOptions.equipment = resp.equipment || []
  } catch (err) {
    filterOptions.workshops = []
    filterOptions.downtimeReasons = []
    filterOptions.equipment = []
    ElMessage.error(err?.message || '加载筛选选项失败')
  }
}

async function loadReport() {
  loading.value = true
  try {
    const resp = await fetchEquipmentDowntimeReport(buildQueryParams())
    items.value = resp.items || []
    total.value = resp.total || 0
  } catch (err) {
    items.value = []
    total.value = 0
    ElMessage.error(err?.message || '加载停机报表失败')
  } finally {
    loading.value = false
  }
}

function handleWorkshopChange() {
  if (!filters.equipmentId) return
  const selected = filterOptions.equipment.find((eq) => eq.id === filters.equipmentId)
  if (selected && filters.workshop && selected.workshop !== filters.workshop) {
    filters.equipmentId = null
  }
}

function handleSearch() {
  page.value = 1
  loadReport()
}

function handleReset() {
  dateRange.value = defaultDateRange()
  filters.workshop = ''
  filters.equipmentId = null
  filters.downtimeReason = ''
  page.value = 1
  loadReport()
}

onMounted(async () => {
  await loadFilters()
  await loadReport()
})
</script>

<style scoped>
.equipment-downtime-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.search-card,
.table-card {
  border-radius: 8px;
}

.search-form {
  flex-wrap: wrap;
}

.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 8px;
}

.toolbar-left,
.toolbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.table-title {
  font-size: 15px;
  font-weight: 600;
}

.sum-text {
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>