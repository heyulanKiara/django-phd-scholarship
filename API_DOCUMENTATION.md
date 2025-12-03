# 信息管理系博士生岗位奖学金管理系统 - API 文档

## 概述

本系统提供纯后端 JSON API 接口，支持学生、教师、管理员三类角色的完整业务流程。

**基础 URL**: `http://your-domain/api/`

**响应格式**: 所有接口返回 JSON 格式，统一结构：
```json
{
  "success": true/false,
  "message": "提示信息",
  "data": {...},
  "error": "错误信息（失败时）"
}
```

---

## 一、学生端 API

### 1.1 账号管理

#### 1.1.1 学生注册
- **URL**: `POST /api/student/register/`
- **请求体**:
```json
{
  "username": "student001",
  "password": "password123",
  "student_no": "2021001",
  "name": "张三",
  "email": "zhangsan@example.com"
}
```
- **响应**:
```json
{
  "success": true,
  "message": "注册成功",
  "student_id": 1,
  "user_id": 1
}
```

#### 1.1.2 学生登录
- **URL**: `POST /api/student/login/`
- **请求体**:
```json
{
  "username": "student001",
  "password": "password123"
}
```
- **响应**:
```json
{
  "success": true,
  "message": "登录成功",
  "student_id": 1,
  "student_no": "2021001",
  "name": "张三"
}
```
- **说明**: 登录成功后，后续请求需要在 Cookie 中携带 sessionid（Django 自动处理）

#### 1.1.3 学生退出登录
- **URL**: `POST /api/student/logout/`
- **需要登录**: 是
- **响应**:
```json
{
  "success": true,
  "message": "已退出登录"
}
```

#### 1.1.4 查看/编辑个人信息
- **URL**: `GET /api/student/profile/` (查看) | `POST /api/student/profile/` (编辑)
- **需要登录**: 是
- **GET 响应**:
```json
{
  "success": true,
  "data": {
    "student_id": 1,
    "student_no": "2021001",
    "name": "张三",
    "gender": "M",
    "enrollment_year": 2021,
    "program": "信息管理",
    "wage": "N",
    "phone": "13800138000",
    "email": "zhangsan@example.com",
    "bank_account": "6222021234567890",
    "is_fulltime": true,
    "status": "enrolled"
  }
}
```
- **POST 请求体** (部分字段可选):
```json
{
  "name": "张三",
  "phone": "13800138000",
  "email": "zhangsan@example.com",
  "bank_account": "6222021234567890"
}
```

### 1.2 岗位申请

#### 1.2.1 查看岗位列表
- **URL**: `GET /api/positions/`
- **查询参数**:
  - `year`: 学年（可选）
  - `status`: 状态（可选，默认 'open'）
  - `type`: 岗位类型（可选：'TA', 'RA', 'OTHER'）
- **响应**:
```json
{
  "success": true,
  "count": 2,
  "data": [
    {
      "position_id": 1,
      "title": "数据库原理助教",
      "type": "TA",
      "type_display": "助教",
      "dept": "信息管理系",
      "supervisor": "李老师",
      "year": 2025,
      "total_slots": 3,
      "salary_month": 2000.0,
      "start_date": "2025-09-01",
      "end_date": "2026-06-30",
      "description": "协助批改作业、答疑",
      "status": "open",
      "status_display": "开放"
    }
  ]
}
```

#### 1.2.2 查看岗位详情
- **URL**: `GET /api/positions/<position_id>/`
- **响应**: 同岗位列表中的单个对象格式

#### 1.2.3 提交岗位申请
- **URL**: `POST /api/applications/create/`
- **需要登录**: 是
- **请求格式**: `multipart/form-data`（因为需要上传文件）
- **表单字段**:
  - `position_id`: 岗位ID（必填）
  - `apply_type`: 类型（可选，默认 'apply'，可选值：'apply', 'quit'）
  - `apply_reason`: 申请理由（可选）
  - `materials`: 证明材料文件（可选，支持 PDF、ZIP 等）
- **响应**:
```json
{
  "success": true,
  "message": "申请提交成功",
  "application_id": 1,
  "status": "pending"
}
```

