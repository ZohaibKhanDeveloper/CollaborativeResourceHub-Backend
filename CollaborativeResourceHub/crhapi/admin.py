from django.contrib.admin import site
from .models import Topic,Resource,Vote,Comment,UserPic
site.register(Topic)
site.register(Resource)
site.register(Vote)
site.register(Comment)
site.register(UserPic)