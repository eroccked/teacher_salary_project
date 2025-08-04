from django.db import models
from django.utils import timezone  # Імпортуємо timezone для роботи з датами
from django.contrib.auth.models import User


class LessonType(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Назва типу заняття"
    )
    rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Ставка за одиницю"
    )
    unit = models.CharField(
        max_length=50,
        default="кількість",  # За замовчуванням "кількість"
        verbose_name="Одиниця виміру"
    )

    class Meta:
        verbose_name = "Тип заняття"
        verbose_name_plural = "Типи занять"

    def __str__(self):
        return f"{self.name} ({self.rate} грн за {self.unit})"


class LessonConducted(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='lessons_conducted',
        verbose_name="Користувач"
    )
    lesson_type = models.ForeignKey(
        LessonType,
        on_delete=models.PROTECT,  # Запобігає видаленню LessonType, якщо на нього є посилання
        related_name='conducted_lessons',
        verbose_name="Тип заняття"
    )
    date = models.DateField(
        default=timezone.now,  # За замовчуванням сьогоднішня дата
        verbose_name="Дата проведення"
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Кількість одиниць"
    )
    income = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Отриманий дохід"
    )

    class Meta:
        verbose_name = "Проведене заняття"
        verbose_name_plural = "Проведені заняття"
        ordering = ['-date']  # Сортування за датою від нових до старих

    def save(self, *args, **kwargs):
        # Якщо дохід не встановлено, розрахувати його на основі поточної ставки LessonType
        if not self.income:
            self.income = self.lesson_type.rate * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"Заняття '{self.lesson_type.name}' від {self.date}: "
            f"{self.quantity} {self.lesson_type.unit}, Дохід: {self.income} грн"
        )
