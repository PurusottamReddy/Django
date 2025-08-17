from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Post, Category, Contact,Comment
from .forms import PostForm, CustomSignUp, ContactForm
from django.contrib.auth.models import Group
from rest_framework import viewsets
from .serializers import PostSerializer,CommentSerializer

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Post, Comment
from .serializers import PostSerializer, CommentSerializer

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer

    @action(detail=True, methods=['get', 'post'])
    def comments(self, request, pk=None):
        post = self.get_object()

        if request.method == 'GET':
            comments = post.comments.all().order_by("created_at")
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)

        elif request.method == 'POST':
            serializer = CommentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(post=post)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ---------------------------
# AUTHENTICATION
# ---------------------------

def custom_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password. Please try again.")

    return render(request, "blog/login.html")


def signup(request):
    if request.method == "POST":
        form = CustomSignUp(request.POST)
        if form.is_valid():
            user = form.save()

            role = form.cleaned_data.get('role')
            
            if role == 'author':
                group, created = Group.objects.get_or_create(name='Author')
                user.groups.add(group)
            else:
                group, created = Group.objects.get_or_create(name='User')
                user.groups.add(group)


            user = authenticate(
                request,
                username=form.cleaned_data.get('username'),
                password=form.cleaned_data.get('password1')
            )
            if user is not None:
                login(request, user)  # now backend attribute is set
                messages.success(request, "Account created successfully!")
                return redirect("home")
            else:
                messages.error(request, "Authentication failed after signup.")
    else:
        form = CustomSignUp()
    return render(request, "blog/signup.html", {"form": form})


@login_required
def profile(request):
    user_posts = Post.objects.filter(author=request.user)
    return render(request, "blog/profile.html", {"user_posts": user_posts})


# ---------------------------
# PUBLIC VIEWS
# ---------------------------

def home(request):
    recent_posts = Post.objects.filter(is_published=True).order_by('-created_at')[:3]
    time = timezone.now()
    return render(
        request, "blog/home.html", {"recent_posts": recent_posts, "current_time": time}
    )


def post_list(request):
    posts = Post.objects.filter(is_published=True).order_by('-created_at')
    return render(request, "blog/post_list.html", {"posts": posts})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)
    return render(request, "blog/post_detail.html", {"post": post})


def category_posts(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    posts = Post.objects.filter(category=category, is_published=True)
    return render(
        request, "blog/category_posts.html", {"category": category, "posts": posts}
    )


def about(request):
    return render(request, "blog/about.html")


# ---------------------------
# AUTHORIZED CONTENT MANAGEMENT
# ---------------------------

@login_required
def create_post(request):
    if not request.user.groups.filter(name="Author").exists():
        return HttpResponseForbidden("You are not allowed to create posts.")

    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Post created successfully!")
            return redirect("post_detail", slug=post.slug)
    else:
        form = PostForm()

    return render(request, "blog/create_post.html", {"form": form})


@login_required
def edit_post(request, slug):
    post = get_object_or_404(Post, slug=slug)

    if post.author != request.user:
        return HttpResponseForbidden("You can only edit your own posts.")

    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect("post_detail", slug=post.slug)
    else:
        form = PostForm(instance=post)

    return render(request, "blog/edit_post.html", {"form": form})

# Remove the permission_required decorator or set up proper permissions
@login_required
def delete_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    
    # Option 1: Only author can delete
    if post.author != request.user:
        return HttpResponseForbidden("You can only delete your own posts.")
    
    # Option 2: Allow staff/admins to delete any post
    # if post.author != request.user and not request.user.is_staff:
    #     return HttpResponseForbidden("You don't have permission to delete this post.")
    
    if request.method == 'POST':  # Always use POST for destructive actions
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect("post_list")
    
    # For GET requests, show confirmation page
    return render(request, "blog/confirm_delete.html", {"post": post})

# ---------------------------
# CONTACT FORM
# ---------------------------

def success(request):
    return render(request, "blog/success.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            Contact.objects.create(
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                subject=form.cleaned_data["subject"],
                message=form.cleaned_data["message"],
                mobile=form.cleaned_data["mobile"],
            )
            messages.success(request, "Thank you for your message!")
            return redirect("success")
    else:
        form = ContactForm()

    return render(request, "blog/contact.html", {"form": form})
