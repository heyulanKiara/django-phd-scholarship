"""
信息管理系博士生岗位奖学金管理系统 - API 视图
纯后端 JSON 接口，无前端页面
"""
import json
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import (
    Department, AdminUser, Student, Position, Application,
    Assignment, WorkLog, Workload, Scholarship, Score, Notification,
    FilterRule, IssueCriteria, Objection, Publicity, AdmissionCriteria
)


def json_response(data, status=200):
    """统一的 JSON 响应格式"""
    return JsonResponse(data, status=status, json_dumps_params={'ensure_ascii': False})


def error_response(message, status=400):
    """错误响应"""
    return json_response({'error': message}, status=status)


def serialize_model(obj, fields):
    """序列化模型对象"""
    data = {}
    for field in fields:
        value = getattr(obj, field, None)
        if isinstance(value, (date, datetime)):
            value = value.isoformat()
        elif isinstance(value, Decimal):
            value = float(value)
        elif hasattr(value, 'pk'):
            value = value.pk
        data[field] = value
    return data


# ==================== 学生端 API ====================

@csrf_exempt
@require_http_methods(["POST"])
def api_student_register(request):
    """学生注册"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        student_no = data.get('student_no')
        name = data.get('name')
        email = data.get('email', '')
        
        if not all([username, password, student_no, name]):
            return error_response('缺少必填字段：username, password, student_no, name')
        
        if User.objects.filter(username=username).exists():
            return error_response('用户名已存在')
        
        if Student.objects.filter(student_no=student_no).exists():
            return error_response('学号已存在')
        
        user = User.objects.create_user(username=username, password=password, email=email)
        student = Student.objects.create(
            student_no=student_no,
            name=name,
            email=email,
            user=user
        )
        
        return json_response({
            'success': True,
            'message': '注册成功',
            'student_id': student.student_id,
            'user_id': user.id
        })
    except Exception as e:
        return error_response(f'注册失败：{str(e)}')


@csrf_exempt
@require_http_methods(["POST"])
def api_student_login(request):
    """学生登录"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return error_response('请提供用户名和密码')
        
        user = authenticate(request, username=username, password=password)
        if user is None:
            return error_response('用户名或密码错误')
        
        # 检查是否是学生
        try:
            student = Student.objects.get(user=user)
        except Student.DoesNotExist:
            return error_response('该账号不是学生账号')
        
        login(request, user)
        
        return json_response({
            'success': True,
            'message': '登录成功',
            'student_id': student.student_id,
            'student_no': student.student_no,
            'name': student.name
        })
    except Exception as e:
        return error_response(f'登录失败：{str(e)}')


# @csrf_exempt
# @require_http_methods(["POST"])
# def api_teacher_login(request):
#     """教师登录"""
#     try:
#         data = json.loads(request.body)
#         username = data.get('username')
#         password = data.get('password')
#         
#         if not username or not password:
#             return error_response('请提供用户名和密码')
#         
#         user = authenticate(request, username=username, password=password)
#         if user is None:
#             return error_response('用户名或密码错误')
#         
#         # 检查是否是教师
#         try:
#             teacher = Teacher.objects.get(user=user)
#         except Teacher.DoesNotExist:
#             return error_response('该账号不是教师账号')
#         
#         login(request, user)
#         
#         return json_response({
#             'success': True,
#             'message': '登录成功',
#             'teacher_id': teacher.teacher_id,
#             'name': teacher.name
#         })
#     except Exception as e:
#         return error_response(f'登录失败：{str(e)}')


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_login(request):
    """管理员登录"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return error_response('请提供用户名和密码')
        
        # 先验证Django User
        user = authenticate(request, username=username, password=password)
        if user is None:
            return error_response('用户名或密码错误')
        
        # 检查是否是管理员
        try:
            admin_user = AdminUser.objects.get(username=username)
        except AdminUser.DoesNotExist:
            return error_response('该账号不是管理员账号')
        
        login(request, user)
        
        return json_response({
            'success': True,
            'message': '登录成功',
            'admin_id': admin_user.id,
            'name': admin_user.username
        })
    except Exception as e:
        return error_response(f'登录失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_student_logout(request):
    """学生退出登录"""
    logout(request)
    return json_response({'success': True, 'message': '已退出登录'})


@csrf_exempt
@login_required
@require_http_methods(["GET", "POST"])
def api_student_profile(request):
    """学生个人信息查看/编辑"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    if request.method == 'GET':
        return json_response({
            'success': True,
            'data': serialize_model(student, [
                'student_id', 'student_no', 'name', 'gender', 'enrollment_year',
                'program', 'wage', 'phone', 'email', 'bank_account',
                'is_fulltime', 'status', 'supervisor', 'cultivation_phase'
            ])
        })
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            for field in ['name', 'gender', 'enrollment_year', 'program', 'wage',
                         'phone', 'email', 'bank_account', 'is_fulltime', 'status',
                         'supervisor', 'cultivation_phase']:
                if field in data:
                    setattr(student, field, data[field])
            student.save()
            
            return json_response({
                'success': True,
                'message': '个人信息更新成功',
                'data': serialize_model(student, [
                    'student_id', 'student_no', 'name', 'gender', 'enrollment_year',
                    'program', 'wage', 'phone', 'email', 'bank_account',
                    'is_fulltime', 'status', 'supervisor', 'cultivation_phase'
                ])
            })
        except Exception as e:
            return error_response(f'更新失败：{str(e)}')


@csrf_exempt
@require_http_methods(["GET"])
def api_departments_list(request):
    """查看部门列表"""
    queryset = Department.objects.all()
    
    departments = []
    for dept in queryset:
        departments.append({
            'id': dept.id,
            'name': dept.name,
            'code': dept.code,
            'parent_id': dept.parent_id.id if dept.parent_id else None,
        })
    
    return json_response({
        'success': True,
        'count': len(departments),
        'data': departments
    })

@csrf_exempt
@require_http_methods(["GET"])
def api_positions_list(request):
    """查看发布的岗位列表"""
    year = request.GET.get('year')
    status = request.GET.get('status', 'open')
    position_type = request.GET.get('type')
    
    queryset = Position.objects.select_related('dept', 'supervisor').all()
    
    if year:
        queryset = queryset.filter(year=int(year))
    if status:
        queryset = queryset.filter(status=status)
    if position_type:
        queryset = queryset.filter(type=position_type)
    
    positions = []
    for pos in queryset:
        positions.append({
            'id': pos.id,
            'title': pos.title,
            'type': pos.type,
            'type_display': pos.get_type_display(),
            'dept': pos.dept.name if pos.dept else None,
            'supervisor': pos.supervisor.name if pos.supervisor else None,
            'year': pos.year,
            'total_slots': pos.total_slots,
            'salary_month': float(pos.salary_month),
            'start_date': pos.start_date.isoformat() if pos.start_date else None,
            'end_date': pos.end_date.isoformat() if pos.end_date else None,
            'description': pos.description,
            'status': pos.status,
            'status_display': pos.get_status_display(),
        })
    
    return json_response({
        'success': True,
        'count': len(positions),
        'data': positions
    })


