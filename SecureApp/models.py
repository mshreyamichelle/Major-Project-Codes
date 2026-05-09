

# Create your models here.
from django.db import models

class DataSharing(models.Model):
    username = models.CharField(max_length=100)
    filename = models.CharField(max_length=200)
    policy = models.CharField(max_length=100)
    verification_code = models.CharField(max_length=500)
    upload_date = models.CharField(max_length=100)
    file_cid = models.CharField(max_length=255, null=True)
    

class Domain(models.Model):
    name = models.CharField(max_length=100)


class User(models.Model):
    username = models.CharField(max_length=100)
    domain = models.ForeignKey(Domain, on_delete=models.CASCADE)


class Policy(models.Model):
    subject = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subject')
    object_owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='object')
    permission = models.IntegerField()  # 1 = allow


class Certificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    public_key = models.CharField(max_length=255)

class UserData(models.Model):
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=25)
    phone = models.CharField(max_length=10)
    email = models.CharField(max_length=50)
    dept = models.CharField(max_length=25)
    domain = models.CharField(max_length=10)
    iot_id = models.CharField(max_length=100)