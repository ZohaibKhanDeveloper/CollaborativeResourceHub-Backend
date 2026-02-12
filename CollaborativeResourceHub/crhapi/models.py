from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class UserPic(models.Model):
    def nameFile(self,filename):
        return '/'.join(['images',str(self.user.username),filename])
    user = models.OneToOneField(User,on_delete=models.CASCADE)
    image = models.ImageField(upload_to=nameFile,blank=True)

class Topic(models.Model):
    name = models.CharField(max_length=100,unique=True)
    slug = models.SlugField(max_length=250,unique=True,null=False)
    description = models.TextField()
    created_by = models.ForeignKey(User,on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
class Resource(models.Model):
    topic = models.ForeignKey(Topic,on_delete=models.CASCADE)
    submitted_by = models.ForeignKey(User,on_delete=models.CASCADE)  
    title = models.CharField(max_length=255,null=False)
    url = models.URLField(max_length=255,unique=True,null=False)  
    resource_type = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.topic.name
    
class Vote(models.Model):
    voted_by = models.ForeignKey(User,on_delete=models.CASCADE)  
    resource = models.ForeignKey(Resource,on_delete=models.CASCADE)
    vote_type = models.SmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.voted_by.username
    
class Comment(models.Model):
    comment_by = models.ForeignKey(User,on_delete=models.CASCADE)  
    resource = models.ForeignKey(Resource,on_delete=models.CASCADE)
    parent_comment = models.ForeignKey('self',null=True,blank=True,on_delete=models.SET_NULL)  
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content[:20]+"..."  