import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'phd_scholarship.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from core.models import AdminUser, Student, Department, Position

# 创建测试客户端
client = Client()

# 测试1: 创建部门和职位
def test_create_department_and_position():
    print("测试1: 创建部门和职位")
    # 创建测试部门
    dept, created = Department.objects.get_or_create(
        id=1, 
        name="计算机科学与技术学院",
        code="CS"
    )
    if created:
        print("部门创建成功")
    else:
        print("部门已存在")
    
    # 创建测试职位
    pos, created = Position.objects.get_or_create(
        id=1, 
        title="助教岗位",
        type="TA",
        year=2024,
        total_slots=10,
        salary_month=2000.00
    )
    if created:
        print("职位创建成功")
    else:
        print("职位已存在")

# 测试2: 学生注册
def test_student_register():
    print("\n测试2: 学生注册")
    response = client.post('/register/', {
        'username': 'testuser',
        'password': 'testpassword',
        'email': 'test@example.com',
        'name': 'Test User',
        'student_no': '20240001',
        'department_id': 1
    })
    print(f"注册响应状态码: {response.status_code}")
    if response.status_code == 302:  # 重定向表示注册成功
        print("注册成功")
    else:
        print("注册失败")

# 测试3: 登录
def test_login():
    print("\n测试3: 用户登录")
    response = client.post('/login/', {
        'username': 'testuser',
        'password': 'testpassword'
    })
    print(f"登录响应状态码: {response.status_code}")
    if response.status_code == 302:  # 重定向表示登录成功
        print("登录成功")
    else:
        print("登录失败")

# 测试4: 学生身份审核
def test_student_verification():
    print("\n测试4: 学生身份审核")
    # 先创建一个管理员用户
    User.objects.create_superuser(
        username='admin',
        password='adminpassword',
        email='admin@example.com'
    )
    AdminUser.objects.create(
        username='admin',
        role='super'
    )
    
    # 管理员登录
    client.login(username='admin', password='adminpassword')
    
    # 获取学生信息
    student = Student.objects.get(student_no='20240001')
    
    # 审核学生身份
    response = client.post(f'/verify_student/{student.id}/', {
        'identity_verified': True,
        'remarks': '身份审核通过'
    })
    print(f"审核响应状态码: {response.status_code}")
    if response.status_code == 302:
        print("身份审核成功")
        # 检查学生状态
        student.refresh_from_db()
        print(f"学生状态: {'已审核' if student.is_verified else '未审核'}")
    else:
        print("身份审核失败")

# 测试5: 工作量生成
def test_workload_generation():
    print("\n测试5: 工作量生成")
    # 创建管理员用户
    User.objects.create_superuser(
        username='admin2',
        password='adminpassword2',
        email='admin2@example.com'
    )
    AdminUser.objects.create(
        username='admin2',
        role='super'
    )
    
    # 管理员登录
    client.login(username='admin2', password='adminpassword2')
    
    # 生成工作量
    response = client.post('/generate_workload/', {
        'year': 2024,
        'semester': 1
    })
    print(f"工作量生成响应状态码: {response.status_code}")
    if response.status_code == 302:
        print("工作量生成成功")
    else:
        print("工作量生成失败")

# 运行所有测试
if __name__ == "__main__":
    test_create_department_and_position()
    test_student_register()
    test_login()
    test_student_verification()
    test_workload_generation()
    print("\n所有测试完成")
