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




]
urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)