from django.contrib import admin
from .models import Profile, Project, Skill, TimelineEntry, Certificate, ContactMessage
admin.site.site_header = 'RK Portfolio Studio'
admin.site.site_title = 'RK Portfolio'
admin.site.index_title = 'Content management workspace'
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not Profile.objects.exists()
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title','category','featured','published','order')
    list_filter = ('category','published','featured')
    list_editable = ('featured','published','order')
    search_fields = ('title','technology','summary')
    prepopulated_fields = {'slug':('title',)}
@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name','category','level','order')
    list_filter = ('category',)
    list_editable = ('level','order')
@admin.register(TimelineEntry)
class TimelineAdmin(admin.ModelAdmin):
    list_display = ('title','kind','organization','period','order')
    list_filter = ('kind',)
    list_editable = ('order',)
@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('title','issuer','issued')
    search_fields = ('title','issuer')
@admin.register(ContactMessage)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('subject','name','email','created_at','read')
    list_filter = ('read','created_at')
    search_fields = ('name','email','subject','message')
    readonly_fields = ('name','email','subject','message','created_at')
    actions = ['mark_read','mark_unread']
    def has_add_permission(self, request): return False
    @admin.action(description='Mark selected messages as read')
    def mark_read(self, request, queryset): queryset.update(read=True)
    @admin.action(description='Mark selected messages as unread')
    def mark_unread(self, request, queryset): queryset.update(read=False)
