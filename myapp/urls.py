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




]
urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)