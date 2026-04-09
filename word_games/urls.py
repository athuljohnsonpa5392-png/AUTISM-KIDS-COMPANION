from django.urls import path
from . import views

app_name = 'word_games'

urlpatterns = [
    path('', views.list_games, name='list'),
    path('<int:game_id>/play/', views.play_game, name='play'),
    path('<int:game_id>/check/', views.check_answer, name='check_answer'),
]