/**
 * 兼容旧设备 OEE 报表视图：后端已迁至 /api/reports/equipment-metrics。
 */
export {
  fetchEquipmentMetricsFilters as fetchEquipmentOeeFilters,
  fetchEquipmentMetricsReport as fetchEquipmentOeeReport,
  exportEquipmentMetricsReport as exportEquipmentOeeReport,
} from './equipmentMetrics.js'
