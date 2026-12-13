from django.shortcuts import render, get_object_or_404, redirect
from django.http import FileResponse, Http404
from django.contrib import messages
from django.views.decorators.http import require_http_methods, require_safe
from .models import Profile, Project, Skill, TimelineEntry, Certificate, PageView
from .forms import ContactForm
from django.utils import timezone
from django.db.models import F

def record_view(request):
    if request.method == "GET" and not request.user.is_staff:
        row, _ = PageView.objects.get_or_create(day=timezone.localdate())
        PageView.objects.filter(pk=row.pk).update(count=F("count")+1)

def profile(): return Profile.objects.order_by('pk').first()

@require_http_methods(['GET','POST'])
def home(request):
    form = ContactForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request,'Your message has been saved. Thank you!')
        return redirect('/#contact')
    record_view(request)
    projects = Project.objects.filter(published=True)
    return render(request,'portfolio/home.html',{'profile':profile(),'projects':projects,'categories':sorted(set(projects.values_list('category',flat=True))),'skills':Skill.objects.all(),'education':TimelineEntry.objects.filter(kind='education'),'experience':TimelineEntry.objects.filter(kind='experience'),'certificates':Certificate.objects.all(),'form':form})

@require_safe
def project_detail(request, slug):
    project=get_object_or_404(Project,published=True,slug=slug)
    record_view(request)
    return render(request,'portfolio/detail.html',{'profile':profile(),'project':project})

@require_safe
def download_cv(request):
    p = profile()
    if not p or not p.cv: raise Http404('CV not uploaded')
    try:
        return FileResponse(p.cv.open('rb'),as_attachment=True,filename='portfolio-cv.pdf',content_type='application/pdf')
    except FileNotFoundError:
        raise Http404('CV file not found')
