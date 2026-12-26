from datetime import datetime

from django.contrib import messages
from django.contrib.auth import authenticate, logout, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render, redirect

# Create your views here.
from django.views.decorators.cache import never_cache

from google.genai import types
import json
from google import genai
from django.db import transaction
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
    return redirect('/myapp/')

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
    data=Tips.objects.get(id=id)
    return render(request,'admin/edit_tips.html',{'data':data})



@login_required(login_url='/myapp/login1')
@never_cache
def edit_tips_post(request):
    id=request.POST['id']
    title = request.POST['title']
    description = request.POST['description']

    Tips.objects.filter(id=id).update(title=title,description=description)
    return redirect('/myapp/view_tips#a')

def delete_tips(request,id):
    Tips.objects.get(id=id).delete()
    messages.success(request,'Successfully deleted')
    return redirect('/myapp/view_tips#a')

def view_tips_students(request):
    ar=[]
    data=Tips.objects.all()
    for i in data:
        ar.append({
            'id':i.id,
            'title':i.title,
            'description':i.description,
        })
    return JsonResponse({"status":'ok','message':'ar'})


def add_subject_student(request):
    name=request.POST['name']
    syllabus=request.POST['syllabus']
    uid=request.POST['uid']
    exam_name=request.POST['exam_name']
    exam_date=request.POST['exam_date']
    exam_time=request.POST['exam_time']
    ob=Subject()
    ob.STUDENT_id=uid
    ob.subject_name=name
    ob.syllabus=syllabus
    ob.save()
    obj=Exam()
    obj.SUBJECT=ob
    obj.exam_name=exam_name
    obj.exam_date=exam_date
    obj.exam_time=exam_time
    obj.save()
    return JsonResponse({"status":'ok'})

def view_subject_student(request):
    uid=request.POST['uid']
    ar=[]
    data=Exam.objects.filter(SUBJECT__STUDENT_id=uid)
    for i in data:
        ar.append({
            'id':i.id,
            'subject_id':i.SUBJECT.id,
            'name':i.SUBJECT.subject_name,
            'syllabus':i.SUBJECT.syllabus,
            'exam_name':i.exam_name,
            'exam_date':i.exam_date,
            'exam_time':i.exam_time,

        })
    return JsonResponse({"status":'ok','message':ar})

def edit_subject_student(request):
    name=request.POST['name']
    syllabus=request.POST['syllabus']
    exam_name = request.POST['exam_name']
    exam_date = request.POST['exam_date']
    exam_time = request.POST['exam_time']
    uid=request.POST['uid']
    exam=Exam.objects.get(id=uid)
    obj=exam.SUBJECT
    obj.subject_name=name
    obj.syllabus=syllabus
    obj.save()
    exam.exam_time=exam_time
    exam.exam_date=exam_date
    exam.exam_name=exam_name
    exam.save()

    return JsonResponse({"status":'ok'})



def add_material(request):
    material_name=request.POST['material_name']
    material_type=request.POST['material_type']
    description=request.POST['description']
    filepath=request.POST['filepath']
    subject_id=request.POST['subject_id']
    uid=request.POST['uid']
    obj=Material_table()
    obj.SUBJECT_id=subject_id
    obj.STUDENT_id=uid
    obj.material_name=material_name
    obj.material_type=material_type
    obj.description=description
    obj.file_path=filepath
    obj.uploaded_date=datetime.today()
    obj.save()
    return JsonResponse({'status':'ok'})

def view_material(request):
    ar=[]
    uid=request.POST['uid']
    data=Material_table.objects.filter(STUDENT_id=uid)
    for i in data:
        ar.append({
            'id':i.id,
            'subject_id':i.SUBJECT.id,
            'subject_name':i.SUBJECT.subject_name,
            'material_name':i.material_name,
            'material_type':i.material_type,
            'description':i.description,
            'filepath':i.file_path,
            'date':i.uploaded_date,
        })
    return JsonResponse({"status":'ok','message':ar})

def edit_material(request):
    material_name = request.POST['material_name']
    material_type = request.POST['material_type']
    description = request.POST['description']
    filepath = request.POST['filepath']
    date=request.POST['date']
    material_id = request.POST['material_id']
    uid=request.POST['uid']
    Material_table.objects.filter(STUDENT_id=uid,id=material_id).update(material_type=material_type,material_name=material_name,description=description,file_path=filepath,uploaded_date=date)
    return JsonResponse({"status":"ok"})



