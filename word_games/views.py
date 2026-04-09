from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
import random
import json

from .models import WordGame, GameSession

@login_required
def list_games(request):
    """Show all word games"""
    games = WordGame.objects.all()
    
    # Check if any games exist
    if not games.exists():
        messages.info(request, "No word games available yet. Please check back later!")
    
    return render(request, 'word_games/list.html', {'games': games})

@login_required
def play_game(request, game_id):
    """Play a word game"""
    game = get_object_or_404(WordGame, id=game_id)
    
    # Check if fragments exist
    fragments = game.fragments
    if not fragments or len(fragments) == 0:
        messages.error(request, "This game has no word fragments configured.")
        return redirect('word_games:list')
    
    # Get existing active session or create new one
    session = GameSession.objects.filter(
        user=request.user,
        game=game,
        is_correct=False  # Only get incomplete sessions
    ).first()
    
    if not session:
        session = GameSession.objects.create(
            user=request.user,
            game=game,
            selected_word=''
        )
    
    # Shuffle fragments
    shuffled_fragments = fragments.copy()
    random.shuffle(shuffled_fragments)
    
    return render(request, 'word_games/play.html', {
        'game': game,
        'session': session,
        'fragments': shuffled_fragments
    })

@login_required
def check_answer(request, game_id):
    """Check user's answer"""
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('word_games:play', game_id=game_id)
    
    game = get_object_or_404(WordGame, id=game_id)
    selected_word = request.POST.get('selected_word', '').strip()
    
    if not selected_word:
        messages.warning(request, "Please select a word!")
        return redirect('word_games:play', game_id=game_id)
    
    # Get or create session
    session = GameSession.objects.filter(
        user=request.user,
        game=game
    ).first()
    
    if not session:
        session = GameSession.objects.create(
            user=request.user,
            game=game
        )
    
    # Check answer
    session.selected_word = selected_word
    session.is_correct = (selected_word == game.correct_word)
    session.score = 10 if session.is_correct else 0
    session.save()
    
    # Add success/error message
    if session.is_correct:
        messages.success(request, f"🎉 Correct! You earned {session.score} points!")
    else:
        messages.warning(request, "Try again! Better luck on the next round.")
    
    return render(request, 'word_games/result.html', {
        'game': game,
        'session': session
    })