from django.db import models
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
from .validators import max_file_size, pdf_signature

class Profile(models.Model):
    name = models.CharField(max_length=100)
    headline = models.CharField(max_length=160)
    bio = models.TextField()
    location = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    github = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    photo = models.ImageField(upload_to='profile/', blank=True, validators=[max_file_size])
    cv = models.FileField(upload_to='cv/', blank=True, validators=[FileExtensionValidator(['pdf']),max_file_size,pdf_signature])
    def __str__(self): return self.name

class Project(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    summary = models.CharField(max_length=260)
    description = models.TextField()
    technology = models.CharField(max_length=220, help_text='Comma-separated technologies')
    category = models.CharField(max_length=60, default='Software')
    image = models.ImageField(upload_to='projects/', blank=True, validators=[max_file_size])
    repository = models.URLField(blank=True)
    demo = models.URLField(blank=True)
    featured = models.BooleanField(default=False)
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ['-featured','order','title']
    @property
    def tags(self): return [x.strip() for x in self.technology.split(',') if x.strip()]
    def __str__(self): return self.title

class Skill(models.Model):
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=80)
    level = models.PositiveSmallIntegerField(default=50, validators=[MinValueValidator(0),MaxValueValidator(100)])
    order = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ['category','order','name']
    def __str__(self): return self.name

class TimelineEntry(models.Model):
    KIND = [('education','Education'),('experience','Experience')]
    kind = models.CharField(max_length=12, choices=KIND)
    title = models.CharField(max_length=140)
    organization = models.CharField(max_length=140)
    period = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ['order','id']
        verbose_name_plural = 'Timeline entries'
    def __str__(self): return self.title

class Certificate(models.Model):
    title = models.CharField(max_length=140)
    issuer = models.CharField(max_length=140)
    issued = models.DateField(null=True, blank=True)
    credential_url = models.URLField(blank=True)
    class Meta:
        ordering = ['-issued','title']
    def __str__(self): return self.title

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    class Meta:
        ordering = ['-created_at']
    def __str__(self): return self.subject

class PageView(models.Model):
    day = models.DateField(unique=True)
    count = models.PositiveBigIntegerField(default=0)
