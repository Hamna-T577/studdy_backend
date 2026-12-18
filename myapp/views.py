from datetime import datetime

from django.contrib import messages
from django.contrib.auth import authenticate, logout, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render, redirect

# Create your views here.
from django.views.decorators.cache import never_cache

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


def user_login(request):
    username=request.POST['username']
    password=request.POST['password']
    data=authenticate(username=username,password=password)
    if data is not None:
        login(request,data)
        if data.groups.filter(name='users').exists():
            if Students.objects.filter(LOGIN=request.user.id).exists():
                uid=Students.objects.get(LOGIN=request.user.id).id
                return JsonResponse({'status':'ok','uid':str(uid)})
            else:
                return JsonResponse({"status":'Enter correct data'})
        else:
            return JsonResponse({"status":'Not registered'})
    else:
        return JsonResponse({'status':'Enter data'})


def user_register(request):
    name=request.POST['name']
    email=request.POST['email']
    place=request.POST['place']
    post=request.POST['post']
    pin=request.POST['pin']
    phone=request.POST['phone']
    lat=request.POST['lat']
    long=request.POST['long']
    password=request.POST['password']
    confirm_password=request.POST['confirmPassword']
    photo=request.FILES['file']
    fs=FileSystemStorage()
    photo_path=fs.url(fs.save(photo.name,photo))
    if User.objects.filter(username=email).exists():
        return JsonResponse({"status":'Email already exists'})
    elif Students.objects.filter(phone=phone).exists():
        return JsonResponse({"status":'Phone already exists'})
    if password==confirm_password:
        o=User()
        o.username=email
        o.password=make_password(password)
        o.save()
        if Group.objects.filter(name='users').exists():
            o.groups.add(Group.objects.get(name='users'))
        else:
            ob=Group()
            ob.name='users'
            ob.save()
            o.groups.add(Group.objects.get(name='users'))
        obj=Students()
        obj.name=name
        obj.email=email
        obj.phone=phone
        obj.place=place
        obj.post=post
        obj.pin=pin
        obj.LOGIN_id=o.id
        obj.latitude=lat
        obj.photo=photo_path
        obj.longitude=long
        obj.save()
        return JsonResponse({"status":'ok'})
    return JsonResponse({"status":'Password Mismatch'})


def view_profile(request):
    ar=[]
    uid=request.POST['uid']
    data=Students.objects.filter(id=uid)
    for i in data:
        ar.append({
            'id':i.id,
            'name':i.name,
            'email':i.email,
            'phone':i.phone,
            'place':i.place,
            'post':i.post,
            'pin':i.pin,
            'photo':i.photo,
            'lat':i.latitude,
            'long':i.longitude,
        })
    return JsonResponse({"status":'ok','message':ar})

def edit_profile(request):
    uid=request.POST['uid']
    name = request.POST['name']
    email = request.POST['email']
    place = request.POST['place']
    post = request.POST['post']
    pin = request.POST['pin']
    phone = request.POST['phone']
    lat = request.POST['lat']
    long = request.POST['long']
    photo=request.FILES['file']
    fs=FileSystemStorage()
    photo_path=fs.url(fs.save(photo.name,photo))

    Students.objects.filter(id=uid).update(name=name,email=email,phone=phone,place=place,post=post,pin=pin,photo=photo_path,latitude=lat,longitude=long)
    return JsonResponse({"status":"ok"})


@login_required(login_url='/myapp/login1')
@never_cache
def view_users(request):
    data=Students.objects.all()
    return render(request,'admin/view_users.html',{'data':data})







@login_required(login_url='/myapp/login1')
@never_cache
def add_subject(request):
    return render(request,'admin/add_subject.html')



@login_required(login_url='/myapp/login1')
@never_cache
def add_subject_post(request):
    name=request.POST['name']
    artist=request.POST['artist']
    album=request.POST['album']
    date=request.POST['date']
    obj=Songs()
    obj.name=name
    obj.artist=artist
    obj.album=album
    obj.release_date=date
    obj.save()
    messages.success(request,'Successfully Added')
    return redirect('/myapp/view_subject#a')



@login_required(login_url='/myapp/login1')
@never_cache
def view_subject(request):
    data=Songs.objects.all()
    return render(request,'admin/manage_subject.html',{'data':data})


@login_required(login_url='/myapp/login1')
@never_cache
def edit_subject(request,id):
    data=Songs.objects.get(id=id)
    return render(request,'admin/edit_subject.html',{'data':data})



@login_required(login_url='/myapp/login1')
@never_cache
def edit_subject_post(request):
    name=request.POST['name']
    artist = request.POST['artist']
    album = request.POST['album']
    date=request.POST['date']
    Songs.objects.filter(id=id).update(name=name,artist=artist,album=album,release_date=date)
    return redirect('/myapp/view_subject#a')


@login_required(login_url='/myapp/login1')
@never_cache
def view_feedback(request):
    data=Feedback.objects.all()
    return render(request,'admin/view_feedback.html',{'data':data})





def add_feedback(request):
    uid=request.POST['uid']
    feedback=request.POST['feedback']
    obj=Feedback()
    obj.STUDENT_id=uid
    obj.feedback=feedback
    obj.date=datetime.today()
    obj.save()
    return JsonResponse({"status":'ok'})











@login_required(login_url='/myapp/login1')
@never_cache
def add_tips(request):
    return render(request,'admin/add_tips.html')



@login_required(login_url='/myapp/login1')
@never_cache
def add_tips_post(request):
    title=request.POST['title']
    description=request.POST['description']

    obj=Tips()
    obj.title=title
    obj.description=description

    obj.save()
    messages.success(request,'Successfully Added')
    return redirect('/myapp/view_tips#a')



@login_required(login_url='/myapp/login1')
@never_cache
def view_tips(request):
    data=Tips.objects.all()
    return render(request,'admin/manage_tips.html',{'data':data})


@login_required(login_url='/myapp/login1')
@never_cache
def edit_tips(request,id):
    data=Songs.objects.get(id=id)
    return render(request,'admin/edit_tips.html',{'data':data})



@login_required(login_url='/myapp/login1')
@never_cache
def edit_tips_post(request):
    title = request.POST['title']
    description = request.POST['description']

    Tips.objects.filter(id=id).update(title=title,description=description)
    return redirect('/myapp/view_tips#a')

