"""
信息管理系博士生岗位奖学金管理系统 - 数据同步服务
模拟对接外部教务系统、科研系统的数据同步功能
"""
import json
import random
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.db import transaction
from django.http import JsonResponse

from .models import Student, Score


class MockEducationSystem:
    """模拟教务系统 API"""
    
    @staticmethod
    def get_student_courses(student_no):
        """获取学生课程成绩"""
        # 模拟数据
        courses = [
            {
                'course_code': f'CS{random.randint(1000, 9999)}',
                'course_name': f'课程{random.randint(1, 10)}',
                'semester': f'2024-{random.choice([1, 2])}',
                'score': random.uniform(60, 100),
                'credit': random.choice([2, 3, 4]),
                'teacher': f'教师{random.randint(1, 20)}'
            }
            for _ in range(random.randint(3, 8))
        ]
        
        return {
            'student_no': student_no,
            'courses': courses,
            'sync_time': datetime.now().isoformat()
        }
    
    @staticmethod
    def get_student_training_progress(student_no):
        """获取学生培养环节进度"""
        # 模拟数据
        training_items = [
            {
                'item_id': f'TR{random.randint(100, 999)}',
                'item_name': random.choice(['开题报告', '中期检查', '预答辩', '学术活动', '实践环节']),
                'status': random.choice(['completed', 'in_progress', 'pending']),
                'completion_date': (date.today() - timedelta(days=random.randint(0, 365))).isoformat() if random.choice([True, False]) else None,
                'score': random.uniform(60, 100) if random.choice([True, False]) else None
            }
            for _ in range(random.randint(2, 5))
        ]
        
        return {
            'student_no': student_no,
            'training_progress': training_items,
            'sync_time': datetime.now().isoformat()
        }


class MockResearchSystem:
    """模拟科研系统 API"""
    
    @staticmethod
    def get_student_research(student_no):
        """获取学生科研成果"""
        # 模拟数据
        research_items = [
            {
                'research_id': f'RS{random.randint(1000, 9999)}',
                'type': random.choice(['paper', 'project', 'patent']),
                'title': f'科研成果{random.randint(1, 10)}',
                'status': random.choice(['published', 'submitted', 'in_progress']),
                'publication_date': (date.today() - timedelta(days=random.randint(0, 730))).isoformat() if random.choice([True, False]) else None,
                'journal_or_conference': f'期刊/会议{random.randint(1, 50)}',
                'impact_factor': random.uniform(0, 10) if random.choice([True, False]) else None,
                'rank': random.choice(['SCI', 'EI', '核心', '普通']) if random.choice([True, False]) else None
            }
            for _ in range(random.randint(1, 5))
        ]
        
        return {
            'student_no': student_no,
            'research_achievements': research_items,
            'sync_time': datetime.now().isoformat()
        }


class DataSyncService:
    """数据同步服务"""
    
    def __init__(self):
        self.education_system = MockEducationSystem()
        self.research_system = MockResearchSystem()
    
    @transaction.atomic
    def sync_student_data(self, student_id=None):
        """同步学生数据
        
        Args:
            student_id: 可选，指定学生ID，默认同步所有学生
        
        Returns:
            dict: 同步结果
        """
        students = Student.objects.all()
        if student_id:
            students = students.filter(id=student_id)
        
        sync_results = {
            'total_students': students.count(),
            'sync_success': 0,
            'sync_failed': 0,
            'details': []
        }
        
        for student in students:
            try:
                # 同步课程成绩
                courses_data = self.education_system.get_student_courses(student.student_no)
                
                # 同步培养环节
                training_data = self.education_system.get_student_training_progress(student.student_no)
                
                # 同步科研成果
                research_data = self.research_system.get_student_research(student.student_no)
                
                # 保存课程成绩到Score模型
                for course in courses_data['courses']:
                    # 检查是否已存在该课程成绩
                    existing_score = Score.objects.filter(
                        student=student,
                        type='course',
                        source_id=course['course_code']
                    ).first()
                    
                    score_data = {
                        'student': student,
                        'type': 'course',
                        'source_id': course['course_code'],
                        'source_name': course['course_name'],
                        'value': Decimal(str(course['score'])),
                        'semester': course['semester'],
                        'extra_data': json.dumps({
                            'credit': course['credit'],
                            'teacher': course['teacher']
                        })
                    }
                    
                    if existing_score:
                        for key, value in score_data.items():
                            if key != 'student':
                                setattr(existing_score, key, value)
                        existing_score.save()
                    else:
                        Score.objects.create(**score_data)
                
                # 保存培养环节成绩
                for training in training_data['training_progress']:
                    if training['score'] is not None:
                        existing_score = Score.objects.filter(
                            student=student,
                            type='training',
                            source_id=training['item_id']
                        ).first()
                        
                        score_data = {
                            'student': student,
                            'type': 'training',
                            'source_id': training['item_id'],
                            'source_name': training['item_name'],
                            'value': Decimal(str(training['score'])),
                            'semester': training['completion_date'].split('-')[0] + '-1' if training['completion_date'] else None,
                            'extra_data': json.dumps({
                                'status': training['status'],
                                'completion_date': training['completion_date']
                            })
                        }
                        
                        if existing_score:
                            for key, value in score_data.items():
                                if key != 'student':
                                    setattr(existing_score, key, value)
                            existing_score.save()
                        else:
                            Score.objects.create(**score_data)
                
                # 保存科研成果
                for research in research_data['research_achievements']:
                    # 科研成果可能没有直接分数，我们可以根据类型和状态计算一个综合评分
                    if research['status'] == 'published':
                        base_score = 80
                        if research['type'] == 'paper':
                            # 根据期刊级别调整分数
                            if research['rank'] == 'SCI':
                                base_score += 20
                            elif research['rank'] == 'EI':
                                base_score += 15
                            elif research['rank'] == '核心':
                                base_score += 10
                        
                        existing_score = Score.objects.filter(
                            student=student,
                            type='research',
                            source_id=research['research_id']
                        ).first()
                        
                        score_data = {
                            'student': student,
                            'type': 'research',
                            'source_id': research['research_id'],
                            'source_name': research['title'],
                            'value': Decimal(str(base_score)),
                            'semester': research['publication_date'].split('-')[0] + '-1' if research['publication_date'] else None,
                            'extra_data': json.dumps({
                                'type': research['type'],
                                'status': research['status'],
                                'journal_or_conference': research['journal_or_conference'],
                                'rank': research['rank'],
                                'impact_factor': research['impact_factor']
                            })
                        }
                        
                        if existing_score:
                            for key, value in score_data.items():
                                if key != 'student':
                                    setattr(existing_score, key, value)
                            existing_score.save()
                        else:
                            Score.objects.create(**score_data)
                
                sync_results['sync_success'] += 1
                sync_results['details'].append({
                    'student_id': student.id,
                    'student_no': student.student_no,
                    'student_name': student.name,
                    'status': 'success',
                    'message': '数据同步成功'
                })
                
            except Exception as e:
                sync_results['sync_failed'] += 1
                sync_results['details'].append({
                    'student_id': student.id if student else None,
                    'student_no': student.student_no if student else None,
                    'student_name': student.name if student else None,
                    'status': 'failed',
                    'message': str(e)
                })
        
        return sync_results


# 全局数据同步服务实例
data_sync_service = DataSyncService()
