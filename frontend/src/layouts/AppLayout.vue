<template>
  <div class="app-layout">
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-logo">
        <span class="logo-icon">E</span>
        <span v-if="!sidebarCollapsed" class="logo-text">ERP 系统</span>
      </div>

      <nav class="sidebar-nav">
        <template v-for="group in menuGroups" :key="group.key">
          <div
            v-if="group.title && !sidebarCollapsed"
            class="nav-group-title"
            @click="toggleGroup(group.key)"
          >
            <span>{{ group.title }}</span>
            <el-icon class="group-arrow" :class="{ expanded: expandedGroups[group.key] }">
              <ArrowDown />
            </el-icon>
          </div>
          <ul
            v-show="sidebarCollapsed || !group.title || expandedGroups[group.key]"
            class="nav-list"
          >
            <template v-for="item in group.items" :key="item.path || item.key">
              <li v-if="item.children" class="nav-submenu">
                <div
                  class="nav-item nav-parent"
                  :class="{ active: isSubmenuActive(item), expanded: expandedSubmenus[item.key] }"
                  @click="toggleSubmenu(item.key)"
                >
                  <el-icon class="nav-icon"><component :is="item.icon" /></el-icon>
                  <span v-if="!sidebarCollapsed" class="nav-label">{{ item.title }}</span>
                  <el-icon v-if="!sidebarCollapsed" class="submenu-arrow">
                    <ArrowDown />
                  </el-icon>
                </div>
                <ul
                  v-show="!sidebarCollapsed && expandedSubmenus[item.key]"
                  class="nav-sublist"
                >
                  <li v-for="child in item.children" :key="child.path || child.key">
                    <template v-if="child.children">
                      <div
                        class="nav-item nav-parent nav-child"
                        :class="{
                          active: isSubmenuActive(child),
                          expanded: expandedSubmenus[child.key],
                        }"
                        @click.stop="toggleSubmenu(child.key)"
                      >
                        <el-icon class="nav-icon"><component :is="child.icon" /></el-icon>
                        <span class="nav-label">{{ child.title }}</span>
                        <el-icon class="submenu-arrow">
                          <ArrowDown />
                        </el-icon>
                      </div>
                      <ul
                        v-show="!sidebarCollapsed && expandedSubmenus[child.key]"
                        class="nav-sublist nav-sublist-nested"
                      >
                        <li v-for="grand in child.children" :key="grand.path">
                          <router-link
                            :to="grand.path"
                            class="nav-item nav-child nav-grandchild"
                            :class="{ active: isChildActive(grand.path) }"
                          >
                            <el-icon class="nav-icon"><component :is="grand.icon" /></el-icon>
                            <span class="nav-label">{{ grand.title }}</span>
                          </router-link>
                        </li>
                      </ul>
                    </template>
                    <router-link
                      v-else
                      :to="child.path"
                      class="nav-item nav-child"
                      :class="{ active: isChildActive(child.path) }"
                    >
                      <el-icon class="nav-icon"><component :is="child.icon" /></el-icon>
                      <span class="nav-label">{{ child.title }}</span>
                    </router-link>
                  </li>
                </ul>
              </li>
              <li v-else>
                <router-link
                  :to="item.path"
                  class="nav-item"
                  :class="{ active: isActive(item.path) }"
                  :title="sidebarCollapsed ? item.title : ''"
                >
                  <el-icon class="nav-icon"><component :is="item.icon" /></el-icon>
                  <span v-if="!sidebarCollapsed" class="nav-label">{{ item.title }}</span>
                  <el-badge
                    v-if="item.badge === 'messages' && unreadCount > 0"
                    :value="unreadCount"
                    :max="99"
                    :class="sidebarCollapsed ? 'nav-badge-collapsed' : 'nav-badge'"
                  />
                </router-link>
              </li>
            </template>
          </ul>
        </template>
      </nav>

      <button class="collapse-btn" @click="sidebarCollapsed = !sidebarCollapsed">
        <el-icon><component :is="sidebarCollapsed ? Expand : Fold" /></el-icon>
      </button>
    </aside>

    <div class="main-area">
      <header class="topbar">
        <div class="topbar-left">
          <el-tabs
            :model-value="activeTab"
            class="top-tabs"
            @tab-change="handleTabChange"
          >
            <el-tab-pane
              v-for="tab in topTabs"
              :key="tab.path"
              :label="tab.label"
              :name="tab.path"
            />
          </el-tabs>
        </div>

        <div class="topbar-right">
          <el-popover
            :visible="searchPanelVisible"
            placement="bottom-end"
            :width="360"
            trigger="manual"
            popper-class="global-search-popper"
          >
            <template #reference>
              <div class="search-group" @focusin="onSearchFocus">
                <el-input
                  v-model="searchKeyword"
                  placeholder="工单/设备/物料"
                  class="search-input"
                  clearable
                  @input="onSearchInput"
                  @keyup.enter="handleSearch"
                  @clear="clearSearchResults"
                />
                <el-button
                  class="search-btn"
                  :icon="Search"
                  :loading="searchLoading"
                  @click="handleSearch"
                />
              </div>
            </template>
            <div class="global-search-panel" v-loading="searchLoading">
              <template v-if="searchKeyword.trim().length < 2">
                <div class="search-hint">请输入至少 2 个字符</div>
              </template>
              <template v-else-if="searchEmpty">
                <div class="search-hint">无匹配结果</div>
              </template>
              <template v-else>
                <div v-if="searchResults.work_orders.length" class="search-group-block">
                  <div class="search-group-title">工单</div>
                  <button
                    v-for="item in searchResults.work_orders"
                    :key="'wo-' + item.id"
                    type="button"
                    class="search-item"
                    @click="goSearchResult('work-order', item)"
                  >
                    <span class="search-item-code">{{ item.order_no }}</span>
                    <span class="search-item-name">{{ item.product_name }}</span>
                  </button>
                </div>
                <div v-if="searchResults.equipment.length" class="search-group-block">
                  <div class="search-group-title">设备</div>
                  <button
                    v-for="item in searchResults.equipment"
                    :key="'eq-' + item.id"
                    type="button"
                    class="search-item"
                    @click="goSearchResult('equipment', item)"
                  >
                    <span class="search-item-code">{{ item.equipment_code }}</span>
                    <span class="search-item-name">{{ item.name }}</span>
                  </button>
                </div>
                <div v-if="searchResults.materials.length" class="search-group-block">
                  <div class="search-group-title">物料</div>
                  <button
                    v-for="item in searchResults.materials"
                    :key="'mat-' + item.id"
                    type="button"
                    class="search-item"
                    @click="goSearchResult('material', item)"
                  >
                    <span class="search-item-code">{{ item.material_code }}</span>
                    <span class="search-item-name">{{ item.material_name }}</span>
                  </button>
                </div>
              </template>
            </div>
          </el-popover>
          <el-tooltip
            :content="pageFavorited ? '取消收藏当前页' : '收藏当前页'"
            placement="bottom"
          >
            <el-button
              class="favorite-btn"
              :class="{ 'is-favorited': pageFavorited }"
              :icon="Star"
              circle
              @click="togglePageFavorite"
            />
          </el-tooltip>
          <el-dropdown trigger="click" class="org-dropdown">
            <div class="org-selector">
              <el-icon class="org-lock"><Lock /></el-icon>
              <span>多组织</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item>默认组织</el-dropdown-item>
                <el-dropdown-item>华东工厂</el-dropdown-item>
                <el-dropdown-item>华南工厂</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-dropdown trigger="click" @command="handleUserCommand">
            <div class="user-dropdown">
              <el-avatar :size="32" class="user-avatar">
                {{ userInitial }}
              </el-avatar>
              <span class="user-name">{{ user?.username || '李杰' }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>
                  {{ user?.role || '操作员' }}
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <div v-if="showPageTab" class="page-tab-bar">
        <span class="page-tab active">{{ currentTitle }}</span>
        <div class="page-tab-actions">
          <el-icon><MoreFilled /></el-icon>
          <el-icon><Refresh /></el-icon>
          <el-icon><ArrowDown /></el-icon>
          <el-icon><FullScreen /></el-icon>
        </div>
      </div>

      <main class="content-area">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, provide, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ArrowDown,
  Expand,
  Fold,
  Search,
  Lock,
  MoreFilled,
  Refresh,
  FullScreen,
  HomeFilled,
  Star,
  Monitor,
  DataAnalysis,
  TrendCharts,
  SetUp,
  Cpu,
  Box,
  DataLine,
  Setting,
  Bell,
  QuestionFilled,
  Document,
  Grid,
  List,
  Calendar,
  Tools,
  Timer,
  Warning,
  EditPen,
  ChatDotRound,
  Goods,
  User,
  ShoppingCart,
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { clearToken, fetchCurrentUser } from '../api/auth'
import { fetchUnreadCount } from '../api/messages'
import { globalSearch } from '../api/search'
import { resolveReportIcon } from '../config/reportIcons.js'
import { getReportMenuEntries } from '../router/reportRoutes.js'
import {
  addFavorite,
  isFavorited,
  removeFavoriteByUrl,
} from '../utils/pageFavorites'
import { CURRENT_USER_KEY } from '../composables/usePermissions'
import { filterMenuByPermissions } from '../utils/permissions'

const router = useRouter()
const route = useRoute()

const sidebarCollapsed = ref(false)
const searchKeyword = ref('')
const searchLoading = ref(false)
const searchPanelVisible = ref(false)
const searchResults = reactive({
  work_orders: [],
  equipment: [],
  materials: [],
})
let searchTimer = null
let searchSeq = 0
const user = ref(null)
provide(CURRENT_USER_KEY, user)
const unreadCount = ref(0)
const favoriteTick = ref(0)

const expandedGroups = reactive({
  overview: true,
  business: true,
  system: true,
})

const expandedSubmenus = reactive({
  production: true,
  'quality-management': true,
  kanban: true,
  equipment: true,
  warehouse: true,
  'material-management': true,
  'material-purchase': true,
  'employee-management': true,
  reports: true,
  'reports-equipment': true,
})

function buildReportMenuItem() {
  const entries = getReportMenuEntries()
  const flatEntries = entries.filter((entry) => !entry.menuGroup)
  const equipmentEntries = entries.filter((entry) => entry.menuGroup === 'equipment')

  const children = flatEntries.map((entry) => ({
    path: entry.path,
    title: entry.title,
    icon: resolveReportIcon(entry.icon, Document),
    permission: 'reports.read',
  }))

  if (equipmentEntries.length) {
    children.push({
      key: 'reports-equipment',
      title: '设备报表',
      icon: Cpu,
      permission: 'reports.read',
      children: equipmentEntries.map((entry) => ({
        path: entry.path,
        title: entry.title,
        icon: resolveReportIcon(entry.icon, Cpu),
        permission: 'reports.read',
      })),
    })
  }

  if (!children.length) return null
  return {
    key: 'reports',
    title: '报表中心',
    icon: DataLine,
    permission: 'reports.read',
    children,
  }
}

const menuGroups = computed(() => {
  const reportMenu = buildReportMenuItem()
  const systemItems = [
    ...(reportMenu ? [reportMenu] : []),
    { path: '/cursor-coding', title: 'Cursor 写码过程', icon: EditPen },
    { path: '/settings', title: '系统设置', icon: Setting },
    {
      path: '/settings/audit-logs',
      title: '操作审计',
      icon: Document,
      permission: 'audit.read',
    },
    { path: '/messages', title: '消息中心', icon: Bell, badge: 'messages' },
    { path: '/help', title: '帮助文档', icon: QuestionFilled },
  ]
  const groups = [
    {
      key: 'overview',
      title: '概览',
      items: [
        { path: '/home', title: '首页', icon: HomeFilled },
        { path: '/favorites', title: '收藏夹', icon: Star },
        { path: '/workbench', title: '工作台', icon: Monitor },
        { path: '/ai-assistant', title: 'AI工作助手', icon: ChatDotRound },
      ],
    },
    {
      key: 'business',
      title: '业务管理',
      items: [
        {
          key: 'quality-analysis',
          title: '品质分析',
          icon: DataAnalysis,
          children: [
            { path: '/quality/ipqc-analysis', title: 'IPQC检验分析', icon: DataAnalysis },
            { path: '/quality/copq', title: '客诉 / COPQ 金额', icon: DataAnalysis },
            { path: '/quality/spc', title: 'SPC控制图', icon: TrendCharts },
          ],
        },
        {
          key: 'quality-management',
          title: '品质管理',
          icon: Warning,
          children: [
            { path: '/quality-management', title: '品质概览', icon: Warning },
            { path: '/quality-management/anomalies', title: '品质异常', icon: Warning },
            { path: '/quality-management/inspection-tasks', title: '检验任务', icon: Document },
            { path: '/quality-management/inspection-records', title: '检验记录查询', icon: List },
            {
              key: 'ipqc',
              title: 'IPQC',
              icon: Document,
              children: [
                { path: '/quality-management/ipqc/templates', title: 'IPQC模板', icon: Document },
                { path: '/quality-management/ipqc/reports', title: 'IPQC报表', icon: DataAnalysis },
                { path: '/quality-management/inspection-records', title: '检验记录查询', icon: List },
                { path: '/quality-management/ipqc/template-versions', title: '模板升级记录', icon: Document },
                { path: '/quality-management/ipqc/template-links', title: '模板关联', icon: Document },
                { path: '/quality-management/ipqc/submit', title: '送检提交', icon: Document },
                { path: '/quality-management/ipqc/test-items', title: '测试项目', icon: List },
                { path: '/quality-management/ipqc/first-article', title: 'IPQC首件录入', icon: EditPen },
                { path: '/quality-management/ipqc/patrol', title: 'IPQC巡检录入', icon: EditPen },
                { path: '/quality-management/ipqc/reinspect', title: '复检结果录入', icon: EditPen },
                { path: '/quality-management/ipqc/record-modify', title: 'IPQC记录修改', icon: EditPen },
                { path: '/quality-management/ipqc/item-query', title: '检验项目查询', icon: List },
              ],
            },
          ],
        },
        {
          key: 'production',
          title: '生产管理',
          icon: SetUp,
          children: [
            { path: '/production', title: '生产概览', icon: SetUp },
            { path: '/work-orders', title: '生产工单', icon: Document },
            { path: '/work-orders/overdue', title: '工单逾期预警', icon: Timer },
            {
              path: '/sales/orders',
              title: '销售订单',
              icon: ShoppingCart,
            },
          ],
        },
        {
          key: 'kanban',
          title: '看板管理',
          icon: Grid,
          children: [
            { path: '/kanban/production', title: '生产看板', icon: SetUp },
            { path: '/quality/dashboard', title: '品质看板', icon: DataAnalysis },
            { path: '/kanban/equipment-oee', title: '设备 OEE', icon: Cpu },
          ],
        },
        {
          key: 'equipment',
          title: '设备管理',
          icon: Cpu,
          children: [
            { path: '/equipment/ledger', title: '设备台账', icon: Cpu },
            { path: '/equipment/inspection', title: '设备点检', icon: List },
            { path: '/equipment/maintenance-plans', title: '保养计划', icon: Calendar },
            { path: '/equipment/maintenance-orders', title: '保养工单', icon: Tools },
            { path: '/equipment/maintenance', title: '设备保养', icon: Document },
            { path: '/equipment/repairs', title: '维修管理', icon: SetUp },
            { path: '/equipment/faults', title: '设备故障', icon: Warning },
          ],
        },
        {
          key: 'warehouse',
          title: '仓储管理',
          icon: Box,
          children: [
            { path: '/warehouse/inventory', title: '物料库存', icon: Box },
            {
              path: '/warehouse/inbound',
              title: '物料入库',
              icon: List,
              permission: 'inventory.write',
            },
            {
              path: '/warehouse/outbound',
              title: '物料出库',
              icon: Box,
              permission: 'inventory.write',
            },
            { path: '/warehouse/low-stock', title: '低库存预警', icon: Warning },
          ],
        },
        {
          key: 'material-management',
          title: '物料管理',
          icon: Goods,
          permission: 'materials.read',
          children: [
            {
              path: '/materials/list',
              title: '物料列表',
              icon: List,
              permission: 'materials.read',
            },
          ],
        },
        {
          key: 'material-purchase',
          title: '物料采购',
          icon: ShoppingCart,
          permission: 'materials.read',
          children: [
            {
              path: '/material-purchases',
              title: '物料采购列表',
              icon: List,
              permission: 'materials.read',
            },
          ],
        },
        {
          key: 'employee-management',
          title: '员工管理',
          icon: User,
          permission: 'employees.read',
          children: [
            {
              path: '/employees',
              title: '员工列表',
              icon: List,
              permission: 'employees.read',
            },
          ],
        },
      ],
    },
    {
      key: 'system',
      title: '系统',
      items: systemItems,
    },
  ]
  return filterMenuByPermissions(groups, user.value)
})

const currentTitle = computed(() => route.meta.title || '首页')

const topTabs = [
  { label: '首页', path: '/home' },
  { label: '收藏夹', path: '/favorites' },
  { label: '工作台', path: '/workbench' },
  { label: 'IPQC检验分析', path: '/quality/ipqc-analysis' },
  { label: '客诉 / COPQ 金额', path: '/quality/copq' },
  { label: 'SPC控制图', path: '/quality/spc' },
]

const activeTab = computed(() => {
  const match = topTabs.find(
    (tab) => route.path === tab.path || route.path.startsWith(tab.path + '/'),
  )
  // 非顶栏路由时不误选「首页」，避免业务页仍高亮首页 Tab
  return match?.path || ''
})

const showPageTab = computed(
  () =>
    route.path === '/home' ||
    route.path === '/' ||
    route.path === '/production' ||
    route.path.startsWith('/production-plan') ||
    route.path === '/warehouse/outbound',
)

function handleTabChange(path) {
  if (path && path !== route.path) {
    router.push(path)
  }
}

const searchEmpty = computed(() => {
  const r = searchResults
  return (
    !r.work_orders.length && !r.equipment.length && !r.materials.length
  )
})

function clearSearchResults() {
  searchResults.work_orders = []
  searchResults.equipment = []
  searchResults.materials = []
}

function onSearchFocus() {
  if (searchKeyword.value.trim().length >= 2) {
    searchPanelVisible.value = true
  }
}

function onSearchInput() {
  if (searchTimer) clearTimeout(searchTimer)
  const kw = searchKeyword.value.trim()
  if (kw.length < 2) {
    clearSearchResults()
    searchPanelVisible.value = kw.length > 0
    return
  }
  searchPanelVisible.value = true
  searchTimer = setTimeout(() => {
    runGlobalSearch(kw)
  }, 280)
}

async function runGlobalSearch(keyword) {
  const seq = ++searchSeq
  searchLoading.value = true
  try {
    const data = await globalSearch(keyword)
    if (seq !== searchSeq) return
    searchResults.work_orders = data.work_orders || []
    searchResults.equipment = data.equipment || []
    searchResults.materials = data.materials || []
    searchPanelVisible.value = true
  } catch (err) {
    if (seq !== searchSeq) return
    clearSearchResults()
    ElMessage.error(err.message || '搜索失败')
  } finally {
    if (seq === searchSeq) searchLoading.value = false
  }
}

function handleSearch() {
  const kw = searchKeyword.value.trim()
  if (kw.length < 2) {
    searchPanelVisible.value = true
    clearSearchResults()
    return
  }
  if (searchTimer) clearTimeout(searchTimer)
  runGlobalSearch(kw)
}

function goSearchResult(type, item) {
  searchPanelVisible.value = false
  if (type === 'work-order') {
    router.push({ path: '/work-orders', query: { orderNo: item.order_no } })
  } else if (type === 'equipment') {
    router.push({
      path: '/equipment/ledger',
      query: { equipmentCode: item.equipment_code },
    })
  } else if (type === 'material') {
    router.push({
      path: '/materials/list',
      query: { materialCode: item.material_code },
    })
  }
}

function onDocClick(e) {
  const el = e.target
  if (!(el instanceof Element)) return
  if (el.closest('.search-group') || el.closest('.global-search-popper')) return
  searchPanelVisible.value = false
}

const userInitial = computed(() => {
  const name = user.value?.username || '李'
  return name.charAt(0).toUpperCase()
})

const currentFavoriteUrl = computed(() => route.fullPath || route.path || '/')

const currentFavoriteTitle = computed(() => {
  const t = route.meta?.title
  if (typeof t === 'string' && t.trim()) return t.trim()
  const tab = topTabs.find(
    (item) =>
      route.path === item.path || route.path.startsWith(`${item.path}/`),
  )
  return tab?.label || currentFavoriteUrl.value
})

const pageFavorited = computed(() => {
  favoriteTick.value
  return isFavorited(user.value?.username || '', currentFavoriteUrl.value)
})

function togglePageFavorite() {
  const username = user.value?.username || ''
  const url = currentFavoriteUrl.value
  if (isFavorited(username, url)) {
    removeFavoriteByUrl(username, url)
    favoriteTick.value += 1
    ElMessage.success('已取消收藏')
    return
  }
  const result = addFavorite(username, {
    title: currentFavoriteTitle.value,
    url,
  })
  favoriteTick.value += 1
  if (!result.ok) {
    ElMessage.warning('无法收藏当前页')
    return
  }
  ElMessage.success('已收藏到收藏夹')
}

function toggleGroup(key) {
  expandedGroups[key] = !expandedGroups[key]
}

function toggleSubmenu(key) {
  expandedSubmenus[key] = !expandedSubmenus[key]
}

function isSubmenuActive(item) {
  return (item.children || []).some((child) => {
    if (child.path) return isActive(child.path)
    return isSubmenuActive(child)
  })
}

function isActive(path) {
  if (path === '/home') {
    return route.path === '/home' || route.path === '/'
  }
  return route.path === path || route.path.startsWith(path + '/')
}

function isChildActive(path) {
  if (route.path === path) return true
  if (!route.path.startsWith(path + '/')) return false
  if (path === '/equipment/ledger' && route.path.startsWith('/equipment/inspection')) {
    return false
  }
  if (path === '/equipment/ledger' && route.path.startsWith('/equipment/maintenance-')) {
    return false
  }
  if (path === '/equipment/ledger' && route.path === '/equipment/maintenance') {
    return false
  }
  if (path === '/equipment/ledger' && route.path.startsWith('/equipment/repairs')) {
    return false
  }
  if (path === '/equipment/ledger' && route.path.startsWith('/equipment/ledger/')) {
    return true
  }
  if (path === '/quality-management' && route.path.startsWith('/quality-management/inspection-')) {
    return false
  }
  return true
}

function handleUserCommand(command) {
  if (command === 'logout') {
    clearToken()
    router.push('/login')
  }
}

async function loadUnreadCount() {
  try {
    const data = await fetchUnreadCount()
    unreadCount.value = data.count ?? 0
  } catch {
    unreadCount.value = 0
  }
}

onMounted(async () => {
  document.addEventListener('click', onDocClick)
  try {
    user.value = await fetchCurrentUser()
    await loadUnreadCount()
  } catch {
    router.push('/login')
  }
})

onUnmounted(() => {
  document.removeEventListener('click', onDocClick)
  if (searchTimer) clearTimeout(searchTimer)
})
</script>

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--erp-content-bg, #eef1f6);
}