@csrf_exempt
@require_http_methods(["GET"])
def api_position_detail(request, position_id):
    """查看岗位详情"""
    try:
        pos = Position.objects.select_related('dept', 'supervisor').get(id=position_id)
        return json_response({
            'success': True,
            'data': {
                'id': pos.id,
                'title': pos.title,
                'type': pos.type,
                'type_display': pos.get_type_display(),
                'dept': pos.dept.name if pos.dept else None,
                'supervisor': pos.supervisor.name if pos.supervisor else None,
                'year': pos.year,
                'total_slots': pos.total_slots,
                'salary_month': float(pos.salary_month),
                'start_date': pos.start_date.isoformat() if pos.start_date else None,
                'end_date': pos.end_date.isoformat() if pos.end_date else None,
                'description': pos.description,
                'status': pos.status,
                'status_display': pos.get_status_display(),
            }
        })
    except Position.DoesNotExist:
        return error_response('岗位不存在', 404)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_application_create(request):
    """提交岗位申请（含文件上传）"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    # 检查学生是否已有工作岗位
    if student.has_job:
        return error_response('您已拥有工作岗位，无法再申请其他岗位')
    
    try:
        position_id = request.POST.get('position_id')
        apply_type = request.POST.get('apply_type', 'apply')
        apply_reason = request.POST.get('apply_reason', '')
        has_communicated = request.POST.get('has_communicated', 'false').lower() == 'true'
        
        # 获取分类材料
        transcript_file = request.FILES.get('transcript')
        cv_file = request.FILES.get('cv')
        certificate_file = request.FILES.get('certificate')
        other_file = request.FILES.get('other')
        
        if not position_id:
            return error_response('请选择岗位')
        
        position = Position.objects.get(id=position_id)
        
        # 检查学生身份信息是否已审核通过
        if not student.identity_verified:
            return error_response('您的身份信息尚未审核通过，请联系管理员审核后再申请')
        
        # 检查学位类型是否为学术学位
        if student.degree_type != 'academic':
            return error_response('只有学术学位博士生可以申请该岗位')
        
        # 检查档案是否已转入
        if not student.archive_transferred:
            return error_response('您的档案尚未转入学校，不符合申请条件')
        
        # 检查是否已申请过
        if Application.objects.filter(student=student, position=position, status='pending').exists():
            return error_response('您已提交过该岗位的申请，请勿重复申请')
        
        # 检查是否有未完成的申请（防止同时申请多个岗位）
        if Application.objects.filter(student=student, status='pending').count() >= 3:
            return error_response('您的待审核申请已达上限，请等待审核结果后再申请其他岗位')
        
        # 文件大小和格式验证
        def validate_file(file, max_size_mb=5, allowed_types=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']):
            if file:
                # 检查文件大小
                if file.size > max_size_mb * 1024 * 1024:
                    return f'文件大小不能超过{max_size_mb}MB'
                # 检查文件格式
                if not file.name.split('.')[-1].lower() in allowed_types:
                    return f'文件格式不支持，仅支持{allowed_types}'
            return None
        
        # 验证各个文件
        file_errors = []
        if transcript_file:
            error = validate_file(transcript_file)
            if error:
                file_errors.append(f'成绩单文件：{error}')
        if cv_file:
            error = validate_file(cv_file)
            if error:
                file_errors.append(f'个人简历文件：{error}')
        if certificate_file:
            error = validate_file(certificate_file)
            if error:
                file_errors.append(f'证明文件：{error}')
        if other_file:
            error = validate_file(other_file)
            if error:
                file_errors.append(f'其他材料：{error}')
        
        if file_errors:
            return error_response('文件验证失败：' + '，'.join(file_errors))
        
        # 应用录取筛选规则验证学生是否符合条件
        # 1. 检查学生是否有成绩记录
        try:
            score = Score.objects.get(student=student)
        except Score.DoesNotExist:
            # 如果没有成绩记录，不阻止申请，但会在教师审核时显示
            score = None
        
        # 2. 获取当前年份的录取筛选规则
        current_year = datetime.now().year
        admission_criteria = AdmissionCriteria.objects.filter(
            year=current_year,
            position_type=position.position_type,
            is_active=True
        ).order_by('-created_at').first()
        
        if admission_criteria and score:
            # 计算综合分数
            total_score = 0
            total_weight = 0
            
            # 课程成绩权重
            if admission_criteria.coursework_weight > 0 and score.coursework_score:
                total_score += float(score.coursework_score) * admission_criteria.coursework_weight / 100
                total_weight += admission_criteria.coursework_weight
            
            # 科研成果权重
            if admission_criteria.research_weight > 0 and score.research_score:
                total_score += float(score.research_score) * admission_criteria.research_weight / 100
                total_weight += admission_criteria.research_weight
            
            # 培养环节权重
            if admission_criteria.training_weight > 0 and score.attitude_score:
                total_score += float(score.attitude_score) * admission_criteria.training_weight / 100
                total_weight += admission_criteria.training_weight
            
            # 检查最低分数要求
            if total_weight > 0 and total_score < admission_criteria.min_total_score:
                return error_response(
                    f'综合分数未达到录取要求（需达到{admission_criteria.min_total_score}分，您的得分：{total_score:.2f}分）', 
                    400
                )
            
            # 检查单项最低要求
            if admission_criteria.min_coursework_score and score.coursework_score:
                if float(score.coursework_score) < admission_criteria.min_coursework_score:
                    return error_response(
                        f'课程成绩未达到最低要求（需达到{admission_criteria.min_coursework_score}分）', 
                        400
                    )
            
            if admission_criteria.min_research_score and score.research_score:
                if float(score.research_score) < admission_criteria.min_research_score:
                    return error_response(
                        f'科研成果未达到最低要求（需达到{admission_criteria.min_research_score}分）', 
                        400
                    )
            
            if admission_criteria.min_training_score and score.attitude_score:
                if float(score.attitude_score) < admission_criteria.min_training_score:
                    return error_response(
                        f'培养环节未达到最低要求（需达到{admission_criteria.min_training_score}分）', 
                        400
                    )
        
        application = Application.objects.create(
            student=student,
            position=position,
            apply_type=apply_type,
            apply_reason=apply_reason,
            has_communicated=has_communicated,
            transcript=transcript_file,
            cv=cv_file,
            certificate=certificate_file,
            other_materials=other_file
        )
        
        return json_response({
            'success': True,
            'message': '申请提交成功',
            'application_id': application.application_id,
            'status': application.status
        })
    except Position.DoesNotExist:
        return error_response('岗位不存在', 404)
    except Exception as e:
        return error_response(f'申请失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_my_applications(request):
    """查询当前学生的申请列表及状态"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    status = request.GET.get('status')
    queryset = Application.objects.filter(student=student).select_related('position')
    
    if status:
        queryset = queryset.filter(status=status)
    
    applications = []
    for app in queryset:
        applications.append({
            'application_id': app.application_id,
            'position': {
                'position_id': app.position.position_id,
                'title': app.position.title,
                'type': app.position.type,
                'type_display': app.position.get_type_display(),
            },
            'apply_time': app.apply_time.isoformat(),
            'apply_type': app.apply_type,
            'apply_type_display': app.get_apply_type_display(),
            'apply_reason': app.apply_reason,
            'status': app.status,
            'status_display': app.get_status_display(),
            'supervisor_preference': app.supervisor_preference,
            'final_score': float(app.final_score) if app.final_score else None,
            'materials_url': app.materials.url if app.materials else None,
        })
    
    return json_response({
        'success': True,
        'count': len(applications),
        'data': applications
    })


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_worklog_create(request):
    """记录工作量"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    try:
        # 支持JSON数据和表单数据
        if request.content_type == 'application/json':
            # 从JSON请求体获取数据
            data = json.loads(request.body)
            assignment_id = data.get('assignment_id')
            work_date = data.get('work_date')
            actual_hours = data.get('actual_hours')
            work_content = data.get('work_content')
            remark = data.get('remark', '')
        else:
            # 从表单获取数据
            assignment_id = request.POST.get('assignment_id')
            work_date = request.POST.get('work_date')
            actual_hours = request.POST.get('actual_hours')
            work_content = request.POST.get('work_content')
            remark = request.POST.get('remark', '')
        
        if not all([assignment_id, work_date, actual_hours, work_content]):
            return error_response('缺少必填字段：assignment_id, work_date, actual_hours, work_content')
        
        # 验证工时格式
        try:
            actual_hours = Decimal(str(actual_hours))
            if actual_hours <= 0 or actual_hours > 8:
                return error_response('实际工时必须在0-8小时之间')
        except (ValueError, InvalidOperation):
            return error_response('实际工时格式不正确，请输入有效的数字')
        
        # 验证日期格式和时间范围
        try:
            work_date = datetime.strptime(work_date, '%Y-%m-%d').date()
            # 检查日期是否在录取期间内
            assignment = Assignment.objects.get(assignment_id=assignment_id, student=student)
            if work_date < assignment.start_date or work_date > assignment.end_date:
                return error_response(f'工作日期必须在录取期间内（{assignment.start_date} 至 {assignment.end_date}）')
            # 检查是否为未来日期
            if work_date > date.today():
                return error_response('不能记录未来日期的工作量')
        except ValueError:
            return error_response('工作日期格式不正确，请使用YYYY-MM-DD格式')
        except Assignment.DoesNotExist:
            return error_response('录取记录不存在或不属于当前学生', 404)
        
        # 检查是否存在重复记录（同一天同一工作内容）
        if WorkLog.objects.filter(
            assignment=assignment,
            work_date=work_date,
            work_content__iexact=work_content
        ).exists():
            return error_response('您已记录过该日期相同内容的工作量，请勿重复记录')
        
        # 检查当天工时总和是否超过8小时
        day_total_hours = WorkLog.objects.filter(
            assignment=assignment,
            work_date=work_date
        ).aggregate(Sum('actual_hours'))['actual_hours__sum'] or Decimal('0')
        
        if day_total_hours + actual_hours > 8:
            return error_response(f'当天工时总和不能超过8小时，当前已记录{day_total_hours}小时')
        
        # 检查工作内容长度
        if len(work_content) < 10 or len(work_content) > 500:
            return error_response('工作内容长度必须在10-500字符之间')
        
        worklog = WorkLog.objects.create(
            assignment=assignment,
            work_date=work_date,
            actual_hours=actual_hours,
            work_content=work_content,
            remark=remark
        )
        
        return json_response({
            'success': True,
            'message': '工作量记录成功',
            'work_id': worklog.work_id
        })
    except Exception as e:
        return error_response(f'记录失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_my_worklogs(request):
    """查看个人工作量审核结果及明细"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    assignment_id = request.GET.get('assignment_id')
    
    queryset = WorkLog.objects.filter(assignment__student=student).select_related('assignment', 'assignment__position')
    
    if assignment_id:
        queryset = queryset.filter(assignment_id=assignment_id)
    
    worklogs = []
    for wl in queryset:
        worklogs.append({
            'work_id': wl.work_id,
            'assignment': {
                'assignment_id': wl.assignment.assignment_id,
                'position': wl.assignment.position.title,
            },
            'work_date': wl.work_date.isoformat(),
            'actual_hours': float(wl.actual_hours),
            'work_content': wl.work_content,
            'supervisor_check': wl.supervisor_check,
            'remark': wl.remark,
        })
    
    return json_response({
        'success': True,
        'count': len(worklogs),
        'data': worklogs
    })


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_my_workloads(request):
    """查询年度工作量统计情况（是否达标）"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    year = request.GET.get('year')
    
    queryset = Workload.objects.filter(assignment__student=student).select_related('assignment', 'assignment__position')
    
    if year:
        queryset = queryset.filter(year_start__year=int(year))
    
    workloads = []
    for wl in queryset:
        workloads.append({
            'workload_id': wl.workload_id,
            'assignment': {
                'assignment_id': wl.assignment.assignment_id,
                'position': wl.assignment.position.title,
            },
            'year_start': wl.year_start.isoformat(),
            'year_end': wl.year_end.isoformat(),
            'hours': wl.hours,
            'adjusted_hours': float(wl.adjusted_hours),
            'evaluation_score': float(wl.evaluation_score) if wl.evaluation_score else None,
            'recorded_at': wl.recorded_at.isoformat(),
        })
    
    return json_response({
        'success': True,
        'count': len(workloads),
        'data': workloads
    })


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_my_scholarships(request):
    """查看奖学金核算结果（支持补发扣发）"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    year = request.GET.get('year')
    
    queryset = Scholarship.objects.filter(student=student)
    
    if year:
        queryset = queryset.filter(year=int(year))
    
    scholarships = []
    for sch in queryset:
        scholarships.append({
            'scholarship_id': sch.scholarship_id,
            'year': sch.year,
            'amount': float(sch.amount),
            'base_workload_id': sch.base_workload.workload_id if sch.base_workload else None,
            'awarded_date': sch.awarded_date.isoformat() if hasattr(sch, 'awarded_date') else sch.issue_date.isoformat(),
            'status': sch.status if hasattr(sch, 'status') else 'awarded',
            'status_display': sch.get_status_display() if hasattr(sch, 'get_status_display') else '已发放',
            'reason': sch.reason,
            'scholarship_type': sch.scholarship_type,
            'scholarship_type_display': sch.get_scholarship_type_display(),
            'is_notified': sch.is_notified,
        })
    
    return json_response({
        'success': True,
        'count': len(scholarships),
        'data': scholarships
    })