#### 1.2.4 查询我的申请列表
- **URL**: `GET /api/applications/my/`
- **需要登录**: 是
- **查询参数**:
  - `status`: 状态筛选（可选：'pending', 'approved', 'rejected', 'withdrawn'）
- **响应**:
```json
{
  "success": true,
  "count": 2,
  "data": [
    {
      "application_id": 1,
      "position": {
        "position_id": 1,
        "title": "数据库原理助教",
        "type": "TA",
        "type_display": "助教"
      },
      "apply_time": "2025-03-15T10:30:00",
      "apply_type": "apply",
      "apply_type_display": "申请",
      "apply_reason": "希望提升教学能力",
      "status": "pending",
      "status_display": "待审核",
      "supervisor_preference": 0,
      "final_score": null,
      "materials_url": "/media/materials/2025/03/成绩单.zip"
    }
  ]
}
```

### 1.3 工作量记录与查询

#### 1.3.1 记录工作量
- **URL**: `POST /api/worklogs/create/`
- **需要登录**: 是
- **请求体**:
```json
{
  "assignment_id": 1,
  "work_date": "2025-03-15",
  "actual_hours": 4.5,
  "work_content": "批改作业30份，答疑2小时",
  "remark": ""
}
```
- **响应**:
```json
{
  "success": true,
  "message": "工作量记录成功",
  "work_id": 1
}
```

#### 1.3.2 查看我的工作量记录
- **URL**: `GET /api/worklogs/my/`
- **需要登录**: 是
- **查询参数**:
  - `assignment_id`: 录取记录ID（可选）
- **响应**:
```json
{
  "success": true,
  "count": 5,
  "data": [
    {
      "work_id": 1,
      "assignment": {
        "assignment_id": 1,
        "position": "数据库原理助教"
      },
      "work_date": "2025-03-15",
      "actual_hours": 4.5,
      "work_content": "批改作业30份，答疑2小时",
      "supervisor_check": true,
      "remark": ""
    }
  ]
}
```

#### 1.3.3 查询年度工作量统计
- **URL**: `GET /api/workloads/my/`
- **需要登录**: 是
- **查询参数**:
  - `year`: 学年（可选）
- **响应**:
```json
{
  "success": true,
  "count": 1,
  "data": [
    {
      "workload_id": 1,
      "assignment": {
        "assignment_id": 1,
        "position": "数据库原理助教"
      },
      "year_start": "2024-07-01",
      "year_end": "2025-06-30",
      "hours": 120,
      "adjusted_hours": 120.0,
      "evaluation_score": 85.5,
      "recorded_at": "2025-06-30T15:00:00"
    }
  ]
}
```

### 1.4 奖学金查询

#### 1.4.1 查看我的奖学金
- **URL**: `GET /api/scholarships/my/`
- **需要登录**: 是
- **查询参数**:
  - `year`: 学年（可选）
- **响应**:
```json
{
  "success": true,
  "count": 1,
  "data": [
    {
      "scholarship_id": 1,
      "year": 2025,
      "amount": 24000.0,
      "base_workload_id": 1,
      "issue_date": "2025-07-01",
      "reason": "年度工作量达标，正常发放"
    }
  ]
}
```

---

## 二、教师端 API

### 2.1 岗位管理

#### 2.1.1 查看我负责的岗位列表
- **URL**: `GET /api/teacher/positions/`
- **需要登录**: 是（教师账号）
- **响应**: 同学生端岗位列表格式

### 2.2 申请筛选

#### 2.2.1 查看申请本岗位的学生列表
- **URL**: `GET /api/teacher/positions/<position_id>/applications/`
- **需要登录**: 是（教师账号）
- **查询参数**:
  - `status`: 状态筛选（可选）
- **响应**:
```json
{
  "success": true,
  "count": 3,
  "data": [
    {
      "application_id": 1,
      "student": {
        "student_id": 1,
        "student_no": "2021001",
        "name": "张三",
        "program": "信息管理"
      },
      "apply_time": "2025-03-15T10:30:00",
      "apply_reason": "希望提升教学能力",
      "status": "pending",
      "status_display": "待审核",
      "supervisor_preference": 0,
      "final_score": null,
      "materials_url": "/media/materials/2025/03/成绩单.zip",
      "score": {
        "coursework_score": 88.5,
        "research_score": 85.0,
        "attitude_score": 90.0
      }
    }
  ]
}
```

