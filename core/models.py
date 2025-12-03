"""
信息管理系博士生岗位奖学金管理系统 - 数据模型
根据 table.txt 中的表结构设计
"""
from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Department(models.Model):
    """部门表"""
    id = models.AutoField(primary_key=True)
    name = models.CharField('部门名称', max_length=120, unique=True)
    code = models.CharField('部门代码', max_length=32, unique=True, blank=True)
    parent_id = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children', db_column='parent_id')

    class Meta:
        db_table = 'departments'
        verbose_name = '部门'
        verbose_name_plural = '部门'

    def __str__(self):
        return self.name


class AdminUser(models.Model):
    """系统管理员表"""
    ROLE_SUPER = 'super'
    ROLE_DEPT_ADMIN = 'dept_admin'
    ROLE_CHOICES = [
        (ROLE_SUPER, '超级管理员'),
        (ROLE_DEPT_ADMIN, '部门管理员'),
    ]

    id = models.AutoField(primary_key=True)
    username = models.CharField('登录账号', max_length=64, unique=True)
    role = models.CharField('权限角色', max_length=16, choices=ROLE_CHOICES, default=ROLE_DEPT_ADMIN)

    class Meta:
        db_table = 'admins'
        verbose_name = '系统管理员'
        verbose_name_plural = '系统管理员'

    def __str__(self):
        return f'{self.username}({self.get_role_display()})'





class Student(models.Model):
    """博士生表"""
    GENDER_M = 'M'
    GENDER_F = 'F'
    GENDER_O = 'O'
    GENDER_CHOICES = [
        (GENDER_M, '男'),
        (GENDER_F, '女'),
        (GENDER_O, '其他'),
    ]

    WAGE_Y = 'Y'
    WAGE_N = 'N'
    WAGE_CHOICES = [
        (WAGE_Y, '有工资'),
        (WAGE_N, '无工资'),
    ]

    STATUS_ENROLLED = 'enrolled'
    STATUS_SUSPENDED = 'suspended'
    STATUS_GRADUATED = 'graduated'
    STATUS_LEFT = 'left'
    STATUS_CHOICES = [
        (STATUS_ENROLLED, '在读'),
        (STATUS_SUSPENDED, '休学'),
        (STATUS_GRADUATED, '已毕业'),
        (STATUS_LEFT, '已离校'),
    ]

    CULTIVATION_PHASE_ONE = 'phase1'
    CULTIVATION_PHASE_TWO = 'phase2'
    CULTIVATION_PHASE_THREE = 'phase3'
    CULTIVATION_PHASE_CHOICES = [
        (CULTIVATION_PHASE_ONE, '第一阶段'),
        (CULTIVATION_PHASE_TWO, '第二阶段'),
        (CULTIVATION_PHASE_THREE, '第三阶段'),
    ]

    DEGREE_TYPE_ACADEMIC = 'academic'  # 学术学位
    DEGREE_TYPE_PROFESSIONAL = 'professional'  # 专业学位
    DEGREE_TYPE_CHOICES = [
        (DEGREE_TYPE_ACADEMIC, '学术学位'),
        (DEGREE_TYPE_PROFESSIONAL, '专业学位'),
    ]

    id = models.AutoField(primary_key=True)
    student_no = models.CharField('学号', max_length=32, unique=True)
    name = models.CharField('姓名', max_length=80)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES, default=GENDER_O)
    enrollment_year = models.IntegerField('入学年份', null=True, blank=True)
    program = models.CharField('培养专业', max_length=120, blank=True)
    wage = models.CharField('是否有工资', max_length=1, choices=WAGE_CHOICES, blank=True)
    phone = models.CharField('联系方式', max_length=30, blank=True)
    email = models.CharField('邮箱', max_length=120, blank=True)
    bank_account = models.CharField('银行卡号', max_length=64, blank=True)
    is_fulltime = models.BooleanField('是否全日制', default=True)
    status = models.CharField('学籍状态', max_length=16, choices=STATUS_CHOICES, default=STATUS_ENROLLED)
    has_job = models.BooleanField('是否已有工作岗位', default=False)
    cultivation_phase = models.CharField('培养阶段', max_length=16, choices=CULTIVATION_PHASE_CHOICES, null=True, blank=True)
    
    # 身份审核相关字段
    degree_type = models.CharField('学位类型', max_length=16, choices=DEGREE_TYPE_CHOICES, null=True, blank=True)
    archive_transferred = models.BooleanField('档案是否转入', default=False)
    identity_verified = models.BooleanField('身份是否审核通过', default=False)
    verify_date = models.DateTimeField('审核日期', null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_students')

    class Meta:
        db_table = 'students'
        verbose_name = '博士生'
        verbose_name_plural = '博士生'

    def __str__(self):
        return f'{self.name}({self.student_no})'


class Position(models.Model):
    """岗位表"""
    TYPE_TA = 'TA'
    TYPE_RA = 'RA'
    TYPE_OTHER = 'OTHER'
    TYPE_CHOICES = [
        (TYPE_TA, '助教'),
        (TYPE_RA, '助研'),
        (TYPE_OTHER, '其他'),
    ]

    STATUS_OPEN = 'open'
    STATUS_CLOSED = 'closed'
    STATUS_COMPLETED = 'completed'
    STATUS_CHOICES = [
        (STATUS_OPEN, '开放'),
        (STATUS_CLOSED, '已关闭'),
        (STATUS_COMPLETED, '已完成'),
    ]

    id = models.AutoField(primary_key=True)
    title = models.CharField('岗位名称', max_length=120)
    type = models.CharField('岗位类型', max_length=16, choices=TYPE_CHOICES)
    dept = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='positions')
    year = models.IntegerField('岗位所属学年')
    total_slots = models.IntegerField('岗位名额')
    salary_month = models.DecimalField('月薪/奖学金基准', max_digits=10, decimal_places=2, default=0)
    workload = models.IntegerField('岗位工作量', default=0, help_text='学生成功申请该岗位后自动获得的工作量')
    start_date = models.DateField('开始日期', null=True, blank=True)
    end_date = models.DateField('结束日期', null=True, blank=True)
    description = models.TextField('岗位描述', blank=True)
    status = models.CharField('岗位状态', max_length=16, choices=STATUS_CHOICES, default=STATUS_OPEN)

    class Meta:
        db_table = 'positions'
        verbose_name = '岗位'
        verbose_name_plural = '岗位'

    def __str__(self):
        return f'{self.title}({self.year})'


