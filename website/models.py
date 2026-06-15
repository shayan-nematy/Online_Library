from django.db import models
from django.conf import settings

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200)
    summary = models.TextField(null=True)
    author = models.CharField(max_length=100)
    publish_date = models.DateField()
    shabak = models.CharField(max_length=20, unique=True)
    image = models.ImageField(upload_to="image_books/", blank=True, null=True)
    categories = models.ManyToManyField(Category, related_name="books") 
    status = models.BooleanField(default=0)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    
    
    class Meta:
        ordering = ['-created_date']
    
    def __str__(self):
        return "{} - {}".format(self.title , self.author)

    
    
class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="favorited_by",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "book")    # هرکاربر هرکتاب رو فقط یکبار میتونه اد کنه
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} ♥ {self.book}"