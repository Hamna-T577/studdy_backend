from datetime import datetime,timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, logout, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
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
    res=check_password(current_password,request.user.password)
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
            'group_table_id':i.id,
            'owner_id':i.STUDENT_id,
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
            'status': task.status,
            'start_time': task.start_time or '',
            'end_time': task.end_time or '',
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




@csrf_exempt
def add_ai_chat(request):

    uid = request.POST.get('uid')
    message = request.POST.get('message')

    # Check input
    if not uid or not message:
        return JsonResponse({
            'status': 'error',
            'message': 'Please provide student ID and message'
        })

    # Get student
    try:
        student = Students.objects.get(id=uid)

    except Students.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Save student's message
    user_chat = AIChat_table.objects.create(
        STUDENT=student,
        sender='user',
        message=message
    )

    # Get previous conversation messages
    previous_chats = AIChat_table.objects.filter(
        STUDENT=student
    ).exclude(
        id=user_chat.id
    ).order_by('-created_at')[:10]

    # Arrange messages in chronological order
    previous_chats = list(previous_chats)[::-1]

    conversation_context = ""

    for chat in previous_chats:

        if chat.sender == 'user':
            conversation_context += "Student: " + chat.message + "\n"

        else:
            conversation_context += "Assistant: " + chat.message + "\n"

    try:
        # Connect to Gemini
        client = genai.Client()

        # Get current date
        today = datetime.today().strftime('%Y-%m-%d')

        # Collect student's study information
        context_details = []

        subjects = Subject.objects.filter(STUDENT=student)

        for subject in subjects:

            context_details.append(
                f"Subject: {subject.subject_name}"
            )

            context_details.append(
                f"Syllabus: {subject.syllabus}"
            )

            # Get examination details
            exams = Exam.objects.filter(SUBJECT=subject)

            for exam in exams:

                context_details.append(
                    f"Exam: {exam.exam_name}, "
                    f"Date: {exam.exam_date}, "
                    f"Time: {exam.exam_time}"
                )

            # Get study plans
            plans = Study_plan_table.objects.filter(
                SUBJECT=subject
            )

            for plan in plans:

                context_details.append(
                    f"Study Plan: {plan.plan_title}, "
                    f"Start Date: {plan.start_date}, "
                    f"End Date: {plan.end_date}, "
                    f"Study Hours: {plan.study_hours}, "
                    f"Status: {plan.status}"
                )

                # Get study progress
                progress = Progress_table.objects.filter(
                    PLAN=plan
                ).first()

                if progress:

                    context_details.append(
                        f"Progress: {progress.completed_task} "
                        f"completed out of {progress.total_task} tasks. "
                        f"Progress Percentage: "
                        f"{progress.progress_percentage}%"
                    )

                # Get study tasks
                tasks = Task_table.objects.filter(
                    PLAN=plan
                ).order_by('due_date')

                for task in tasks:

                    context_details.append(
                        f"Task: {task.task_name}, "
                        f"Description: {task.description}, "
                        f"Due Date: {task.due_date}, "
                        f"Priority: {task.priority}, "
                        f"Status: {task.status}"
                    )

        # Convert collected information into text
        study_context = "\n".join(context_details)

        if not study_context:
            study_context = (
                "The student has not added any study information yet."
            )

        # Prepare context-aware AI prompt
        prompt = f"""
        You are an intelligent AI study assistant for students.

        Today's Date: {today}

       STUDENT'S SAVED STUDY INFORMATION:
        {study_context}
        
        PREVIOUS CONVERSATION:
        {conversation_context}
        
        STUDENT'S CURRENT QUESTION:
        {message}

        INSTRUCTIONS:

        1. Answer in simple and understandable language.
        2. Use the student's saved subjects, syllabus, exams,
           study plans and tasks when answering.
        3. Identify pending and completed tasks correctly.
        4. Suggest which pending topic the student should study next.
        5. Consider exam dates, task deadlines and study progress.
        6. Do not invent subjects, exams, tasks or progress details.
        7. If information is missing, clearly tell the student.
        8. Give helpful study and time-management suggestions.
        9. Do not claim that you have modified or saved the timetable.
        10. Remind students to verify official academic instructions
            with their institution or faculty.

        Give a friendly and helpful response.
        """

        # Generate answer using Gemini
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt
        )

        ai_reply = response.text

        if not ai_reply:
            ai_reply = "Sorry, I could not generate an answer. Please try again."

        # Save AI response
        AIChat_table.objects.create(
            STUDENT=student,
            sender='ai',
            message=ai_reply
        )

        # Return both messages
        return JsonResponse({
            'status': 'ok',
            'user_message': message,
            'ai_message': ai_reply
        })

    except Exception as e:

        print("AI Chat Error:", str(e))

        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })



@csrf_exempt
def view_ai_chat(request):

    uid = request.POST.get('uid')

    if not uid:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID is required'
        })

    try:
        student = Students.objects.get(id=uid)

    except Students.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Get all previous conversations of this student
    data = AIChat_table.objects.filter(
        STUDENT=student
    ).order_by('created_at', 'id')

    ar = []

    for i in data:
        ar.append({
            'id': i.id,
            'sender': i.sender,
            'message': i.message,
            'created_at': i.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })

    return JsonResponse({
        'status': 'ok',
        'message': ar
    })


@csrf_exempt
def prepare_task_schedule_change(request):

    uid = request.POST.get('uid')
    message = request.POST.get('message', '').strip()

    if not uid or not message:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID and message are required'
        })

    # Avoid an unnecessary Gemini request for normal questions
    schedule_keywords = [
        'reschedule', 'postpone', 'delay', 'move',
        'shift', 'change', 'adjust', 'schedule',
        'push back', 'bring forward', 'set time',
        'set date'
    ]

    if not any(word in message.lower() for word in schedule_keywords):
        return JsonResponse({'status': 'not_reschedule'})

    try:
        student = Students.objects.get(id=uid)
    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Get this student's pending tasks
    pending_tasks = Task_table.objects.filter(
        PLAN__SUBJECT__STUDENT=student
    ).exclude(
        status__iexact='Completed'
    ).select_related(
        'PLAN', 'PLAN__SUBJECT'
    )

    task_details = []

    for task in pending_tasks:
        task_details.append(
            f"Task ID: {task.id}, "
            f"Task Name: {task.task_name}, "
            f"Subject: {task.PLAN.SUBJECT.subject_name}, "
            f"Current Due Date: {task.due_date}, "
            f"Current Start Time: {task.start_time or 'Not set'}, "
            f"Current End Time: {task.end_time or 'Not set'}, "
            f"Plan Start: {task.PLAN.start_date}, "
            f"Plan End: {task.PLAN.end_date}"
        )

    task_context = "\n".join(task_details)

    # Include recent conversation to understand follow-up requests
    recent_chats = AIChat_table.objects.filter(
        STUDENT=student
    ).order_by('-created_at')[:8]

    recent_chats = list(recent_chats)[::-1]

    conversation_context = ""

    for chat in recent_chats:
        if chat.sender == 'user':
            conversation_context += "Student: " + chat.message + "\n"
        else:
            conversation_context += "Assistant: " + chat.message + "\n"

    today = datetime.today().strftime('%Y-%m-%d')

    prompt = f"""
You are a study timetable modification assistant.

Today's date is {today}.

STUDENT'S PENDING TASKS:
{task_context}

RECENT CONVERSATION:
{conversation_context}

CURRENT STUDENT MESSAGE:
{message}

Identify whether the student wants to modify an existing task's date,
start time or end time.

Return these JSON fields:
intent, task_id, new_due_date, new_start_time,
new_end_time, reply.

Rules:

1. Select a task only from the supplied task list.
2. Never invent a task ID.
3. Understand dates such as tomorrow and next Monday using today's date.
4. Use YYYY-MM-DD for dates.
5. Use 24-hour HH:MM format for times.
6. If the student requests only a date change, leave the new time fields empty.
7. If the student requests only a time change, leave new_due_date empty.
8. If the student requests a date and time change, return all requested values.
9. For example, "at 5 PM for one hour" means 17:00 to 18:00.
10. If only a new start time is requested and an existing duration is
    available, preserve that duration.
11. If the task or requested changes are unclear, return intent unclear.
12. For an ordinary study question, return intent other.
13. Do not claim that anything has been saved or modified.

Return only valid JSON matching the schema.
"""

    schema = {
        "type": "OBJECT",
        "properties": {
            "intent": {
                "type": "STRING",
                "enum": ["reschedule", "other", "unclear"]
            },
            "task_id": {
                "type": "STRING"
            },
            "new_due_date": {
                "type": "STRING"
            },
            "new_start_time": {
                "type": "STRING"
            },
            "new_end_time": {
                "type": "STRING"
            },
            "reply": {
                "type": "STRING"
            }
        },
        "required": [
            "intent",
            "task_id",
            "new_due_date",
            "new_start_time",
            "new_end_time",
            "reply"
        ]
    }

    try:
        client = genai.Client()

        response = client.models.generate_content(
            model='gemini-4-hydrogen',
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_json_schema": schema
            }
        )

        if not response or not response.text:
            raise ValueError("Empty AI response")

        result = json.loads(response.text)

        if result.get('intent') == 'other':
            return JsonResponse({'status': 'not_reschedule'})

        if result.get('intent') == 'unclear':
            return JsonResponse({
                'status': 'clarification',
                'message': result.get(
                    'reply',
                    'Please mention the task name and the changes you want.'
                )
            })

        # Safely identify the task
        try:
            task_id = int(result.get('task_id'))
        except (TypeError, ValueError):
            task_id = None

        task = pending_tasks.filter(id=task_id).first()

        if not task:
            return JsonResponse({
                'status': 'clarification',
                'message': 'I could not identify the task. Please mention its exact name.'
            })

        # If date is not changed, retain its existing date
        requested_date = result.get('new_due_date', '').strip()

        if requested_date:
            new_date = datetime.strptime(
                requested_date, '%Y-%m-%d'
            ).date()
        else:
            new_date = datetime.strptime(
                task.due_date, '%Y-%m-%d'
            ).date()

        plan_start = datetime.strptime(
            task.PLAN.start_date, '%Y-%m-%d'
        ).date()

        plan_end = datetime.strptime(
            task.PLAN.end_date, '%Y-%m-%d'
        ).date()

        today_date = datetime.today().date()

        if new_date < today_date:
            return JsonResponse({
                'status': 'clarification',
                'message': 'The new date cannot be in the past. Please choose another date.'
            })

        if new_date < plan_start or new_date >= plan_end:
            return JsonResponse({
                'status': 'clarification',
                'message': 'Choose a date within your study plan and before your examination.'
            })

        # Get requested session times
        requested_start = result.get('new_start_time', '').strip()
        requested_end = result.get('new_end_time', '').strip()

        # Keep existing times unless the student requests changes
        new_start_time = task.start_time or ''
        new_end_time = task.end_time or ''

        if requested_start and not requested_end:

            # Preserve existing session duration
            if task.start_time and task.end_time:

                old_start = datetime.strptime(
                    task.start_time, '%H:%M'
                )

                old_end = datetime.strptime(
                    task.end_time, '%H:%M'
                )

                duration = old_end - old_start

                new_start = datetime.strptime(
                    requested_start, '%H:%M'
                )

                new_end = new_start + duration

                if new_end.date() != new_start.date():
                    return JsonResponse({
                        'status': 'clarification',
                        'message': 'The new study session would extend beyond midnight. Please provide both start and end times.'
                    })

                new_start_time = requested_start
                new_end_time = new_end.strftime('%H:%M')

            else:
                return JsonResponse({
                    'status': 'clarification',
                    'message': 'Please provide both the new start time and end time.'
                })

        elif requested_end and not requested_start:

            if task.start_time:
                new_start_time = task.start_time
                new_end_time = requested_end
            else:
                return JsonResponse({
                    'status': 'clarification',
                    'message': 'Please provide both the start time and end time.'
                })

        elif requested_start and requested_end:

            new_start_time = requested_start
            new_end_time = requested_end

        # Validate session times
        if new_start_time or new_end_time:

            if not new_start_time or not new_end_time:
                return JsonResponse({
                    'status': 'clarification',
                    'message': 'Please provide both start time and end time.'
                })

            start = datetime.strptime(
                new_start_time, '%H:%M'
            ).time()

            end = datetime.strptime(
                new_end_time, '%H:%M'
            ).time()

            if start >= end:
                return JsonResponse({
                    'status': 'clarification',
                    'message': 'End time must be after start time.'
                })

            # Check whether another task already occupies this time
            conflict = Task_table.objects.filter(
                PLAN__SUBJECT__STUDENT=student,
                due_date=new_date.strftime('%Y-%m-%d'),
                start_time__lt=new_end_time,
                end_time__gt=new_start_time
            ).exclude(
                id=task.id
            ).exclude(
                status__iexact='Completed'
            ).exists()

            if conflict:
                return JsonResponse({
                    'status': 'clarification',
                    'message': 'Another study session already exists during this time. Please choose another time.'
                })

        # Return proposal. Database is NOT modified here.
        return JsonResponse({
            'status': 'confirmation_required',
            'task_id': task.id,
            'task_name': task.task_name,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'old_due_date': task.due_date,
            'new_due_date': new_date.strftime('%Y-%m-%d'),
            'old_start_time': task.start_time or '',
            'old_end_time': task.end_time or '',
            'new_start_time': new_start_time,
            'new_end_time': new_end_time,
            'message': 'Do you want to save these timetable changes?'
        })

    except Exception as e:
        print("Schedule analysis error:", str(e))

        return JsonResponse({
            'status': 'error',
            'message': 'Unable to understand the schedule modification request.'
        })


@csrf_exempt
def modify_task_schedule(request):

    uid = request.POST.get('uid')
    task_id = request.POST.get('task_id')
    new_due_date = request.POST.get('new_due_date')

    if not uid or not task_id or not new_due_date:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID, task ID and date are required'
        })

    try:
        task = Task_table.objects.get(
            id=int(task_id),
            PLAN__SUBJECT__STUDENT_id=uid
        )

    except (Task_table.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Task not found'
        })

    if task.status.lower() == 'completed':
        return JsonResponse({
            'status': 'error',
            'message': 'Completed tasks cannot be rescheduled'
        })

    try:
        new_date = datetime.strptime(
            new_due_date, '%Y-%m-%d'
        ).date()

        plan_start = datetime.strptime(
            task.PLAN.start_date, '%Y-%m-%d'
        ).date()

        plan_end = datetime.strptime(
            task.PLAN.end_date, '%Y-%m-%d'
        ).date()

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid date format. Use YYYY-MM-DD'
        })

    today = datetime.today().date()

    if new_date < today:
        return JsonResponse({
            'status': 'error',
            'message': 'New date cannot be in the past'
        })

    if new_date < plan_start or new_date >= plan_end:
        return JsonResponse({
            'status': 'error',
            'message': 'New date must be within the study plan and before the examination'
        })

    # If time fields are not supplied, retain existing times
    new_start_time = request.POST.get(
        'new_start_time', task.start_time or ''
    ).strip()

    new_end_time = request.POST.get(
        'new_end_time', task.end_time or ''
    ).strip()

    if bool(new_start_time) != bool(new_end_time):
        return JsonResponse({
            'status': 'error',
            'message': 'Both start time and end time are required'
        })

    if new_start_time and new_end_time:

        try:
            start = datetime.strptime(
                new_start_time, '%H:%M'
            ).time()

            end = datetime.strptime(
                new_end_time, '%H:%M'
            ).time()

        except ValueError:
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid time format. Use HH:MM'
            })

        if start >= end:
            return JsonResponse({
                'status': 'error',
                'message': 'End time must be after start time'
            })

        # Check overlapping sessions on the new date
        conflict = Task_table.objects.filter(
            PLAN__SUBJECT__STUDENT_id=uid,
            due_date=new_date.strftime('%Y-%m-%d'),
            start_time__lt=new_end_time,
            end_time__gt=new_start_time
        ).exclude(
            id=task.id
        ).exclude(
            status__iexact='Completed'
        ).exists()

        if conflict:
            return JsonResponse({
                'status': 'error',
                'message': 'Another study session already exists during this time'
            })

    # Save date and session times
    task.due_date = new_date.strftime('%Y-%m-%d')
    task.start_time = new_start_time
    task.end_time = new_end_time
    task.save()

    return JsonResponse({
        'status': 'ok',
        'message': 'Task schedule updated successfully',
        'task_id': task.id,
        'task_name': task.task_name,
        'new_due_date': task.due_date,
        'new_start_time': task.start_time,
        'new_end_time': task.end_time
    })




@csrf_exempt
def view_timetable(request):

    uid = request.POST.get('uid')
    view_type = request.POST.get('view_type', 'weekly')
    selected_date = request.POST.get('date')

    # Check student ID
    if not uid:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID is required'
        })

    # Check student
    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Get selected date
    try:
        if selected_date:
            date_obj = datetime.strptime(
                selected_date, '%Y-%m-%d'
            ).date()
        else:
            date_obj = datetime.today().date()

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid date format. Use YYYY-MM-DD'
        })

    # Calculate date range
    if view_type == 'daily':

        start_date = date_obj
        end_date = date_obj

    elif view_type == 'weekly':

        start_date = date_obj - timedelta(
            days=date_obj.weekday()
        )

        end_date = start_date + timedelta(days=6)

    else:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid view type'
        })

    # Convert dates into strings
    start = start_date.strftime('%Y-%m-%d')
    end = end_date.strftime('%Y-%m-%d')

    # Get student's tasks
    tasks = Task_table.objects.filter(
        PLAN__SUBJECT__STUDENT=student,
        due_date__range=(start, end)
    ).select_related(
        'PLAN', 'PLAN__SUBJECT'
    ).order_by('due_date', 'id')

    task_list = []

    for task in tasks:

        task_list.append({
            'id': task.id,
            'task_name': task.task_name,
            'description': task.description,
            'due_date': task.due_date,
            'priority': task.priority,
            'status': task.status,
            'plan_title': task.PLAN.plan_title,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'start_time': task.start_time,
            'end_time': task.end_time,
        })

    return JsonResponse({
        'status': 'ok',
        'view_type': view_type,
        'start_date': start,
        'end_date': end,
        'total_tasks': len(task_list),
        'tasks': task_list
    })



@csrf_exempt
def update_task_time(request):

    uid = request.POST.get('uid')
    task_id = request.POST.get('task_id')
    start_time = request.POST.get('start_time')
    end_time = request.POST.get('end_time')

    if not all([uid, task_id, start_time, end_time]):
        return JsonResponse({
            'status': 'error',
            'message': 'Please provide all details'
        })

    # Validate time format
    try:
        start = datetime.strptime(start_time, '%H:%M').time()
        end = datetime.strptime(end_time, '%H:%M').time()

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid time format'
        })

    # End time must be after start time
    if start >= end:
        return JsonResponse({
            'status': 'error',
            'message': 'End time must be after start time'
        })

    # Find the task belonging to the student
    try:
        task = Task_table.objects.get(
            id=task_id,
            PLAN__SUBJECT__STUDENT_id=uid
        )

    except (Task_table.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Task not found'
        })

    # Check for overlapping sessions on the same date
    conflict = Task_table.objects.filter(
        PLAN__SUBJECT__STUDENT_id=uid,
        due_date=task.due_date,
        start_time__lt=end_time,
        end_time__gt=start_time
    ).exclude(
        id=task.id
    ).exclude(
        status__iexact='Completed'
    ).exists()

    if conflict:
        return JsonResponse({
            'status': 'error',
            'message': 'Another study session already exists during this time'
        })

    task.start_time = start_time
    task.end_time = end_time
    task.save()

    return JsonResponse({
        'status': 'ok',
        'message': 'Study session time updated successfully',
        'task_name': task.task_name,
        'start_time': task.start_time,
        'end_time': task.end_time
    })




@csrf_exempt
def view_calendar(request):

    uid = request.POST.get('uid')
    selected_date = request.POST.get('date')

    if not uid:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID is required'
        })

    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Get the selected date
    try:
        if selected_date:
            selected = datetime.strptime(
                selected_date, '%Y-%m-%d'
            ).date()
        else:
            selected = datetime.today().date()

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid date format'
        })

    # Calculate first and last day of the month
    month_start = selected.replace(day=1)

    if selected.month == 12:
        next_month = datetime(
            selected.year + 1, 1, 1
        ).date()
    else:
        next_month = datetime(
            selected.year, selected.month + 1, 1
        ).date()

    month_end = next_month - timedelta(days=1)

    start = month_start.strftime('%Y-%m-%d')
    end = month_end.strftime('%Y-%m-%d')

    events = []

    # Get tasks for the selected month
    tasks = Task_table.objects.filter(
        PLAN__SUBJECT__STUDENT=student,
        due_date__range=(start, end)
    ).select_related(
        'PLAN', 'PLAN__SUBJECT'
    ).order_by('due_date', 'id')

    for task in tasks:

        events.append({
            'id': task.id,
            'event_type': 'task',
            'title': task.task_name,
            'date': task.due_date,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'description': task.description,
            'priority': task.priority,
            'status': task.status,
            'start_time': task.start_time or '',
            'end_time': task.end_time or ''
        })

    # Get examinations for the selected month
    exams = Exam.objects.filter(
        SUBJECT__STUDENT=student
    ).select_related('SUBJECT')

    for exam in exams:

        exam_date = None

        for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y']:
            try:
                exam_date = datetime.strptime(
                    str(exam.exam_date).strip(), fmt
                ).date()
                break
            except ValueError:
                continue

        if exam_date and month_start <= exam_date <= month_end:

            events.append({
                'id': exam.id,
                'event_type': 'exam',
                'title': exam.exam_name,
                'date': exam_date.strftime('%Y-%m-%d'),
                'subject_name': exam.SUBJECT.subject_name,
                'description': 'Examination',
                'priority': 'High',
                'status': 'Upcoming',
                'start_time': exam.exam_time,
                'end_time': ''
            })

    # Sort events by date
    events.sort(
        key=lambda item: (item['date'], item['event_type'])
    )

    return JsonResponse({
        'status': 'ok',
        'month': selected.month,
        'year': selected.year,
        'start_date': start,
        'end_date': end,
        'total_events': len(events),
        'events': events
    })




@csrf_exempt
def view_reminders(request):

    uid = request.POST.get('uid')

    if not uid:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID is required'
        })

    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    today = datetime.today().date()
    end_date = today + timedelta(days=30)
    old_date = today - timedelta(days=30)

    start = old_date.strftime('%Y-%m-%d')
    end = end_date.strftime('%Y-%m-%d')

    events = []

    # Pending tasks: overdue and due within the next 30 days
    tasks = Task_table.objects.filter(
        PLAN__SUBJECT__STUDENT=student,
        due_date__range=(start, end)
    ).exclude(
        status__iexact='Completed'
    ).select_related(
        'PLAN', 'PLAN__SUBJECT'
    )

    for task in tasks:

        events.append({
            'id': task.id,
            'event_type': 'task',
            'title': task.task_name,
            'date': task.due_date,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'priority': task.priority,
            'status': task.status,
            'start_time': task.start_time or '',
            'end_time': task.end_time or ''
        })

    # Upcoming examinations
    exams = Exam.objects.filter(
        SUBJECT__STUDENT=student
    ).select_related('SUBJECT')

    for exam in exams:

        exam_date = None

        for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y']:
            try:
                exam_date = datetime.strptime(
                    str(exam.exam_date).strip(), fmt
                ).date()
                break
            except ValueError:
                continue

        if exam_date and today <= exam_date <= end_date:

            events.append({
                'id': exam.id,
                'event_type': 'exam',
                'title': exam.exam_name,
                'date': exam_date.strftime('%Y-%m-%d'),
                'subject_name': exam.SUBJECT.subject_name,
                'priority': 'High',
                'status': 'Upcoming',
                'start_time': exam.exam_time,
                'end_time': ''
            })

    events.sort(
        key=lambda item: (item['date'], item['event_type'])
    )

    return JsonResponse({
        'status': 'ok',
        'total_events': len(events),
        'events': events
    })