.sidebar {
  width: 220px;
  height: 100%;
  background: linear-gradient(180deg, #151b2e 0%, #1a2340 55%, #16213e 100%);
  display: flex;
  flex-direction: column;
  transition: width 0.25s ease;
  flex-shrink: 0;
  position: relative;
  overflow: hidden;
  box-shadow: 2px 0 12px rgba(15, 23, 42, 0.12);
}

.sidebar.collapsed {
  width: 64px;
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.logo-icon {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 16px;
  flex-shrink: 0;
}

.logo-text {
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
}

.sidebar-nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 12px 0;
}

.nav-group-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 20px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.45);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  cursor: pointer;
  user-select: none;
}

.group-arrow {
  transition: transform 0.2s;
}

.group-arrow.expanded {
  transform: rotate(0deg);
}

.group-arrow:not(.expanded) {
  transform: rotate(-90deg);
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 20px;
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
  border-left: 3px solid transparent;
  position: relative;
}

.sidebar.collapsed .nav-item {
  justify-content: center;
  padding: 12px;
}

.nav-item:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.06);
}

.nav-item.active {
  color: #fff;
  background: rgba(102, 126, 234, 0.25);
  border-left-color: #667eea;
}

.nav-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.nav-label {
  white-space: nowrap;
  flex: 1;
}