# ==================== 教师端 API ====================

# @csrf_exempt
# @login_required
# @require_http_methods(["GET"])
# def api_teacher_positions(request):
#     """教师查看自己负责的岗位列表"""
#     try:
#         teacher = Teacher.objects.get(user=request.user)
#     except Teacher.DoesNotExist:
#         return error_response('未找到教师信息', 404)
#     
#     positions = Position.objects.filter(supervisor=teacher).select_related('dept')
#     
#     result = []
#     for pos in positions:
#         result.append({
#             'id': pos.id,
#             'title': pos.title,
#             'type': pos.type,
#             'type_display': pos.get_type_display(),
#             'dept': pos.dept.name if pos.dept else None,
#             'year': pos.year,
#             'total_slots': pos.total_slots,
#             'status': pos.status,
#             'status_display': pos.get_status_display(),
#         })
#     
#     return json_response({
#         'success': True,
#         'count': len(result),
#         'data': result
#     })


# @csrf_exempt
# @login_required
# @require_http_methods(["GET"])
# def api_teacher_applications(request, position_id):
#     """查看申请本岗位的学生列表及材料"""
#     try:
#         teacher = Teacher.objects.get(user=request.user)
#     except Teacher.DoesNotExist:
#         return error_response('未找到教师信息', 404)
#     
#     try:
#         position = Position.objects.get(id=position_id, supervisor=teacher)
#     except Position.DoesNotExist:
#         return error_response('岗位不存在或不属于当前教师', 404)
#     
#     status = request.GET.get('status')
#     queryset = Application.objects.filter(position=position).select_related('student')
#     
#     if status:
#         queryset = queryset.filter(status=status)
#     
#     applications = []
#     for app in queryset:
#         # 获取学生年度考评信息
#         score = Score.objects.filter(student=app.student, year=position.year).first()
#         
#         applications.append({
#             'application_id': app.application_id,
#             'student': {
#                 'student_id': app.student.student_id,
#                 'student_no': app.student.student_no,
#                 'name': app.student.name,
#                 'program': app.student.program,
#                 'supervisor': app.student.supervisor.name if app.student.supervisor else None,
#                 'cultivation_phase': app.student.cultivation_phase,
#             },
#             'apply_time': app.apply_time.isoformat(),
#             'apply_reason': app.apply_reason,
#             'status': app.status,
#             'status_display': app.get_status_display(),
#             'supervisor_preference': app.supervisor_preference,
#             'final_score': float(app.final_score) if app.final_score else None,
#             'materials': {
#                 'transcript': app.transcript.url if app.transcript else None,
#                 'cv': app.cv.url if app.cv else None,
#                 'certificate': app.certificate.url if app.certificate else None,
#                 'other_materials': app.other_materials.url if app.other_materials else None,
#             },
#             'score': {
#                 'coursework_score': float(score.coursework_score) if score and score.coursework_score else None,
#                 'research_score': float(score.research_score) if score and score.research_score else None,
#                 'attitude_score': float(score.attitude_score) if score and score.attitude_score else None,
#             } if score else None,
#         })
#     
#     return json_response({
#         'success': True,
#         'count': len(applications),
#         'data': applications
#     })


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_admin_application_review(request, application_id):
    """管理员审核申请"""
    # 检查是否是管理员
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    try:
        application = Application.objects.select_related('position', 'student').get(application_id=application_id)
    except Application.DoesNotExist:
        return error_response('申请不存在', 404)
    
    try:
        data = json.loads(request.body)
        status = data.get('status')
        note = data.get('note', '')
        
        application.status = status
        if note:
            application.note = note
        application.save()
        
        # 如果审核通过或已录取，创建或更新录取记录，并分配工作量
        if status in ['approved', 'admitted', 'registered']:
            assignment, created = Assignment.objects.get_or_create(
                application=application,
                defaults={
                    'student': application.student,
                    'position': application.position,
                    'start_date': application.position.start_date,
                    'end_date': application.position.end_date,
                }
            )
            
            # 更新学生的has_job状态为True
            student = application.student
            student.has_job = True
            student.save()
            
            # 自动为学生分配岗位对应的工作量
            # 检查是否已经存在该岗位的工作量记录
            workload_exists = Workload.objects.filter(
                student=student,
                position=application.position
            ).exists()
            
            if not workload_exists and application.position.workload > 0:
                # 创建新的工作量记录
                Workload.objects.create(
                    student=student,
                    position=application.position,
                    amount=application.position.workload,
                    workload_type=application.position.type,
                    year=application.position.year,
                    status='confirmed',  # 直接确认，因为是岗位对应的固定工作量
                    verified_by=request.user
                )
            
            return json_response({
                'success': True,
                'message': '审核完成，已创建录取记录并分配工作量',
                'assignment_id': assignment.assignment_id
            })
        
        return json_response({
            'success': True,
            'message': '审核完成'
        })
    except Exception as e:
        return error_response(f'审核失败：{str(e)}')