def add_grp(request):
    grp_name=request.POST['grp_name']
    grp_description=request.POST['grp_description']
    status=request.POST['status']
    uid=request.POST['uid']
    obj=Group_table()
    obj.STUDENT_id=uid
    obj.group_name=grp_name
    obj.group_description=grp_description
    obj.created_date=datetime.today()
    obj.group_status=status
    obj.save()
    return JsonResponse({"status":'ok'})


def view_grp(request):
    ar=[]
    uid=request.POST['uid']
    data=Group_table.objects.filter(STUDENT_id=uid)
    for i in data:
        ar.append({
            'id':i.id,
            'grp_name':i.group_name,
            'grp_description':i.group_description,
            'date':i.created_date,
            'status':i.group_status,

        })
    return JsonResponse({"status":'ok','message':ar})

def edit_grp(request):
    grp_name = request.POST['grp_name']
    grp_description = request.POST['grp_description']
    date = request.POST['date']
    status = request.POST['status']
    uid=request.POST['uid']

    Group_table.objects.filter(STUDENT_id=uid).update(group_name=grp_name,group_description=grp_description,created_date=date,group_status=status)
    return JsonResponse({"status":'ok'})


#
# def add_study_plan(request):
#     study_plan=request.POST['study_hours']
#     uid=request.POST['subject_id']
#     obj=Study_plan_table()
#     obj.SUBJECT_id=uid
#     obj.study_hours=study_plan
#     obj.save()
#     return JsonResponse({"status":'ok'})