.nav-badge {
  margin-left: auto;
  flex-shrink: 0;
}

.nav-badge :deep(.el-badge__content) {
  border: none;
}

.nav-badge-collapsed {
  position: absolute;
  top: 6px;
  right: 8px;
}

.nav-badge-collapsed :deep(.el-badge__content) {
  border: none;
  transform: scale(0.85);
}

.nav-submenu {
  list-style: none;
}

.nav-parent {
  cursor: pointer;
  position: relative;
}

.submenu-arrow {
  margin-left: auto;
  font-size: 12px;
  transition: transform 0.2s;
}

.nav-parent.expanded .submenu-arrow {
  transform: rotate(180deg);
}

.nav-sublist {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-child {
  padding-left: 48px !important;
  font-size: 13px;
}

.nav-sublist-nested .nav-grandchild {
  padding-left: 64px !important;
  font-size: 13px;
}

.collapse-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  transition: all 0.2s;
}

.collapse-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: linear-gradient(90deg, #2f3340 0%, #3a3f4b 100%);
  gap: 16px;
  min-height: 48px;
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.04);
}

.topbar-left {
  flex: 1;
  min-width: 0;
}

.top-tabs {
  --el-tabs-header-height: 48px;
}

.top-tabs :deep(.el-tabs__header) {
  margin: 0;
  border-bottom: none;
}