# @csrf_exempt
# @login_required
# @require_http_methods(["GET"])
# def api_teacher_worklogs_pending(request):
#     """教师查看待审核的工作量记录"""
#     try:
#         teacher = Teacher.objects.get(user=request.user)
#     except Teacher.DoesNotExist:
#         return error_response('未找到教师信息', 404)
#     
#     # 获取该教师负责的岗位下的所有未确认工作日志
#     worklogs = WorkLog.objects.filter(
#         assignment__position__supervisor=teacher,
#         supervisor_check=False
#     ).select_related('assignment', 'assignment__student', 'assignment__position')
#     
#     result = []
#     for wl in worklogs:
#         result.append({
#             'work_id': wl.work_id,
#             'student': {
#                 'student_id': wl.assignment.student.student_id,
#                 'student_no': wl.assignment.student.student_no,
#                 'name': wl.assignment.student.name,
#             },
#             'position': wl.assignment.position.title,
#             'work_date': wl.work_date.isoformat(),
#             'actual_hours': float(wl.actual_hours),
#             'work_content': wl.work_content,
#             'remark': wl.remark,
#         })
#     
#     return json_response({
#         'success': True,
#         'count': len(result),
#         'data': result
#     })


# @csrf_exempt
# @login_required
# @require_http_methods(["POST"])
# def api_worklog_review(request, work_id):
#     """教师审核工作量记录：确认/驳回"""
#     try:
#         teacher = Teacher.objects.get(user=request.user)
#     except Teacher.DoesNotExist:
#         return error_response('未找到教师信息', 404)
#     
#     try:
#         worklog = WorkLog.objects.select_related('assignment', 'assignment__position').get(work_id=work_id)
#     except WorkLog.DoesNotExist:
#         return error_response('工作记录不存在', 404)
#     
#     if worklog.assignment.position.supervisor != teacher:
#         return error_response('无权审核该工作记录', 403)
#     
#     try:
#         data = json.loads(request.body)
#         action = data.get('action')  # 'approve' or 'reject'
#         remark = data.get('remark', '')
#         
#         if action == 'approve':
#             worklog.supervisor_check = True
#             worklog.remark = remark if remark else worklog.remark
#             worklog.save()
#             return json_response({
#                 'success': True,
#                 'message': '工作记录已确认'
#             })
#         elif action == 'reject':
#             worklog.remark = remark
#             worklog.save()
#             return json_response({
#                 'success': True,
#                 'message': '工作记录已驳回'
#             })
#         else:
#             return error_response('无效的操作：action 应为 approve 或 reject')
#     except Exception as e:
#         return error_response(f'审核失败：{str(e)}')


# @csrf_exempt
# @login_required
# @require_http_methods(["POST"])
# def api_workload_evaluate(request, workload_id):
#     """教师对学生岗位表现进行附加评价"""
#     try:
#         teacher = Teacher.objects.get(user=request.user)
#     except Teacher.DoesNotExist:
#         return error_response('未找到教师信息', 404)
#     
#     try:
#         workload = Workload.objects.select_related('assignment', 'assignment__position').get(workload_id=workload_id)
#     except Workload.DoesNotExist:
#         return error_response('工作量记录不存在', 404)
#     
#     if workload.assignment.position.supervisor != teacher:
#         return error_response('无权评价该工作量', 403)
#     
#     try:
#         data = json.loads(request.body)
#         evaluation_score = data.get('evaluation_score')
#         remark = data.get('remark', '')
#         
#         if evaluation_score is not None:
#             workload.evaluation_score = Decimal(str(evaluation_score))
#         if remark:
#             workload.remark = remark
#         workload.recorded_by = teacher
#         workload.save()
#         
#         return json_response({
#             'success': True,
#             'message': '评价完成'
#         })
#     except Exception as e:
#         return error_response(f'评价失败：{str(e)}')


# @csrf_exempt
# @login_required
# @require_http_methods(["GET"])
# def api_teacher_statistics(request):
#     """教师查看本岗位历年申请量、录取情况、工作量完成情况"""
#     try:
#         teacher = Teacher.objects.get(user=request.user)
#     except Teacher.DoesNotExist:
#         return error_response('未找到教师信息', 404)
    
    position_id = request.GET.get('position_id')
    
    positions = Position.objects.filter(supervisor=teacher)
    if position_id:
        positions = positions.filter(id=position_id)
    
    result = []
    for pos in positions:
        applications_count = Application.objects.filter(position=pos).count()
        approved_count = Application.objects.filter(position=pos, status='approved').count()
        assignments_count = Assignment.objects.filter(position=pos).count()
        
        # 统计工作量
        workloads = Workload.objects.filter(assignment__position=pos)
        total_hours = workloads.aggregate(Sum('hours'))['hours__sum'] or 0
        
        result.append({
            'id': pos.id,
            'title': pos.title,
            'year': pos.year,
            'applications_count': applications_count,
            'approved_count': approved_count,
            'assignments_count': assignments_count,
            'total_workload_hours': total_hours,
        })
    
    return json_response({
        'success': True,
        'count': len(result),
        'data': result
    })


# ==================== 数据导出 API ====================

@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_data_export(request):
    """管理员导出数据"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    try:
        from .data_export import DataExportService
        
        # 获取导出参数
        export_type = request.GET.get('type')
        
        if not export_type:
            return error_response('缺少导出类型参数：type')
        
        # 收集查询参数
        query_params = {
            'year': request.GET.get('year'),
            'dept_id': request.GET.get('dept_id'),
            'status': request.GET.get('status'),
            'position_id': request.GET.get('position_id'),
            'student_id': request.GET.get('student_id'),
            'semester': request.GET.get('semester'),
            'type': request.GET.get('sub_type')
        }
        
        # 过滤空值参数
        query_params = {k: v for k, v in query_params.items() if v is not None}
        
        # 根据导出类型调用相应的导出方法
        if export_type == 'students':
            return DataExportService.export_students(query_params)
        elif export_type == 'applications':
            return DataExportService.export_applications(query_params)
        elif export_type == 'workloads':
            return DataExportService.export_workloads(query_params)
        elif export_type == 'scholarships':
            return DataExportService.export_scholarships(query_params)
        elif export_type == 'scores':
            return DataExportService.export_scores(query_params)
        else:
            return error_response(f'不支持的导出类型：{export_type}')
            
    except Exception as e:
        return error_response(f'导出失败：{str(e)}')


# ==================== 数据同步 API ====================

@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_data_sync(request):
    """管理员触发数据同步（对接教务/科研系统）"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    try:
        from .data_sync import data_sync_service
        
        # 获取请求参数
        data = json.loads(request.body) if request.body else {}
        student_id = data.get('student_id')
        
        # 执行数据同步
        sync_results = data_sync_service.sync_student_data(student_id)
        
        return json_response({
            'success': True,
            'message': f'数据同步完成，成功 {sync_results["sync_success"]} 条，失败 {sync_results["sync_failed"]} 条',
            'data': sync_results
        })
    except Exception as e:
        return error_response(f'数据同步失败：{str(e)}')


# ==================== 身份信息审核 API ====================