class Application(models.Model):
    """岗位申请表"""
    APPLY_TYPE_APPLY = 'apply'
    APPLY_TYPE_QUIT = 'quit'
    APPLY_TYPE_CHOICES = [
        (APPLY_TYPE_APPLY, '申请'),
        (APPLY_TYPE_QUIT, '辞退'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_WITHDRAWN = 'withdrawn'
    STATUS_ACCEPTED = 'accepted'  # 已录取
    STATUS_ENROLLED = 'enrolled'  # 已注册
    STATUS_CHOICES = [
        (STATUS_PENDING, '待审核'),
        (STATUS_APPROVED, '已通过'),
        (STATUS_REJECTED, '已拒绝'),
        (STATUS_WITHDRAWN, '已撤回'),
        (STATUS_ACCEPTED, '已录取'),
        (STATUS_ENROLLED, '已注册'),
    ]

    id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='applications')
    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name='applications')
    apply_time = models.DateTimeField('申请时间', auto_now_add=True)
    apply_type = models.CharField('类型', max_length=16, choices=APPLY_TYPE_CHOICES, default=APPLY_TYPE_APPLY)
    apply_reason = models.TextField('申请理由', blank=True)
    status = models.CharField('审核状态', max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    supervisor_preference = models.IntegerField('负责人意愿分', default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    final_score = models.DecimalField('综合评分', max_digits=6, decimal_places=3, null=True, blank=True)
    note = models.TextField('备注', blank=True)
    reject_reason = models.TextField('拒绝理由', blank=True)
    has_communicated = models.BooleanField('是否与老师沟通过', default=False)
    # 分类证明材料文件（上传）
    transcript = models.FileField('成绩单', upload_to='materials/transcripts/%Y/%m/', blank=True, null=True)
    cv = models.FileField('简历', upload_to='materials/cvs/%Y/%m/', blank=True, null=True)
    certificate = models.FileField('证书', upload_to='materials/certificates/%Y/%m/', blank=True, null=True)
    other_materials = models.FileField('其他材料', upload_to='materials/others/%Y/%m/', blank=True, null=True)

    class Meta:
        db_table = 'applications'
        verbose_name = '岗位申请'
        verbose_name_plural = '岗位申请'
        ordering = ['-apply_time']

    def __str__(self):
        return f'{self.student.name} -> {self.position.title}'


class Assignment(models.Model):
    """录取记录表（从申请生成）"""
    STATUS_ACTIVE = 'active'
    STATUS_FINISHED = 'finished'
    STATUS_TERMINATED = 'terminated'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, '进行中'),
        (STATUS_FINISHED, '已完成'),
        (STATUS_TERMINATED, '已终止'),
    ]

    id = models.AutoField(primary_key=True)
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='assignment')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='assignments')
    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name='assignments')
    start_date = models.DateField('开始日期', null=True, blank=True)
    end_date = models.DateField('结束日期', null=True, blank=True)
    status = models.CharField('状态', max_length=16, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'assignments'
        verbose_name = '录取记录'
        verbose_name_plural = '录取记录'

    def __str__(self):
        return f'{self.student.name} - {self.position.title}'


class WorkLog(models.Model):
    """日常工作记录表"""
    id = models.AutoField(primary_key=True)
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='worklogs')
    work_date = models.DateField('工作日期')
    actual_hours = models.DecimalField('实际工作时长（小时）', max_digits=5, decimal_places=2)
    work_content = models.TextField('工作内容描述')
    supervisor_check = models.BooleanField('负责教师确认状态', default=False)
    remark = models.TextField('备注', blank=True)

    class Meta:
        db_table = 'worklog'
        verbose_name = '日常工作记录'
        verbose_name_plural = '日常工作记录'
        ordering = ['-work_date']

    def __str__(self):
        return f'{self.assignment.student.name} - {self.work_date}'