.top-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.top-tabs :deep(.el-tabs__item) {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.65);
  padding: 0 18px;
  height: 48px;
  line-height: 48px;
}

.top-tabs :deep(.el-tabs__item.is-active) {
  color: #fff;
  font-weight: 500;
}

.top-tabs :deep(.el-tabs__active-bar) {
  background-color: #409eff;
  height: 2px;
  border-radius: 0;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.search-group {
  display: flex;
  align-items: center;
  gap: 0;
}

.search-input {
  width: 180px;
}

.global-search-panel {
  max-height: 360px;
  overflow-y: auto;
  min-height: 48px;
}

.search-hint {
  padding: 12px 4px;
  color: #909399;
  font-size: 13px;
  text-align: center;
}

.search-group-block + .search-group-block {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}

.search-group-title {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
  padding: 0 4px;
}

.search-item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  border: none;
  background: transparent;
  padding: 8px 6px;
  border-radius: 4px;
  cursor: pointer;
  text-align: left;
  font-size: 13px;
  color: #303133;
}

.search-item:hover {
  background: #f5f7fa;
}

.search-item-code {
  font-weight: 600;
  color: #409eff;
  flex-shrink: 0;
}

.search-item-name {
  color: #606266;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.search-input :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.12);
  box-shadow: none;
  border-radius: 4px 0 0 4px;
  border: none;
}