def add_study_plan(request):

    uid = request.POST.get('uid')
    subject_id = request.POST.get('subject_id')
    study_hours = request.POST.get('study_hours')

    # Validate input
    if not uid or not subject_id or not study_hours:
        return JsonResponse({
            'status': 'error',
            'message': 'Please provide all required details'
        })

    try:
        hours = float(study_hours)

        if hours <= 0 or hours > 24:
            raise ValueError

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Enter valid study hours'
        })

    # Get student's subject
    try:
        subject = Subject.objects.get(
            id=subject_id,
            STUDENT_id=uid
        )
    except Subject.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Subject not found'
        })

    # Get exam details
    exam = Exam.objects.filter(SUBJECT=subject).first()

    if not exam:
        return JsonResponse({
            'status': 'error',
            'message': 'Please add exam details first'
        })

    # Validate exam date
    raw_exam_date = str(exam.exam_date).strip()
    exam_date = None

    for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y']:
        try:
            exam_date = datetime.strptime(
                raw_exam_date, fmt
            ).date()
            break
        except ValueError:
            continue

    today_date = datetime.today().date()

    if exam_date is None:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid exam date. Use YYYY-MM-DD format.'
        })

    if exam_date <= today_date:
        return JsonResponse({
            'status': 'error',
            'message': 'Exam date must be a future date'
        })

    today = today_date.strftime('%Y-%m-%d')
    exam_date_text = exam_date.strftime('%Y-%m-%d')

    # Prepare AI prompt
    prompt = f"""
    You are an intelligent AI study planner.

    Prepare a personalized study plan for a student.

    Subject: {subject.subject_name}

    Complete Syllabus: {subject.syllabus}

    Examination Date: {exam_date_text}

    Examination Time: {exam.exam_time}

    Available Study Hours Per Day: {hours}

    Today's Date: {today}

    Instructions:

    1. Divide the syllabus into small study tasks.
    2. Arrange tasks in a logical learning order.
    3. Assign a due date to each task.
    4. All task dates must be from today up to
       the day before the examination.
    5. Use YYYY-MM-DD date format.
    6. Assign priority as High, Medium or Low.
    7. Give a useful description for each task.
    8. Include revision and practice tasks.
    9. Consider the student's available study hours.
    10. Do not create tasks after the exam date.

    Return only valid JSON matching the given schema.
    """

    # JSON response format
    schema = {
        "type": "OBJECT",
        "properties": {
            "plan_title": {
                "type": "STRING"
            },
            "tasks": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "task_name": {
                            "type": "STRING"
                        },
                        "description": {
                            "type": "STRING"
                        },
                        "due_date": {
                            "type": "STRING"
                        },
                        "priority": {
                            "type": "STRING",
                            "enum": ["High", "Medium", "Low"]
                        }
                    },
                    "required": [
                        "task_name",
                        "description",
                        "due_date",
                        "priority"
                    ]
                }
            }
        },
        "required": [
            "plan_title",
            "tasks"
        ]
    }

    # Connect to Gemini and try available models
    ai_data = None

    try:
        client = genai.Client()

        models = [
            'gemini-4-hydrogen',
            'gemini-3.8-flash',
            'gemini-3.5-flash-lite'
        ]

        for model_name in models:

            try:
                print("Trying AI model:", model_name)

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "response_json_schema": schema
                    }
                )

                if response and response.text:
                    ai_data = json.loads(response.text)
                    print("Successfully generated using:", model_name)
                    break

            except Exception as e:
                print("Model failed:", model_name, str(e))

        if ai_data is None:
            return JsonResponse({
                'status': 'error',
                'message': 'All AI models are temporarily unavailable. Try again.'
            }, status=503)

    except Exception as e:
        print("Gemini connection error:", str(e))

        return JsonResponse({
            'status': 'error',
            'message': 'Unable to connect to AI'
        }, status=503)

    # Validate generated data
    try:

        plan_title = ai_data.get('plan_title', '').strip()
        tasks = ai_data.get('tasks', [])

        if not plan_title or not tasks:
            raise ValueError("AI generated incomplete data")

        valid_tasks = []

        for task in tasks:

            task_name = task['task_name'].strip()
            description = task['description'].strip()
            priority = task['priority'].title()

            task_date = datetime.strptime(
                task['due_date'], '%Y-%m-%d'
            ).date()

            if task_date < today_date or task_date >= exam_date:
                raise ValueError("Invalid task due date")

            if not task_name or not description:
                raise ValueError("Task details are incomplete")

            if priority not in ['High', 'Medium', 'Low']:
                raise ValueError("Invalid task priority")

            valid_tasks.append({
                'task_name': task_name,
                'description': description,
                'due_date': task_date.strftime('%Y-%m-%d'),
                'priority': priority
            })

    except Exception as e:
        print("AI data validation error:", str(e))

        return JsonResponse({
            'status': 'error',
            'message': 'AI generated invalid task details. Please try again.'
        }, status=502)

    # Save study plan, tasks and progress
    try:

        with transaction.atomic():

            plan = Study_plan_table.objects.create(
                SUBJECT=subject,
                plan_title=plan_title,
                start_date=today,
                end_date=exam_date_text,
                study_hours=str(hours),
                created_date=today,
                status='Active'
            )

            # Save AI-generated tasks
            for task in valid_tasks:

                Task_table.objects.create(
                    PLAN=plan,
                    task_name=task['task_name'],
                    description=task['description'],
                    due_date=task['due_date'],
                    priority=task['priority'],
                    created_date=today,
                    status='Pending'
                )

            # Initial progress
            Progress_table.objects.create(
                SUBJECT=subject,
                PLAN=plan,
                completed_task='0',
                total_task=str(len(valid_tasks)),
                progress_percentage='0',
                updated_date=today
            )

        return JsonResponse({
            'status': 'ok',
            'message': 'AI Study Plan Generated Successfully',
            'plan_id': plan.id,
            'task_count': len(valid_tasks)
        })

    except Exception as e:
        print("Database saving error:", str(e))

        return JsonResponse({
            'status': 'error',
            'message': 'Unable to save study plan'
        }, status=500)







def view_study_plan(request):

    uid = request.POST.get('uid')
    plan_id = request.POST.get('plan_id')

    try:
        plan = Study_plan_table.objects.get(
            id=plan_id,
            SUBJECT__STUDENT_id=uid
        )

    except (Study_plan_table.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Study plan not found'
        })

    tasks = Task_table.objects.filter(
        PLAN=plan
    ).order_by('due_date', 'id')

    progress = Progress_table.objects.filter(
        PLAN=plan
    ).first()

    task_list = []

    for task in tasks:
        task_list.append({
            'id': task.id,
            'task_name': task.task_name,
            'description': task.description,
            'due_date': task.due_date,
            'priority': task.priority,
            'status': task.status
        })

    return JsonResponse({
        'status': 'ok',

        'plan': {
            'id': plan.id,
            'plan_title': plan.plan_title,
            'subject': plan.SUBJECT.subject_name,
            'start_date': plan.start_date,
            'end_date': plan.end_date,
            'study_hours': plan.study_hours,
            'status': plan.status
        },

        'tasks': task_list,

        'progress': {
            'completed_task': progress.completed_task,
            'total_task': progress.total_task,
            'progress_percentage': progress.progress_percentage
        } if progress else None
    })



