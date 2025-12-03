"""
信息管理系博士生岗位奖学金管理系统 - 数据导出服务
支持导出数据为 CSV 和 Excel 格式
"""
import csv
import io
from datetime import date, datetime
from decimal import Decimal

from django.http import HttpResponse
from django.db.models import Q

from .models import (
    Student, Position, Application, WorkLog, Workload, Scholarship,
    Score, Assignment, Teacher
)


class DataExportService:
    """数据导出服务类"""
    
    @staticmethod
    def export_to_csv(queryset, fields, filename):
        """将查询集导出为CSV格式
        
        Args:
            queryset: Django查询集
            fields: 要导出的字段列表
            filename: 导出文件名
            
        Returns:
            HttpResponse: 包含CSV文件的响应
        """
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        writer = csv.writer(response)
        
        # 写入表头
        writer.writerow(fields)
        
        # 写入数据行
        for obj in queryset:
            row = []
            for field in fields:
                value = getattr(obj, field, None)
                
                # 处理关联对象
                if '__' in field:
                    field_parts = field.split('__')
                    temp_value = obj
                    for part in field_parts:
                        if temp_value is not None:
                            temp_value = getattr(temp_value, part, None)
                        else:
                            break
                    value = temp_value
                
                # 格式化特殊类型
                if isinstance(value, (date, datetime)):
                    value = value.strftime('%Y-%m-%d')
                elif isinstance(value, Decimal):
                    value = float(value)
                elif value is None:
                    value = ''
                row.append(value)
            writer.writerow(row)
        
        return response
    
    @staticmethod
    def export_students(query_params=None):
        """导出学生数据
        
        Args:
            query_params: 查询参数
            
        Returns:
            HttpResponse: 包含CSV文件的响应
        """
        queryset = Student.objects.select_related('user', 'dept')
        
        # 应用过滤条件
        if query_params:
            year = query_params.get('year')
            dept_id = query_params.get('dept_id')
            status = query_params.get('status')
            
            if year:
                queryset = queryset.filter(year=year)
            if dept_id:
                queryset = queryset.filter(dept_id=dept_id)
            if status:
                queryset = queryset.filter(status=status)
        
        fields = [
            'student_no', 'name', 'user__username', 'user__email',
            'dept__name', 'year', 'major', 'status', 'created_at'
        ]
        
        return DataExportService.export_to_csv(
            queryset, fields, f'students_{date.today().isoformat()}.csv'
        )
    
    @staticmethod
    def export_applications(query_params=None):
        """导出申请数据
        
        Args:
            query_params: 查询参数
            
        Returns:
            HttpResponse: 包含CSV文件的响应
        """
        queryset = Application.objects.select_related(
            'student', 'position', 'position__dept', 'position__supervisor'
        )
        
        # 应用过滤条件
        if query_params:
            year = query_params.get('year')
            position_id = query_params.get('position_id')
            status = query_params.get('status')
            student_id = query_params.get('student_id')
            
            if year:
                queryset = queryset.filter(position__year=year)
            if position_id:
                queryset = queryset.filter(position_id=position_id)
            if status:
                queryset = queryset.filter(status=status)
            if student_id:
                queryset = queryset.filter(student_id=student_id)
        
        fields = [
            'id', 'student__student_no', 'student__name', 'position__title',
            'position__type', 'position__dept__name', 'position__supervisor__name',
            'apply_date', 'status', 'review_date', 'remark'
        ]
        
        return DataExportService.export_to_csv(
            queryset, fields, f'applications_{date.today().isoformat()}.csv'
        )
    
    @staticmethod
    def export_workloads(query_params=None):
        """导出工作量数据
        
        Args:
            query_params: 查询参数
            
        Returns:
            HttpResponse: 包含CSV文件的响应
        """
        queryset = Workload.objects.select_related(
            'assignment', 'assignment__student', 'assignment__position'
        )
        
        # 应用过滤条件
        if query_params:
            year = query_params.get('year')
            student_id = query_params.get('student_id')
            position_id = query_params.get('position_id')
            
            if year:
                queryset = queryset.filter(year_start__year=year)
            if student_id:
                queryset = queryset.filter(assignment__student_id=student_id)
            if position_id:
                queryset = queryset.filter(assignment__position_id=position_id)
        
        fields = [
            'workload_id', 'assignment__student__student_no', 'assignment__student__name',
            'assignment__position__title', 'year_start', 'year_end', 'hours',
            'adjusted_hours', 'evaluation_score', 'remark'
        ]
        
        return DataExportService.export_to_csv(
            queryset, fields, f'workloads_{date.today().isoformat()}.csv'
        )
    
    @staticmethod
    def export_scholarships(query_params=None):
        """导出奖学金数据
        
        Args:
            query_params: 查询参数
            
        Returns:
            HttpResponse: 包含CSV文件的响应
        """
        queryset = Scholarship.objects.select_related(
            'student', 'base_workload', 'base_workload__assignment'
        )
        
        # 应用过滤条件
        if query_params:
            year = query_params.get('year')
            student_id = query_params.get('student_id')
            scholarship_type = query_params.get('type')
            
            if year:
                queryset = queryset.filter(year=year)
            if student_id:
                queryset = queryset.filter(student_id=student_id)
            if scholarship_type:
                queryset = queryset.filter(scholarship_type=scholarship_type)
        
        fields = [
            'id', 'student__student_no', 'student__name', 'year', 'amount',
            'scholarship_type', 'base_workload__workload_id', 'issue_date',
            'status', 'reason'
        ]
        
        return DataExportService.export_to_csv(
            queryset, fields, f'scholarships_{date.today().isoformat()}.csv'
        )
    
    @staticmethod
    def export_scores(query_params=None):
        """导出成绩数据
        
        Args:
            query_params: 查询参数
            
        Returns:
            HttpResponse: 包含CSV文件的响应
        """
        queryset = Score.objects.select_related('student')
        
        # 应用过滤条件
        if query_params:
            student_id = query_params.get('student_id')
            score_type = query_params.get('type')
            semester = query_params.get('semester')
            
            if student_id:
                queryset = queryset.filter(student_id=student_id)
            if score_type:
                queryset = queryset.filter(type=score_type)
            if semester:
                queryset = queryset.filter(semester=semester)
        
        fields = [
            'id', 'student__student_no', 'student__name', 'type', 'source_id',
            'source_name', 'value', 'semester', 'created_at'
        ]
        
        return DataExportService.export_to_csv(
            queryset, fields, f'scores_{date.today().isoformat()}.csv'
        )
