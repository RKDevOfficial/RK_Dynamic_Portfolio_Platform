from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from .models import Profile, Project, ContactMessage, Skill
from .forms import ContactForm
from .validators import pdf_signature, max_file_size

class PortfolioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profile=Profile.objects.create(name='Sample Developer',headline='Engineer',bio='Sample biography')
        cls.project=Project.objects.create(title='Visible project',slug='visible',summary='Example',description='Details',technology='Python, Django',published=True)
        Project.objects.create(title='Private draft',slug='draft',summary='Hidden',description='Hidden',technology='Python',published=False)
        cls.admin=get_user_model().objects.create_superuser('admin','admin@example.com','Example!Pass2026')
    def test_home(self):
        response=self.client.get(reverse('home'))
        self.assertContains(response,'Sample Developer')
        self.assertContains(response,'Visible project')
        self.assertNotContains(response,'Private draft')
    def test_public_detail(self):
        self.assertContains(self.client.get(reverse('project_detail',args=['visible'])),'Details')
    def test_draft_detail_hidden(self):
        self.assertEqual(self.client.get(reverse('project_detail',args=['draft'])).status_code,404)
    def test_tags(self): self.assertEqual(self.project.tags,['Python','Django'])
    def test_contact_submission(self):
        response=self.client.post(reverse('home'),{'name':'Visitor','email':'visitor@example.com','subject':'Hello','message':'Sample message'})
        self.assertRedirects(response,'/#contact',fetch_redirect_response=False)
        self.assertTrue(ContactMessage.objects.filter(subject='Hello',read=False).exists())
    def test_invalid_email(self):
        response=self.client.post(reverse('home'),{'name':'Visitor','email':'bad','subject':'Hello','message':'Message'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(ContactMessage.objects.count(),0)
    def test_honeypot(self):
        form=ContactForm({'name':'Bot','email':'bot@example.com','subject':'Spam','message':'Spam','website':'spam'})
        self.assertFalse(form.is_valid())
    def test_csrf(self): self.assertEqual(Client(enforce_csrf_checks=True).post(reverse('home'),{}).status_code,403)
    def test_admin_login_required(self): self.assertEqual(self.client.get(reverse('studio_home')).status_code,302)
    def test_admin_access(self):
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('studio_home')),'Welcome back, admin.')
    def test_no_cv(self): self.assertEqual(self.client.get(reverse('download_cv')).status_code,404)
    def test_skill_range(self):
        with self.assertRaises(ValidationError): Skill(name='Invalid',category='Test',level=101).full_clean()
    def test_pdf_signature(self):
        pdf_signature(SimpleUploadedFile('cv.pdf',b'%PDF-1.4\n'))
        with self.assertRaises(ValidationError): pdf_signature(SimpleUploadedFile('cv.pdf',b'Not PDF'))
    def test_file_limit(self):
        with self.assertRaises(ValidationError): max_file_size(SimpleUploadedFile('large.pdf',b'x'*(5*1024*1024+1)))

    def test_nonstaff_denied(self):
        user=get_user_model().objects.create_user('visitor',password='Example!Pass2026')
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('studio_home')).status_code,302)
        self.assertEqual(self.client.post(reverse('studio_create',args=['projects']),{}).status_code,302)
    def test_custom_login(self):
        self.assertRedirects(self.client.post(reverse('studio_login'),{'username':'admin','password':'Example!Pass2026'}),reverse('studio_home'))
    def test_admin_route_removed(self):
        self.assertEqual(self.client.get('/admin/').status_code,404)
    def test_project_management(self):
        self.client.force_login(self.admin)
        url=reverse('studio_create',args=['projects'])
        payload={'title':'New project','slug':'new-project','summary':'New','description':'Details','technology':'Python','category':'Web','order':0}
        self.assertRedirects(self.client.post(url,payload),reverse('studio_records',args=['projects']))
        project=Project.objects.get(slug='new-project')
        self.assertFalse(project.published)
        payload['published']='on'
        self.assertRedirects(self.client.post(reverse('studio_edit',args=['projects',project.pk]),payload),reverse('studio_records',args=['projects']))
        project.refresh_from_db(); self.assertTrue(project.published)
        url=reverse('studio_delete',args=['projects',project.pk])
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertTrue(Project.objects.filter(pk=project.pk).exists())
        self.client.post(url); self.assertFalse(Project.objects.filter(pk=project.pk).exists())
    def test_timeline_separation(self):
        from .models import TimelineEntry
        self.client.force_login(self.admin)
        obj=TimelineEntry.objects.create(kind='experience',title='Job',organization='Org',period='2026')
        self.assertEqual(self.client.get(reverse('studio_edit',args=['education',obj.pk])).status_code,404)
        self.assertRedirects(self.client.post(reverse('studio_create',args=['education']),{'title':'Degree','organization':'University','period':'2026','order':0}),reverse('studio_records',args=['education']))
        self.assertTrue(TimelineEntry.objects.filter(title='Degree',kind='education').exists())
    def test_page_view_counter(self):
        from .models import PageView
        self.client.get(reverse('home')); self.client.get(reverse('project_detail',args=['visible']))
        self.assertEqual(PageView.objects.get().count,2)
        self.client.force_login(self.admin); self.client.get(reverse('home'))
        self.assertEqual(PageView.objects.get().count,2)
    def test_message_action(self):
        msg=ContactMessage.objects.create(name='Visitor',email='v@example.com',subject='Hello',message='Message')
        self.client.force_login(self.admin)
        url=reverse('studio_message_action',args=[msg.pk,'read'])
        self.assertEqual(self.client.get(url).status_code,405)
        self.client.post(url); msg.refresh_from_db(); self.assertTrue(msg.read)
    def test_profile_update(self):
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.post(reverse('studio_profile'),{'name':'Updated','headline':'Engineer','bio':'New biography'}),reverse('studio_profile'))
        self.profile.refresh_from_db(); self.assertEqual(self.profile.name,'Updated')
    def test_dashboard_csrf(self):
        client=Client(enforce_csrf_checks=True); client.force_login(self.admin)
        self.assertEqual(client.post(reverse('studio_delete',args=['projects',self.project.pk])).status_code,403)
