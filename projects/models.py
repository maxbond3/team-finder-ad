from django.conf import settings
from django.db import models

from team_finder.constants import MAX_PROJECT_NAME_LENGTH, MAX_PROJECT_STATUS_LENGTH


class Project(models.Model):
    class Status(models.TextChoices):
        OPEN = ("open", "Open")
        CLOSED = ("closed", "Closed")

    name = models.CharField("Название проекта", max_length=MAX_PROJECT_NAME_LENGTH)
    description = models.TextField("Описание проекта", blank=True, default="")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Автор проекта",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    github_url = models.URLField("Ссылка на GitHub", blank=True, default="")
    status = models.CharField(
        "Статус",
        max_length=MAX_PROJECT_STATUS_LENGTH,
        choices=Status.choices,
        default=Status.OPEN,
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="participated_projects",
        verbose_name="Участники",
        blank=True,
    )

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"

    def __str__(self):
        return self.name
