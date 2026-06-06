from django.contrib.auth.models import AbstractBaseUser
from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class User(AbstractBaseUser):
    user_name = models.CharField(max_length = 1000, blank = False, null = False, unique = False)
    email_id = models.EmailField( blank = False, null= False,unique = True)
    contact_no = models.CharField(max_length = 15, blank=False, null= False, unique=True)
    user_role = models.CharField(max_length=10, blank = False, null = False, unique = False)
    city = models.CharField(max_length = 50, blank= False, null= False, unique= False)
    gender = models.CharField(max_length = 10, blank= False, null= False, unique= False)
    passkey = models.CharField(max_length=100,blank=False, null=False, unique=False)

    USERNAME_FIELD = "email_id"   # Django will use email for login
    REQUIRED_FIELDS = ["user_name"]

    class Meta:
        db_table = "users"

    def set_password(self, raw_password):
        self.passkey = make_password(raw_password)
 
    def check_password(self, raw_password):
        return check_password(raw_password, self.passkey)
    
    def __str__(self):
        return self.user_id
    