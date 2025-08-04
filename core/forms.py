from django import forms
from .models import LessonConducted, LessonType
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class LessonConductedForm(forms.ModelForm):
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Дата проведення"
    )

    class Meta:
        model = LessonConducted
        fields = ['lesson_type', 'date', 'quantity']
        labels = {
            'lesson_type': 'Тип заняття',
            'quantity': 'Кількість одиниць',
        }


class LessonTypeForm(forms.ModelForm):
    class Meta:
        model = LessonType
        fields = ['name', 'rate', 'unit']
        labels = {
            'name': 'Назва типу заняття',
            'rate': 'Ставка за одиницю',
            'unit': 'Одиниця виміру',
        }
        widgets = {
            'unit': forms.TextInput(attrs={'readonly': 'readonly'})  # Робимо поле "одиниця виміру" тільки для читання
        }


class NewLessonTypeForm(forms.ModelForm):
    class Meta:
        model = LessonType
        fields = ['name', 'rate', 'unit']
        labels = {
            'name': 'Назва типу заняття',
            'rate': 'Ставка за одиницю',
            'unit': 'Одиниця виміру',
        }
        widgets = {
            'unit': forms.TextInput(attrs={'value': 'кількість', 'placeholder': 'кількість'})  # Початкове значення
        }


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email") # Дозволяємо також вказувати email при реєстрації
        labels = {
            "username": "Ім'я користувача",
            "email": "Електронна пошта",
        }