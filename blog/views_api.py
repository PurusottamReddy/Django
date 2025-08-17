from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User, Group
from .models import Post, Comment
from .forms import CustomSignUp
from .serializers import PostSerializer, CommentSerializer, UserSerializer

# ---------------------------
# AUTH API
# ---------------------------

class SignupAPI(APIView):
    permission_classes = []  # Allow unauthenticated access to signup

    def post(self, request):
        form = CustomSignUp(data=request.data)
        if not form.is_valid():
            return Response(form.errors, status=status.HTTP_400_BAD_REQUEST)

        user = form.save()
        role = form.cleaned_data.get('role')
        if role:
            group, _ = Group.objects.get_or_create(name=role.capitalize())
            user.groups.add(group)

        # Ensure token creation is idempotent
        token, _ = Token.objects.get_or_create(user=user)

        # Fallback for missing username
        user_identifier = user.username or user.email or str(user.id)
        return Response({
            "token": token.key,
            "user": user_identifier,
        }, status=status.HTTP_201_CREATED)


class LoginAPI(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        token = Token.objects.get(key=response.data['token'])
        user = token.user

        user_identifier = user.username or user.email or str(user.id)
        return Response({
            "token": token.key,
            "user": user_identifier,
        }, status=status.HTTP_200_OK)


# ---------------------------
# POST + COMMENT API
# ---------------------------

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and (user.is_staff or user.groups.filter(name="Author").exists()):
            return Post.objects.all()
        return Post.objects.filter(is_published=True)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=['get', 'post'],
            permission_classes=[permissions.IsAuthenticatedOrReadOnly])
    def comments(self, request, pk=None):
        post = self.get_object()

        if not post.is_published and not (
            request.user.is_authenticated and (request.user.is_staff or post.author == request.user)
        ):
            return Response(
                {"error": "Cannot view or comment on unpublished posts."},
                status=status.HTTP_403_FORBIDDEN
            )

        if request.method == 'GET':
            comments = post.comments.all().order_by('-created_at')
            serializer = CommentSerializer(comments, many=True, context={"request": request})
            return Response(serializer.data)

        # POST
        serializer = CommentSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save(author=request.user, post=post)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
