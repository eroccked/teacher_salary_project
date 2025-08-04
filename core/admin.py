from django.contrib import admin
from .models import LessonType, LessonConducted

@admin.register(LessonType)
class LessonTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'rate', 'unit')
    search_fields = ('name',)
    list_filter = ('unit',)

@admin.register(LessonConducted)
class LessonConductedAdmin(admin.ModelAdmin):
    list_display = ('lesson_type', 'date', 'quantity', 'income')
    list_filter = ('lesson_type', 'date')
    search_fields = ('lesson_type__name',)
    date_hierarchy = 'date' # Дозволяє зручну навігацію по датах
    readonly_fields = ('income',) # Поле доходу буде розраховуватися автоматично і не буде редагованим