class Workload(models.Model):
    """年度工作量记录表"""
    PERIOD_FULL = 'full'  # 全年
    PERIOD_FIRST_SEMESTER = 'first_semester'  # 第一学期
    PERIOD_SECOND_SEMESTER = 'second_semester'  # 第二学期
    PERIOD_CHOICES = [
        (PERIOD_FULL, '全年'),
        (PERIOD_FIRST_SEMESTER, '第一学期'),
        (PERIOD_SECOND_SEMESTER, '第二学期'),
    ]

    id = models.AutoField(primary_key=True)
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='workloads')
    year_start = models.DateField('统计开始日期（7/1）')
    year_end = models.DateField('统计结束日期（次年6/30）')
    period = models.CharField('统计周期', max_length=32, choices=PERIOD_CHOICES, default=PERIOD_FULL)
    hours = models.IntegerField('实际工作小时', default=0)
    adjusted_hours = models.DecimalField('加权工时', max_digits=7, decimal_places=2, default=0)
    evaluation_score = models.DecimalField('教师评分', max_digits=5, decimal_places=2, null=True, blank=True)
    supervisor_comment = models.TextField('教师评价', blank=True)
    recorded_at = models.DateTimeField('记录时间', auto_now_add=True)
    remark = models.TextField('备注', blank=True)

    class Meta:
        db_table = 'workloads'
        verbose_name = '年度工作量记录'
        verbose_name_plural = '年度工作量记录'
        unique_together = [['assignment', 'year_start', 'year_end', 'period']]

    def __str__(self):
        return f'{self.assignment.student.name} - {self.year_start.year} - {self.get_period_display()}'


class Scholarship(models.Model):
    """奖学金发放表"""
    TYPE_NORMAL = 'normal'  # 正常发放
    TYPE_SUPPLEMENT = 'supplement'  # 补发
    TYPE_DEDUCTION = 'deduction'  # 扣发
    TYPE_CHOICES = [
        (TYPE_NORMAL, '正常发放'),
        (TYPE_SUPPLEMENT, '补发'),
        (TYPE_DEDUCTION, '扣发'),
    ]

    id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='scholarships')
    year = models.IntegerField('学年')
    amount = models.DecimalField('发放金额', max_digits=12, decimal_places=2)
    scholarship_type = models.CharField('发放类型', max_length=16, choices=TYPE_CHOICES, default=TYPE_NORMAL)
    base_workload = models.ForeignKey(Workload, on_delete=models.SET_NULL, null=True, blank=True, related_name='scholarships')
    issue_date = models.DateField('发放日期', auto_now_add=True)
    reason = models.TextField('发放原因', blank=True)
    is_notified = models.BooleanField('已通知', default=False)

    class Meta:
        db_table = 'scholarships'
        verbose_name = '奖学金发放'
        verbose_name_plural = '奖学金发放'
        unique_together = [['student', 'year', 'scholarship_type']]

    def __str__(self):
        return f'{self.student.name} - {self.year}年 - {self.amount}元 - {self.get_scholarship_type_display()}'