def update_task_status(request):

    uid = request.POST.get('uid')
    task_id = request.POST.get('task_id')

    try:
        task = Task_table.objects.get(
            id=task_id,
            PLAN__SUBJECT__STUDENT_id=uid
        )

        # Update task status
        task.status = 'Completed'
        task.save()

        plan = task.PLAN

        # Calculate progress
        tasks = Task_table.objects.filter(PLAN=plan)

        total = tasks.count()
        completed = tasks.filter(status='Completed').count()

        percentage = 0

        if total > 0:
            percentage = round((completed / total) * 100, 2)

        # Update Progress table
        progress, created = Progress_table.objects.get_or_create(
            PLAN=plan,
            defaults={
                'SUBJECT': plan.SUBJECT,
                'completed_task': '0',
                'total_task': '0',
                'progress_percentage': '0',
                'updated_date': datetime.today().strftime('%Y-%m-%d')
            }
        )

        progress.completed_task = str(completed)
        progress.total_task = str(total)
        progress.progress_percentage = str(percentage)
        progress.updated_date = datetime.today().strftime('%Y-%m-%d')

        progress.save()

        return JsonResponse({
            'status': 'ok',
            'message': 'Task completed successfully',
            'completed_task': completed,
            'total_task': total,
            'progress_percentage': percentage
        })

    except Task_table.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Task not found'
        })


def ViewStudyPlan_all(request):
    uid=request.POST['uid']
    data=Study_plan_table.objects.filter(SUBJECT__STUDENT_id=uid)
    ar=[]
    for i in data:
        ar.append({
            'id':i.id,
            'subject_name':i.SUBJECT.subject_name,
            'plan_title':i.plan_title,
            'start_date':i.start_date,
            'end_date':i.end_date,
            'study_hours':i.study_hours,
            'created_date':i.created_date,
            'status':i.status,
        })
    return JsonResponse({"status":"ok",'message':ar})

def change_password_user(request):
    current_password=request.POST['current_password']
    new_password=request.POST['new_password']
    confirm_password=request.POST['confirm_password']
    uid=request.POST['uid']
    student=Students.objects.get(id=uid)
    user=student.LOGIN
    res=check_password(current_password,user.password)
    if res:
        if current_password==new_password:
            return JsonResponse({"status":'not have changed the password'})
        elif new_password!=confirm_password:
            return JsonResponse({"status":'password mismatch'})
        else:

            user.set_password(new_password)
            user.save()
            logout(request)
            return JsonResponse({"status":'ok'})
    else:
        return JsonResponse({"status":'current password is wrong'})





def add_ai_chat(request):
    uid = request.POST.get('uid')
    message = request.POST.get('message')

    if not uid or not message:
        return JsonResponse({
            'status': 'error',
            'message': 'Please provide student ID and message'
        })

    try:
        student = Students.objects.get(id=uid)
    except Students.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Save the student's message
    AIChat_table.objects.create(
        STUDENT=student,
        sender='user',
        message=message
    )

    try:
        # Connect to Gemini
        client = genai.Client()

        prompt = f"""
        You are an AI study assistant for students.
        Answer the student's question in simple and clear language.
        Give helpful answers related to studying, learning,
        time management, exams and productivity.

        Student question: {message}
        """

        response = client.models.generate_content(
            model='gemini-4-hydrogen',
            contents=prompt
        )

        ai_reply = response.text

        # Save Gemini's reply
        AIChat_table.objects.create(
            STUDENT=student,
            sender='ai',
            message=ai_reply
        )

        return JsonResponse({
            'status': 'ok',
            'user_message': message,
            'ai_message': ai_reply
        })

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })