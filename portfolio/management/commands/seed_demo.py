from django.core.management.base import BaseCommand
from portfolio.models import Profile, Project, Skill, TimelineEntry, Certificate
class Command(BaseCommand):
    help = 'Create fictional sample content without overwriting existing records.'
    def handle(self,*args,**kwargs):
        if not Profile.objects.exists():
            Profile.objects.create(name='RK Developer',headline='Software engineer & creative technologist',bio='I build practical, reliable software with a focus on intuitive interfaces, data and automation. This is a sample profile; replace it with your own information.',location='Kampala, Uganda')
        for title,slug,summary,tech,cat in [('API Observatory','api-observatory','Monitor API availability and latency in real time.','Python, FastAPI, JavaScript','Web'),('Data Studio','data-studio','Transform web content into structured datasets.','Python, BeautifulSoup, Flask','Data'),('Vision Lab','vision-lab','Explore real-time computer vision and image processing.','Python, OpenCV','AI')]:
            Project.objects.get_or_create(slug=slug,defaults={'title':title,'summary':summary,'description':summary+' This is fictional demonstration content. Edit it in the administration dashboard.','technology':tech,'category':cat,'featured':True})
        for name,category,level in [('Python','Backend',85),('Django','Backend',75),('JavaScript','Frontend',70),('HTML & CSS','Frontend',85),('SQL','Data',75)]:
            Skill.objects.get_or_create(name=name,category=category,defaults={'level':level})
        TimelineEntry.objects.get_or_create(title='Computer Science studies',kind='education',defaults={'organization':'Example University','period':'2024 – present','description':'Sample academic record.'})
        TimelineEntry.objects.get_or_create(title='Independent developer',kind='experience',defaults={'organization':'Personal projects','period':'2025 – present','description':'Sample experience building software projects.'})
        Certificate.objects.get_or_create(title='Sample web development certificate',issuer='Example Learning Institute')
        self.stdout.write(self.style.SUCCESS('Sample portfolio is ready. Replace fictional records before publishing.'))
