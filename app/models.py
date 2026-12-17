from django.db import models
from django.db.models import Avg
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Movie(models.Model):
    AGE_RATING_CHOICES = [
        ("0", "0+"),
        ("6", "6+"),
        ("12", "12+"),
        ("18", "18+"),
    ]
    title = models.CharField(max_length=255)
    description = models.TextField()
    release_date = models.DateField()
    duration = models.PositiveIntegerField(help_text="Duration in minutes")
    genre = models.CharField(max_length=100)
    director = models.CharField(max_length=100)
    age_rating = models.CharField(choices=AGE_RATING_CHOICES, default="0")
    favorited_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="favorite_movies",
        blank=True,
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"

    @property 
    def average_rating(self):
        return self.reviews.aggregate(
            avg=Avg('rating')
        )['avg']

class Review(models.Model):
    movie = models.ForeignKey(Movie, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Оценка {self.movie.title} на {self.rating}"

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"


class ViewHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="view_history")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="view_history")
    viewed_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} смотрел(а) {self.movie.title}"

    class Meta:
        verbose_name = "Просмотр"
        verbose_name_plural = "История просмотров"
        ordering = ["-viewed_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "movie"], name="unique_view_history")
        ]