@csrf_exempt
def study_analytics(request):

    uid = request.POST.get('uid')

    if not uid:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID is required'
        })

    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    today = datetime.today().strftime('%Y-%m-%d')

    # Get all tasks belonging to this student
    tasks = Task_table.objects.filter(
        PLAN__SUBJECT__STUDENT=student
    ).select_related(
        'PLAN', 'PLAN__SUBJECT'
    )

    total = tasks.count()

    completed = tasks.filter(
        status__iexact='Completed'
    )

    pending = tasks.exclude(
        status__iexact='Completed'
    )

    completed_count = completed.count()
    pending_count = pending.count()

    # Get overdue tasks
    overdue = pending.filter(
        due_date__lt=today
    )

    overdue_count = overdue.count()

    # Calculate overall progress
    percentage = 0

    if total > 0:
        percentage = round(
            (completed_count / total) * 100, 2
        )

    # Subject-wise progress
    subject_data = []

    subjects = Subject.objects.filter(
        STUDENT=student
    )

    for subject in subjects:

        subject_tasks = tasks.filter(
            PLAN__SUBJECT=subject
        )

        subject_total = subject_tasks.count()

        subject_completed = subject_tasks.filter(
            status__iexact='Completed'
        ).count()

        subject_pending = subject_total - subject_completed

        subject_percentage = 0

        if subject_total > 0:
            subject_percentage = round(
                (subject_completed / subject_total) * 100, 2
            )

        subject_data.append({
            'subject_name': subject.subject_name,
            'total_tasks': subject_total,
            'completed_tasks': subject_completed,
            'pending_tasks': subject_pending,
            'progress_percentage': subject_percentage
        })

    # Completed task list
    completed_list = []

    for task in completed.order_by('-id')[:10]:

        completed_list.append({
            'id': task.id,
            'task_name': task.task_name,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'due_date': task.due_date,
            'status': task.status
        })

    # Overdue task list
    overdue_list = []

    for task in overdue.order_by('due_date', 'id')[:10]:

        overdue_list.append({
            'id': task.id,
            'task_name': task.task_name,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'due_date': task.due_date,
            'priority': task.priority,
            'status': task.status
        })

    # Upcoming pending tasks
    upcoming_list = []

    for task in pending.filter(
        due_date__gte=today
    ).order_by('due_date', 'id')[:10]:

        upcoming_list.append({
            'id': task.id,
            'task_name': task.task_name,
            'subject_name': task.PLAN.SUBJECT.subject_name,
            'due_date': task.due_date,
            'priority': task.priority,
            'status': task.status
        })

    # Total study plans
    total_plans = Study_plan_table.objects.filter(
        SUBJECT__STUDENT=student
    ).count()

    return JsonResponse({

        'status': 'ok',

        'summary': {
            'total_tasks': total,
            'completed_tasks': completed_count,
            'pending_tasks': pending_count,
            'overdue_tasks': overdue_count,
            'progress_percentage': percentage,
            'total_study_plans': total_plans
        },

        'subjects': subject_data,

        'completed_list': completed_list,

        'overdue_list': overdue_list,

        'upcoming_list': upcoming_list

    })





@csrf_exempt
def view_study_availability(request):

    uid = request.POST.get('uid')

    if not uid:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID is required'
        })

    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    availability = StudyAvailability.objects.filter(
        STUDENT=student
    ).order_by('id')

    data = []

    for item in availability:

        data.append({
            'day_of_week': item.day_of_week,
            'start_time': item.start_time,
            'end_time': item.end_time,
            'break_start': item.break_start,
            'break_end': item.break_end,
            'session_duration': item.session_duration
        })

    return JsonResponse({
        'status': 'ok',
        'availability': data
    })


@csrf_exempt
def save_study_availability(request):

    uid = request.POST.get('uid')
    raw_availability = request.POST.get('availability')

    if not uid or not raw_availability:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID and availability are required'
        })

    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    try:
        availability = json.loads(raw_availability)

        if not isinstance(availability, list) or not availability:
            raise ValueError('Select at least one available day')

        allowed_days = [
            'Monday', 'Tuesday', 'Wednesday',
            'Thursday', 'Friday', 'Saturday', 'Sunday'
        ]

        prepared = []
        used_days = set()

        for item in availability:

            day = item.get('day_of_week', '')
            start_time = item.get('start_time', '')
            end_time = item.get('end_time', '')
            break_start = item.get('break_start', '')
            break_end = item.get('break_end', '')

            if day not in allowed_days or day in used_days:
                raise ValueError('Invalid or duplicate study day')

            used_days.add(day)

            # Validate available time
            start = datetime.strptime(
                start_time, '%H:%M'
            ).time()

            end = datetime.strptime(
                end_time, '%H:%M'
            ).time()

            if start >= end:
                raise ValueError(
                    'Available end time must be after start time'
                )

            # Validate optional break
            if bool(break_start) != bool(break_end):
                raise ValueError(
                    'Both break start and break end are required'
                )

            if break_start and break_end:

                bs = datetime.strptime(
                    break_start, '%H:%M'
                ).time()

                be = datetime.strptime(
                    break_end, '%H:%M'
                ).time()

                if bs >= be:
                    raise ValueError(
                        'Break end time must be after break start time'
                    )

                if bs < start or be > end:
                    raise ValueError(
                        'Break must be within available study hours'
                    )

            duration = int(item.get('session_duration', 60))

            if duration < 15 or duration > 240:
                raise ValueError(
                    'Session duration must be between 15 and 240 minutes'
                )

            prepared.append(
                StudyAvailability(
                    STUDENT=student,
                    day_of_week=day,
                    start_time=start_time,
                    end_time=end_time,
                    break_start=break_start,
                    break_end=break_end,
                    session_duration=duration
                )
            )

        # Save all selected days together
        with transaction.atomic():

            StudyAvailability.objects.filter(
                STUDENT=student
            ).delete()

            StudyAvailability.objects.bulk_create(prepared)

        return JsonResponse({
            'status': 'ok',
            'message': 'Study availability saved successfully',
            'total_days': len(prepared)
        })

    except (ValueError, TypeError, json.JSONDecodeError) as e:

        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })


@csrf_exempt
def generate_automatic_timetable(request):

    uid = request.POST.get('uid')
    plan_id = request.POST.get('plan_id')

    if not uid or not plan_id:
        return JsonResponse({
            'status': 'error',
            'message': 'Student ID and study plan ID are required'
        })

    # Find the student
    try:
        student = Students.objects.get(id=uid)

    except (Students.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Student not found'
        })

    # Find the selected study plan
    try:
        plan = Study_plan_table.objects.get(
            id=plan_id,
            SUBJECT__STUDENT=student
        )

    except (Study_plan_table.DoesNotExist, ValueError, TypeError):
        return JsonResponse({
            'status': 'error',
            'message': 'Study plan not found'
        })

    # Read saved availability
    availability_records = StudyAvailability.objects.filter(
        STUDENT=student
    )

    availability = {
        item.day_of_week: item
        for item in availability_records
    }

    if not availability:
        return JsonResponse({
            'status': 'error',
            'message': 'Please save your study availability first'
        })

    # Validate plan dates
    try:
        plan_start = datetime.strptime(
            plan.start_date, '%Y-%m-%d'
        ).date()

        plan_end = datetime.strptime(
            plan.end_date, '%Y-%m-%d'
        ).date()

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid study plan dates'
        })

    today = datetime.today().date()

    # No tasks can be scheduled on or after the examination date
    last_date = plan_end - timedelta(days=1)

    if last_date < max(today, plan_start):
        return JsonResponse({
            'status': 'error',
            'message': 'There are no available study days remaining in this plan'
        })

    # Get all unfinished tasks in this plan
    tasks = list(
        Task_table.objects.filter(
            PLAN=plan
        ).exclude(
            status__iexact='Completed'
        )
    )

    if not tasks:
        return JsonResponse({
            'status': 'ok',
            'message': 'There are no pending tasks to schedule',
            'scheduled_count': 0,
            'unscheduled_count': 0,
            'scheduled_tasks': [],
            'unscheduled_tasks': []
        })

    # High priority tasks first when due dates are the same
    priority_order = {
        'high': 0,
        'medium': 1,
        'low': 2
    }

    tasks.sort(
        key=lambda task: (
            task.due_date,
            priority_order.get(task.priority.lower(), 3),
            task.id
        )
    )

    scheduled_tasks = []
    unscheduled_tasks = []

    for task in tasks:

        # Existing manually/chat scheduled sessions are preserved
        if task.start_time and task.end_time:
            continue

        try:
            original_due_date = datetime.strptime(
                task.due_date, '%Y-%m-%d'
            ).date()

        except ValueError:
            unscheduled_tasks.append({
                'task_id': task.id,
                'task_name': task.task_name,
                'reason': 'Invalid task due date'
            })
            continue

        # Do not schedule before the original due date,
        # the plan start date, or today
        first_date = max(
            original_due_date,
            plan_start,
            today
        )

        task_scheduled = False

        if first_date > last_date:
            unscheduled_tasks.append({
                'task_id': task.id,
                'task_name': task.task_name,
                'reason': 'No scheduling days remain before the examination'
            })
            continue

        # Search forward for an available study slot
        current_date = first_date

        while current_date <= last_date:

            day_name = current_date.strftime('%A')

            # Check whether student is available on this weekday
            day_availability = availability.get(day_name)

            if day_availability is None:
                current_date += timedelta(days=1)
                continue

            try:
                available_start = datetime.strptime(
                    day_availability.start_time, '%H:%M'
                ).time()

                available_end = datetime.strptime(
                    day_availability.end_time, '%H:%M'
                ).time()

                duration = int(
                    day_availability.session_duration
                )

            except (ValueError, TypeError):
                current_date += timedelta(days=1)
                continue

            if duration <= 0:
                current_date += timedelta(days=1)
                continue

            cursor = datetime.combine(
                current_date,
                available_start
            )

            day_end = datetime.combine(
                current_date,
                available_end
            )

            # Read optional break
            break_start = None
            break_end = None

            if (day_availability.break_start and
                    day_availability.break_end):

                try:
                    break_start = datetime.combine(
                        current_date,
                        datetime.strptime(
                            day_availability.break_start, '%H:%M'
                        ).time()
                    )

                    break_end = datetime.combine(
                        current_date,
                        datetime.strptime(
                            day_availability.break_end, '%H:%M'
                        ).time()
                    )

                except ValueError:
                    break_start = None
                    break_end = None

            # Search for a free slot
            while cursor + timedelta(minutes=duration) <= day_end:

                session_end = cursor + timedelta(minutes=duration)

                # Do not schedule over the student's break
                if (break_start and break_end and
                        cursor < break_end and
                        session_end > break_start):

                    cursor = break_end
                    continue

                start_text = cursor.strftime('%H:%M')
                end_text = session_end.strftime('%H:%M')
                date_text = current_date.strftime('%Y-%m-%d')

                # Check for another unfinished task at this time
                conflicts = Task_table.objects.filter(
                    PLAN__SUBJECT__STUDENT=student,
                    due_date=date_text,
                    start_time__lt=end_text,
                    end_time__gt=start_text
                ).exclude(
                    id=task.id
                ).exclude(
                    status__iexact='Completed'
                )

                if conflicts.exists():

                    # Move cursor to the end of the conflicting session
                    existing_end_times = conflicts.values_list(
                        'end_time', flat=True
                    )

                    valid_end_times = []

                    for value in existing_end_times:
                        try:
                            valid_end_times.append(
                                datetime.strptime(
                                    value, '%H:%M'
                                ).time()
                            )
                        except (ValueError, TypeError):
                            continue

                    if valid_end_times:

                        latest_end = max(valid_end_times)

                        new_cursor = datetime.combine(
                            current_date,
                            latest_end
                        )

                        if new_cursor > cursor:
                            cursor = new_cursor
                        else:
                            cursor += timedelta(minutes=5)

                    else:
                        cursor += timedelta(minutes=5)

                    continue

                # Save the generated session
                task.due_date = date_text
                task.start_time = start_text
                task.end_time = end_text

                task.save(update_fields=[
                    'due_date',
                    'start_time',
                    'end_time'
                ])

                scheduled_tasks.append({
                    'task_id': task.id,
                    'task_name': task.task_name,
                    'subject_name': plan.SUBJECT.subject_name,
                    'date': date_text,
                    'start_time': start_text,
                    'end_time': end_text,
                    'priority': task.priority
                })

                task_scheduled = True
                break

            if task_scheduled:
                break

            current_date += timedelta(days=1)

        if not task_scheduled:

            unscheduled_tasks.append({
                'task_id': task.id,
                'task_name': task.task_name,
                'reason': 'No free slot available before the examination'
            })

    return JsonResponse({
        'status': 'ok',
        'message': 'Automatic timetable generation completed',
        'scheduled_count': len(scheduled_tasks),
        'unscheduled_count': len(unscheduled_tasks),
        'scheduled_tasks': scheduled_tasks,
        'unscheduled_tasks': unscheduled_tasks
    })




