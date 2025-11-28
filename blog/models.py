from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Post(models.Model):
    title = models.CharField(max_length=200)
    text = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    created_date = models.DateTimeField(auto_now_add=True)
    published_date = models.DateTimeField(null=True, blank=True, default=None)

    class Meta:
        ordering = ['-published_date', '-created_date']
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'

    def __str__(self):
        return self.title

    def publish(self):
        """Method to publish a post"""
        self.published_date = timezone.now()
        self.save()

    def is_published(self):
        """Check if post is published"""
        return self.published_date is not None

    def get_excerpt(self, length=200):
        """Get excerpt of post text"""
        if len(self.text) > length:
            return self.text[:length] + '...'
        return self.text
