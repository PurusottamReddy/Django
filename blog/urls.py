from django.urls import path,include
from django.contrib.auth import views as auth_views
from . import views
from rest_framework.routers import DefaultRouter
from .views import PostViewSet
from .views_api import PostViewSet,SignupAPI,LoginAPI
router=DefaultRouter()
router.register(r'api/posts',PostViewSet,basename="post")

urlpatterns = [
    

    path('', views.home, name='home'), 
     path("about",views.about,name='about'), # Homepage with recent posts
    path('posts/', views.post_list, name='post_list'),  # All posts
    path('posts/<slug:slug>/', views.post_detail, name='post_detail'),  # Single post detail
    path('category/<int:category_id>/', views.category_posts, name='category_posts'),  # Posts by category
    path('create_post',views.create_post,name="create_post"),
       path('post/<slug:slug>/edit/', views.edit_post, name='edit_post'),
              path('post/<slug:slug>/delete/', views.delete_post, name='delete_post'),
    path('contact',views.contact,name="contact"),
    path('success',views.success,name="success"),
       # Authentication URLs
    path('login/', auth_views.LoginView.as_view(template_name='blog/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile, name='profile'),
    path('create-post/', views.create_post, name='create_post'),

        path('auth/signup/', SignupAPI.as_view(), name='api_signup'),
    path('auth/login/', LoginAPI.as_view(), name='api_login'),
      path('',include(router.urls))

]
