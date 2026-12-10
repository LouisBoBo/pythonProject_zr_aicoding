import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '../api/auth'
import AppLayout from '../layouts/AppLayout.vue'
import LoginView from '../views/LoginView.vue'
import HomeIndex from '../views/home/Index.vue'
import FavoritesIndex from '../views/favorites/Index.vue'
import WorkbenchIndex from '../views/workbench/Index.vue'
import QualityIndex from '../views/quality/Index.vue'
import QualityDashboardView from '../views/quality/DashboardView.vue'
import IpqcAnalysisView from '../views/quality/IpqcAnalysisView.vue'
import CopqAnalysisView from '../views/quality/CopqAnalysisView.vue'
import SpcControlView from '../views/quality/SpcControlView.vue'
import QualityManagementIndex from '../views/quality-management/Index.vue'
import QualityAnomaliesView from '../views/quality-management/AnomaliesView.vue'
import IpqcTemplatesView from '../views/quality-management/ipqc/TemplatesView.vue'
import IpqcTestItemsView from '../views/quality-management/ipqc/TestItemsView.vue'
import IpqcTemplateVersionsView from '../views/quality-management/ipqc/TemplateVersionsView.vue'
import IpqcTemplateLinksView from '../views/quality-management/ipqc/TemplateLinksView.vue'
import IpqcEntryView from '../views/quality-management/ipqc/EntryView.vue'
import IpqcDetailView from '../views/quality-management/ipqc/DetailView.vue'
import IpqcEditView from '../views/quality-management/ipqc/EditView.vue'
import IpqcRecordModifyListView from '../views/quality-management/ipqc/RecordModifyListView.vue'
import ProductionIndex from '../views/production/Index.vue'
import InspectionRecordsView from '../views/production/InspectionRecordsView.vue'
import InspectionTasksView from '../views/production/InspectionTasksView.vue'
import MaterialOutboundView from '../views/warehouse/MaterialOutboundView.vue'
import EquipmentInspection from '../views/equipment/InspectionView.vue'
import EquipmentLedgerView from '../views/equipment/EquipmentLedgerView.vue'
import EquipmentDetailView from '../views/equipment/EquipmentDetailView.vue'
import MaintenancePlansView from '../views/equipment/MaintenancePlansView.vue'
import MaintenanceOrdersView from '../views/equipment/MaintenanceOrdersView.vue'
import MaintenanceRecordsView from '../views/equipment/MaintenanceRecordsView.vue'
import RepairManagement from '../views/equipment/RepairManagement.vue'
import RepairDetail from '../views/equipment/RepairDetail.vue'
import FaultSimulationView from '../views/equipment/FaultSimulationView.vue'
import MaterialInventoryView from '../views/warehouse/MaterialInventoryView.vue'
import InventoryLowStockAlertView from '../views/InventoryLowStockAlertView.vue'
import MaterialInboundListView from '../views/warehouse/MaterialInboundListView.vue'
import ReportsIndex from '../views/reports/Index.vue'
import { buildReportRoutes } from './reportRoutes.js'
import SettingsIndex from '../views/settings/Index.vue'
import AuditLogsView from '../views/settings/AuditLogsView.vue'
import MessagesIndex from '../views/messages/Index.vue'
import HelpIndex from '../views/help/Index.vue'
import WorkOrdersView from '../views/WorkOrdersView.vue'
import OverdueAlertsView from '../views/work-orders/OverdueAlertsView.vue'
import ProcessViewerView from '../views/cursor-coding/ProcessViewerView.vue'
import WorkBuddyView from '../views/ai-assistant/WorkBuddyView.vue'
import KanbanBoardsView from '../views/KanbanBoardsView.vue'
import ProductionKanbanView from '../views/kanban/ProductionKanbanView.vue'
import EquipmentOeeKanbanView from '../views/kanban/EquipmentOeeKanbanView.vue'
import WarehouseDashboard from '../views/board/WarehouseDashboard.vue'
import MaterialListView from '../views/materials/MaterialListView.vue'
import MaterialPurchaseListView from '../views/materials/PurchaseListView.vue'
import EmployeeManagementView from '../views/employees/Index.vue'
import SalesOrdersView from '../views/sales/OrdersView.vue'
const authRequired = { requiresAuth: true }

