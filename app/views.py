from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, Review, ViewHistory
from .forms import ReviewForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.views.decorators.http import require_POST
from django.db.models import Avg, Q, Count, Max, Min, Sum, F
from django.utils import timezone
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import UpdateView, DeleteView
from django.utils.http import url_has_allowed_host_and_scheme

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()

    context = {
        "form": form
    }
    return render(request, 'app/register.html', context)

def main(request):
    movies = Movie.objects.annotate(avg_rating=Avg("reviews__rating"))

    search_text = request.GET.get("search", "").strip()    
    rating = request.GET.get("rating", "")
    age_rating = request.GET.get("age_rating", "")

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    if search_text:
        movies = movies.filter(
            Q(title__icontains=search_text) |
            Q(description__icontains=search_text) |
            Q(director__icontains=search_text) |
            Q(genre__icontains=search_text)
        )

    ordering = {
        "rating_asc": F("avg_rating").asc(nulls_last=True),
        "rating_desc": F("avg_rating").desc(nulls_last=True),
    }
    
    if rating in ordering:
        movies = movies.order_by(ordering[rating])
    
    favorite_ids = set()
    if request.user.is_authenticated:
        favorite_ids = set(
            request.user.favorite_movies.values_list("id", flat=True)
        )

    context = {
        "movies": movies,
        "favorite_ids": favorite_ids,
        "search_text": search_text,
        "rating": rating,
        "age_rating": age_rating,
    }
    return render(request, 'app/main.html', context)

@login_required
def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    reviews = movie.reviews.all()

    ViewHistory.objects.update_or_create(
        user=request.user,
        movie=movie,
        defaults={"viewed_at": timezone.now()},
    )

    error = ""
    is_favorite = request.user.is_authenticated and movie.favorited_by.filter(id=request.user.id).exists()

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        existing_review = reviews.filter(user=request.user).first()

        if existing_review:
            error = "Вы уже оценили этот фильм"
        elif form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            error = "Ваш отзыв успешно добавлен"  
            form = ReviewForm()        
    else:
        form = ReviewForm()

    order = request.GET.get("order", "")

    ordering = {
        "rating_asc": "rating",
        "rating_desc": "-rating",
        "created_at_asc": "created_at",
        "created_at_desc": "-created_at",
    }
    if order in ordering:
        reviews = reviews.order_by(ordering[order])

    context = {
        "movie": movie,
        "reviews": reviews,
        "form": form,
        "error": error,
        "is_favorite": is_favorite,
        "order": order,
        "user": request.user
    }
    return render(request, 'app/movie_detail.html', context)

def favorites(request):
    if not request.user.is_authenticated:
        return redirect('login')

    favorites = request.user.favorite_movies.all()

    context = {
        "favorites": favorites
    }
    return render(request, 'app/favorites.html', context)

@login_required
@require_POST
def toggle_favorite(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if movie.favorited_by.filter(id=request.user.id).exists():
        movie.favorited_by.remove(request.user)
    else:
        movie.favorited_by.add(request.user)
    return redirect(request.META.get("HTTP_REFERER", "/"))

def statistic(request):
    movies_count = Movie.objects.count()
    reviews_count = Review.objects.count()

    movies = Movie.objects.annotate(
        avg_rating=Avg("reviews__rating"),
        num_reviews=Count("reviews")
    )    

    avg_rating = movies.aggregate(avg=Avg("avg_rating"))["avg"]

    rated = movies.filter(avg_rating__isnull=False)
    top_movie = rated.order_by("-avg_rating").first()
    bottom_movie = rated.order_by("avg_rating").first()

    max_reviews_movie = movies.order_by("-num_reviews").first()
    min_reviews_movie = movies.order_by("num_reviews").first()

    avg_reviews_per_movie = reviews_count / movies_count if movies_count else None

    review_stats = Review.objects.aggregate(
        max_rating=Max("rating"),
        min_rating=Min("rating"),
    )
    
    total_duration = Movie.objects.aggregate(total=Sum("duration"))["total"]

    genres = (
        Movie.objects.values("genre")
        .annotate(
            movies_in_genre=Count("id", distinct=True),
            genre_avg_rating=Avg("reviews__rating"),
        )
        .order_by("-movies_in_genre", "genre")
    )

    context = {
        "movies_count": movies_count,
        "reviews_count": reviews_count,
        "avg_rating": avg_rating,
        "top_movie": top_movie,
        "bottom_movie": bottom_movie,
        "max_reviews_movie": max_reviews_movie,
        "min_reviews_movie": min_reviews_movie,
        "avg_reviews_per_movie": avg_reviews_per_movie,
        "max_rating": review_stats["max_rating"],
        "min_rating": review_stats["min_rating"],
        "total_duration": total_duration,
        "genres": genres,
    }
    return render(request, 'app/statistic.html', context)

@login_required
def profile(request):
    user = request.user
    reviews = Review.objects.filter(user=user).select_related("movie").order_by("-created_at")
    history = ViewHistory.objects.filter(user=user).select_related("movie")[:10]

    context = {
        "user": user,
        "reviews": reviews,
        "favorites": user.favorite_movies.all(),
        "history": history,
    }
    return render(request, 'app/profile.html', context)


class ReviewUpdateView(LoginRequiredMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = "app/review_form.html"

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)

    def get_success_url(self):
        next_url = self.request.POST.get("next")
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={self.request.get_host()}):
            return next_url
        return reverse("movie_detail", args=[self.object.movie.pk])


class ReviewDeleteView(LoginRequiredMixin, DeleteView):
    model = Review
    template_name = "app/review_confirm_delete.html"

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)

    def get_success_url(self):
        next_url = self.request.POST.get("next")
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={self.request.get_host()}):
            return next_url
        return reverse("movie_detail", args=[self.object.movie.pk])
