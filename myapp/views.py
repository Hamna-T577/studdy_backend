from django.contrib import messages
from django.contrib.auth import authenticate, logout, login
from django.contrib.auth.hashers import check_password
from django.shortcuts import render, redirect

# Create your views here.
from myapp.models import *
def index(request):
    return render(request,'index.html')

def login1(request):
    return render(request,'login.html')

def login_post(request):
    username=request.POST['name']
    password=request.POST['password']
    data=authenticate(username=username,password=password)
    if data is not None:
        login(request,data)
        if data.is_superuser:
            messages.success(request,'Successfully loginned')
            return redirect('/myapp/admin_home')
        else:
            messages.alert(request,'Not an admin')
            return redirect('/myapp/login')
    else:
        messages.alert(request,'Plz Enter data')
        return redirect('/myapp/login')

def logout1(request):
    logout(request)
    messages.success(request,'Logout Successfully')
    return redirect('/myapp/index')

def admin_home(request):
    return render(request,'admin/admin_home.html')

def change_password_admin(request):
    return render(request,'admin/change_password.html')

def change_password_admin_post(request):
    current_password=request.POST['current_password']
    new_password=request.POST['new_password']
    confirm_password=request.POST['confirm_password']
    res=check_password(current_password,request.user(password))
    if res:
        if current_password==new_password:
            messages.alert(request,'password is same')
            return redirect('/myapp/change_password_admin')
        elif new_password!=confirm_password:
            messages.alert(request,'Password mismatch in new password and confirm password')
            return render('/myapp/change_password_admin')
        else:
            user=request.user
            user.set_password(new_password)
            user.save()
            logout(request)
            messages.success(request,'Successfully logout')
            return redirect('/myapp/login1')
    else:
        messages.alert(request,'Enter correct current password')
        return redirect('/myapp/change_password_admin')






from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User, Group
import random
from django.conf import settings
import os


def forgotpassword(request):
    return render(request, "forgotpassword.html")



def forgotpasswordbuttonclick(request):
    email = request.POST['textfield']

    if User.objects.filter(username=email).exists():

        pwd = str(random.randint(1100, 9999))

        request.session['otp'] = pwd
        request.session['email'] = email

        subject = f"Your OTP - {os.path.basename(settings.BASE_DIR)}"

        html_content = f"""
        <html>
        <body style="font-family:Arial,sans-serif;">
            <h2 style="color:#2c7be5;">{os.path.basename(settings.BASE_DIR)}</h2>

            <p>Hello,</p>

            <p>Your OTP is:</p>

            <div style="
                padding:10px;
                border:1px solid #ddd;
                display:inline-block;
                font-size:20px;
                font-weight:bold;
                color:#2c7be5;
                background:#f5f5f5;
            ">
                {pwd}
            </div>

            <p>Please do not share this OTP with anyone.</p>

            <hr>
            <small>This is an automated email from {os.path.basename(settings.BASE_DIR)}.</small>

        </body>
        </html>
        """

        email_message = EmailMultiAlternatives(
            subject=subject,
            body="Your OTP: " + pwd,
            from_email=None,
            to=[email]
        )

        email_message.attach_alternative(html_content, "text/html")
        email_message.send()

        return HttpResponse(
            "<script>window.location='/myapp/otp'</script>"
        )

    else:
        return HttpResponse(
            "<script>alert('Email not found');window.location='/myapp/forgotpassword'</script>"
        )


def otp(request):
    return render(request,"otp.html")



def otpbuttonclick(request):
    otp = request.POST["textfield"]

    if otp == str(request.session['otp']):
        return HttpResponse("<script>window.location='/myapp/forgotpswdpswed'</script>")
    else:
        return HttpResponse("<script>alert('Incorrect OTP');window.location='/myapp/otp'</script>")



def forgotpswdpswed(request):
    return render(request,"forgotpswdpswed.html")



def forgotpswdpswedbuttonclick(request):
    np = request.POST["password"]

    User.objects.filter(
        username=request.session['email']
    ).update(password=make_password(np))

    return HttpResponse(
        "<script>alert('Password changed successfully');window.location='/myapp/'</script>"
    )




def forgotemail(request):
    from django.core.mail import EmailMultiAlternatives
    from django.http import JsonResponse
    from django.contrib.auth.models import User
    from django.conf import settings
    from datetime import datetime
    import random
    import os
    email = request.POST['email']

    data = User.objects.filter(username=email)

    if data.exists():

        otp = str(random.randint(100000,999999))

        # store in session instead of returning to client
        request.session['otp'] = otp
        request.session['email'] = email

        try:

            project_name = os.path.basename(settings.BASE_DIR)

            subject = "🔑 Forgot Password"

            html = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family:Arial,sans-serif">

                <div style="
                background:#2c7be5;
                padding:20px;
                text-align:center;
                color:white">

                    <h1>{project_name}</h1>

                </div>

                <div style="padding:25px">

                    <h2>Password Reset Request</h2>

                    <p>Hello,</p>

                    <p>Use the OTP below:</p>

                    <div style="
                    text-align:center;
                    font-size:30px;
                    font-weight:bold;
                    letter-spacing:8px;
                    color:#2c7be5;
                    border:1px dashed #ccc;
                    padding:15px">

                        {otp}

                    </div>

                    <p>Valid for 10 minutes</p>

                    <p>
                    Never share this OTP with anyone.
                    </p>

                    <hr>

                    <small>
                    © {datetime.now().year}
                    {project_name}
                    </small>

                </div>

            </body>
            </html>
            """

            email_message = EmailMultiAlternatives(
                subject=subject,
                body=f"Your OTP: {otp}",
                to=[email]
            )

            email_message.attach_alternative(
                html,
                "text/html"
            )

            email_message.send()

            return JsonResponse({
                'status':'ok', 'otpp':otp
            })

        except Exception as e:

            print(e)

            return JsonResponse({
                'status':'mail failed'
            })

    return JsonResponse({
        'status':'not found'
    })



def forgotpass(request):
    email = request.POST['email']
    npass = request.POST['password']
    cpass = request.POST['confirmpassword']
    print(email,npass,cpass)
    if npass == cpass:
        User.objects.filter(username=email).update(password = make_password(npass))
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status':'invalid'})


