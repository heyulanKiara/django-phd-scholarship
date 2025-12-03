"""
API 路由配置
纯后端 JSON 接口
"""
from django.urls import path

from . import api_views

app_name = 'api'

urlpatterns = [
    # ==================== 公共 API ====================
    # 公示信息
    path('publicity/', api_views.api_publicity_list, name='publicity_list'),
    path('publicity/<int:publicity_id>/', api_views.api_publicity_detail, name='publicity_detail'),
    
    # ==================== 学生端 API ====================
    # 账号管理
    path('student/register/', api_views.api_student_register, name='student_register'),
    path('student/login/', api_views.api_student_login, name='student_login'),
    path('student/logout/', api_views.api_student_logout, name='student_logout'),
    path('student/profile/', api_views.api_student_profile, name='student_profile'),
    
    # 岗位申请
    path('departments/', api_views.api_departments_list, name='departments_list'),
    path('positions/', api_views.api_positions_list, name='positions_list'),
    path('positions/<int:position_id>/', api_views.api_position_detail, name='position_detail'),
    path('applications/create/', api_views.api_application_create, name='application_create'),
    path('applications/my/', api_views.api_my_applications, name='my_applications'),
    
    # 工作量记录与查询
    path('worklogs/create/', api_views.api_worklog_create, name='worklog_create'),
    path('worklogs/my/', api_views.api_my_worklogs, name='my_worklogs'),
    path('workloads/my/', api_views.api_my_workloads, name='my_workloads'),
    
    # 奖学金查询
    path('scholarships/my/', api_views.api_my_scholarships, name='my_scholarships'),
    
    # 系统通知
    path('notifications/', api_views.api_notifications_list, name='notifications_list'),
    path('notifications/<int:notification_id>/read/', api_views.api_notification_read, name='notification_read'),
    
# 报表功能
    path('admin/workload-report/', api_views.api_workload_report, name='workload_report'),
    path('admin/scholarship-report/', api_views.api_scholarship_report, name='scholarship_report'),
    
    # ==================== 教师端 API ====================
    # 已移除教师角色功能
    # 账号管理
    # path('teacher/login/', api_views.api_teacher_login, name='teacher_login'),
    # path('teacher/logout/', api_views.api_student_logout, name='teacher_logout'),  # 使用相同的登出逻辑
    
    # 岗位管理
    # path('teacher/positions/', api_views.api_teacher_positions, name='teacher_positions'),
    
    # 申请筛选
    # path('teacher/positions/<int:position_id>/applications/', api_views.api_teacher_applications, name='teacher_applications'),
    # path('applications/<int:application_id>/review/', api_views.api_application_review, name='application_review'),
    
    # 工作量审核
    # path('teacher/worklogs/pending/', api_views.api_teacher_worklogs_pending, name='teacher_worklogs_pending'),
    # path('worklogs/<int:work_id>/review/', api_views.api_worklog_review, name='worklog_review'),
    # path('workloads/<int:workload_id>/evaluate/', api_views.api_workload_evaluate, name='workload_evaluate'),
    
    # 数据查询
    # path('teacher/statistics/', api_views.api_teacher_statistics, name='teacher_statistics'),
    
    # ==================== 管理员端 API ====================
    # 账号管理
    path('admin/login/', api_views.api_admin_login, name='admin_login'),
    path('admin/logout/', api_views.api_student_logout, name='admin_logout'),  # 使用相同的登出逻辑
    
    # 岗位与申请管理
    path('admin/positions/', api_views.api_position_manage, name='admin_positions'),
    path('admin/positions/<int:position_id>/', api_views.api_position_manage, name='admin_position_detail'),
    path('admin/applications/<int:application_id>/review/', api_views.api_admin_application_review, name='admin_application_review'),
    
    # 身份信息审核
    path('admin/students/identity/list/', api_views.api_student_identity_list, name='admin_student_identity_list'),
    path('admin/students/identity/verify/<str:student_id>/', api_views.api_student_identity_verify, name='admin_student_identity_verify'),
    
    # 系统配置管理
    path('admin/admission-criteria/', api_views.api_admission_criteria, name='admin_admission_criteria'),
    path('admin/admission-criteria/<int:criteria_id>/', api_views.api_admission_criteria, name='admin_admission_criteria_detail'),
    path('admin/scholarship-criteria/', api_views.api_scholarship_criteria, name='admin_scholarship_criteria'),
    path('admin/scholarship-criteria/<int:criteria_id>/', api_views.api_scholarship_criteria, name='admin_scholarship_criteria_detail'),
    path('admin/issue-criteria/', api_views.api_issue_criteria, name='admin_issue_criteria'),
    # 暂时注释掉系统配置路由，待实现SystemConfig模型和视图后再启用
    # path('admin/system-config/', api_views.api_system_config, name='admin_system_config'),
    
    # 数据同步与导入
    path('admin/data-sync/', api_views.api_data_sync, name='admin_data_sync'),
    
    # 工作量与奖学金管理
    path('admin/workloads/generate/', api_views.api_workload_generate, name='admin_workload_generate'),
    path('admin/scholarships/create/', api_views.api_scholarship_create, name='admin_scholarship_create'),
    
    # 数据导出与报表
    path('admin/export/', api_views.api_data_export, name='admin_data_export'),
    
    # 流程监控与统计
    path('admin/overview/', api_views.api_admin_overview, name='admin_overview'),
    path('admin/statistics/', api_views.api_admin_statistics, name='admin_statistics'),
    
    # 公示与异议管理
    path('admin/publicity/deactivate/<int:publicity_id>/', api_views.api_publicity_deactivate, name='publicity_deactivate'),
    path('objections/create/<int:publicity_id>/', api_views.api_objection_create, name='objection_create'),
    path('admin/objections/', api_views.api_admin_objections_list, name='admin_objections_list'),
    path('admin/objections/respond/<int:objection_id>/', api_views.api_objection_respond, name='objection_respond'),
]