#### 2.2.2 审核申请（录入评价、确认录取）
- **URL**: `POST /api/applications/<application_id>/review/`
- **需要登录**: 是（教师账号）
- **请求体**:
```json
{
  "status": "approved",
  "supervisor_preference": 85,
  "final_score": 87.5,
  "note": "表现优秀，优先录取"
}
```
- **说明**: 
  - `status`: 必填，可选值：'approved', 'rejected', 'withdrawn'
  - 当 `status` 为 'approved' 时，系统会自动创建录取记录（Assignment）
- **响应**:
```json
{
  "success": true,
  "message": "审核完成，已创建录取记录",
  "assignment_id": 1
}
```

### 2.3 工作量审核

#### 2.3.1 查看待审核的工作量记录
- **URL**: `GET /api/teacher/worklogs/pending/`
- **需要登录**: 是（教师账号）
- **响应**:
```json
{
  "success": true,
  "count": 5,
  "data": [
    {
      "work_id": 1,
      "student": {
        "student_id": 1,
        "student_no": "2021001",
        "name": "张三"
      },
      "position": "数据库原理助教",
      "work_date": "2025-03-15",
      "actual_hours": 4.5,
      "work_content": "批改作业30份，答疑2小时",
      "remark": ""
    }
  ]
}
```

#### 2.3.2 审核工作量记录（确认/驳回）
- **URL**: `POST /api/worklogs/<work_id>/review/`
- **需要登录**: 是（教师账号）
- **请求体**:
```json
{
  "action": "approve",
  "remark": "工作量合理，已确认"
}
```
- **说明**: 
  - `action`: 必填，可选值：'approve'（确认）, 'reject'（驳回）
  - `remark`: 可选，备注信息
- **响应**:
```json
{
  "success": true,
  "message": "工作记录已确认"
}
```

#### 2.3.3 对学生岗位表现进行附加评价
- **URL**: `POST /api/workloads/<workload_id>/evaluate/`
- **需要登录**: 是（教师账号）
- **请求体**:
```json
{
  "evaluation_score": 88.5,
  "remark": "工作积极主动，质量高"
}
```
- **响应**:
```json
{
  "success": true,
  "message": "评价完成"
}
```

### 2.4 数据查询

#### 2.4.1 查看本岗位历年申请量、录取情况、工作量完成情况
- **URL**: `GET /api/teacher/statistics/`
- **需要登录**: 是（教师账号）
- **查询参数**:
  - `position_id`: 岗位ID（可选，不填则返回所有岗位）
- **响应**:
```json
{
  "success": true,
  "count": 2,
  "data": [
    {
      "position_id": 1,
      "title": "数据库原理助教",
      "year": 2025,
      "applications_count": 10,
      "approved_count": 3,
      "assignments_count": 3,
      "total_workload_hours": 360
    }
  ]
}
```

---

## 三、管理员端 API

### 3.1 系统配置

#### 3.1.1 发布/编辑/下架岗位信息
- **URL**: 
  - `GET /api/admin/positions/` - 获取所有岗位列表
  - `GET /api/admin/positions/<position_id>/` - 获取单个岗位详情
  - `POST /api/admin/positions/` - 创建新岗位
  - `POST /api/admin/positions/<position_id>/` - 更新岗位信息
- **需要登录**: 是（管理员账号，`is_staff=True`）
- **POST 创建/更新请求体**:
```json
{
  "title": "数据库原理助教",
  "type": "TA",
  "dept_id": 1,
  "supervisor_id": 1,
  "year": 2025,
  "total_slots": 3,
  "salary_month": 2000.0,
  "start_date": "2025-09-01",
  "end_date": "2026-06-30",
  "description": "协助批改作业、答疑",
  "status": "open"
}
```

### 3.2 流程监控

