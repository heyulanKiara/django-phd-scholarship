from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Application, Student


class StudentRegisterForm(UserCreationForm):
    """学生注册表单：创建 User + Student。"""

    student_no = forms.CharField(label='学号', max_length=32)
    name = forms.CharField(label='姓名', max_length=80)
    program = forms.CharField(label='培养专业', max_length=120, required=False)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2', 'student_no', 'name', 'program']

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Student.objects.create(
                user=user,
                student_no=self.cleaned_data['student_no'],
                name=self.cleaned_data['name'],
                program=self.cleaned_data.get('program', ''),
            )
        return user


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_no', 'name', 'program', 'phone', 'email', 'bank_account']


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['student', 'position', 'apply_reason', 'transcript', 'cv', 'certificate', 'other_materials', 'status']



