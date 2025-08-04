# core/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from datetime import datetime
from .models import LessonType, LessonConducted
from .forms import LessonConductedForm, LessonTypeForm, NewLessonTypeForm, CustomUserCreationForm
from django.db.models import Sum, F
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages

@login_required
def home(request):
    # Головна сторінка, поки що пуста
    return render(request, 'core/home.html')

@login_required
def add_lesson(request):
    if request.method == 'POST':
        form = LessonConductedForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            # Дохід розрахується автоматично в методі save моделі LessonConducted
            lesson.save()
            return redirect('home')  # Перенаправляємо на головну сторінку після збереження
    else:
        form = LessonConductedForm()
    return render(request, 'core/add_lesson.html', {'form': form})

@login_required
def reports(request):
    # Отримуємо параметри для фільтрації з URL-адреси
    # Наприклад: /reports/?start_date=2024-01-01&end_date=2024-01-31&report_type=month
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    report_type = request.GET.get('report_type', 'month')  # 'month' або 'custom'

    today = timezone.localdate()
    current_month_start = today.replace(day=1)
    next_month_start = (current_month_start + timedelta(days=32)).replace(
        day=1)  # Щоб отримати початок наступного місяця
    current_month_end = next_month_start - timedelta(days=1)

    lessons = LessonConducted.objects.all()
    total_income = 0
    detailed_report = {}  # Для деталізації по типам занять

    if report_type == 'month':
        # Звіт за поточний місяць за замовчуванням
        start_date = current_month_start
        end_date = current_month_end
    elif start_date_str and end_date_str:
        # Звіт за довільний період
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            # Якщо дати некоректні, повертаємось до поточного місяця
            start_date = current_month_start
            end_date = current_month_end
            report_type = 'month'
    else:
        # Якщо немає параметрів або вони некоректні, беремо поточний місяць
        start_date = current_month_start
        end_date = current_month_end
        report_type = 'month'

    # Фільтруємо заняття за датами
    lessons = lessons.filter(date__range=(start_date, end_date)).order_by('-date')

    # Розраховуємо загальний дохід
    total_income = lessons.aggregate(total=Sum('income'))['total'] or 0

    # Розраховуємо детальний звіт по типам занять
    # Ми хочемо отримати 'lesson_type__name' як ключ і суму 'income' для цього типу
    detailed_report_query = lessons.values('lesson_type__name').annotate(
        total_quantity=Sum('quantity'),
        total_income_type=Sum('income')
    ).order_by('lesson_type__name')

    detailed_report_list = []
    for item in detailed_report_query:
        detailed_report_list.append({
            'name': item['lesson_type__name'],
            'total_quantity': item['total_quantity'],
            'total_income': item['total_income_type']
        })

    context = {
        'lessons': lessons,  # Усі відфільтровані заняття
        'total_income': total_income,
        'start_date': start_date,
        'end_date': end_date,
        'report_type': report_type,
        'detailed_report': detailed_report_list,
    }
    return render(request, 'core/reports.html', context)

@login_required
def profile(request):
    # Форми для редагування існуючих типів занять
    lesson_types = LessonType.objects.all()
    existing_forms = []
    for lt in lesson_types:
        existing_forms.append(LessonTypeForm(instance=lt, prefix=f'existing_{lt.id}'))  # Змінено префікс

    # Форма для додавання нового типу заняття
    new_lesson_type_form = NewLessonTypeForm()

    if request.method == 'POST':
        # Обробка форми для додавання нового типу заняття
        if 'add_new_type' in request.POST:  # Перевіряємо, чи була відправлена форма додавання
            new_lesson_type_form = NewLessonTypeForm(request.POST)
            if new_lesson_type_form.is_valid():
                new_lesson_type_form.save()
                return redirect('profile')  # Перенаправляємо, щоб оновити список

        # Обробка форм для редагування існуючих типів занять
        for lt in lesson_types:
            form = LessonTypeForm(request.POST, instance=lt, prefix=f'existing_{lt.id}')  # Змінено префікс
            if form.is_valid():
                form.save()
        return redirect('profile')  # Перенаправляємо після збереження всіх змін

    context = {
        'existing_forms': existing_forms,
        'new_lesson_type_form': new_lesson_type_form,
    }
    return render(request, 'core/profile.html', context)

@login_required
def delete_lesson_type(request, pk):
    lesson_type = get_object_or_404(LessonType, pk=pk)
    if request.method == 'POST':
        try:
            lesson_type.delete()
            # Додамо повідомлення про успішне видалення
            from django.contrib import messages
            messages.success(request, f"Тип заняття '{lesson_type.name}' успішно видалено.")
        except Exception as e:
            # Додамо повідомлення про помилку, якщо видалити не вдалося (наприклад, через пов'язані заняття)
            from django.contrib import messages
            messages.error(request,
                           f"Не вдалося видалити тип заняття '{lesson_type.name}': {e}. Можливо, існують проведені заняття цього типу.")
        return redirect('profile')
    # Якщо запит GET, можна показати сторінку підтвердження видалення,
    # але для простоти ми просто перенаправляємо на профіль.
    return redirect('profile')

@login_required
def delete_lesson_conducted(request, pk):
    lesson_conducted = get_object_or_404(LessonConducted, pk=pk)
    if request.method == 'POST':
        lesson_conducted.delete()
        from django.contrib import messages
        messages.success(request, "Запис про заняття успішно видалено.")
        return redirect('reports')  # Перенаправляємо на сторінку звітів
    return redirect('reports')

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Автоматичний вхід після реєстрації
            messages.success(request, "Реєстрація успішна! Ласкаво просимо.")
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})