from django.db import models
from django.conf import settings

class WordGame(models.Model):
    image = models.ImageField(upload_to='word_games/')
    correct_word = models.CharField(max_length=50)
    fragments = models.JSONField(default=list)  # ["break", "fast", "meal"]
    hint = models.TextField(blank=True)
    category = models.CharField(max_length=50, default='General')
    
    def __str__(self):
        return self.correct_word


class GameSession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    game = models.ForeignKey(WordGame, on_delete=models.CASCADE)
    selected_word = models.CharField(max_length=50, blank=True)
    is_correct = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.game.correct_word}"