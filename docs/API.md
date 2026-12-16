# ERP 制造执行系统 API 接口文档

| 项目 | 说明 |
|------|------|
| 基址 | `http://127.0.0.1:8009`（本地默认） |
| 在线调试 | Swagger：[/docs](http://127.0.0.1:8009/docs)　·　ReDoc：[/redoc](http://127.0.0.1:8009/redoc) |
| 认证方式 | Header：`Authorization: Bearer <access_token>` |
| 数据来源 | **全部业务接口从数据库查询/写入，无 Mock** |
| 表结构文档 | [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md) |
| 文档版本 | 2026-12-16 |

---

## 1. 使用说明

1. 调用「用户登录」获取 Token。
2. 后续请求在 Header 携带：`Authorization: Bearer <token>`。
3. 成功多返回 JSON；删除类接口可能返回 `204`。
4. 失败时响应体含 `detail` 说明原因。

### 登录示例

```bash
curl -X POST http://127.0.0.1:8009/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin123","enterprise_code":"江西中软电子有限公司"}'
```

---

## 2. 接口一览

| 模块 | 方法 | 路径 | 中文说明 |
|------|------|------|----------|
| 系统 | `GET` | `/api/health` | 健康检查 |
| 认证 | `POST` | `/api/auth/login` | 用户登录 |
| 认证 | `GET` | `/api/auth/me` | 获取当前登录用户 |
| 工作台 | `GET` | `/api/dashboard` | 获取工作台首页数据 |
| 生产工单 | `GET` | `/api/work-orders` | 查询生产工单列表 |
| 生产工单 | `POST` | `/api/work-orders` | 新建生产工单 |
| 生产工单 | `DELETE` | `/api/work-orders/{work_order_id}` | 删除生产工单 |
| 生产工单 | `GET` | `/api/work-orders/{work_order_id}` | 获取生产工单详情 |
| 生产工单 | `PUT` | `/api/work-orders/{work_order_id}` | 更新生产工单 |
| 生产工单 | `PATCH` | `/api/work-orders/{work_order_id}/status` | 变更生产工单状态 |
| 生产总览 | `GET` | `/api/production/overview` | 生产概览（经典版） |
| 生产总览 | `GET` | `/api/production/overview-v2` | 生产概览（联动版） |
| 生产看板 | `GET` | `/api/kanban/production` | 生产看板数据 |
| 设备 OEE 看板 | `GET` | `/api/kanban/equipment-oee` | 设备 OEE 看板 KPI 与排行 |
| 综合看板 | `GET` | `/api/kanban/general` | 综合看板数据 |
| 看板配置 | `GET` | `/api/kanban-boards` | 查询看板配置列表 |
| 看板配置 | `POST` | `/api/kanban-boards` | 新建看板配置 |
| 看板配置 | `DELETE` | `/api/kanban-boards/{board_id}` | 删除看板配置 |
| 看板配置 | `GET` | `/api/kanban-boards/{board_id}` | 获取看板配置详情 |
| 看板配置 | `PUT` | `/api/kanban-boards/{board_id}` | 更新看板配置 |
| 看板配置 | `PATCH` | `/api/kanban-boards/{board_id}/status` | 变更看板配置状态 |
| 点检设备 | `GET` | `/api/devices` | 查询点检设备列表 |
| 设备点检 | `GET` | `/api/inspection/dashboard/stats` | 点检看板统计 |
| 设备点检 | `GET` | `/api/inspection/plan-items/by-device/{device_id}` | 按设备获取点检项模板 |
| 设备点检 | `GET` | `/api/inspection/plans` | 查询点检计划列表 |
| 设备点检 | `POST` | `/api/inspection/plans` | 新建点检计划 |
| 设备点检 | `DELETE` | `/api/inspection/plans/{plan_id}` | 删除点检计划 |
| 设备点检 | `PUT` | `/api/inspection/plans/{plan_id}` | 更新点检计划 |
| 设备点检 | `PATCH` | `/api/inspection/plans/{plan_id}/toggle` | 启用/停用点检计划 |
| 设备点检 | `GET` | `/api/inspection/records` | 查询点检记录列表 |
| 设备点检 | `POST` | `/api/inspection/records` | 新建点检记录 |
| 设备点检 | `GET` | `/api/inspection/records/{record_id}` | 获取点检记录详情 |
| 设备点检 | `PUT` | `/api/inspection/records/{record_id}` | 更新点检记录 |
| 设备台账 | `GET` | `/api/equipment` | 查询设备台账列表 |
| 设备台账 | `POST` | `/api/equipment` | 新建设备台账 |
| 设备台账 | `GET` | `/api/equipment/export` | 导出设备台账 Excel |
| 设备台账 | `POST` | `/api/equipment/import` | 导入设备台账 Excel |
| 设备台账 | `DELETE` | `/api/equipment/{equipment_id}` | 删除设备台账 |
| 设备台账 | `GET` | `/api/equipment/{equipment_id}` | 获取设备台账详情 |
| 设备台账 | `PUT` | `/api/equipment/{equipment_id}` | 更新设备台账 |
| 设备保养 | `GET` | `/api/equipment-maintenance/alerts` | 保养到期预警 |
| 设备保养 | `GET` | `/api/equipment-maintenance/equipment/{equipment_id}/status` | 单台设备保养状态 |
| 设备保养 | `GET` | `/api/equipment-maintenance/orders` | 查询保养工单列表 |
| 设备保养 | `POST` | `/api/equipment-maintenance/orders` | 新建保养工单 |
| 设备保养 | `POST` | `/api/equipment-maintenance/orders/generate-from-plan/{plan_id}` | 按计划生成保养工单 |
| 设备保养 | `DELETE` | `/api/equipment-maintenance/orders/{order_id}` | 删除保养工单 |
| 设备保养 | `GET` | `/api/equipment-maintenance/orders/{order_id}` | 获取保养工单详情 |
| 设备保养 | `PUT` | `/api/equipment-maintenance/orders/{order_id}` | 更新保养工单 |
| 设备保养 | `POST` | `/api/equipment-maintenance/orders/{order_id}/dispatch` | 派工保养工单 |
| 设备保养 | `POST` | `/api/equipment-maintenance/orders/{order_id}/execute` | 提交保养执行结果 |
| 设备保养 | `POST` | `/api/equipment-maintenance/orders/{order_id}/start` | 开始执行保养工单 |
| 设备保养 | `GET` | `/api/equipment-maintenance/plans` | 查询保养计划列表 |
| 设备保养 | `POST` | `/api/equipment-maintenance/plans` | 新建保养计划 |
| 设备保养 | `DELETE` | `/api/equipment-maintenance/plans/{plan_id}` | 删除保养计划 |
| 设备保养 | `GET` | `/api/equipment-maintenance/plans/{plan_id}` | 获取保养计划详情 |
| 设备保养 | `PUT` | `/api/equipment-maintenance/plans/{plan_id}` | 更新保养计划 |
| 设备维修 | `GET` | `/api/equipment-repairs` | 查询维修工单列表 |
| 设备维修 | `POST` | `/api/equipment-repairs` | 新建维修工单 |
| 设备维修 | `DELETE` | `/api/equipment-repairs/{repair_id}` | 删除维修工单 |
| 设备维修 | `GET` | `/api/equipment-repairs/{repair_id}` | 获取维修工单详情 |
| 设备维修 | `PUT` | `/api/equipment-repairs/{repair_id}` | 更新维修工单 |
| 设备维修 | `GET` | `/api/equipment-repairs/{repair_id}/parts` | 查询维修配件明细 |
| 设备看板 | `GET` | `/api/device/alarms/trend` | 设备告警趋势 |
| 设备看板 | `GET` | `/api/device/list` | 设备看板列表 |
| 设备看板 | `GET` | `/api/device/oee` | 设备综合 OEE |
| 设备看板 | `GET` | `/api/device/output` | 设备产量排行 |
| 设备看板 | `GET` | `/api/device/status/summary` | 设备状态汇总 |
| 设备看板 | `GET` | `/api/device/utilization` | 设备利用率趋势 |
| 品质管理 | `GET` | `/api/quality/anomalies` | 品质异常列表 |
| 品质管理 | `GET` | `/api/quality/defect-distribution` | 不良分布 |
| 品质管理 | `GET` | `/api/quality/kpi` | 品质 KPI |
| 品质管理 | `GET` | `/api/quality/process-yield` | 工序良率 |
| 品质管理 | `GET` | `/api/quality/top-defects` | Top 不良项 |
| 品质管理 | `GET` | `/api/quality/trend` | 品质趋势 |
| 仓储看板 | `GET` | `/api/warehouse/dashboard` | 仓储看板数据 |
| 报表中心 | `GET` | `/api/reports/employee-work-hours` | 员工时报表（按员工×日期汇总报工工时） |
| 报表中心 | `GET` | `/api/reports/employee-work-hours/filters` | 员工时报表筛选选项（部门列表） |
| 报表中心 | `GET` | `/api/reports/equipment-downtime` | 停机报表（运行日志停机明细） |
| 报表中心 | `GET` | `/api/reports/equipment-downtime/filters` | 停机报表筛选选项 |
| 报表中心 | `GET` | `/api/reports/equipment-metrics` | 设备报表（OEE 与稼动指标） |
| 报表中心 | `GET` | `/api/reports/equipment-metrics/filters` | 设备报表筛选选项 |
| 报表中心 | `GET` | `/api/reports/equipment-metrics/export` | 导出设备报表 Excel |

**合计：81 个接口**

---

## 3. 接口明细

### 系统

> 健康检查等系统级接口

#### 健康检查

- **方法 / 路径**：`GET` `/api/health`
- **说明**：探测后端服务是否正常运行，无需登录。返回 `{"status":"ok"}`。
- **数据来源**：数据库查询/写入
- **鉴权**：不需要

### 认证

> 登录与当前用户信息

#### 用户登录

- **方法 / 路径**：`POST` `/api/auth/login`
- **说明**：使用用户名、密码和企业编码登录。校验通过后返回 JWT `access_token`，后续接口请在 Header 中携带：`Authorization: Bearer <token>`。
- **数据来源**：数据库查询/写入
- **鉴权**：不需要（本接口用于获取 Token）

#### 获取当前登录用户

- **方法 / 路径**：`GET` `/api/auth/me`
- **说明**：根据 Token 返回当前用户的 id、用户名和角色信息。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 工作台

> 首页工作台统计、待办与制造看板数据

#### 获取工作台首页数据

- **方法 / 路径**：`GET` `/api/dashboard`
- **说明**：从工单、产量事实、品质异常、待办等表聚合首页数据，包括：待处理工单数、今日产量、活跃异常、本月完成率、产量趋势、工单状态分布、待办列表，以及制造看板（月/日产量、效率、异常占比等）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 生产工单

> 生产工单的增删改查与状态变更

#### 查询生产工单列表

- **方法 / 路径**：`GET` `/api/work-orders`
- **说明**：分页查询生产工单，支持按状态、产线、关键词等条件筛选（以实际 Query 参数为准）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建生产工单

- **方法 / 路径**：`POST` `/api/work-orders`
- **说明**：创建一条生产工单并写入 `work_orders` 表。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除生产工单

- **方法 / 路径**：`DELETE` `/api/work-orders/{work_order_id}`
- **说明**：按 ID 删除生产工单。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取生产工单详情

- **方法 / 路径**：`GET` `/api/work-orders/{work_order_id}`
- **说明**：按工单 ID 返回单条生产工单的完整信息。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新生产工单

- **方法 / 路径**：`PUT` `/api/work-orders/{work_order_id}`
- **说明**：按 ID 全量/部分更新工单字段。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 变更生产工单状态

- **方法 / 路径**：`PATCH` `/api/work-orders/{work_order_id}/status`
- **说明**：仅更新工单状态（如 pending / in_progress / completed 等）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 生产总览

> 生产概览 KPI、趋势与产线负荷（查库聚合）

#### 生产概览（经典版）

- **方法 / 路径**：`GET` `/api/production/overview`
- **说明**：从当日产量事实表聚合完成数、面积产出、不良率、来料板数，并返回时段完成曲线与明细行。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 生产概览（联动版）

- **方法 / 路径**：`GET` `/api/production/overview-v2`
- **说明**：支持按时间粒度（日/周/月）与产线筛选。从生产计划、产量、WIP、负荷、工单、品质等表聚合 KPI、达成对比、产出趋势、工单状态、产线负荷、在制品分布、品质与设备利用率。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 生产看板

> 车间生产看板实时展示数据

#### 生产看板数据

- **方法 / 路径**：`GET` `/api/kanban/production`
- **说明**：车间大屏用生产看板：从当日产量事实表聚合分时累计产量、不良率、达成率及流程卡明细。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 综合看板

> 生产/品质/设备/交付/物料五大模块综合监控

#### 综合看板数据

- **方法 / 路径**：`GET` `/api/kanban/general`
- **说明**：五大模块一次返回：生产进度、品质概览、设备监控、订单交付、物料库存。全部由工单、计划、产量、品质、设备、销售订单、发货、库存等表聚合。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 看板配置

> 看板元数据配置管理

#### 查询看板配置列表

- **方法 / 路径**：`GET` `/api/kanban-boards`
- **说明**：分页查询看板元数据配置（`kanban_boards` 表）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建看板配置

- **方法 / 路径**：`POST` `/api/kanban-boards`
- **说明**：创建看板配置记录。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除看板配置

- **方法 / 路径**：`DELETE` `/api/kanban-boards/{board_id}`
- **说明**：按 ID 删除看板配置。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取看板配置详情

- **方法 / 路径**：`GET` `/api/kanban-boards/{board_id}`
- **说明**：按 ID 返回单条看板配置。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新看板配置

- **方法 / 路径**：`PUT` `/api/kanban-boards/{board_id}`
- **说明**：按 ID 更新看板配置字段。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 变更看板配置状态

- **方法 / 路径**：`PATCH` `/api/kanban-boards/{board_id}/status`
- **说明**：仅更新看板状态（如 draft / published）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 点检设备

> 点检用设备主数据

#### 查询点检设备列表

- **方法 / 路径**：`GET` `/api/devices`
- **说明**：返回点检域设备及设备类型列表（`devices` / `device_types`）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 设备点检

> 点检计划、记录与统计

#### 点检看板统计

- **方法 / 路径**：`GET` `/api/inspection/dashboard/stats`
- **说明**：从点检计划与记录表聚合完成率、异常数等统计指标。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 按设备获取点检项模板

- **方法 / 路径**：`GET` `/api/inspection/plan-items/by-device/{device_id}`
- **说明**：根据设备匹配适用点检计划，返回待执行检查项列表，供现场执行页使用。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 查询点检计划列表

- **方法 / 路径**：`GET` `/api/inspection/plans`
- **说明**：分页查询点检计划及其检查项。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建点检计划

- **方法 / 路径**：`POST` `/api/inspection/plans`
- **说明**：创建点检计划及下属检查项。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除点检计划

- **方法 / 路径**：`DELETE` `/api/inspection/plans/{plan_id}`
- **说明**：删除点检计划及其检查项。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新点检计划

- **方法 / 路径**：`PUT` `/api/inspection/plans/{plan_id}`
- **说明**：更新点检计划内容与检查项。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 启用/停用点检计划

- **方法 / 路径**：`PATCH` `/api/inspection/plans/{plan_id}/toggle`
- **说明**：切换计划的 `is_active` 状态。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 查询点检记录列表

- **方法 / 路径**：`GET` `/api/inspection/records`
- **说明**：分页查询点检执行记录，可按设备、日期等筛选。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建点检记录

- **方法 / 路径**：`POST` `/api/inspection/records`
- **说明**：提交一次点检执行结果及各检查项实测值。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取点检记录详情

- **方法 / 路径**：`GET` `/api/inspection/records/{record_id}`
- **说明**：按 ID 返回点检记录及明细项。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新点检记录

- **方法 / 路径**：`PUT` `/api/inspection/records/{record_id}`
- **说明**：修改点检记录内容与明细。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 设备台账

> 设备台账 CRUD、导入导出

#### 查询设备台账列表

- **方法 / 路径**：`GET` `/api/equipment`
- **说明**：分页查询设备台账，支持状态、部门、关键词等筛选。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建设备台账

- **方法 / 路径**：`POST` `/api/equipment`
- **说明**：新增一台设备到台账表。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 导出设备台账 Excel

- **方法 / 路径**：`GET` `/api/equipment/export`
- **说明**：将当前筛选条件下的设备台账导出为 Excel 文件下载。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 导入设备台账 Excel

- **方法 / 路径**：`POST` `/api/equipment/import`
- **说明**：上传 Excel 批量导入/更新设备台账，返回成功与失败明细。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除设备台账

- **方法 / 路径**：`DELETE` `/api/equipment/{equipment_id}`
- **说明**：按 ID 删除设备（需注意关联保养/维修数据）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取设备台账详情

- **方法 / 路径**：`GET` `/api/equipment/{equipment_id}`
- **说明**：按 ID 返回单台设备台账信息。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新设备台账

- **方法 / 路径**：`PUT` `/api/equipment/{equipment_id}`
- **说明**：按 ID 更新设备台账字段。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 设备保养

> 保养计划、工单、派工执行与到期预警

#### 保养到期预警

- **方法 / 路径**：`GET` `/api/equipment-maintenance/alerts`
- **说明**：查询即将到期或已逾期的保养计划/工单预警列表。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 单台设备保养状态

- **方法 / 路径**：`GET` `/api/equipment-maintenance/equipment/{equipment_id}/status`
- **说明**：汇总指定设备的保养计划进度与下次到期时间。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 查询保养工单列表

- **方法 / 路径**：`GET` `/api/equipment-maintenance/orders`
- **说明**：分页查询保养工单。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建保养工单

- **方法 / 路径**：`POST` `/api/equipment-maintenance/orders`
- **说明**：手工创建保养工单。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 按计划生成保养工单

- **方法 / 路径**：`POST` `/api/equipment-maintenance/orders/generate-from-plan/{plan_id}`
- **说明**：根据保养计划自动生成一条待执行保养工单。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除保养工单

- **方法 / 路径**：`DELETE` `/api/equipment-maintenance/orders/{order_id}`
- **说明**：删除指定保养工单。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取保养工单详情

- **方法 / 路径**：`GET` `/api/equipment-maintenance/orders/{order_id}`
- **说明**：按 ID 返回保养工单详情。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新保养工单

- **方法 / 路径**：`PUT` `/api/equipment-maintenance/orders/{order_id}`
- **说明**：更新保养工单字段。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 派工保养工单

- **方法 / 路径**：`POST` `/api/equipment-maintenance/orders/{order_id}/dispatch`
- **说明**：为保养工单指定执行人并进入待执行状态。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 提交保养执行结果

- **方法 / 路径**：`POST` `/api/equipment-maintenance/orders/{order_id}/execute`
- **说明**：填写保养项目执行结果并完成工单。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 开始执行保养工单

- **方法 / 路径**：`POST` `/api/equipment-maintenance/orders/{order_id}/start`
- **说明**：标记保养工单开始执行，记录实际开始时间。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 查询保养计划列表

- **方法 / 路径**：`GET` `/api/equipment-maintenance/plans`
- **说明**：分页查询设备保养计划。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建保养计划

- **方法 / 路径**：`POST` `/api/equipment-maintenance/plans`
- **说明**：为指定设备创建周期性保养计划。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除保养计划

- **方法 / 路径**：`DELETE` `/api/equipment-maintenance/plans/{plan_id}`
- **说明**：删除指定保养计划。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取保养计划详情

- **方法 / 路径**：`GET` `/api/equipment-maintenance/plans/{plan_id}`
- **说明**：按 ID 返回保养计划详情。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新保养计划

- **方法 / 路径**：`PUT` `/api/equipment-maintenance/plans/{plan_id}`
- **说明**：更新保养计划周期、项目与状态等。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 设备维修

> 维修工单与配件明细

#### 查询维修工单列表

- **方法 / 路径**：`GET` `/api/equipment-repairs`
- **说明**：分页查询设备维修工单，支持状态、紧急度等筛选。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 新建维修工单

- **方法 / 路径**：`POST` `/api/equipment-repairs`
- **说明**：登记设备故障并创建维修工单（可含配件）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 删除维修工单

- **方法 / 路径**：`DELETE` `/api/equipment-repairs/{repair_id}`
- **说明**：删除维修工单及其配件明细。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 获取维修工单详情

- **方法 / 路径**：`GET` `/api/equipment-repairs/{repair_id}`
- **说明**：返回维修工单及更换配件明细。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 更新维修工单

- **方法 / 路径**：`PUT` `/api/equipment-repairs/{repair_id}`
- **说明**：更新维修状态、维修说明、配件等。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 查询维修配件明细

- **方法 / 路径**：`GET` `/api/equipment-repairs/{repair_id}/parts`
- **说明**：仅返回某维修单下的配件更换列表。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 设备故障采集

> 设备故障页联调：人工模拟 MES 故障事件，可批量录入、逐条上报，经本机 equipment-failure 入站服务（`pythonProject_dingtai`，与 AI 诊断同进程同端口）完成「落账 → 排队 → 降噪 → AI 诊断 → 企业微信告警」。

#### 参与角色与部署拓扑

| 角色 | 本机地址 | 职责 |
| --- | --- | --- |
| 前端（Vue） | `http://127.0.0.1:5175` | 设备故障页：录入采集清单、逐条上报、轮询状态 |
| 后端（FastAPI） | `http://127.0.0.1:8009` | 登录鉴权、组装事件、代取入站 token、探测入站健康 |
| 入站服务（FastAPI） | `http://127.0.0.1:8000` | 校验、幂等落账、排队、降噪、AI 诊断、企微推送 |
| 维修管理 AI 诊断 | `http://113.90.149.166:19770/dingtai-api` | 返回 Markdown 故障分析与解决方案 |
| 企业微信机器人 | `https://qyapi.weixin.qq.com/cgi-bin/webhook/send` | 出站告警卡片 |

浏览器不接触入站 token：token 由服务生成在 `~/.zhongruan/equipment-failure/credentials/alarm_ingest.token`，后端通过回环管理接口 `GET /api/alarms/ingest-token` 读取。

#### 端到端流程图

```mermaid
flowchart TD
    U["前端：填写表单 → 加入采集清单（可多条）"] --> SUB["逐条点「上报」"]
    SUB --> R1["zr 后端 POST /api/equipment-fault-alarms/simulate<br/>（登录鉴权 + 组装事件）"]
    R1 --> R2["回环读取 GET /api/alarms/ingest-token"]
    R2 --> I1["POST /hooks/mes/alarms<br/>Authorization: Bearer token"]
    I1 --> V{"token / 入站契约校验"}
    V -- "失败" --> E["400 / 401 / 413"]
    V -- "通过" --> ID{"event_id 是否已存在"}
    ID -- "是" --> DUP["200 duplicate=true<br/>返回已有事件状态"]
    ID -- "否" --> ACK["先落账，立即 200 accepted=true<br/>status=queued"]
    ACK --> L[("事件账本<br/>alarms/events/*.json")]
    L --> Q["业务队列<br/>同设备串行（在途 1）/ 全局并发 2<br/>单设备排队上限 3 / 非 critical TTL 900s"]
    Q --> POL{"降噪策略（按序判定）"}
    POL -- "抑制" --> SUP["suppressed<br/>status_reason 记录原因"]
    SUP -. 仅计数类抑制，每 15 分钟且 ≥2 条 .-> DIG["抑制摘要卡片"]
    POL -- "放行" --> AI["AI 诊断（失败重试 1 次）"]
    AI -- "成功" --> OK1["analyzing → analyzed<br/>诊断卡片"]
    AI -- "失败" --> OK2["analyzed<br/>status_reason=ai_unavailable<br/>降级卡片（仍推送）"]
    OK1 --> PUSH["pushing → 企业微信 Webhook"]
    OK2 --> PUSH
    DIG --> PUSH
    PUSH -- "sent / dry_run" --> DONE["pushed"]
    PUSH -- "skipped / failed" --> FAIL["failed<br/>wecom_unconfigured / wecom_failed"]

    U -. 每 2s 轮询（最长 2 分钟） .-> POLL["GET /api/equipment-fault-alarms/status"]
    POLL --> SVC["zr 后端探测 /hooks/mes/alarms/health<br/>并读取 GET /api/alarms/events"]
    SVC -. 读取 .-> L
    SVC --> UI["清单状态列 + 最近故障事件表刷新<br/>（可查看 AI 诊断）"]
```

#### 前端使用流程（多条采集、逐条上报）

1. 填写左侧表单：设备、故障码必填；严重度默认 `high`，发生时间留空则取当前时间。
2. 点「加入采集清单」把当前表单快照加入清单，可重复多次，形成多条待上报采集。
3. 在「采集清单」点某一行的「上报」，该条独立调用 `POST /simulate`；每条都会生成自己的 `event_id`（留空时由后端生成）。
4. 上报成功后该行显示实际事件 ID 与状态，按钮禁用防重复；失败显示「失败」标签，可再次点「上报」重试；「删除」可移出清单。
5. 提交后前端每 2 秒轮询 `GET /status`，清单状态列与「最近故障事件」表同步刷新；AI 诊断完成后可在事件表点「查看」。

> 同设备同故障码在服务端只保留最新一条（旧的记 `superseded`）。测排队请用不同故障码或不同设备；同设备在途只允许 1 条，所以同一设备的多次上报会按 FIFO 依次分析、依次推送，不同设备最多 2 条并行。

#### 端到端步骤（与流程图对应）

1. 前端逐条提交后，后端组装事件（`equipment_code`、`fault_code`、`severity`、`occurred_at` 等）并读取入站 token。
2. 后端携带 `Authorization: Bearer <token>` 调用 `POST http://127.0.0.1:8000/hooks/mes/alarms`。
3. 入站服务校验 token 与字段契约；按 `event_id` 幂等落账后立即 200 ACK（`status=queued`），重复投递返回 `duplicate=true`。
4. 事件进入业务队列：同设备串行、全局并发受控；同设备同故障码只保留最新一条。
5. 出队后执行降噪策略：恢复事件、critical、严重度门槛、静默时段、小时配额、活跃态升级、冷却。
6. 放行事件调用维修管理 AI 诊断；失败自动重试，仍失败则用降级卡片继续推送。
7. 推送企业微信（可 dry-run），成功记 `pushed`（`delivery_status=sent|dry_run`），失败记 `failed` 并带错误码。
8. 前端轮询状态接口，后端探测入站健康并读取最近 20 条事件（含 `diagnosis`），页面实时展示。

#### 事件状态机

```mermaid
stateDiagram-v2
    [*] --> queued: 入站受理（快 ACK）
    queued --> analyzing: 出队，降噪放行
    queued --> suppressed: 降噪抑制
    queued --> superseded: 同设备同码被替代 / 排队溢出
    queued --> expired: 非 critical 排队超时（默认 900s）
    analyzing --> analyzed: AI 成功（携带 diagnosis）
    analyzing --> analyzed: AI 失败（降级卡片，ai_unavailable）
    analyzed --> pushing
    pushing --> pushed: 企微 sent / dry_run
    pushing --> failed: 企微 skipped / 发送失败
    pushing --> failed: 进程重启（interrupted_during_push）
    analyzing --> queued: 进程重启恢复
    analyzed --> queued: 进程重启恢复
    pushed --> [*]
    failed --> [*]
    suppressed --> [*]
    superseded --> [*]
    expired --> [*]
```

| 状态 | 含义 | 终态 |
| --- | --- | --- |
| `queued` | 已受理入队，等待出队 | 否 |
| `analyzing` | 正在调用 AI 诊断 | 否 |
| `analyzed` | 诊断完成（含降级），准备推送 | 否 |
| `pushing` | 正在投递企业微信 | 否 |
| `pushed` | 推送成功（`delivery_status=sent` 或 `dry_run`） | 是 |
| `suppressed` | 被降噪策略抑制，`status_reason` 记录原因 | 是 |
| `superseded` | 被同设备同故障码的新事件替代，或排队溢出 | 是 |
| `expired` | 非 critical 排队超过 TTL | 是 |
| `failed` | 推送失败或推送中进程重启 | 是 |

#### 队列与降噪规则

| 队列规则 | 默认 | 说明 |
| --- | --- | --- |
| 单设备在途 | 1 | 同设备事件串行处理 |
| 全局并发 | 2 | 不同设备最多 2 条并行 |
| 单设备排队上限 | 3 | 溢出淘汰最旧的非 critical |
| critical 例外 | — | 不受单设备排队/在途槽位限制，仍受全局并发限制 |
| 非 critical 排队 TTL | 900s | 超时记 `expired` |
| 幂等键 | `event_id` | 重复投递不重复推送 |
| 重启恢复 | 自动 | `analyzing/analyzed` 回队列；`pushing` 记失败 |

降噪按顺序判定（命中即停）：

| 顺序 | 条件 | 结果 |
| --- | --- | --- |
| 1 | 恢复事件且此前未推送过 | `suppressed / cleared_not_notified`，不计数 |
| 2 | `severity=critical` | 直接放行 |
| 3 | 严重度低于 `ALARM_MIN_SEVERITY_TO_PUSH` | `suppressed / below_min_severity`，不计数 |
| 4 | 静默时段（`ALARM_QUIET_HOURS`） | `suppressed / quiet_hours`，计数进摘要 |
| 5 | 单设备小时推送达上限 | `suppressed / hourly_cap`，计数进摘要 |
| 6 | 同一故障活跃且严重度未升级 | `suppressed / state_unchanged`，计数进摘要 |
| 7 | 同设备同故障码冷却期内 | `suppressed / cooldown`，计数进摘要 |

> 完整参数与默认值见 `pythonProject_dingtai/docs/README.md` 的「设备故障告警采集（并入本服务）」章节；本机联调实例启动时推送门槛为 `high`。

#### 接口定义

##### 模拟故障采集

- **方法 / 路径**：`POST` `/api/equipment-fault-alarms/simulate`
- **说明**：组装故障事件并投递本机 Webhook（默认 `http://127.0.0.1:8000/hooks/mes/alarms`，可用 `DEVICE_ALARM_WEBHOOK_URL` 覆盖）；入站 token 由该服务的 `GET /api/alarms/ingest-token` 下发（可用 `DEVICE_ALARM_INGEST_TOKEN` 覆盖），仅后端读取；返回受理状态与上游响应。
- **数据来源**：调用本机 equipment-failure 入站服务（`pythonProject_dingtai`）
- **鉴权**：需要登录 Token

##### 设备故障入站状态

- **方法 / 路径**：`GET` `/api/equipment-fault-alarms/status`
- **说明**：探测入站健康并返回最近 20 条故障事件；事件内含 `diagnosis`（维修管理 AI 诊断结论）。
- **数据来源**：调用本机 equipment-failure 管理接口
- **鉴权**：需要登录 Token

#### 异常与排查

| 现象 | 可能原因 | 处理 |
| --- | --- | --- |
| 页面「Webhook 未连接」 | 8000 入站服务未启动或地址不一致 | `curl http://127.0.0.1:8000/hooks/mes/alarms/health`，启动 `pythonProject_dingtai` |
| 上报返回 503「未获取到 token」 | 入站服务未启动 / token 接口不可达 | 启动服务，或设置 `DEVICE_ALARM_INGEST_TOKEN` |
| `failed` + `wecom_unconfigured` | 企微推送未开启或未配置 key | 设置 `WECOM_PUSH_ENABLED=1`、`WECOM_WEBHOOK_KEY` |
| 显示「已推送」但群里没消息 | 服务以 dry-run 启动 | 查看 `delivery_status` 是否为 `dry_run`，以 `WECOM_PUSH_DRY_RUN=0` 重启 |
| `suppressed` + `below_min_severity` | 严重度低于推送门槛 | 检查 `ALARM_MIN_SEVERITY_TO_PUSH`（默认 `medium`） |
| `suppressed` + `cooldown` | 同设备同故障码冷却中 | 换故障码或等待冷却（默认 300s） |
| `suppressed` + `state_unchanged` | 同一故障活跃且未升级 | 等待活跃超时（默认 1800s）或升级严重度 |
| `suppressed` + `quiet_hours` / `hourly_cap` | 静默时段 / 单设备小时配额 | 调整 `ALARM_QUIET_HOURS` / 配额 |
| `superseded` | 同设备同码被新事件替代，或排队溢出 | 测排队改用不同故障码/设备 |
| `expired` | 排队超过 TTL | 降低上报频率或调大 `ALARM_QUEUE_TTL_SEC` |

> 入站服务对接状态：✅ 已对接（2026-12-10 本机验证）。入站能力已并入 `pythonProject_dingtai`（与 AI 诊断同进程、同端口 8000，取代原 `pythonProject_EquipmentFailure` 的 18901 独立服务）；健康标识 `service=equipment-failure-service`，token 经 `/api/alarms/ingest-token` 下发，事件账本在 `~/.zhongruan/equipment-failure`。原 18901 实例的验证结论（投递 `E1042` 后 `analyzing → pushed`、AI 诊断正常、`WECOM_PUSH_DRY_RUN=0` 实测 `delivery_status=sent`、5 条清单逐条上报串行分析）在并入后沿用同一契约。

> AI 诊断对接状态：✅ 已对接（2026-12-09 本机验证）。中转接口 `POST http://113.90.149.166:19770/dingtai-api/api/equipment/ai-diagnose`，入参 `equipmentCode`/`faultDesc`（可选 `equipmentName`、`user`），返回 `data.diagnosis` Markdown 故障分析与解决方案；Dify Key 仅存中转服务端。

### 设备看板

> 设备运行状态、OEE、利用率、告警与产量

#### 设备告警趋势

- **方法 / 路径**：`GET` `/api/device/alarms/trend`
- **说明**：近 10 日告警数量趋势及按告警类型的分布（`equipment_alarms`）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 设备看板列表

- **方法 / 路径**：`GET` `/api/device/list`
- **说明**：分页列出设备，附累计运行小时与最近告警时间。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 设备综合 OEE

- **方法 / 路径**：`GET` `/api/device/oee`
- **说明**：对当日（或最近）OEE 快照求平均，返回可用率、性能率、质量率与 OEE。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 设备产量排行

- **方法 / 路径**：`GET` `/api/device/output`
- **说明**：返回各设备今日与本周产量（`equipment_output_records`），按今日产量排序。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 设备状态汇总

- **方法 / 路径**：`GET` `/api/device/status/summary`
- **说明**：按运行/停机/待机/维修统计设备台数与占比（来自 `equipment` 表）。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 设备利用率趋势

- **方法 / 路径**：`GET` `/api/device/utilization`
- **说明**：按日/周/月返回设备可用率（利用率）趋势序列，数据来自 OEE 快照。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 品质管理

> 品质 KPI、趋势、不良分布与异常

#### 品质异常列表

- **方法 / 路径**：`GET` `/api/quality/anomalies`
- **说明**：查询品质异常工单列表。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 不良分布

- **方法 / 路径**：`GET` `/api/quality/defect-distribution`
- **说明**：按缺陷类型汇总不良数量分布。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 品质 KPI

- **方法 / 路径**：`GET` `/api/quality/kpi`
- **说明**：从品质日汇总表计算良率、不良率、报废率等核心指标。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 工序良率

- **方法 / 路径**：`GET` `/api/quality/process-yield`
- **说明**：按工序维度汇总良率对比。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### Top 不良项

- **方法 / 路径**：`GET` `/api/quality/top-defects`
- **说明**：返回数量最高的不良类型排行。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

#### 品质趋势

- **方法 / 路径**：`GET` `/api/quality/trend`
- **说明**：按日期返回良率/不良趋势曲线数据。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 仓储看板

> 库存 KPI、出入库趋势、库位与物料明细

#### 仓储看板数据

- **方法 / 路径**：`GET` `/api/warehouse/dashboard`
- **说明**：从仓库、库位、物料、库存余额、库存流水表聚合：总库存、SKU 数、库位使用率、周转率、出入库趋势、预警、库位分布、实时流水与物料明细表。
- **数据来源**：数据库查询/写入
- **鉴权**：需要登录 Token

### 报表中心

> 生产、设备、人员等统计报表（明细查询与筛选）

#### 停机报表

- **方法 / 路径**：`GET` `/api/reports/equipment-downtime`
- **说明**：分页查询 `equipment_runtime_logs` 中 `status=停机` 的明细记录；支持 Query：`date_from` / `date_to`（停机开始日期，含边界）、`workshop`（车间）、`equipment_id`（设备 ID）、`downtime_reason`（停机原因）、`page` / `page_size`；默认近 7 日，日期跨度上限与设备类报表一致；按停机开始时间降序。
- **数据来源**：数据库查询
- **鉴权**：需要登录 Token

#### 停机报表筛选选项

- **方法 / 路径**：`GET` `/api/reports/equipment-downtime/filters`
- **说明**：返回车间列表、停机原因预设项与设备下拉选项（编码、名称、车间）。
- **数据来源**：数据库查询
- **鉴权**：需要登录 Token

---

## 4. 数据来源确认

| 结论 | 说明 |
|------|------|
| ✅ 业务接口全部查库 | 工作台、生产、看板、设备、品质、仓储等均从对应表聚合或 CRUD |
| ✅ 无 Mock 接口 | 原硬编码路由已改造为查库；前端演示数据回退已移除 |
| ℹ️ 聚合类接口 | 看板/总览会联合多表计算 KPI，结果仍全部源于库内数据 |

更完整的交互式说明请打开后端 Swagger：`http://127.0.0.1:8009/docs`。