const kanbanRoutes = [
  { path: 'production', title: '生产看板', category: 'production' },
  { path: 'quality', title: '品质看板', category: 'quality' },
  { path: 'equipment-oee', title: '设备 OEE', category: 'equipment' },
]

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView },
    {
      path: '/',
      component: AppLayout,
      meta: authRequired,
      children: [
        { path: '', redirect: '/home' },
        { path: 'home', name: 'home', component: HomeIndex, meta: { title: '首页', ...authRequired } },
        { path: 'favorites', name: 'favorites', component: FavoritesIndex, meta: { title: '收藏夹', ...authRequired } },
        { path: 'workbench', name: 'workbench', component: WorkbenchIndex, meta: { title: '工作台', ...authRequired } },
        { path: 'quality', name: 'quality', redirect: '/quality/ipqc-analysis', meta: { title: '品质分析', ...authRequired } },
        {
          path: 'quality/ipqc-analysis',
          name: 'quality-ipqc-analysis',
          component: IpqcAnalysisView,
          meta: { title: 'IPQC检验分析', ...authRequired },
        },
        {
          path: 'quality/copq',
          name: 'quality-copq',
          component: CopqAnalysisView,
          meta: { title: '客诉 / COPQ 金额', ...authRequired },
        },
        {
          path: 'quality/spc',
          name: 'quality-spc',
          component: SpcControlView,
          meta: { title: 'SPC控制图', ...authRequired },
        },
        { path: 'quality/dashboard', name: 'quality-dashboard', component: QualityDashboardView, meta: { title: '品质看板', ...authRequired } },
        { path: 'quality/:id', name: 'quality-detail', component: QualityIndex, meta: { title: '品质分析', ...authRequired } },
        {
          path: 'quality-management',
          name: 'quality-management',
          component: QualityManagementIndex,
          meta: { title: '品质管理', ...authRequired },
        },
        {
          path: 'quality-management/anomalies',
          name: 'quality-anomalies',
          component: QualityAnomaliesView,
          meta: { title: '品质异常', ...authRequired },
        },
        {
          path: 'quality-management/inspection-records',
          name: 'quality-inspection-records',
          component: InspectionRecordsView,
          meta: { title: '检验记录', ...authRequired },
        },
        {
          path: 'quality-management/inspection-tasks',
          name: 'quality-inspection-tasks',
          component: InspectionTasksView,
          meta: { title: '检验任务', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/templates',
          name: 'ipqc-templates',
          component: IpqcTemplatesView,
          meta: { title: 'IPQC模板', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/template-links',
          name: 'ipqc-template-links',
          component: IpqcTemplateLinksView,
          meta: { title: '模板关联', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/record-modify',
          name: 'ipqc-record-modify',
          component: IpqcRecordModifyListView,
          meta: { title: 'IPQC记录修改', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/template-versions',
          name: 'ipqc-template-versions',
          component: IpqcTemplateVersionsView,
          meta: { title: '模板升级记录', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/test-items',
          name: 'ipqc-test-items',
          component: IpqcTestItemsView,
          meta: { title: '测试项目', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/item-query',
          name: 'ipqc-item-query',
          component: IpqcTestItemsView,
          meta: { title: '检验项目查询', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/submit',
          name: 'ipqc-submit',
          component: IpqcEntryView,
          meta: { title: '送检提交', ...authRequired },
          props: { entryType: 'submit' },
        },
        {
          path: 'quality-management/ipqc/first-article',
          name: 'ipqc-first-article',
          component: IpqcEntryView,
          meta: { title: 'IPQC首件录入', ...authRequired },
          props: { entryType: 'first_article' },
        },
        {
          path: 'quality-management/ipqc/patrol',
          name: 'ipqc-patrol',
          component: IpqcEntryView,
          meta: { title: 'IPQC巡检录入', ...authRequired },
          props: { entryType: 'patrol' },
        },
        {
          path: 'quality-management/ipqc/reinspect',
          name: 'ipqc-reinspect',
          component: IpqcEntryView,
          meta: { title: '复检结果录入', ...authRequired },
          props: { entryType: 'reinspect' },
        },
        {
          path: 'quality-management/ipqc/detail/:id',
          name: 'ipqc-detail',
          component: IpqcDetailView,
          meta: { title: 'IPQC详情', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/edit/:id',
          name: 'ipqc-edit',
          component: IpqcEditView,
          meta: { title: 'IPQC记录修改', ...authRequired },
        },
        {
          path: 'quality-management/ipqc/reports',
          redirect: '/quality/ipqc-analysis',
        },
        { path: 'production', name: 'production', component: ProductionIndex, meta: { title: '生产概览', ...authRequired } },
        { path: 'production-plan/:id?', name: 'production-plan', component: ProductionIndex, meta: { title: '生产概览', ...authRequired } },
        { path: 'equipment', redirect: '/equipment/ledger' },
        {
          path: 'equipment/ledger',
          name: 'equipment-ledger',
          component: EquipmentLedgerView,
          meta: { title: '设备台账', ...authRequired },
        },
        {
          path: 'equipment/ledger/:id',
          name: 'equipment-ledger-detail',
          component: EquipmentDetailView,
          meta: { title: '设备详情', ...authRequired },
        },
        { path: 'equipment/inspection', name: 'equipment-inspection', component: EquipmentInspection, meta: { title: '设备点检', ...authRequired } },
        {
          path: 'equipment/maintenance-plans',
          name: 'equipment-maintenance-plans',
          component: MaintenancePlansView,
          meta: { title: '保养计划', ...authRequired },
        },
        {
          path: 'equipment/maintenance-orders',
          name: 'equipment-maintenance-orders',
          component: MaintenanceOrdersView,
          meta: { title: '保养工单', ...authRequired },
        },
        {
          path: 'equipment/maintenance',
          name: 'equipment-maintenance-records',
          component: MaintenanceRecordsView,
          meta: { title: '设备保养', ...authRequired },
        },
        {
          path: 'equipment/repairs',
          name: 'equipment-repairs',
          component: RepairManagement,
          meta: { title: '维修管理', ...authRequired },
        },
        {
          path: 'equipment/repairs/:id',
          name: 'equipment-repair-detail',
          component: RepairDetail,
          meta: { title: '维修详情', ...authRequired },
        },
        {
          path: 'equipment/faults',
          name: 'equipment-faults',
          component: FaultSimulationView,
          meta: { title: '设备故障', ...authRequired },
        },
        { path: 'inspection/dashboard', redirect: { path: '/equipment/inspection', query: { tab: 'dashboard' } } },
        { path: 'inspection/records', redirect: (to) => ({ path: '/equipment/inspection', query: { tab: 'records', ...to.query } }) },
        { path: 'inspection/execute', redirect: { path: '/equipment/inspection', query: { tab: 'execute' } } },
        { path: 'inspection/plans', redirect: { path: '/equipment/inspection', query: { tab: 'plans' } } },
        { path: 'inspection', redirect: { path: '/equipment/inspection', query: { tab: 'dashboard' } } },
        { path: 'warehouse', redirect: '/warehouse/inventory' },
        {
          path: 'warehouse/inventory',
          name: 'warehouse-inventory',
          component: MaterialInventoryView,
          meta: { title: '物料库存', ...authRequired },
        },
        {
          path: 'warehouse/inbound',
          name: 'warehouse-inbound',
          component: MaterialInboundListView,
          meta: { title: '物料入库', ...authRequired },
        },
        {
          path: 'warehouse/outbound',
          name: 'warehouse-material-outbound',
          component: MaterialOutboundView,
          meta: { title: '物料出库', ...authRequired },
        },
        {
          path: 'warehouse/low-stock',
          name: 'warehouse-low-stock',
          component: InventoryLowStockAlertView,
          meta: { title: '低库存预警', ...authRequired },
        },
        { path: 'warehouse/:id', redirect: '/warehouse/inventory' },
        { path: 'materials', redirect: '/materials/list' },
        {
          path: 'materials/list',
          name: 'materials-list',
          component: MaterialListView,
          meta: { title: '物料列表', ...authRequired },
        },
        {
          path: 'material-purchases',
          name: 'material-purchases',
          component: MaterialPurchaseListView,
          meta: { title: '物料采购列表', ...authRequired },
        },
        {
          path: 'employees',
          name: 'employees',
          component: EmployeeManagementView,
          meta: { title: '员工列表', ...authRequired },
        },
        {
          path: 'reports',
          name: 'reports',
          component: ReportsIndex,
          meta: { title: '报表中心', ...authRequired },
        },
        ...buildReportRoutes(authRequired),
        { path: 'reports/:pathMatch(.*)*', redirect: { name: 'reports' } },
        { path: 'settings', name: 'settings', component: SettingsIndex, meta: { title: '系统设置', ...authRequired } },
        {
          path: 'settings/audit-logs',
          name: 'settings-audit-logs',
          component: AuditLogsView,
          meta: { title: '操作审计', ...authRequired },
        },
        { path: 'messages', name: 'messages', component: MessagesIndex, meta: { title: '消息中心', ...authRequired } },
        { path: 'messages/:tab', redirect: '/messages' },
        { path: 'help', name: 'help', component: HelpIndex, meta: { title: '帮助文档', ...authRequired } },
        {
          path: 'cursor-coding',
          name: 'cursor-coding',
          component: ProcessViewerView,
          meta: { title: 'Cursor 写码过程', ...authRequired },
        },
        {
          path: 'ai-assistant',
          name: 'ai-assistant',
          component: WorkBuddyView,
          meta: { title: 'AI工作助手', ...authRequired },
        },
        {
          path: 'work-orders/new',
          redirect: { path: '/work-orders', query: { create: '1' } },
        },
        {
          path: 'work-orders/overdue',
          name: 'work-orders-overdue',
          component: OverdueAlertsView,
          meta: { title: '工单逾期预警', ...authRequired },
        },
        {
          path: 'work-orders/:id?',
          name: 'work-orders',
          component: WorkOrdersView,
          meta: { title: '生产工单', ...authRequired },
        },
        {
          path: 'sales/orders',
          name: 'sales-orders',
          component: SalesOrdersView,
          meta: { title: '销售订单', ...authRequired },
        },
        {
          path: 'kanban-boards/new',
          redirect: { path: '/kanban/production', query: { create: '1' } },
        },
        {
          path: 'kanban-boards/:id?',
          redirect: '/kanban/production',
        },
        ...kanbanRoutes.map(({ path, title, category }) => ({
          path: `kanban/${path}`,
          name: `kanban-${path}`,
          component:
            path === 'production' ? ProductionKanbanView
            : path === 'quality' ? QualityDashboardView
            : path === 'equipment-oee' ? EquipmentOeeKanbanView
            : path === 'warehouse' ? WarehouseDashboard
            : KanbanBoardsView,
          meta: { title, category, ...authRequired },
        })),
        {
          path: 'kanban',
          redirect: '/kanban/production',
        },
        { path: 'dashboard', redirect: '/home' },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const token = getToken()
  if (to.meta.requiresAuth && !token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && token) {
    return { name: 'home' }
  }
})

export default router

