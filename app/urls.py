from django.urls import path
from . import views
from django.contrib.auth import views as auth_view

urlpatterns = [
    path('', views.main, name='main'),
    path('movie/<int:pk>/', views.movie_detail, name='movie_detail'),
    path('favorites/', views.favorites, name='favorites'),
    path("movie/<int:pk>/favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("statistic/", views.statistic, name="statistic"),
    path("profile/", views.profile, name="profile"),
    path("review/<int:pk>/edit/", views.ReviewUpdateView.as_view(), name="review_edit"),
    path("review/<int:pk>/delete/", views.ReviewDeleteView.as_view(), name="review_delete"),

    path('users/register/', views.register, name='register'),
    path('users/login/', auth_view.LoginView.as_view(template_name="app/login.html"), name='login'),
    path('users/logout/', auth_view.LogoutView.as_view(), name='logout'),    
]
