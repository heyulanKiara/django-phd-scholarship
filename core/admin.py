"""
Django Admin 后台管理配置
"""
from django.contrib import admin

from .models import (
    Department, AdminUser, Student, Position, Application,
    Assignment, WorkLog, Workload, Scholarship, Score
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code']
    search_fields = ['name', 'code']


@admin.register(AdminUser)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ['id', 'username', 'role']
    list_filter = ['role']
    search_fields = ['username']


# 教师模型已移除
# @admin.register(Teacher)
# class TeacherAdmin(admin.ModelAdmin):
#     list_display = ['id', 'teacher_no', 'name', 'dept', 'is_active']
#     list_filter = ['is_active', 'dept']
#     search_fields = ['teacher_no', 'name']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['id', 'student_no', 'name', 'enrollment_year', 'status', 'is_fulltime']
    list_filter = ['status', 'gender', 'wage', 'is_fulltime']
    search_fields = ['student_no', 'name']


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'type', 'year', 'total_slots', 'status']
    list_filter = ['type', 'status', 'year', 'dept']
    search_fields = ['title']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'position', 'apply_type', 'status', 'apply_time']
    list_filter = ['status', 'apply_type']
    search_fields = ['student__name', 'student__student_no', 'position__title']
    readonly_fields = ['apply_time']


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'position', 'status', 'start_date', 'end_date']
    list_filter = ['status']
    search_fields = ['student__name', 'position__title']


@admin.register(WorkLog)
class WorkLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'assignment', 'work_date', 'actual_hours', 'supervisor_check']
    list_filter = ['supervisor_check', 'work_date']
    search_fields = ['assignment__student__name']


@admin.register(Workload)
class WorkloadAdmin(admin.ModelAdmin):
    list_display = ['id', 'assignment', 'year_start', 'year_end', 'hours', 'adjusted_hours']
    list_filter = ['year_start']
    search_fields = ['assignment__student__name']


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'year', 'amount', 'issue_date']
    list_filter = ['year']
    search_fields = ['student__name', 'student__student_no']


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'year', 'coursework_score', 'research_score', 'attitude_score']
    list_filter = ['year']
    search_fields = ['student__name', 'student__student_no']