#### 3.2.1 查看全流程进度监控
- **URL**: `GET /api/admin/overview/`
- **需要登录**: 是（管理员账号）
- **响应**:
```json
{
  "success": true,
  "data": {
    "applications": {
      "pending": 15,
      "approved": 20,
      "rejected": 5
    },
    "worklogs": {
      "pending": 30,
      "confirmed": 150
    },
    "positions": {
      "total": 10,
      "open": 8
    }
  }
}
```

### 3.3 统计报表

#### 3.3.1 生成年度/季度统计报表
- **URL**: `GET /api/admin/statistics/`
- **需要登录**: 是（管理员账号）
- **查询参数**:
  - `year`: 学年（可选）
- **响应**:
```json
{
  "success": true,
  "data": {
    "year": 2025,
    "applications": {
      "total": 50,
      "approved": 20,
      "approval_rate": 40.0
    },
    "position_workloads": {
      "数据库原理助教": {
        "hours": 360,
        "adjusted_hours": 360.0
      },
      "机器学习助研": {
        "hours": 480,
        "adjusted_hours": 480.0
      }
    },
    "total_scholarship": 480000.0
  }
}
```

### 3.4 工作量生成与奖学金管理

#### 3.4.1 生成年度工作量统计
- **URL**: `POST /api/workloads/generate/`
- **需要登录**: 是（管理员或教师）
- **请求体**:
```json
{
  "assignment_id": 1,
  "year_start": "2024-07-01",
  "year_end": "2025-06-30"
}
```
- **响应**:
```json
{
  "success": true,
  "message": "工作量统计生成成功",
  "workload_id": 1,
  "hours": 120,
  "adjusted_hours": 120.0
}
```

#### 3.4.2 创建奖学金发放记录
- **URL**: `POST /api/scholarships/create/`
- **需要登录**: 是（管理员账号）
- **请求体**:
```json
{
  "student_id": 1,
  "year": 2025,
  "amount": 24000.0,
  "base_workload_id": 1,
  "reason": "年度工作量达标，正常发放"
}
```
- **响应**:
```json
{
  "success": true,
  "message": "奖学金记录创建成功",
  "scholarship_id": 1
}
```

---

## 四、错误处理

所有接口在出错时返回统一格式：
```json
{
  "error": "错误信息描述"
}
```

常见 HTTP 状态码：
- `200`: 成功
- `400`: 请求参数错误
- `403`: 权限不足
- `404`: 资源不存在
- `500`: 服务器内部错误

---

## 五、认证说明

1. **学生/教师登录**: 使用 Django Session 认证，登录后 Cookie 中自动携带 `sessionid`
2. **管理员接口**: 需要用户 `is_staff=True`
3. **文件上传**: 申请提交时使用 `multipart/form-data` 格式

---

## 六、数据库表结构

详见 `table.txt` 文件，包含以下表：
- `departments` - 部门表
- `admins` - 系统管理员表
- `teachers` - 教师表
- `students` - 博士生表
- `positions` - 岗位表
- `applications` - 岗位申请表
- `assignments` - 录取记录表
- `worklog` - 日常工作记录表
- `workloads` - 年度工作量记录表
- `scholarships` - 奖学金发放表
- `scores` - 学生年度考评表

---

## 七、使用示例（Python requests）

```python
import requests

BASE_URL = "http://localhost:8000/api"

# 1. 学生注册
response = requests.post(f"{BASE_URL}/student/register/", json={
    "username": "student001",
    "password": "password123",
    "student_no": "2021001",
    "name": "张三",
    "email": "zhangsan@example.com"
})
print(response.json())

# 2. 学生登录
session = requests.Session()
response = session.post(f"{BASE_URL}/student/login/", json={
    "username": "student001",
    "password": "password123"
})
print(response.json())

# 3. 查看岗位列表
response = session.get(f"{BASE_URL}/positions/")
print(response.json())

# 4. 提交申请（含文件上传）
files = {'materials': open('成绩单.pdf', 'rb')}
data = {
    'position_id': 1,
    'apply_reason': '希望提升教学能力'
}
response = session.post(f"{BASE_URL}/applications/create/", files=files, data=data)
print(response.json())

# 5. 查看我的申请
response = session.get(f"{BASE_URL}/applications/my/")
print(response.json())
```


