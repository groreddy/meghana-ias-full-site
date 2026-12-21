from django.contrib import admin
from .models import Course, Enrollment, Exam, Material, Question, Attempt

admin.site.site_header = "Meghana IAS Academy"
admin.site.register(Course)
admin.site.register(Material)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "active", "payment_reference", "created")
    list_filter = ("active", "course")
    search_fields = ("student__username", "student__email", "payment_reference")


class Questions(admin.StackedInline):
    model = Question
    extra = 1


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    inlines = [Questions]
    list_display = ("title", "course", "published")


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("student", "exam", "score", "total", "submitted")
    list_filter = ("exam",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
