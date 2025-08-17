from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Categories"
    
    def __str__(self):
        return self.name

class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']  # Newest first
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('post_detail', args=[self.slug])
    
class Contact(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField()
    subject=models.CharField(max_length=200)
    mobile=models.IntegerField()
    message=models.TextField(max_length=500)
    submitted=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name}-{self.subject}"


class Comment(models.Model):
    
    class Rating(models.TextChoices):
         ONE_STAR = '1', '⭐ One Star'
         TWO_STARS = '2', '⭐⭐ Two Stars'
         THREE_STARS = '3', '⭐⭐⭐ Three Stars'
         FOUR_STARS = '4', '⭐⭐⭐⭐ Four Stars'
         FIVE_STARS = '5', '⭐⭐⭐⭐⭐ Five Stars'

    post= models.ForeignKey(Post,related_name="comments",on_delete=models.CASCADE) 
    comment=models.TextField(max_length=100)
    author=models.ForeignKey(User,on_delete=models.CASCADE)
    rating=models.CharField(max_length=1,
                            choices=Rating.choices,
                            default="give rating")                 
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__ (self):
        return self.rating