@csrf_exempt
@login_required
@require_http_methods(["GET"])  
def api_student_identity_list(request):
    """管理员查看待审核学生身份列表"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    try:
        # 获取过滤参数
        student_id = request.GET.get('student_id')
        name = request.GET.get('name')
        status = request.GET.get('status')  # 'pending' 或 'verified'
        
        # 构建查询
        students = Student.objects.select_related('supervisor')
        
        if student_id:
            students = students.filter(student_no__contains=student_id)
        if name:
            students = students.filter(name__contains=name)
        if status == 'pending':
            students = students.filter(identity_verified=False)
        elif status == 'verified':
            students = students.filter(identity_verified=True)
        
        # 转换为响应数据
        result = []
        for student in students:
            result.append({
                'student_id': student.student_no,
                'name': student.name,
                'gender': student.get_gender_display(),
                'enrollment_year': student.enrollment_year,
                'program': student.program,
                'degree_type': student.get_degree_type_display() if student.degree_type else None,
                'archive_transferred': student.archive_transferred,
                'identity_verified': student.identity_verified,
                'verify_date': student.verify_date.isoformat() if student.verify_date else None,
                'verified_by': student.verified_by.username if student.verified_by else None,
                'supervisor': student.supervisor.name if student.supervisor else None
            })
        
        return json_response({
            'success': True,
            'count': len(result),
            'data': result
        })
        
    except Exception as e:
        return error_response(f'获取待审核学生列表失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])  
def api_student_identity_verify(request, student_id):
    """管理员审核学生身份"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    try:
        data = json.loads(request.body)
        verify_result = data.get('verify_result')
        degree_type = data.get('degree_type')
        archive_transferred = data.get('archive_transferred')
        
        if verify_result is None:
            return error_response('缺少审核结果参数：verify_result')
        
        # 获取学生
        student = Student.objects.get(student_no=student_id)
        
        # 更新学生信息
        if degree_type:
            student.degree_type = degree_type
        if archive_transferred is not None:
            student.archive_transferred = archive_transferred
        
        student.identity_verified = verify_result
        if verify_result:
            student.verify_date = datetime.now()
            student.verified_by = request.user
        else:
            student.verify_date = None
            student.verified_by = None
        
        student.save()
        
        return json_response({
            'success': True,
            'message': '身份审核成功',
            'student': {
                'student_id': student.student_no,
                'name': student.name,
                'identity_verified': student.identity_verified,
                'verify_date': student.verify_date.isoformat() if student.verify_date else None,
                'verified_by': student.verified_by.username if student.verified_by else None
            }
        })
        
    except Student.DoesNotExist:
        return error_response('学生不存在', 404)
    except Exception as e:
        return error_response(f'身份审核失败：{str(e)}')


# ==================== 系统配置 API ====================

@csrf_exempt
@login_required
@require_http_methods(["GET", "POST"])
def api_admission_criteria(request, criteria_id=None):
    """管理员配置录取筛选规则"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    if request.method == 'GET':
        if criteria_id:
            try:
                criteria = AdmissionCriteria.objects.get(id=criteria_id)
                return json_response({
                    'success': True,
                    'data': serialize_model(criteria, [
                        'id', 'year', 'position_type', 'course_weight', 'research_weight',
                        'training_weight', 'supervisor_weight', 'min_course_score',
                        'min_research_papers', 'min_training_progress', 'is_active'
                    ])
                })
            except AdmissionCriteria.DoesNotExist:
                return error_response('规则不存在', 404)
        else:
            criteria_list = AdmissionCriteria.objects.all()
            result = []
            for criteria in criteria_list:
                result.append(serialize_model(criteria, [
                    'id', 'year', 'position_type', 'course_weight', 'research_weight',
                    'training_weight', 'supervisor_weight', 'min_course_score',
                    'min_research_papers', 'min_training_progress', 'is_active'
                ]))
            return json_response({'success': True, 'data': result})
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            if criteria_id:
                criteria = AdmissionCriteria.objects.get(id=criteria_id)
                for field in ['year', 'position_type', 'course_weight', 'research_weight',
                             'training_weight', 'supervisor_weight', 'min_course_score',
                             'min_research_papers', 'min_training_progress', 'is_active']:
                    if field in data:
                        setattr(criteria, field, data[field])
                criteria.save()
                return json_response({'success': True, 'message': '规则更新成功'})
            else:
                criteria = AdmissionCriteria.objects.create(**data)
                return json_response({
                    'success': True,
                    'message': '规则创建成功',
                    'id': criteria.id
                })
        except Exception as e:
            return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET", "POST"])
def api_scholarship_criteria(request, criteria_id=None):
    """管理员配置奖学金发放标准"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    if request.method == 'GET':
        if criteria_id:
            try:
                criteria = IssueCriteria.objects.get(id=criteria_id)
                return json_response({
                    'success': True,
                    'data': serialize_model(criteria, [
                        'id', 'year', 'position_type', 'min_workload_hours', 'base_amount',
                        'bonus_rate', 'deduction_rate'
                    ])
                })
            except IssueCriteria.DoesNotExist:
                return error_response('标准不存在', 404)
        else:
            criteria_list = IssueCriteria.objects.all()
            result = []
            for criteria in criteria_list:
                result.append(serialize_model(criteria, [
                    'id', 'year', 'position_type', 'min_workload_hours', 'base_amount',
                    'bonus_rate', 'deduction_rate'
                ]))
            return json_response({'success': True, 'data': result})
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            if criteria_id:
                criteria = IssueCriteria.objects.get(id=criteria_id)
                for field in ['year', 'position_type', 'min_workload_hours', 'base_amount',
                             'bonus_rate', 'deduction_rate']:
                    if field in data:
                        setattr(criteria, field, data[field])
                criteria.save()
                return json_response({'success': True, 'message': '标准更新成功'})
            else:
                criteria = IssueCriteria.objects.create(**data)
                return json_response({
                    'success': True,
                    'message': '标准创建成功',
                    'id': criteria.id
                })
        except Exception as e:
            return error_response(f'操作失败：{str(e)}')

# 添加api_issue_criteria作为api_scholarship_criteria的别名
api_issue_criteria = api_scholarship_criteria


# ==================== 管理员端 API ====================

