from django.db import models


class UserRegistrationModel(models.Model):
    name = models.CharField(max_length=100)
    loginid = models.CharField(unique=True, max_length=100)
    password = models.CharField(max_length=255)  # Stores bcrypt hash
    mobile = models.CharField(unique=True, max_length=15)
    email = models.EmailField(unique=True, max_length=150)
    locality = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    status = models.CharField(max_length=20, default='activated')
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return self.loginid

    class Meta:
        db_table = 'UserRegistrations'