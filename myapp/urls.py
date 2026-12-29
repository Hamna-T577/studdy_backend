from myapp import views
from django.urls import path
from django.contrib import admin
from django.conf.urls.static import static
from django.conf import settings
urlpatterns=[
        path('admin/', admin.site.urls),
        path('',views.index),
         path('login1',views.login1),
    path('login_post',views.login_post),
    path('admin_home',views.admin_home),
    path('logout1',views.logout1),
    path('change_password_admin_post',views.change_password_admin_post),
    path('change_password_admin',views.change_password_admin),


    path('forgotpassword',views.forgotpassword),
    path('forgotpasswordbuttonclick',views.forgotpasswordbuttonclick),
    path('otp',views.otp),
    path('otpbuttonclick',views.otpbuttonclick),
    path('forgotpswdpswed',views.forgotpswdpswed),
    path('forgotpswdpswedbuttonclick',views.forgotpswdpswedbuttonclick),
    path('forgotemail', views.forgotemail),
    path('forgotpass', views.forgotpass),
    path('user_register',views.user_register),
    path('user_login',views.user_login),
    path('view_profile',views.view_profile),
    path('edit_profile',views.edit_profile),
    path('view_users',views.view_users),
    path('add_subject_post',views.add_subject_post),
    path('add_subject',views.add_subject),
    path('view_subject',views.view_subject),
    path('edit_subject_post',views.edit_subject_post),
    path('edit_subject/<id>',views.edit_subject),
    path('view_feedback',views.view_feedback),
    path('add_feedback',views.add_feedback),
    path('edit_tips_post',views.edit_tips_post),
    path('edit_tips/<id>',views.edit_tips),
    path('view_tips',views.view_tips),
    path('add_tips',views.add_tips),
    path('add_tips_post',views.add_tips_post),
    path('delete_tips/<id>',views.delete_tips),
    path('view_tips_students',views.view_tips_students),
    path('view_subject_student',views.view_subject_student),
    path('add_subject_student',views.add_subject_student),
    path('edit_subject_student',views.edit_subject_student),
    path('add_material',views.add_material),
    path('view_material',views.view_material),
    path('edit_material',views.edit_material),
    path('edit_grp',views.edit_grp),
    path('add_grp',views.add_grp),
    path('view_grp',views.view_grp),
    path('add_study_plan',views.add_study_plan),
    path('view_study_plan',views.view_study_plan),
    path('update_task_status',views.update_task_status),
    path('ViewStudyPlan_all',views.ViewStudyPlan_all),
    path('change_password_user',views.change_password_user),
    path('add_ai_chat',views.add_ai_chat),
    path('view_ai_chat',views.view_ai_chat),
    path('modify_task_schedule',views.modify_task_schedule),
    path('prepare_task_schedule_change',views.prepare_task_schedule_change),
    path('view_timetable',views.view_timetable),
    path('update_task_time',views.update_task_time),
    path('view_calendar',views.view_calendar),
    path('view_reminders',views.view_reminders),
    path('study_analytics',views.study_analytics),
    path('save_study_availability',views.save_study_availability),
    path('view_study_availability',views.view_study_availability),
    path('generate_automatic_timetable',views.generate_automatic_timetable),
    path('user_sendchat',views.user_sendchat),
    path('user_viewchat',views.user_viewchat),
    path('view_others_grp',views.view_others_grp),
    path('join_to_grp',views.join_to_grp),
    path('view_joined_grp',views.view_joined_grp),










]
urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)