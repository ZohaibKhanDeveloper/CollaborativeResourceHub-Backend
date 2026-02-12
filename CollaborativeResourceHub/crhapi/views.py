from rest_framework.response import Response
from .serializers import (TopicSerializer,LoginUserSerializer,RegisterUserSerializer,ResourceSerializer,
VoteSerializer,CommentSerializer,UserSerializer,VoteSerializerForLoggedInUser,CommentSerializerForLoggedInUser,
UpdatingLoggedInUserSerializer,AddingCommentSerializer,ResourceSerializerForLoggedInUser,UploadingPicSerializer)
from .models import Topic,Resource,Vote,Comment,UserPic
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.decorators import api_view,permission_classes,authentication_classes
from rest_framework.permissions import IsAdminUser,IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication
from django.core.paginator import Paginator
import math
from datetime import date
import calendar
# Below are the views for login, logout and registeration of the user
class LoginApiView(APIView):
    def post(self, request):
        data = request.data
        serializer = LoginUserSerializer(data=data)
        if not serializer.is_valid():
            return Response(
                {'message': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        # print(username,password)
        user_obj = authenticate(username=username, password=password)
        if user_obj is not None:
            try:    
                user_pic = UserPic.objects.get(user=user_obj.id)
                user_pic = str(user_pic.image)
            except UserPic.DoesNotExist:
                user_pic = ""   
            user_details = {
                "id":user_obj.id,
                "username":user_obj.username,
                "fname":user_obj.first_name,
                "lname":user_obj.last_name,
                "user_pic":user_pic,
            }
            token, _ = Token.objects.get_or_create(user=user_obj)
            return Response(
                {'token': str(token),'user_details':user_details,"isLoggedIn":True},
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {'message': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
class LogoutApiView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            request.user.auth_token.delete()
            return Response(
                {'message': 'Successfully logged out.'},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'message': 'Logout failed. Token not found or internal error.', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )        
        

@api_view(['POST'])
def register_user(request):
    if request.method == 'POST':
        serializer = RegisterUserSerializer(data=request.data)
        if serializer.is_valid():
            # print(serializer.validated_data)
            data = serializer.validated_data
            if User.objects.filter(username=data['username']).exists():
                return Response({
                    "message":"User Already Exists.",
                },status=status.HTTP_400_BAD_REQUEST)
            elif User.objects.filter(email=data['email']).exists():
                return Response({
                    "message":"Email Already Exists.",
                },status=status.HTTP_400_BAD_REQUEST)
            try:
                created_user = User.objects.create_user(
                    username=data['username'],
                    email=data['email'],
                    password=data['password'],
                    first_name = data['first_name'],
                    last_name=data['last_name']
                )   
                return Response({
                    "message":"User Created Sucsessfully",
                    "username":created_user.username,
                    "email":created_user.email
                },status=status.HTTP_200_OK) 
            
            except Exception as e:
                return Response({
                    "message":"Please Provide full data",
                },status=status.HTTP_400_BAD_REQUEST) 
    return Response({
        "message":"Please Provide the data"
    },status=status.HTTP_400_BAD_REQUEST)                     


# Below is the view for public page topics or section in the plateform after home page
@api_view(['GET'])
def topics(request):
    try:
        items = int(request.GET.get('items'))
        page_num = int(request.GET.get('page')) 
    except:
        items = 6
        page_num = 1    
    all_topics = Topic.objects.all().order_by('-created_at')
    paginator = Paginator(all_topics,per_page=items)
    page = paginator.get_page(page_num)
    serializer = TopicSerializer(page,many=True)
    total_pages = math.ceil(len(all_topics)/items)
    return Response({
        "data":serializer.data,
        "total_pages":total_pages,
        "current_page":page_num
        },status=status.HTTP_200_OK)

# Below is the view for getting all the resources to get when a user clicked on the topic in the topic section.
#  A page will appear to show all the resources on the clicked topic. but the view will send these in pagination
# to reduce the burden on the api
@api_view(['GET','POST'])
def resources_on_topic(request,topic_id):
    try:
        topic = Topic.objects.get(pk=topic_id)
    except Topic.DoesNotExist:
        return Response({"msg":"This topic does not exist"},status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'GET':
        try:
            items = int(request.GET.get('items'))
            page_num = int(request.GET.get('page')) 
        except:
            items = 6
            page_num = 1        
        topic = TopicSerializer(topic)    
        topic_resources = Resource.objects.filter(topic=topic_id).order_by('-created_at')
        paginator = Paginator(topic_resources,per_page=items)
        page = paginator.get_page(page_num)
        serializer = ResourceSerializer(page,many=True)
        total_pages = paginator.num_pages
        return Response({
            "topic":topic.data,
            "resources":serializer.data,
            "total_pages":total_pages,
            "current_page":page_num
            },status=status.HTTP_200_OK) 
    elif request.method == 'POST':
        serializer = ResourceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "data":request.data,
                "msg":"Resource Created Successfully"
            },status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    return Response({"msg":"Mehtod Error"},status=status.HTTP_400_BAD_REQUEST)

# This will return the length of likes and dislikes on the resource just to show on the page.
@api_view(['GET'])
def likes_dislikes_comments_on_resource(request,resc_id):
    likes = Vote.objects.filter(resource=resc_id,vote_type=1).count()
    dislikes = Vote.objects.filter(resource=resc_id,vote_type=-1).count()
    comments = Comment.objects.filter(resource=resc_id).count()
    return Response({
        "likes":likes,
        "dislikes":dislikes,
        "comments":comments
    },status=status.HTTP_200_OK)

# This view will create/update votes on the resources likes or dislike
@api_view(['POST'])
def post_vote(request,resc_id):
    if request.method == 'POST':
        try:
            updating_vote = Vote.objects.get(voted_by=request.data["voted_by_id"],resource=request.data["resource_id"])
            serializer = VoteSerializer(updating_vote,data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({"msg":"Vote Updated Successfully..."},status=status.HTTP_200_OK)
            return Response(serializer.error_messages,status=status.HTTP_400_BAD_REQUEST)
        except Vote.DoesNotExist:    
            try:
                resource = Resource.objects.get(id=resc_id)
                serializer = VoteSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response({"msg":"Voted Successfully..."},status=status
                                    .HTTP_200_OK)
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
            except Resource.DoesNotExist:
                return Response({"msg":"Resource Does not exists..."},status=status.HTTP_400_BAD_REQUEST)    

# This will send last 10 comments on the resource.
@api_view(['GET','POST'])
def comments_on_resource(request,resc_id):
    if request.method == 'GET':
        comments = Comment.objects.filter(resource=resc_id).order_by('-created_at')  
        paginator = Paginator(comments,per_page=10)
        page = paginator.get_page(1)  
        serializer = AddingCommentSerializer(page,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    elif request.method == 'POST':   
        try:
            resource = Resource.objects.get(id=resc_id)
            serializer = CommentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({"msg":"Comment added Successfully..."},status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Resource.DoesNotExist:
            return Response({"msg":"Resource Does not exists..."},status=status.HTTP_400_BAD_REQUEST) 

# Now below views are created for the user when a user click on the user icon who created that topic.
@api_view(['GET'])
def user_details(request,id):
    try:
        user = User.objects.get(pk=id)
    except User.DoesNotExist:
        return Response({"msg":"User Does not exists..."},status=status.HTTP_400_BAD_REQUEST);    
    serializer = UserSerializer(user)
    total_topics = Topic.objects.filter(created_by=id).count()
    total_resources = Resource.objects.filter(submitted_by=id).count()
    total_comments = Comment.objects.filter(resource__submitted_by=id).count()
    total_likes = Vote.objects.filter(resource__submitted_by=id,vote_type=1).count()
    total_dislikes = Vote.objects.filter(resource__submitted_by=id,vote_type=-1).count()
    return Response({
        "user_bio":serializer.data,
        "total_topics":total_topics,
        "total_resources":total_resources,
        "total_comments":total_comments,
        "total_likes":total_likes,
        "total_dislikes":total_dislikes,
    },status=status.HTTP_200_OK)

# Now in the user profile the visited user will see the all the topics submitted by this user
# but as like shown in the public user page and they can visit the full topic detail page or the current user page.
# can be used for logged in user as well
@api_view(['GET'])
def user_topics(request,id):
    try:
        items = int(request.GET.get('items'))
        page_num = int(request.GET.get('page')) 
    except:
        items = 8
        page_num = 1
    try:
        user_topics = Topic.objects.filter(created_by=id).order_by('-created_at')
        paginator = Paginator(user_topics,per_page=items)
        page = paginator.get_page(page_num)
        serializer = TopicSerializer(page,many=True)
        total_pages = math.ceil(len(user_topics)/items)
        return Response({
            "data":serializer.data,
            "total_pages":total_pages,
            "current_page":page_num,
            "total_topics":len(user_topics)
            },status=status.HTTP_200_OK)
    except Exception:
        return Response({"msg":"Topics does not exists..."},status=status.HTTP_400_BAD_REQUEST)


# Now below all the views for the current user which is logged in. Mean a user can change thier profile can see their 
# post can update thier posts like topics resources liked resources or disliked resources etc. All the views 
# result can be appear when a user clicked on the pic icon at the right of the header

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def logged_in_user_details(request):
    try:
        user_id = int(request.user.id)
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response({"msg":"User Does not exists..."},status=status.HTTP_400_BAD_REQUEST);    
    serializer = UserSerializer(user)
    total_topics = Topic.objects.filter(created_by=user_id).count()
    total_resources = Resource.objects.filter(submitted_by=user_id).count()
    total_comments = Comment.objects.filter(resource__submitted_by=user_id).count()
    total_likes = Vote.objects.filter(resource__submitted_by=user_id,vote_type=1).count()
    total_dislikes = Vote.objects.filter(resource__submitted_by=user_id,vote_type=-1).count()
    return Response({
        "user_bio":serializer.data,
        "total_topics":total_topics,
        "total_resources":total_resources,
        "total_comments":total_comments,
        "total_likes":total_likes,
        "total_dislikes":total_dislikes,
    },status=status.HTTP_200_OK)

# For Logged In user Dashboard below are the three views one view will also be used user_details
# Line or Bar Chart
@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def monthly_topic_analytics(request):
    user_id = int(request.user.id)
    try:
        year = int(request.GET.get('year'))
    except:
        year = date.today().year
    # topics_count_monthly = {}    
    monthly_analytics = []
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"] 
    for i in range(0,12):
        monthly_analytics.append({
            "Month":months[i],
            "Count": Topic.objects.filter(created_by=user_id,created_at__year=year,created_at__month=i+1).count()
        })
        # topics_count_monthly[topics_created[i]] = 
    return Response({
        "year":year,
        "activity":monthly_analytics,
    },status=status.HTTP_200_OK)

# Line or Bar chart
@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def monthly_resource_analytics(request):
    user_id = int(request.user.id)
    try:
        year = int(request.GET.get('year'))
    except:
        year = date.today().year
    # resources_created = [1,2,3,4,5,6,7,8,9,10,11,12] 
    monthly_analytics = []
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]  
    for i in range(0,12):
        monthly_analytics.append({
            "Month":months[i],
            "Count":Resource.objects.filter(submitted_by=user_id,created_at__year=year,created_at__month=i+1).count()
            })
    return Response({
        "year":year,
        "activity":monthly_analytics
    },status=status.HTTP_200_OK)

# Pie Chart
@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def user_likes_dislikes_comments(request):
    user_id = int(request.user.id)
    likes = Vote.objects.filter(resource__submitted_by=user_id,vote_type=1).count()
    dislikes = Vote.objects.filter(resource__submitted_by=user_id,vote_type=-1).count()
    comments = Comment.objects.filter(resource__submitted_by=user_id).count()
    return Response([
        {"name":"Likes","count":likes},
        {"name":"Dislikes","count":dislikes},
        {"name":"Comments","count":comments}
    ],status=status.HTTP_200_OK)


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def create_topic(request):
    user_id = int(request.user.id)
    if "name" in request.data:
        request.data["created_by_id"] = user_id
        request.data["slug"] = request.data["name"].replace(" ","-")
    serializer = TopicSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"msg":"Topic Created Successfully..."},status=status.HTTP_200_OK)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

@api_view(['PATCH','DELETE'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def update_delete_user_topic(request,id):
    user_id = int(request.user.id)
    try:
        topic = Topic.objects.get(pk=id)
    except Topic.DoesNotExist:
        return Response({
            "message":"Topic Does not exists...",
        },status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'PATCH':
            serializer = TopicSerializer(topic,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "data":serializer.data,
                    "message":"Data updated Successfully..."
                },status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
                topic.delete()
                return Response(
                    {"message":"Data Deleted Successfully..."},
                    status=status.HTTP_200_OK
                    )    
    return Response({"message":"This is not the topic of this user..."},status=status.HTTP_400_BAD_REQUEST)

# All the resources will be paginated and send to the logged in user who created those on self or other
# users topics
@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def user_resources(request):
    user_id = int(request.user.id)
    try:
        page = int(request.GET.get('page'))
        items = int(request.GET.get('items'))
    except:
        page = 1
        items = 6    
    resources = Resource.objects.filter(submitted_by=user_id)
    paginator = Paginator(resources,per_page=items)
    res_page = paginator.get_page(page)
    serializer = ResourceSerializerForLoggedInUser(res_page,many=True)
    total_pages = math.ceil(len(resources)/items)
    return Response({
        "resources":serializer.data,
        "current_page":page,
        "total_pages":total_pages
    },status=status.HTTP_200_OK)

@api_view(['PATCH','DELETE'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def update_delete_user_resource(request,id):
    user_id = int(request.user.id)
    try:
        resource = Resource.objects.get(pk=id)
    except Resource.DoesNotExist:
        return Response({
            "message":"Resource Does not exists...",
        },status=status.HTTP_400_BAD_REQUEST)  
    is_user_resource = Resource.objects.filter(pk=id,submitted_by=user_id)
    if is_user_resource:
        if request.method == 'PATCH':
            serializer = ResourceSerializerForLoggedInUser(resource,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "data":request.data,
                    "message":"Resource Updated Successfully..."
                },status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        elif request.method == 'DELETE':
            resource.delete()
            return Response({
                "message":"Resource Deleted Successfully..."
            },status=status.HTTP_200_OK)
    return Response(
        {"message":"This resource is not created by this user..."},
        status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def user_votes(request):
    try:
        page = int(request.GET.get('page'))
        items = int(request.GET.get('items'))
    except:
        page = 1
        items = 6  
    user_id = int(request.user.id)
    votes = Vote.objects.filter(voted_by=user_id).order_by('-created_at')
    paginator = Paginator(votes,per_page=items)
    votes_page = paginator.get_page(page)
    serializer = VoteSerializerForLoggedInUser(votes_page,many=True)
    total_pages = paginator.num_pages
    return Response({
        "votes": serializer.data,
        "current_page":page,
        "total_pages":total_pages
    },status=status.HTTP_200_OK)

@api_view(['PATCH','DELETE'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def update_delete_user_vote(request,id):
    user_id = int(request.user.id)
    try:
        vote = Vote.objects.get(pk=id)
    except Vote.DoesNotExist:
        return Response({
            "message":"Vote Does not exists...",
        },status=status.HTTP_400_BAD_REQUEST)  
    is_user_vote = Vote.objects.filter(pk=id,voted_by=user_id)
    if is_user_vote:
        if request.method == 'PATCH':
            serializer = VoteSerializer(vote,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "data":request.data,
                    "message":"Vote Updated Successfully..."
                },status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        elif request.method == 'DELETE':
            vote.delete()
            return Response({
                    "message":"Vote Deleted Successfully..."
                },status=status.HTTP_200_OK)
    return Response({
        "message":"This resoure is not voted by this user..."
    },status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def user_comments(request):
    try:
        page = int(request.GET.get('page'))
        items = int(request.GET.get('items'))
    except:
        page = 1
        items = 6  
    user_id = int(request.user.id)
    user_comments = Comment.objects.filter(comment_by=user_id).order_by('-created_at')
    paginator = Paginator(user_comments,per_page=items)
    comment_page = paginator.get_page(page)
    serializer = CommentSerializerForLoggedInUser(comment_page,many=True)
    total_pages = paginator.num_pages
    return Response({
        "user_comments":serializer.data,
        "total_pages":total_pages,
        "current_page":page
    },status=status.HTTP_200_OK)

@api_view(['PATCH','DELETE'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def update_delete_user_comment(request,id):
    user_id = int(request.user.id)
    try:
        comment = Comment.objects.get(pk=id)
    except Comment.DoesNotExist:
        return Response({
            "message":"Comment Does not exists...",
        },status=status.HTTP_400_BAD_REQUEST)
    is_user_comment = Comment.objects.filter(pk=id,comment_by=user_id)
    if is_user_comment:
        if request.method == 'PATCH':
            serializer = CommentSerializer(comment,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message":"Comment Updated Successfully..."
                },status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        elif request.method == 'DELETE':
            comment.delete()
            return Response({
                "message":"Comment Deleted Successfully..."
            },status=status.HTTP_200_OK)
    return Response({
        "message":"This comment is not created by this user..."
    },status=status.HTTP_400_BAD_REQUEST)

@api_view(['PATCH'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def update_user_bio(request):
    user_id = int(request.user.id)
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response({
            "message":"Requested User Does not exists..."
        },status=status.HTTP_400_BAD_REQUEST)
    serializer = UpdatingLoggedInUserSerializer(user,data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({
            "message":"User Bio Data Updated Successfully..."
        },status=status.HTTP_200_OK)
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def update_password(request):
    user_id = int(request.user.id)
    try:
        user = User.objects.get(pk=user_id)
        if user.check_password(request.data["last_password"]):
            print(request.data["last_password"])
            user.set_password(request.data["new_password"])
            user.save()
            return Response({"msg":"Password Updated successfully"})
        return Response({"msg":"Your Password Did not matched."},status=status.HTTP_400_BAD_REQUEST)    
    except User.DoesNotExist:
        return Response({"msg":"User Does not exists."},status=status.HTTP_400_BAD_REQUEST)    

@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def upload_user_pic(request):
    if 'image' not in request.FILES:
        return Response({"error": "No image provided"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        user_pic = UserPic.objects.filter(user=request.user).first()
        if user_pic:
            serializer = UploadingPicSerializer(user_pic, data=request.data, partial=True)
        else:
            serializer = UploadingPicSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response({"msg": "Pic Uploaded Successfully."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    except Exception as e:
        return Response({"msg": "Internal Server Error", "details": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR) 

@api_view(['DELETE'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def delete_user_account(request):
    user_id = int(request.user.id)
    try:
        user = User.objects.get(pk=user_id)
        user.delete()
        return Response({"msg":"User account Deleted Successfully."},status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({"msg":"User Does not exists"},status=status.HTTP_400_BAD_REQUEST)