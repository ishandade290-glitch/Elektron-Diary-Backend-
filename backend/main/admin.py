from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, EmailVerificationCode, Subject, Lesson, Homework, Remind

# =======================
# USER ADMIN
# =======================

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id","username", "email", "level", "points", "is_staff")
    list_filter = ("level", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "email")
    ordering = ("-date_joined",)

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Дополнительная информация", {
            "fields": ("avatar", "points", "level")
        }),
    )

# =======================
# EMAIL VERIFICATION
# =======================

@admin.register(EmailVerificationCode)
class EmailVerificationCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code", "created_at", "expires_at", "is_verified", "is_expired_display")
    list_filter = ("is_verified", "created_at")
    search_fields = ("user__username", "user__email", "code")
    readonly_fields = ("created_at", "expires_at")

    def is_expired_display(self, obj):
        return obj.is_expired()
    is_expired_display.boolean = True
    is_expired_display.short_description = "Expired"

# =======================
# SUBJECT ADMIN
# =======================

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("title",)
    search_fields = ("title",)

# =======================
# HOMEWORK INLINE (внутри Lesson)
# =======================

class HomeworkInline(admin.TabularInline):
    model = Homework
    extra = 1
    fields = ("title", "deadline", "difficulty", "is_completed")
    show_change_link = True

# =======================
# LESSON ADMIN
# =======================

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("subject", "date", "start_time", "end_time")
    list_filter = ("subject", "date")
    search_fields = ("subject__title",)
    filter_horizontal = ("users",)
    inlines = [HomeworkInline]
    date_hierarchy = "date"

# =======================
# HOMEWORK ADMIN
# =======================

@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ("title", "lesson", "deadline", "difficulty", "is_completed", "created_at")
    list_filter = ("difficulty", "is_completed", "deadline")
    search_fields = ("title", "lesson__subject__title")
    readonly_fields = ("created_at",)
    date_hierarchy = "deadline"

# =======================
# REMIND ADMIN
# =======================

@admin.register(Remind)
class RemindAdmin(admin.ModelAdmin):
    list_display = ("user", "homework", "remind_at", "is_sent")
    list_filter = ("is_sent", "remind_at")
    search_fields = ("user__username", "homework__title")
    date_hierarchy = "remind_at"