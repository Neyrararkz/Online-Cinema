from django import forms
from .models import Review

RATING_CHOICES = [("", "Выберите оценку")] + [(i, str(i)) for i in range(10, 0, -1)]


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        labels = {
            'rating': 'Оценка',
            'text': 'Отзыв',
        }
        widgets = {
            'rating': forms.Select(choices=RATING_CHOICES),
            'text': forms.Textarea(attrs={'rows': 4}),
        }