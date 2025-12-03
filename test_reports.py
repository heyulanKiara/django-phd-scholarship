#!/usr/bin/env python3
"""
测试报表生成功能
"""
import os
import sys
import requests
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 基本配置
BASE_URL = "http://127.0.0.1:8000/api"

# 管理员登录凭证
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "adminpassword"

def test_admin_login():
    """测试管理员登录（使用session认证）"""
    print("=== 测试管理员登录 ===")
    url = f"{BASE_URL}/admin/login/"
    data = {
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    }
    
    try:
        # 创建session对象以保持登录状态
        session = requests.Session()
        response = session.post(url, json=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"登录成功: {result}")
            return session
        else:
            print(f"登录失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"登录出错: {e}")
        return None

def test_workload_report(session):
    """测试工作量统计报表"""
    print("\n=== 测试工作量统计报表 ===")
    url = f"{BASE_URL}/admin/workload-report/"
    
    try:
        response = session.get(url)
        if response.status_code == 200:
            result = response.json()
            print("报表生成成功!")
            print(f"汇总统计: {result['summary']}")
            print(f"部门统计: {len(result['department_stats'])} 个部门")
            print(f"岗位类型统计: {len(result['position_type_stats'])} 种类型")
            print(f"详细记录: {result['count']} 条")
            return True
        else:
            print(f"报表生成失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"测试出错: {e}")
        return False

def test_scholarship_report(session):
    """测试奖学金发放报表"""
    print("\n=== 测试奖学金发放报表 ===")
    url = f"{BASE_URL}/admin/scholarship-report/"
    
    try:
        response = session.get(url)
        if response.status_code == 200:
            result = response.json()
            print("报表生成成功!")
            print(f"汇总统计: {result['summary']}")
            print(f"部门统计: {len(result['department_stats'])} 个部门")
            print(f"奖学金类型统计: {len(result['type_stats'])} 种类型")
            print(f"详细记录: {result['count']} 条")
            return True
        else:
            print(f"报表生成失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"测试出错: {e}")
        return False

def main():
    """主测试函数"""
    print("博士生助教奖学金管理系统 - 报表功能测试")
    print("=" * 50)
    
    # 1. 管理员登录获取session
    session = test_admin_login()
    if not session:
        print("\n❌ 测试失败: 无法登录管理员账号")
        return False
    
    # 2. 测试工作量统计报表
    workload_result = test_workload_report(session)
    
    # 3. 测试奖学金发放报表
    scholarship_result = test_scholarship_report(session)
    
    # 4. 输出测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print(f"✅ 工作量统计报表: {'通过' if workload_result else '失败'}")
    print(f"✅ 奖学金发放报表: {'通过' if scholarship_result else '失败'}")
    
    if workload_result and scholarship_result:
        print("\n🎉 所有报表功能测试通过!")
        return True
    else:
        print("\n❌ 部分报表功能测试失败!")
        return False

if __name__ == "__main__":
    main()
