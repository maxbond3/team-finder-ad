from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models

from team_finder.constants import (
    MAX_ABOUT_LENGTH,
    MAX_PHONE_LENGTH,
    MAX_SKILL_NAME_LENGTH,
    MAX_USER_NAME_LENGTH,
)

from .utils import generate_default_avatar


class Skill(models.Model):
    name = models.CharField("Название навыка", max_length=MAX_SKILL_NAME_LENGTH, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Навык"
        verbose_name_plural = "Навыки"

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, surname=surname, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name="admin", surname="admin", password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self.create_user(email, name, surname, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Email", unique=True)
    name = models.CharField("Имя", max_length=MAX_USER_NAME_LENGTH)
    surname = models.CharField("Фамилия", max_length=MAX_USER_NAME_LENGTH)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    phone = models.CharField("Телефон", max_length=MAX_PHONE_LENGTH, blank=True, default="")
    github_url = models.URLField("Ссылка на GitHub", blank=True, default="")
    about = models.TextField("О себе", max_length=MAX_ABOUT_LENGTH, blank=True, default="")
    skills = models.ManyToManyField(Skill, verbose_name="Навыки", related_name="users", blank=True)

    is_active = models.BooleanField("Активен", default=True)
    is_staff = models.BooleanField("Администратор", default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    class Meta:
        ordering = ("-id",)
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"

    def save(self, *args, **kwargs):
        if not self.avatar:
            self.avatar = generate_default_avatar(self.name)
        super().save(*args, **kwargs)
