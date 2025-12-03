from django.urls import path

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    # 账号相关
    path('login/', views.StudentLoginView.as_view(), name='login'),
    path('logout/', views.StudentLogoutView.as_view(), name='logout'),
    path('register/', views.student_register, name='student_register'),
    path('profile/', views.student_profile, name='student_profile'),
    # 岗位和申请
    path('positions/', views.position_list, name='position_list'),
    path('apply/', views.apply_position, name='apply_position'),
    path('my-applications/', views.my_applications, name='my_applications'),
]




