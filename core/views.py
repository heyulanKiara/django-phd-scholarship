from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy

from .forms import ApplicationForm, StudentProfileForm, StudentRegisterForm
from .models import Application, Position, Student


def home(request):
    return render(request, 'core/home.html')


class StudentLoginView(LoginView):
    template_name = 'core/login.html'


class StudentLogoutView(LogoutView):
    next_page = reverse_lazy('core:home')


def student_register(request):
    """学生注册：创建账号并填写基本信息。"""
    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('core:student_profile')
    else:
        form = StudentRegisterForm()
    return render(request, 'core/student_register.html', {'form': form})


@login_required
def student_profile(request):
    """学生个人信息查看 / 编辑。"""
    profile = get_object_or_404(Student, user=request.user)
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('core:student_profile')
    else:
        form = StudentProfileForm(instance=profile)
    return render(request, 'core/student_profile.html', {'form': form})


def position_list(request):
    """简化的岗位列表（无需登录）。"""
    positions = Position.objects.all()
    return render(request, 'core/position_list.html', {'positions': positions})


@login_required
def apply_position(request):
    """学生提交岗位申请并上传证明材料。"""
    profile = get_object_or_404(Student, user=request.user)
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.student = profile
            application.save()
            return redirect('core:my_applications')
    else:
        form = ApplicationForm()
    return render(request, 'core/apply_position.html', {'form': form})


@login_required
def my_applications(request):
    """当前登录学生查看自己的申请列表和状态。"""
    profile = get_object_or_404(Student, user=request.user)
    applications = Application.objects.filter(student=profile)
    return render(request, 'core/my_applications.html', {'applications': applications})



