import os
import sys
import django
from datetime import datetime
from decimal import Decimal

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'phd_scholarship.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import (
    Department, Teacher, Student, Position, Application, Assignment, 
    Workload, Scholarship, AdmissionCriteria, IssueCriteria, AdminUser
)

# 测试1: 创建基本数据
print("测试1: 创建基本数据")

try:
    # 创建部门
    dept, _ = Department.objects.get_or_create(
        name="计算机科学与技术学院",
        defaults={"code": "CS"}
    )
    print(f"部门创建/获取成功: {dept.name}")
    
    # 创建教师
    teacher, _ = Teacher.objects.get_or_create(
        teacher_no="T001",
        defaults={
            "name": "张教授",
            "dept": dept,
            "phone": "13800138001",
            "email": "zhang@example.com"
        }
    )
    print(f"教师创建/获取成功: {teacher.name}")
    
    # 创建学生
    student, _ = Student.objects.get_or_create(
        student_no="20240001",
        defaults={
            "name": "李四",
            "gender": "M",
            "enrollment_year": 2024,
            "program": "计算机科学与技术",
            "phone": "13900139001",
            "email": "lisi@example.com",
            "supervisor": teacher,
            "cultivation_phase": "phase1",
            "degree_type": "academic",
            "archive_transferred": True
        }
    )
    print(f"学生创建/获取成功: {student.name}")
    
    # 创建岗位
    position, _ = Position.objects.get_or_create(
        title="助教岗位",
        year=2024,
        defaults={
            "type": "TA",
            "dept": dept,
            "supervisor": teacher,
            "total_slots": 10,
            "salary_month": 2000.00
        }
    )
    print(f"岗位创建/获取成功: {position.title}")
    
    # 创建申请
    application, _ = Application.objects.get_or_create(
        student=student,
        position=position,
        defaults={
            "apply_type": "apply",
            "apply_reason": "需要工作经验"
        }
    )
    print(f"申请创建/获取成功: {application.id}")
    
    # 创建录取记录
    assignment, _ = Assignment.objects.get_or_create(
        application=application,
        defaults={
            "student": student,
            "position": position
        }
    )
    print(f"录取记录创建/获取成功: {assignment.id}")
    
    print("基本数据创建成功")
    
except Exception as e:
    print(f"基本数据创建失败: {e}")

# 测试2: 学生身份审核机制
print("\n测试2: 学生身份审核机制")

try:
    # 创建管理员用户
    admin_user, _ = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@example.com',
            'is_superuser': True,
            'is_staff': True
        }
    )
    # 设置密码
    admin_user.set_password('adminpassword')
    admin_user.save()
    
    # 创建AdminUser记录
    AdminUser.objects.get_or_create(
        username='admin',
        defaults={'role': 'super'}
    )
    
    # 审核学生身份
    student.identity_verified = True
    student.verify_date = datetime.now()
    student.verified_by = admin_user
    student.save()
    
    # 验证审核结果
    student = Student.objects.get(student_no="20240001")
    if student.identity_verified:
        print(f"学生身份审核通过: {student.name}")
        print(f"审核日期: {student.verify_date}")
        print(f"审核人: {student.verified_by.username}")
    else:
        print("学生身份审核失败")
        
except Exception as e:
    print(f"学生身份审核测试失败: {e}")

# 测试3: 工作量生成
print("\n测试3: 工作量生成")

try:
    # 获取录取记录
    assignment = Assignment.objects.get(application__student__student_no="20240001")
    
    # 创建工作量记录
    workload, _ = Workload.objects.get_or_create(
        assignment=assignment,
        defaults={
            "year_start": datetime(2024, 7, 1),
            "year_end": datetime(2025, 6, 30),
            "hours": 400,
            "adjusted_hours": 450.00,
            "evaluation_score": 90.5,
            "recorded_by": teacher
        }
    )
    
    print(f"工作量记录创建/获取成功: {workload.id}")
    print(f"工作小时: {workload.hours}")
    print(f"加权工时: {workload.adjusted_hours}")
    print(f"教师评分: {workload.evaluation_score}")
    
except Exception as e:
    print(f"工作量生成测试失败: {e}")

# 测试4: 奖学金发放标准与计算
print("\n测试4: 奖学金发放标准与计算")

try:
    # 创建奖学金发放标准
    issue_criteria, _ = IssueCriteria.objects.get_or_create(
        year=2024,
        position_type="TA",
        defaults={
            "base_amount": 2000.00,
            "bonus_rate": Decimal('0.1'),
            "min_workload_hours": 300
        }
    )
    
    print(f"奖学金发放标准创建/获取成功: {issue_criteria.id}")
    print(f"基础金额: {issue_criteria.base_amount}")
    print(f"奖金比例: {issue_criteria.bonus_rate}")
    print(f"最低工作量: {issue_criteria.min_workload_hours}")
    
    # 获取工作量记录
    workload = Workload.objects.get(assignment__application__student__student_no="20240001")
    
    # 计算并发放奖学金
    if workload.hours >= issue_criteria.min_workload_hours:
        bonus = workload.adjusted_hours * issue_criteria.bonus_rate
        total_amount = issue_criteria.base_amount + bonus
        
        scholarship, _ = Scholarship.objects.get_or_create(
            student=student,
            year=2024,
            defaults={
                "amount": total_amount,
                "base_workload": workload,
                "reason": f"基于工作量: {workload.hours}小时，加权工时: {workload.adjusted_hours}"
            }
        )
        
        print(f"奖学金发放成功: {scholarship.id}")
        print(f"发放金额: {scholarship.amount}")
        print(f"发放原因: {scholarship.reason}")
    else:
        print("工作量不足，不满足奖学金发放条件")
        
except Exception as e:
    print(f"奖学金发放测试失败: {e}")

print("\n所有核心功能测试完成")
