from functools import wraps
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.contrib.auth import logout
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST, require_http_methods
from django.utils import timezone
from datetime import timedelta
from .models import Profile, Project, Skill, TimelineEntry, Certificate, ContactMessage, PageView

staff_only = user_passes_test(lambda u: u.is_active and u.is_staff, login_url='studio_login')

class StaffLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError('This workspace is restricted to staff accounts.')

class StudioLogin(LoginView):
    template_name = 'dashboard/login.html'
    authentication_form = StaffLoginForm
    next_page = reverse_lazy('studio_home')

class StudioPassword(PasswordChangeView):
    template_name = 'dashboard/form.html'
    success_url = reverse_lazy('studio_home')
    def get_context_data(self, **kwargs):
        return super().get_context_data(**kwargs, title='Change password', back_url=reverse_lazy('studio_home'))
    def form_valid(self, form):
        messages.success(self.request, 'Password updated.')
        return super().form_valid(form)

# Fixed allowlist: no arbitrary model or field names supplied by clients.
SECTIONS = {
    'projects': (Project, 'Projects', ['title','slug','summary','description','technology','category','image','repository','demo','featured','published','order'], ['title','category','published'], None),
    'skills': (Skill, 'Skills', ['name','category','level','order'], ['name','category','level'], None),
    'education': (TimelineEntry,'Education',['title','organization','period','description','order'],['title','organization','period'], 'education'),
    'experience': (TimelineEntry,'Experience',['title','organization','period','description','order'],['title','organization','period'], 'experience'),
    'certificates': (Certificate,'Certificates',['title','issuer','issued','credential_url'],['title','issuer','issued'],None),
}

def section(key):
    from django.http import Http404
    if key not in SECTIONS: raise Http404('Unknown section')
    model,title,fields,columns,kind=SECTIONS[key]
    qs=model.objects.all()
    if kind: qs=qs.filter(kind=kind)
    return model,title,fields,columns,kind,qs

def form_class(model, fields):
    return forms.modelform_factory(model, fields=fields, widgets={'issued':forms.DateInput(format='%Y-%m-%d',attrs={'type':'date'})} if model is Certificate else {})

@staff_only
@require_http_methods(['GET'])
def overview(request):
    today=timezone.localdate()
    days=[today-timedelta(days=i) for i in range(6,-1,-1)]
    counts=dict(PageView.objects.filter(day__in=days).values_list('day','count'))
    maximum=max([1,*counts.values()])
    chart=[{'label':d.strftime('%a'),'count':counts.get(d,0),'height':round(100*counts.get(d,0)/maximum)} for d in days]
    from django.db.models import Sum
    stats=[('Projects',Project.objects.count()),('Published',Project.objects.filter(published=True).count()),('Page views',PageView.objects.aggregate(total=Sum('count'))['total'] or 0),('Unread messages',ContactMessage.objects.filter(read=False).count())]
    return render(request,'dashboard/overview.html',{'title':'Overview','stats':stats,'chart':chart,'recent':Project.objects.order_by('-pk')[:5],'inbox':ContactMessage.objects.all()[:4]})

@staff_only
@require_http_methods(['GET','POST'])
def edit_profile(request):
    instance=Profile.objects.order_by('pk').first() or Profile()
    cls=form_class(Profile,['name','headline','bio','location','email','github','linkedin','photo','cv'])
    form=cls(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,instance=instance)
    if request.method=='POST' and form.is_valid():
        form.save(); messages.success(request,'Profile and CV saved.'); return redirect('studio_profile')
    return render(request,'dashboard/form.html',{'title':'Profile & CV','form':form,'active':'profile','back_url':reverse_lazy('studio_home')})

@staff_only
@require_http_methods(['GET'])
def records(request,key):
    model,title,fields,columns,kind,qs=section(key)
    rows=[{'pk':obj.pk,'cells':[('Yes' if getattr(obj,c) else 'No') if isinstance(getattr(obj,c),bool) else getattr(obj,c) for c in columns]} for obj in qs]
    return render(request,'dashboard/records.html',{'title':title,'active':key,'key':key,'columns':[model._meta.get_field(c).verbose_name for c in columns],'rows':rows})

@staff_only
@require_http_methods(['GET','POST'])
def edit_record(request,key,pk=None):
    model,title,fields,columns,kind,qs=section(key)
    obj=get_object_or_404(qs,pk=pk) if pk is not None else model()
    if kind: obj.kind=kind
    cls=form_class(model,fields)
    form=cls(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,instance=obj)
    if request.method=='POST' and form.is_valid():
        form.save(); messages.success(request,'Record saved.'); return redirect('studio_records',key=key)
    return render(request,'dashboard/form.html',{'title':('Edit ' if pk else 'Add to ')+title,'active':key,'form':form,'back_url':reverse_lazy('studio_records',kwargs={'key':key})})

@staff_only
@require_http_methods(['GET','POST'])
def delete_record(request,key,pk):
    *_,qs=section(key)
    obj=get_object_or_404(qs,pk=pk)
    if request.method=='POST':
        obj.delete(); messages.success(request,'Record deleted.'); return redirect('studio_records',key=key)
    return render(request,'dashboard/confirm.html',{'title':'Delete record','object':obj,'back_url':reverse_lazy('studio_records',kwargs={'key':key})})

@staff_only
@require_http_methods(['GET'])
def inbox(request):
    return render(request,'dashboard/inbox.html',{'title':'Messages','active':'messages','inbox':ContactMessage.objects.all()})

@staff_only
@require_POST
def message_action(request,pk,action):
    obj=get_object_or_404(ContactMessage,pk=pk)
    if action=='read': obj.read=True; obj.save(update_fields=['read'])
    elif action=='unread': obj.read=False; obj.save(update_fields=['read'])
    elif action=='delete': obj.delete()
    else:
        from django.http import Http404
        raise Http404()
    return redirect('studio_inbox')

@staff_only
@require_POST
def logout_view(request):
    logout(request); return redirect('studio_login')