@csrf_exempt
@login_required
@require_http_methods(["GET", "POST"])
def api_position_manage(request, position_id=None):
    """管理员发布/编辑/下架岗位信息"""
    # 检查是否是管理员
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    if request.method == 'GET':
        if position_id:
            try:
                pos = Position.objects.select_related('dept', 'supervisor').get(id=position_id)
                return json_response({
                    'success': True,
                    'data': serialize_model(pos, [
                        'id', 'title', 'type', 'dept', 'supervisor',
                        'year', 'total_slots', 'salary_month', 'start_date',
                        'end_date', 'description', 'status'
                    ])
                })
            except Position.DoesNotExist:
                return error_response('岗位不存在', 404)
        else:
            positions = Position.objects.select_related('dept', 'supervisor').all()
            result = []
            for pos in positions:
                result.append(serialize_model(pos, [
                    'id', 'title', 'type', 'dept', 'supervisor',
                    'year', 'total_slots', 'salary_month', 'start_date',
                    'end_date', 'description', 'status'
                ]))
            return json_response({'success': True, 'data': result})
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            if position_id:
                pos = Position.objects.get(id=position_id)
                for field in ['title', 'type', 'year', 'total_slots', 'salary_month',
                             'start_date', 'end_date', 'description', 'status']:
                    if field in data:
                        setattr(pos, field, data[field])
                if 'dept_id' in data:
                    pos.dept_id = data['dept_id']
                if 'supervisor_id' in data:
                    pos.supervisor_id = data['supervisor_id']
                pos.save()
                return json_response({'success': True, 'message': '岗位更新成功'})
            else:
                pos = Position.objects.create(**data)
                return json_response({
                    'success': True,
                    'message': '岗位创建成功',
                    'id': pos.id
                })
        except Exception as e:
            return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_admin_overview(request):
    """管理员查看全流程进度监控"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    # 统计各阶段数量
    pending_applications = Application.objects.filter(status='pending').count()
    approved_applications = Application.objects.filter(status='approved').count()
    rejected_applications = Application.objects.filter(status='rejected').count()
    
    pending_worklogs = WorkLog.objects.filter(supervisor_check=False).count()
    confirmed_worklogs = WorkLog.objects.filter(supervisor_check=True).count()
    
    total_positions = Position.objects.count()
    open_positions = Position.objects.filter(status='open').count()
    
    return json_response({
        'success': True,
        'data': {
            'applications': {
                'pending': pending_applications,
                'approved': approved_applications,
                'rejected': rejected_applications,
            },
            'worklogs': {
                'pending': pending_worklogs,
                'confirmed': confirmed_worklogs,
            },
            'positions': {
                'total': total_positions,
                'open': open_positions,
            }
        }
    })


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_admin_statistics(request):
    """生成年度/季度统计报表"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    year = request.GET.get('year')
    
    # 申请量统计
    applications_qs = Application.objects.all()
    if year:
        applications_qs = applications_qs.filter(position__year=int(year))
    
    applications_count = applications_qs.count()
    approved_count = applications_qs.filter(status='approved').count()
    approval_rate = (approved_count / applications_count * 100) if applications_count > 0 else 0
    
    # 各岗位工作量分布
    workloads_qs = Workload.objects.all()
    if year:
        workloads_qs = workloads_qs.filter(year_start__year=int(year))
    
    position_workloads = {}
    for wl in workloads_qs.select_related('assignment', 'assignment__position'):
        pos_title = wl.assignment.position.title
        if pos_title not in position_workloads:
            position_workloads[pos_title] = {'hours': 0, 'adjusted_hours': 0}
        position_workloads[pos_title]['hours'] += wl.hours
        position_workloads[pos_title]['adjusted_hours'] += float(wl.adjusted_hours)
    
    # 奖学金发放统计（支持补发扣发）
    scholarships_qs = Scholarship.objects.all()
    if year:
        scholarships_qs = scholarships_qs.filter(year=int(year))
    
    total_scholarship = scholarships_qs.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # 按奖学金类型统计
    scholarship_stats = {
        'regular': 0,  # 正常发放
        'supplement': 0,  # 补发
        'deduction': 0,  # 扣发
    }
    
    for scholarship_type in scholarship_stats.keys():
        type_amount = scholarships_qs.filter(scholarship_type=scholarship_type).aggregate(Sum('amount'))['amount__sum'] or 0
        scholarship_stats[scholarship_type] = float(type_amount)
    
    return json_response({
        'success': True,
        'data': {
            'year': int(year) if year else None,
            'applications': {
                'total': applications_count,
                'approved': approved_count,
                'approval_rate': round(approval_rate, 2),
            },
            'position_workloads': position_workloads,
            'scholarship_stats': {
                'total': float(total_scholarship),
                'by_type': scholarship_stats,
            },
        }
    })


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_workload_generate(request):
    """管理员/教师生成年度工作量统计"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
        
    try:
        data = json.loads(request.body)
        assignment_id = data.get('assignment_id')
        year_start = data.get('year_start')  # 格式：'2024-07-01'
        year_end = data.get('year_end')  # 格式：'2025-06-30'
        
        if not all([assignment_id, year_start, year_end]):
            return error_response('缺少必填字段：assignment_id, year_start, year_end')
        
        assignment = Assignment.objects.get(assignment_id=assignment_id)
        
        # 统计该时间段内已确认的工作日志
        worklogs = WorkLog.objects.filter(
            assignment=assignment,
            work_date__gte=year_start,
            work_date__lte=year_end,
            supervisor_check=True
        )
        
        total_hours = sum(float(wl.actual_hours) for wl in worklogs)
        
        # 创建或更新工作量记录
        workload, created = Workload.objects.update_or_create(
            assignment=assignment,
            year_start=year_start,
            year_end=year_end,
            defaults={
                'hours': int(total_hours),
                'adjusted_hours': Decimal(str(total_hours)),  # 简化：实际工时=加权工时
            }
        )
        
        return json_response({
            'success': True,
            'message': '工作量统计生成成功',
            'workload_id': workload.workload_id,
            'hours': workload.hours,
            'adjusted_hours': float(workload.adjusted_hours),
        })
    except Assignment.DoesNotExist:
        return error_response('录取记录不存在', 404)
    except Exception as e:
        return error_response(f'生成失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_scholarship_create(request):
    """创建奖学金发放记录"""
    if not request.user.is_staff:
        return error_response('无权访问', 403)
    
    try:
        data = json.loads(request.body)
        student_id = data.get('student_id')
        year = data.get('year')
        amount = data.get('amount')
        base_workload_id = data.get('base_workload_id')
        reason = data.get('reason', '')
        scholarship_type = data.get('scholarship_type', 'regular')
        
        if not all([student_id, year, amount]):
            return error_response('缺少必填字段：student_id, year, amount')
        
        student = Student.objects.get(student_id=student_id)
        
        # 应用奖学金发放标准规则验证学生是否符合条件
        # 1. 获取当前年份的奖学金发放标准
        issue_criteria = IssueCriteria.objects.filter(
            year=year,
            is_active=True
        ).order_by('-created_at').first()
        
        if issue_criteria:
            # 验证学生是否符合奖学金发放标准
            # 检查是否有基础工作量
            if base_workload_id:
                try:
                    workload = Workload.objects.get(workload_id=base_workload_id, student=student)
                    
                    # 检查最低工作量要求
                    if workload.total_workload < issue_criteria.min_workload:
                        return error_response(
                            f'工作量未达到最低要求（需达到{issue_criteria.min_workload}小时，当前工作量：{workload.total_workload}小时）', 
                            400
                        )
                    
                except Workload.DoesNotExist:
                    return error_response('未找到对应的工作量记录', 404)
            else:
                # 如果没有指定基础工作量，检查是否有符合条件的工作量记录
                recent_workloads = Workload.objects.filter(
                    student=student,
                    year=year
                ).order_by('-created_at')
                
                if not recent_workloads.exists():
                    return error_response('该学生在当前学年没有工作量记录', 400)
                
                # 检查最近的工作量是否符合最低要求
                latest_workload = recent_workloads.first()
                if latest_workload.total_workload < issue_criteria.min_workload:
                    return error_response(
                        f'工作量未达到最低要求（需达到{issue_criteria.min_workload}小时，当前工作量：{latest_workload.total_workload}小时）', 
                        400
                    )
                
                # 设置基础工作量ID为最近的符合条件的工作量
                base_workload_id = latest_workload.workload_id
        
        # 根据奖学金发放标准计算实际发放金额
        calculated_amount = Decimal(str(amount))
        if issue_criteria:
            # 1. 应用基础金额规则
            if issue_criteria.base_amount > 0:
                calculated_amount = issue_criteria.base_amount
            
            # 2. 应用奖励系数规则（如果有工作量记录）
            if base_workload_id:
                try:
                    workload = Workload.objects.get(workload_id=base_workload_id)
                    
                    # 如果工作量超过基础要求，应用奖励系数
                    if workload.total_workload > issue_criteria.min_workload and issue_criteria.reward_coefficient > 0:
                        extra_workload = workload.total_workload - issue_criteria.min_workload
                        reward_amount = extra_workload * issue_criteria.reward_coefficient
                        calculated_amount += Decimal(str(reward_amount))
                    
                    # 如果工作量不足，应用扣除系数
                    if workload.total_workload < issue_criteria.min_workload and issue_criteria.deduction_coefficient > 0:
                        deficit_workload = issue_criteria.min_workload - workload.total_workload
                        deduction_amount = deficit_workload * issue_criteria.deduction_coefficient
                        calculated_amount = max(0, calculated_amount - Decimal(str(deduction_amount)))
                except Workload.DoesNotExist:
                    pass
        
        scholarship = Scholarship.objects.create(
            student=student,
            year=year,
            amount=calculated_amount,
            base_workload_id=base_workload_id,
            reason=reason,
            scholarship_type=scholarship_type
        )
        
        return json_response({
            'success': True,
            'message': '奖学金记录创建成功',
            'scholarship_id': scholarship.scholarship_id,
            'calculated_amount': float(calculated_amount),
            'original_amount': float(Decimal(str(amount)))
        })
    except Student.DoesNotExist:
        return error_response('学生不存在', 404)
    except Exception as e:
        return error_response(f'创建失败：{str(e)}')


# ==================== 系统通知 API ====================

@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_notifications_list(request):
    """获取用户的通知列表"""
    try:
        notifications = Notification.objects.filter(user=request.user)
        result = []
        for notification in notifications:
            result.append({
                'notification_id': notification.notification_id,
                'title': notification.title,
                'content': notification.content,
                'notification_type': notification.notification_type,
                'notification_type_display': notification.get_notification_type_display(),
                'is_read': notification.is_read,
                'created_at': notification.created_at.isoformat(),
                'related_object_id': notification.related_object_id,
                'related_object_type': notification.related_object_type
            })
        
        return json_response({
            'success': True,
            'count': len(result),
            'data': result
        })
    except Exception as e:
        return error_response(f'获取通知失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_notification_read(request, notification_id):
    """标记通知为已读"""
    try:
        notification = Notification.objects.get(notification_id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        return json_response({'success': True, 'message': '通知已标记为已读'})
    except Notification.DoesNotExist:
        return error_response('通知不存在', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_notification_delete(request, notification_id):
    """删除通知"""
    try:
        notification = Notification.objects.get(notification_id=notification_id, user=request.user)
        notification.delete()
        return json_response({'success': True, 'message': '通知已删除'})
    except Notification.DoesNotExist:
        return error_response('通知不存在', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_notifications_read_all(request):
    """标记所有通知为已读"""
    try:
        notifications = Notification.objects.filter(user=request.user, is_read=False)
        notifications.update(is_read=True)
        return json_response({'success': True, 'message': '所有通知已标记为已读'})
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


# ==================== 公示记录 API ====================

@csrf_exempt
@login_required
@require_http_methods(["GET", "POST"])
def api_publicities(request, publicity_id=None):
    """公示记录管理：创建/查询"""
    try:
        if request.method == "GET":
            # 查询公示列表或详情
            if publicity_id:
                # 获取单个公示详情
                publicity = Publicity.objects.get(publicity_id=publicity_id)
                # 获取该公示的异议记录
                objections = Objection.objects.filter(publicity=publicity)
                objection_list = []
                for obj in objections:
                    objection_list.append({
                        'objection_id': obj.objection_id,
                        'content': obj.content,
                        'status': obj.status,
                        'status_display': obj.get_status_display(),
                        'response': obj.response,
                        'created_at': obj.created_at.isoformat(),
                        'responded_at': obj.responded_at.isoformat() if obj.responded_at else None,
                        'student': {
                            'student_id': obj.student.student_id,
                            'name': obj.student.name
                        } if obj.student else None
                    })
                
                return json_response({
                    'success': True,
                    'data': {
                        'publicity_id': publicity.publicity_id,
                        'title': publicity.title,
                        'content': publicity.content,
                        'publicity_type': publicity.publicity_type,
                        'publicity_type_display': publicity.get_publicity_type_display(),
                        'start_date': publicity.start_date.isoformat(),
                        'end_date': publicity.end_date.isoformat(),
                        'is_active': publicity.is_active,
                        'created_at': publicity.created_at.isoformat(),
                        'objections': objection_list
                    }
                })
            else:
                # 获取公示列表
                publicities = Publicity.objects.filter(is_active=True)
                result = []
                for pub in publicities:
                    result.append({
                        'publicity_id': pub.publicity_id,
                        'title': pub.title,
                        'content': pub.content,
                        'publicity_type': pub.publicity_type,
                        'publicity_type_display': pub.get_publicity_type_display(),
                        'start_date': pub.start_date.isoformat(),
                        'end_date': pub.end_date.isoformat(),
                        'is_active': pub.is_active,
                        'created_at': pub.created_at.isoformat()
                    })
                return json_response({
                    'success': True,
                    'count': len(result),
                    'data': result
                })
        
        elif request.method == "POST":
            # 创建公示记录（仅管理员）
            if not request.user.is_staff:
                return error_response('无权访问', 403)
            
            data = json.loads(request.body)
            title = data.get('title')
            content = data.get('content')
            publicity_type = data.get('publicity_type')
            start_date = data.get('start_date')
            end_date = data.get('end_date')
            
            if not all([title, content, publicity_type, start_date, end_date]):
                return error_response('缺少必填字段')
            
            admin_user = AdminUser.objects.get(user=request.user)
            
            publicity = Publicity.objects.create(
                title=title,
                content=content,
                publicity_type=publicity_type,
                start_date=date.fromisoformat(start_date),
                end_date=date.fromisoformat(end_date),
                created_by=admin_user
            )
            
            return json_response({
                'success': True,
                'message': '公示创建成功',
                'publicity_id': publicity.publicity_id
            })
    except Publicity.DoesNotExist:
        return error_response('公示不存在', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_objection_create(request, publicity_id):
    """学生提交公示异议"""
    try:
        publicity = Publicity.objects.get(publicity_id=publicity_id)
        student = Student.objects.get(user=request.user)
        
        data = json.loads(request.body)
        content = data.get('content')
        
        if not content:
            return error_response('异议内容不能为空')
        
        objection = Objection.objects.create(
            publicity=publicity,
            student=student,
            content=content
        )
        
        return json_response({
            'success': True,
            'message': '异议提交成功',
            'objection_id': objection.objection_id
        })
    except Publicity.DoesNotExist:
        return error_response('公示不存在', 404)
    except Student.DoesNotExist:
        return error_response('学生信息不存在', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_admin_objections_list(request):
    """管理员查看异议列表"""
    try:
        if not request.user.is_staff:
            return error_response('无权访问', 403)
        
        status = request.GET.get('status')
        queryset = Objection.objects.select_related('publicity', 'student').order_by('-created_at')
        
        if status:
            queryset = queryset.filter(status=status)
        
        objections = []
        for obj in queryset:
            objections.append({
                'objection_id': obj.objection_id,
                'publicity': {
                    'publicity_id': obj.publicity.publicity_id,
                    'title': obj.publicity.title,
                    'publicity_type': obj.publicity.publicity_type
                },
                'student': {
                    'student_id': obj.student.student_id,
                    'name': obj.student.name,
                    'student_no': obj.student.student_no
                },
                'content': obj.content,
                'status': obj.status,
                'status_display': obj.get_status_display(),
                'created_at': obj.created_at.isoformat(),
                'response': obj.response,
                'responded_at': obj.responded_at.isoformat() if obj.responded_at else None
            })
        
        return json_response({
            'success': True,
            'count': len(objections),
            'data': objections
        })
    except Exception as e:
        return error_response(f'获取异议列表失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_objection_respond(request, objection_id):
    """管理员处理异议"""
    try:
        if not request.user.is_staff:
            return error_response('无权访问', 403)
        
        objection = Objection.objects.get(objection_id=objection_id)
        
        data = json.loads(request.body)
        response = data.get('response')
        status = data.get('status', 'handled')
        
        if not response:
            return error_response('处理意见不能为空')
        
        objection.response = response
        objection.status = status
        objection.responded_at = datetime.now()
        objection.save()
        
        # 创建通知给提出异议的学生
        Notification.objects.create(
            student=objection.student,
            title='异议处理结果通知',
            content=f'您对"{objection.publicity.title}"的异议已处理，请查看详情。',
            notification_type='objection_response'
        )
        
        return json_response({
            'success': True,
            'message': '异议处理完成'
        })
    except Objection.DoesNotExist:
        return error_response('异议记录不存在', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_publicity_deactivate(request, publicity_id):
    """管理员结束公示"""
    try:
        if not request.user.is_staff:
            return error_response('无权访问', 403)
        
        publicity = Publicity.objects.get(publicity_id=publicity_id)
        publicity.is_active = False
        publicity.save()
        
        return json_response({
            'success': True,
            'message': '公示已结束'
        })
    except Publicity.DoesNotExist:
        return error_response('公示不存在', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@require_http_methods(["GET"])
def api_publicity_list(request):
    """查看公示列表（所有用户都能访问）"""
    try:
        # 获取所有激活的公示
        publicities = Publicity.objects.filter(is_active=True).order_by('-start_date')
        
        result = []
        for pub in publicities:
            result.append({
                'publicity_id': pub.publicity_id,
                'title': pub.title,
                'content': pub.content,
                'publicity_type': pub.publicity_type,
                'publicity_type_display': pub.get_publicity_type_display(),
                'start_date': pub.start_date.isoformat(),
                'end_date': pub.end_date.isoformat(),
                'created_at': pub.created_at.isoformat(),
                'created_by': pub.created_by.name if pub.created_by else None,
                'is_active': pub.is_active
            })
        
        return json_response({
            'success': True,
            'count': len(result),
            'data': result
        })
    except Exception as e:
        return error_response(f'获取公示列表失败：{str(e)}')


@csrf_exempt
@require_http_methods(["GET"])
def api_publicity_detail(request, publicity_id):
    """查看公示详情（所有用户都能访问）"""
    try:
        pub = Publicity.objects.get(publicity_id=publicity_id)
        
        return json_response({
            'success': True,
            'data': {
                'publicity_id': pub.publicity_id,
                'title': pub.title,
                'content': pub.content,
                'publicity_type': pub.publicity_type,
                'publicity_type_display': pub.get_publicity_type_display(),
                'start_date': pub.start_date.isoformat(),
                'end_date': pub.end_date.isoformat(),
                'created_at': pub.created_at.isoformat(),
                'created_by': pub.created_by.name if pub.created_by else None,
                'is_active': pub.is_active
            }
        })
    except Publicity.DoesNotExist:
        return error_response('公示不存在', 404)
    except Exception as e:
        return error_response(f'获取公示详情失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_notifications_list(request):
    """查看系统通知（学生端）"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return error_response('未找到学生信息', 404)
    
    queryset = Notification.objects.filter(student=student).order_by('-created_at')
    
    notifications = []
    for note in queryset:
        notifications.append({
            'notification_id': note.notification_id,
            'title': note.title,
            'content': note.content,
            'notification_type': note.notification_type,
            'created_at': note.created_at.isoformat(),
            'is_read': note.is_read,
            'read_at': note.read_at.isoformat() if note.read_at else None
        })
    
    return json_response({
        'success': True,
        'count': len(notifications),
        'data': notifications
    })


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_notification_read(request, notification_id):
    """标记通知为已读（学生端）"""
    try:
        student = Student.objects.get(user=request.user)
        notification = Notification.objects.get(notification_id=notification_id, student=student)
        
        notification.is_read = True
        notification.read_at = datetime.now()
        notification.save()
        
        return json_response({
            'success': True,
            'message': '通知已标记为已读'
        })
    except (Student.DoesNotExist, Notification.DoesNotExist):
        return error_response('未找到通知信息', 404)
    except Exception as e:
        return error_response(f'操作失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_workload_report(request):
    """工作量统计报表（管理员）"""
    try:
        if not request.user.is_staff:
            return error_response('无权访问', 403)
        
        # 获取筛选参数
        academic_year = request.GET.get('academic_year')
        department_id = request.GET.get('department_id')
        position_type = request.GET.get('position_type')
        teacher_id = request.GET.get('teacher_id')
        
        # 构建查询集
        queryset = Workload.objects.select_related('assignment', 'assignment__student', 'assignment__position', 'assignment__position__dept')
        
        # 应用筛选条件
        if academic_year:
            # 根据学年计算日期范围（学年为2024表示2024-07-01至2025-06-30）
            year = int(academic_year)
            queryset = queryset.filter(
                year_start__year=year,
                year_end__year=year+1
            )
        if department_id:
            queryset = queryset.filter(assignment__position__dept_id=department_id)
        if position_type:
            queryset = queryset.filter(assignment__position__type=position_type)
        if teacher_id:
            queryset = queryset.filter(assignment__position__supervisor_id=teacher_id)
        
        # 计算汇总统计
        summary = queryset.aggregate(
            total_students=Count('assignment__student', distinct=True),
            total_hours=Sum('hours'),
            total_weighted_hours=Sum('adjusted_hours'),
            avg_rating=Avg('evaluation_score')
        )
        
        # 按部门统计
        department_stats = queryset.values('assignment__position__dept_id', 'assignment__position__dept__name')
        department_stats = department_stats.annotate(
            student_count=Count('assignment__student', distinct=True),
            total_hours=Sum('hours'),
            total_weighted_hours=Sum('adjusted_hours')
        ).order_by('assignment__position__dept__name')
        
        # 按岗位类型统计
        position_type_stats = queryset.values('assignment__position__type')
        position_type_stats = position_type_stats.annotate(
            student_count=Count('assignment__student', distinct=True),
            total_hours=Sum('hours'),
            total_weighted_hours=Sum('adjusted_hours')
        ).order_by('assignment__position__type')
        
        # 生成详细列表
        details = []
        for workload in queryset:
            # 初始化默认值
            student_info = {
                'student_id': None,
                'name': None,
                'student_no': None,
                'department': {
                    'department_id': None,
                    'name': None
                }
            }
            
            position_info = {
                'position_id': None,
                'title': None,
                'position_type': None,
                'teacher': {
                    'teacher_id': None,
                    'name': None
                }
            }
            
            # 获取学年信息，处理可能的空值
            academic_year = None
            if hasattr(workload, 'year_start') and workload.year_start:
                academic_year = workload.year_start.year
            
            # 获取创建时间，处理可能的空值
            created_at = None
            if hasattr(workload, 'recorded_at') and workload.recorded_at:
                created_at = workload.recorded_at.isoformat()
            
            # 填充学生和部门信息
            if hasattr(workload, 'assignment') and workload.assignment:
                assignment = workload.assignment
                
                # 填充学生信息
                if hasattr(assignment, 'student') and assignment.student:
                    student_info['student_id'] = assignment.student.id
                    student_info['name'] = assignment.student.name
                    student_info['student_no'] = assignment.student.student_no
                
                # 填充岗位和部门信息
                if hasattr(assignment, 'position') and assignment.position:
                    position = assignment.position
                    position_info['position_id'] = position.id
                    position_info['title'] = position.title
                    position_info['position_type'] = position.type
                    
                    # 填充教师信息
                    if hasattr(position, 'supervisor') and position.supervisor:
                        position_info['teacher']['teacher_id'] = position.supervisor.id
                        position_info['teacher']['name'] = position.supervisor.name
                    
                    # 填充部门信息
                    if hasattr(position, 'dept') and position.dept:
                        student_info['department']['department_id'] = position.dept.id
                        student_info['department']['name'] = position.dept.name
            
            details.append({
                'workload_id': workload.id,
                'academic_year': academic_year,
                'student': student_info,
                'position': position_info,
                'actual_hours': workload.hours,
                'weighted_hours': workload.adjusted_hours,
                'teacher_rating': workload.evaluation_score,
                'created_at': created_at
            })
        
        return json_response({
            'success': True,
            'summary': summary,
            'department_stats': list(department_stats),
            'position_type_stats': list(position_type_stats),
            'details': details,
            'count': len(details)
        })
    except Exception as e:
        return error_response(f'生成工作量报表失败：{str(e)}')


@csrf_exempt
@login_required
@require_http_methods(["GET"])
def api_scholarship_report(request):
    """奖学金发放报表（管理员）"""
    try:
        if not request.user.is_staff:
            return error_response('无权访问', 403)
        
        # 获取筛选参数
        academic_year = request.GET.get('academic_year')
        department_id = request.GET.get('department_id')
        scholarship_type = request.GET.get('scholarship_type')
        
        # 构建查询集
        queryset = Scholarship.objects.select_related('student', 'base_workload', 'base_workload__assignment', 'base_workload__assignment__position', 'base_workload__assignment__position__dept')
        
        # 应用筛选条件
        if academic_year:
            queryset = queryset.filter(year=academic_year)
        if department_id:
            queryset = queryset.filter(base_workload__assignment__position__dept_id=department_id)
        if scholarship_type:
            queryset = queryset.filter(scholarship_type=scholarship_type)
        
        # 计算汇总统计
        summary = queryset.aggregate(
            total_students=Count('student', distinct=True),
            total_amount=Sum('amount'),
            avg_amount=Avg('amount')
        )
        
        # 按部门统计
        department_stats = queryset.values('base_workload__assignment__position__dept_id', 'base_workload__assignment__position__dept__name')
        department_stats = department_stats.annotate(
            student_count=Count('student', distinct=True),
            total_amount=Sum('amount')
        ).order_by('base_workload__assignment__position__dept__name')
        
        # 按奖学金类型统计
        type_stats = queryset.values('scholarship_type')
        type_stats = type_stats.annotate(
            student_count=Count('student', distinct=True),
            total_amount=Sum('amount')
        ).order_by('scholarship_type')
        
        # 生成详细列表
        details = []
        for scholarship in queryset:
            # 初始化部门信息
            department_info = {
                'department_id': None,
                'name': None
            }
            
            # 初始化岗位信息
            position_info = {
                'position_id': None,
                'title': None,
                'position_type': None
            }
            
            # 初始化工作量信息
            workload_info = {
                'actual_hours': None,
                'weighted_hours': None,
                'teacher_rating': None
            }
            
            # 填充部门、岗位和工作量信息（如果base_workload存在）
            if scholarship.base_workload:
                workload_info['actual_hours'] = scholarship.base_workload.hours
                workload_info['weighted_hours'] = scholarship.base_workload.adjusted_hours
                workload_info['teacher_rating'] = scholarship.base_workload.evaluation_score
                
                if scholarship.base_workload.assignment:
                    if scholarship.base_workload.assignment.position:
                        position_info['position_id'] = scholarship.base_workload.assignment.position.id
                        position_info['title'] = scholarship.base_workload.assignment.position.title
                        position_info['position_type'] = scholarship.base_workload.assignment.position.type
                        
                        if scholarship.base_workload.assignment.position.dept:
                            department_info['department_id'] = scholarship.base_workload.assignment.position.dept.id
                            department_info['name'] = scholarship.base_workload.assignment.position.dept.name
            
            details.append({
                'scholarship_id': scholarship.id,
                'academic_year': scholarship.year,
                'student': {
                    'student_id': scholarship.student.id,
                    'name': scholarship.student.name,
                    'student_no': scholarship.student.student_no,
                    'department': department_info
                },
                'position': position_info,
                'workload': workload_info,
                'scholarship_type': scholarship.scholarship_type,
                'amount': scholarship.amount,
                'issue_date': scholarship.issue_date.isoformat() if scholarship.issue_date else None
            })
        
        return json_response({
            'success': True,
            'summary': summary,
            'department_stats': list(department_stats),
            'type_stats': list(type_stats),
            'details': details,
            'count': len(details)
        })
    except Exception as e:
        return error_response(f'生成奖学金报表失败：{str(e)}')


