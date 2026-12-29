from django.db import models

# Create your models here.
from django.contrib.auth.models import User




class Students(models.Model):
    name=models.CharField(max_length=100)
    email=models.CharField(max_length=100)
    phone=models.CharField(max_length=100)
    place=models.CharField(max_length=100)
    post=models.CharField(max_length=100)
    pin=models.CharField(max_length=100)
    photo=models.CharField(max_length=100)


    latitude = models.CharField(max_length=100)
    longitude = models.CharField(max_length=100)
    LOGIN=models.ForeignKey(User,on_delete=models.CASCADE)



class Songs(models.Model):
    artist=models.CharField(max_length=100)
    album=models.CharField(max_length=100)
    release_date=models.CharField(max_length=100)
    name=models.CharField(max_length=100)




class Tips(models.Model):
    title=models.CharField(max_length=100)
    description=models.CharField(max_length=100)



class Feedback(models.Model):
    STUDENT= models.ForeignKey(Students, on_delete=models.CASCADE)
    feedback = models.CharField(max_length=100)
    date = models.CharField(max_length=100)





class Subject(models.Model):
    STUDENT=models.ForeignKey(Students,on_delete=models.CASCADE)
    subject_name=models.CharField(max_length=100)
    syllabus = models.TextField()


class Exam(models.Model):
    SUBJECT=models.ForeignKey(Subject,on_delete=models.CASCADE)
    exam_name=models.CharField(max_length=100)
    exam_date=models.CharField(max_length=100)
    exam_time=models.CharField(max_length=100)





class Study_plan_table(models.Model):
    SUBJECT=models.ForeignKey(Subject,on_delete=models.CASCADE)
    plan_title=models.CharField(max_length=100)
    start_date=models.CharField(max_length=100)
    end_date=models.CharField(max_length=100)

    study_hours=models.CharField(max_length=100)
    created_date=models.CharField(max_length=100)
    status=models.CharField(max_length=100)





class Progress_table(models.Model):
    SUBJECT=models.ForeignKey(Subject,on_delete=models.CASCADE)
    PLAN=models.ForeignKey(Study_plan_table,on_delete=models.CASCADE)
    completed_task=models.CharField(max_length=100)
    total_task=models.CharField(max_length=100)
    progress_percentage=models.CharField(max_length=100)

    updated_date=models.CharField(max_length=100)


class Material_table(models.Model):
    SUBJECT=models.ForeignKey(Subject,on_delete=models.CASCADE)
    STUDENT=models.ForeignKey(Students,on_delete=models.CASCADE)
    material_name=models.CharField(max_length=100)
    material_type=models.CharField(max_length=100)
    file_path=models.CharField(max_length=100)
    description=models.CharField(max_length=100)
    uploaded_date=models.CharField(max_length=100)




class Group_table(models.Model):
    STUDENT=models.ForeignKey(Students,on_delete=models.CASCADE)

    group_name=models.CharField(max_length=100)
    group_description=models.CharField(max_length=100)
    created_date=models.CharField(max_length=100)

    group_status=models.CharField(max_length=100)


class Chat_table(models.Model):
    GROUP_TABLE=models.ForeignKey(Group_table,on_delete=models.CASCADE)
    message=models.CharField(max_length=100)
    FROMID=models.CharField(max_length=100)
    TOID=models.CharField(max_length=100)
    date=models.CharField(max_length=100)





class Joined_group_table(models.Model):
    GROUP_TABLE=models.ForeignKey(Group_table,on_delete=models.CASCADE)
    STUDENT=models.ForeignKey(Students,on_delete=models.CASCADE)
    joined_date=models.CharField(max_length=100)
    member_role=models.CharField(max_length=100)
    status=models.CharField(max_length=100)



class Task_table(models.Model):
    PLAN=models.ForeignKey(Study_plan_table,on_delete=models.CASCADE)
    task_name=models.CharField(max_length=100)
    description=models.TextField()
    due_date=models.CharField(max_length=100)

    priority=models.CharField(max_length=100)

    created_date=models.CharField(max_length=100)
    status=models.CharField(max_length=100)

    start_time = models.CharField(max_length=5, blank=True, default='')
    end_time = models.CharField(max_length=5, blank=True, default='')




class AIChat_table(models.Model):

    STUDENT = models.ForeignKey(
        Students,
        on_delete=models.CASCADE
    )

    sender = models.CharField(max_length=20)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

class StudyAvailability(models.Model):

    STUDENT = models.ForeignKey(
        Students,
        on_delete=models.CASCADE
    )

    day_of_week = models.CharField(max_length=10)

    start_time = models.CharField(max_length=5)

    end_time = models.CharField(max_length=5)

    break_start = models.CharField(
        max_length=5,
        blank=True,
        default=''
    )

    break_end = models.CharField(
        max_length=5,
        blank=True,
        default=''
    )

    session_duration = models.IntegerField(default=60)

    class Meta:
        unique_together = ('STUDENT', 'day_of_week')