class AdmissionCriteria(models.Model):
    """录取筛选规则表"""
    id = models.AutoField(primary_key=True)
    year = models.IntegerField('学年')
    position_type = models.CharField('岗位类型', max_length=16, choices=Position.TYPE_CHOICES)
    coursework_weight = models.DecimalField('课程成绩权重', max_digits=5, decimal_places=3, default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    research_weight = models.DecimalField('科研成果权重', max_digits=5, decimal_places=3, default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    training_weight = models.DecimalField('培养环节权重', max_digits=5, decimal_places=3, default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    supervisor_weight = models.DecimalField('负责人意愿权重', max_digits=5, decimal_places=3, default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    minimum_requirements = models.JSONField('最低要求', default=dict, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'admission_criteria'
        verbose_name = '录取筛选规则'
        verbose_name_plural = '录取筛选规则'
        unique_together = [['year', 'position_type']]

    def __str__(self):
        return f'{self.year}年 - {self.get_position_type_display()}录取规则'


class Score(models.Model):
    """学生年度考评表"""
    id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='scores')
    year = models.IntegerField('学年')
    coursework_score = models.DecimalField('课程成绩', max_digits=5, decimal_places=2, null=True, blank=True)
    research_score = models.DecimalField('科研表现', max_digits=5, decimal_places=2, null=True, blank=True)
    attitude_score = models.DecimalField('工作态度', max_digits=5, decimal_places=2, null=True, blank=True)
    extra_info = models.JSONField('附加信息', default=dict, blank=True)

    class Meta:
        db_table = 'scores'
        verbose_name = '学生年度考评'
        verbose_name_plural = '学生年度考评'
        unique_together = [['student', 'year']]

    def __str__(self):
        return f'{self.student.name} - {self.year}年度考评'


class Notification(models.Model):
    """系统通知表"""
    NOTIFICATION_TYPE_SYSTEM = 'system'  # 系统通知
    NOTIFICATION_TYPE_APPLICATION = 'application'  # 申请相关
    NOTIFICATION_TYPE_WORKLOAD = 'workload'  # 工作量相关
    NOTIFICATION_TYPE_SCHOLARSHIP = 'scholarship'  # 奖学金相关
    NOTIFICATION_TYPE_CHOICES = [
        (NOTIFICATION_TYPE_SYSTEM, '系统通知'),
        (NOTIFICATION_TYPE_APPLICATION, '申请通知'),
        (NOTIFICATION_TYPE_WORKLOAD, '工作量通知'),
        (NOTIFICATION_TYPE_SCHOLARSHIP, '奖学金通知'),
    ]

    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField('标题', max_length=255)
    content = models.TextField('内容')
    notification_type = models.CharField('通知类型', max_length=32, choices=NOTIFICATION_TYPE_CHOICES, default=NOTIFICATION_TYPE_SYSTEM)
    is_read = models.BooleanField('是否已读', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    related_object_id = models.IntegerField('关联对象ID', null=True, blank=True)
    related_object_type = models.CharField('关联对象类型', max_length=64, null=True, blank=True)

    class Meta:
        db_table = 'notifications'
        verbose_name = '系统通知'
        verbose_name_plural = '系统通知'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.user.username}'


class FilterRule(models.Model):
    """录取筛选规则表"""
    FIELD_GPA = 'gpa'  # 平均成绩
    FIELD_RESEARCH = 'research'  # 科研表现
    FIELD_ATTITUDE = 'attitude'  # 工作态度
    FIELD_CULTIVATION_PHASE = 'cultivation_phase'  # 培养阶段
    FIELD_ENROLLMENT_YEAR = 'enrollment_year'  # 入学年份
    FIELD_CHOICES = [
        (FIELD_GPA, '平均成绩'),
        (FIELD_RESEARCH, '科研表现'),
        (FIELD_ATTITUDE, '工作态度'),
        (FIELD_CULTIVATION_PHASE, '培养阶段'),
        (FIELD_ENROLLMENT_YEAR, '入学年份'),
    ]

    OPERATOR_GREATER = '>'  # 大于
    OPERATOR_GREATER_EQUAL = '>='  # 大于等于
    OPERATOR_EQUAL = '='  # 等于
    OPERATOR_LESS = '<'  # 小于
    OPERATOR_LESS_EQUAL = '<='  # 小于等于
    OPERATOR_CHOICES = [
        (OPERATOR_GREATER, '大于'),
        (OPERATOR_GREATER_EQUAL, '大于等于'),
        (OPERATOR_EQUAL, '等于'),
        (OPERATOR_LESS, '小于'),
        (OPERATOR_LESS_EQUAL, '小于等于'),
    ]

    id = models.AutoField(primary_key=True)
    position_type = models.CharField('岗位类型', max_length=16, choices=Position.TYPE_CHOICES)
    field = models.CharField('筛选字段', max_length=64, choices=FIELD_CHOICES)
    operator = models.CharField('操作符', max_length=8, choices=OPERATOR_CHOICES)
    value = models.CharField('筛选值', max_length=128)
    is_active = models.BooleanField('是否启用', default=True)
    created_by = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True, related_name='created_rules')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'filter_rules'
        verbose_name = '录取筛选规则'
        verbose_name_plural = '录取筛选规则'

    def __str__(self):
        return f'{self.get_position_type_display()} - {self.get_field_display()} {self.get_operator_display()} {self.value}'


class IssueCriteria(models.Model):
    """奖学金发放标准表"""
    id = models.AutoField(primary_key=True)
    year = models.IntegerField('适用学年')
    position_type = models.CharField('岗位类型', max_length=16, choices=Position.TYPE_CHOICES)
    min_workload_hours = models.IntegerField('最低工作量（小时）', default=0)
    base_amount = models.DecimalField('基础金额', max_digits=12, decimal_places=2)
    bonus_rate = models.DecimalField('奖励系数', max_digits=5, decimal_places=2, default=0)
    deduction_rate = models.DecimalField('扣除系数', max_digits=5, decimal_places=2, default=0)
    created_by = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True, related_name='created_criteria')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'issue_criteria'
        verbose_name = '奖学金发放标准'
        verbose_name_plural = '奖学金发放标准'
        unique_together = [['year', 'position_type']]

    def __str__(self):
        return f'{self.year}年 - {self.get_position_type_display()}发放标准'


class Objection(models.Model):
    """异议处理表"""
    STATUS_PENDING = 'pending'  # 待处理
    STATUS_RESOLVED = 'resolved'  # 已解决
    STATUS_REJECTED = 'rejected'  # 已驳回
    STATUS_CHOICES = [
        (STATUS_PENDING, '待处理'),
        (STATUS_RESOLVED, '已解决'),
        (STATUS_REJECTED, '已驳回'),
    ]

    id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='objections')
    related_object_id = models.IntegerField('关联对象ID')
    related_object_type = models.CharField('关联对象类型', max_length=64)
    reason = models.TextField('异议原因')
    supporting_materials = models.FileField('证明材料', upload_to='objections/%Y/%m/', blank=True, null=True)
    status = models.CharField('处理状态', max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    resolution = models.TextField('处理结果', blank=True)
    handled_by = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='handled_objections')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'objections'
        verbose_name = '异议处理'
        verbose_name_plural = '异议处理'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student.name} - {self.get_status_display()}'


class Publicity(models.Model):
    """公示记录表"""
    PUBLICITY_TYPE_APPLICATION = 'application'  # 申请结果
    PUBLICITY_TYPE_WORKLOAD = 'workload'  # 工作量统计
    PUBLICITY_TYPE_SCHOLARSHIP = 'scholarship'  # 奖学金发放
    PUBLICITY_TYPE_CHOICES = [
        (PUBLICITY_TYPE_APPLICATION, '申请结果公示'),
        (PUBLICITY_TYPE_WORKLOAD, '工作量统计公示'),
        (PUBLICITY_TYPE_SCHOLARSHIP, '奖学金发放公示'),
    ]

    id = models.AutoField(primary_key=True)
    title = models.CharField('公示标题', max_length=255)
    content = models.TextField('公示内容')
    publicity_type = models.CharField('公示类型', max_length=32, choices=PUBLICITY_TYPE_CHOICES)
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    is_active = models.BooleanField('是否有效', default=True)
    created_by = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True, related_name='created_publicities')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'publicities'
        verbose_name = '公示记录'
        verbose_name_plural = '公示记录'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.get_publicity_type_display()}'
