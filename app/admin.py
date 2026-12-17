from django.contrib import admin
from .models import Movie, Review, ViewHistory

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'release_date', 'duration', 'genre', 'director', 'age_rating', 'average_rating')
    search_fields = ('title', 'description', 'director', 'genre')
    list_filter = ('age_rating',)
    ordering = ('title',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('movie', 'user', 'rating', 'created_at')
    search_fields = ('movie__title', 'user__username', 'text')
    list_filter = ('rating', 'created_at')
    ordering = ('-created_at',)


@admin.register(ViewHistory)
class ViewHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'viewed_at')
    search_fields = ('user__username', 'movie__title')
    list_filter = ('viewed_at',)