def user_sendchat(request):
    FROM_id=request.POST['from_id']
    TOID_id=request.POST['to_id']
    group_table_id=request.POST['group_table_id']
    # print(FROM_id, TOID_id,"Lk")
    msg=request.POST['message']
    from  datetime import datetime
    c=Chat_table()
    c.GROUP_TABLE_id=group_table_id
    c.FROMID=FROM_id
    c.TOID=TOID_id
    c.message=msg
    c.date=datetime.now()
    c.save()
    return JsonResponse({'status':"ok"})
@csrf_exempt
def user_viewchat(request):
    from_id=request.POST['from_id']
    to_id=request.POST['to_id']
    group_table_id=request.POST['group_table_id']
    # print(to_id)
    l=[]
    data=Chat_table.objects.filter(GROUP_TABLE_id=group_table_id).order_by('id')

    for res in data:
        l.append({'id':res.id,'from':res.FROMID,'to':res.TOID,'msg':res.message,'date':res.date})
    return JsonResponse({'status':"ok",'data':l})

def view_others_grp(request):
    uid=request.POST['uid']
    data=Group_table.objects.exclude(STUDENT_id=uid)
    ar=[]
    for i in data:
        ar.append({
            'id': i.id,
            'grp_name': i.group_name,
            'grp_description': i.group_description,
            'date': i.created_date,
            'status': i.group_status,

        })
        return JsonResponse({"status": 'ok', 'message': ar})


def join_to_grp(request):
    uid=request.POST['uid']
    gid=request.POST['gid']
    obj=Joined_group_table()
    obj.joined_date=datetime.today()
    obj.STUDENT_id=uid
    obj.GROUP_TABLE_id=gid
    obj.status='joined'
    obj.member_role='member'
    obj.save()
    return JsonResponse({"status":"ok"})

def view_joined_grp(request):
    uid=request.POST['uid']
    data=Joined_group_table.objects.filter(STUDENT_id=uid)
    ar=[]
    for i in data:
        ar.append({
            'id': i.id,
            'group_table_id':i.GROUP_TABLE.id,
            'owner_id':i.GROUP_TABLE.STUDENT.id,
            'group_name':i.GROUP_TABLE.group_name,
            'description':i.GROUP_TABLE.group_description,
            'joined_date': i.joined_date,
            'member_role': i.member_role,
            'status': i.status,

        })
    return JsonResponse({"status": 'ok', 'message': ar})