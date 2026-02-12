from rest_framework import serializers
from .models import Topic,Resource,Vote,Comment,UserPic
from django.contrib.auth.models import User


class LoginUserSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class RegisterUserSerializer(serializers.Serializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    email = serializers.EmailField()
    username = serializers.CharField()
    password = serializers.CharField(write_only=True,min_length=8)


class UserPicSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPic
        fields = ('id','image')

class UserSerializer(serializers.ModelSerializer):
    userpic = UserPicSerializer(read_only=True)
    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name', 'userpic')
        read_only_fields = fields

class TopicSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    created_by_id = serializers.PrimaryKeyRelatedField(source='created_by',queryset=User.objects.all(),write_only=True)
    class Meta:
        model = Topic
        fields = ('id', 'name', 'slug', 'description', 'created_at', 'created_by','created_by_id')

class ResourceSerializer(serializers.ModelSerializer):
    topic_id = serializers.PrimaryKeyRelatedField(source='topic',queryset=Topic.objects.all(),write_only=True)
    topic = serializers.PrimaryKeyRelatedField(read_only=True)
    submitted_by = UserSerializer(read_only=True)
    submitted_by_id = serializers.PrimaryKeyRelatedField(source='submitted_by',queryset=User.objects.all(),write_only=True)
    class Meta:
        model = Resource
        fields = ('id','topic','submitted_by','title','url','resource_type','created_at','topic_id','submitted_by_id')        


class VoteSerializer(serializers.ModelSerializer):
    voted_by = UserSerializer(read_only=True)
    resource = ResourceSerializer(read_only=True)
    voted_by_id = serializers.PrimaryKeyRelatedField(source='voted_by',queryset=User.objects.all(),write_only=True)
    resource_id = serializers.PrimaryKeyRelatedField(source='resource',queryset=Resource.objects.all(),write_only=True)
    class Meta:
        model = Vote
        fields = ('id','voted_by','resource','vote_type','created_at','voted_by_id','resource_id')

class CommentSerializer(serializers.ModelSerializer):
    comment_by = UserSerializer(read_only=True)
    resource = ResourceSerializer(read_only=True)
    comment_by_id = serializers.PrimaryKeyRelatedField(source='comment_by',queryset=User.objects.all(),write_only=True)
    resource_id = serializers.PrimaryKeyRelatedField(source='resource',queryset=Resource.objects.all(),write_only=True)
    parent_comment_id = serializers.PrimaryKeyRelatedField(source='parent_comment',queryset=Comment.objects.all(),required=False,allow_null=True,write_only=True)
    class Meta:
        model = Comment
        fields = ('id','comment_by','resource','content','created_at','comment_by_id','resource_id','parent_comment_id')

class AddingCommentSerializer(serializers.ModelSerializer):
    comment_by = UserSerializer(read_only=True)
    comment_by_id = serializers.PrimaryKeyRelatedField(source='comment_by',queryset=User.objects.all(),write_only=True)
    resource_id = serializers.PrimaryKeyRelatedField(source='resource',queryset=Resource.objects.all(),write_only=True)
    class Meta:
        model = Comment
        fields = ('id','comment_by','resource','content','created_at','comment_by_id','resource_id')
        extra_kwargs = {
            'resource':{'read_only':True}
        }
# Login user Vote and Resource serializers
class ResourceSerializerForLoggedInUser(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ('id','topic','title','url','resource_type','created_at')
        extra_kwargs = {
            'id':{'read_only':True},
            'topic':{'read_only':True},
            'created_at':{'read_only':True}
        }


class ResourceSerializerForComment(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ('topic','title')

class VoteSerializerForLoggedInUser(serializers.ModelSerializer):
    resource = ResourceSerializerForComment(read_only=True)
    class Meta:
        model = Vote
        fields = ('id','resource','vote_type','created_at')

class CommentSerializerForLoggedInUser(serializers.ModelSerializer):
    resource = ResourceSerializerForComment(read_only=True)
    class Meta:
        model = Comment
        fields = ('id','resource','content','created_at')
        # extra_kwargs = {
        #     'resource':{'read_only':True}
        # }

class UpdatingLoggedInUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id','first_name','last_name','username','email','password')

class UploadingPicSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPic
        fields = ['id','user','image']
        extra_kwargs = {
            'user': {'read_only': True}
        }