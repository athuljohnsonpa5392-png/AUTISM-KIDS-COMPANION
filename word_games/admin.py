# # word_games/admin.py
from django.contrib import admin
from .models import WordGame, GameSession

@admin.register(WordGame)
class WordGameAdmin(admin.ModelAdmin):
    list_display = ['correct_word', 'category']
    list_filter = ['category']

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'game', 'is_correct', 'score', 'created_at']
    list_filter = ['is_correct', 'game']
