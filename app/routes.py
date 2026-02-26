from flask import Blueprint, render_template, request, redirect, url_for, session
from .generator import get_ai_question
import random
import string
main = Blueprint("main", __name__)

games = {}

def generate_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))

@main.route('/')
def home():
    return render_template('home.html')

@main.route('/host', methods=['POST'])
def host():
    code = generate_code()
    games[code] = {'teams': [], 'started': False}
    session['room_code'] = code
    session['is_host'] = True
    return redirect(url_for('main.lobby', room_code = code))

@main.route('/join', methods=['POST'])
def join():
    code = request.form.get('room_code').upper()
    team = request.form.get('team_name')

    if code in games:
        games[code]['teams'].append(team)
        session['room_code'] = code
        session['team_name'] = team
        session['is_host'] = False
        return redirect(url_for('main.lobby', room_code=code))
    return "Error: Room not found. Go back and try again!", 404

@main.route('/lobby/<room_code>')
def lobby(room_code):
    game = games.get(room_code)
    if not game:
        return redirect(url_for('main.home'))
    
    # Check if the person viewing this page is the one who hosted it
    is_host = session.get('is_host', False)
    
    return render_template('lobby.html', 
                           room_code=room_code, 
                           teams=game['teams'], 
                           is_host=is_host)


@main.route('/start_game', methods=['POST'])
def start_game():
    room_code = session.get('room_code')
    if room_code in games:
        # 1. Ask Qwen for a question
        first_question = get_ai_question("Pop Culture")
        
        # 2. Store it in our 'games' dictionary for this room
        games[room_code]['current_question'] = first_question
        games[room_code]['started'] = True
        
        return redirect(url_for('main.play'))
    return redirect(url_for('main.home'))

@main.route('/play')
def play():
    room_code = session.get('room_code')
    game = games.get(room_code)
    
    if not game or 'current_question' not in game:
        return redirect(url_for('main.home'))

    return render_template('play.html', 
                           question=game['current_question'])


@main.route('/test-ai')
def test_ai():
    # This will trigger the LLM!
    question_data = generate_trivia_question("Movies")
    return question_data # This will display the JSON in your browser