.search-btn {
  border-radius: 0 4px 4px 0;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: rgba(255, 255, 255, 0.85);
  height: 32px;
  padding: 0 10px;
}

.search-btn:hover {
  background: rgba(255, 255, 255, 0.28);
  color: #fff;
}

.favorite-btn {
  background: rgba(255, 255, 255, 0.12);
  border: none;
  color: rgba(255, 255, 255, 0.75);
}

.favorite-btn:hover {
  background: rgba(255, 255, 255, 0.22);
  color: #ffd666;
}

.favorite-btn.is-favorited {
  color: #ffd666;
  background: rgba(255, 214, 102, 0.18);
}

.search-input :deep(.el-input__inner) {
  color: #fff;
}

.search-input :deep(.el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.45);
}

.search-input :deep(.el-input__prefix .el-icon) {
  color: rgba(255, 255, 255, 0.5);
}

.org-selector {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  color: rgba(255, 255, 255, 0.85);
  font-size: 13px;
  cursor: pointer;
  white-space: nowrap;
}

.org-selector:hover {
  background: rgba(255, 255, 255, 0.16);
}

.org-lock {
  font-size: 14px;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background 0.2s;
  color: rgba(255, 255, 255, 0.85);
}

.user-dropdown:hover {
  background: rgba(255, 255, 255, 0.1);
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
}

.user-name {
  font-size: 14px;
}

.page-tab-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: #fff;
  border-bottom: 1px solid #e8e8e8;
  min-height: 40px;
}

.page-tab {
  font-size: 14px;
  color: #666;
  padding: 10px 0;
  position: relative;
}

.page-tab.active {
  color: #409eff;
  font-weight: 500;
}

.page-tab.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: #409eff;
}

.page-tab-actions {
  display: flex;
  align-items: center;
  gap: 14px;
  color: #999;
  font-size: 16px;
}

.page-tab-actions .el-icon {
  cursor: pointer;
}

.page-tab-actions .el-icon:hover {
  color: #666;
}

.content-area {
  flex: 1;
  min-height: 0;
  padding: 16px 20px 20px;
  overflow-y: auto;
  overflow-x: hidden;
  background: var(--erp-content-bg, #eef1f6);
}
</style>
