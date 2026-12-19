
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")

        email = self.normalize_email(email)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None

    email = models.EmailField(unique=True)
    companies = models.ManyToManyField("company.Company",related_name="users",blank=True)
    current_company = models.ForeignKey("company.Company",on_delete=models.SET_NULL,null=True,blank=True,related_name="current_users")
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email
    
    def clean(self):
        super().clean()

        if (
            self.current_company_id
            and self.pk
            and not self.companies.filter(
                pk=self.current_company_id
            ).exists()
        ):
            from django.core.exceptions import ValidationError

            raise ValidationError({
                "current_company": (
                    "Selected company must belong to the user's companies."
                )
            })

