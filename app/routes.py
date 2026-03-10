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
    code = generate_code().upper()
    games[code] = {'teams': {}, 'used_wagers': {}, 'started': False, 'current_question': None}
    session['room_code'] = code
    session['is_host'] = True
    return redirect(url_for('main.lobby', room_code = code))

@main.route('/join', methods=['POST'])
def join():
    code = request.form.get('room_code').upper()
    team = request.form.get('team_name').strip()

    if code in games:
        games[code]['teams'][team] = 0
        games[code]['used_wagers'][team] = []

        session['room_code'] = code
        session['team_name'] = team
        session['is_host'] = False
        return redirect(url_for('main.lobby', room_code=code))

    print(f"Failed join attempt. Code entered: {code}. Available: {list(games.keys())}")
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
    team_name = session.get('team_name')
    game = games.get(room_code)
    
    if not game or 'current_question' not in game:
        return redirect(url_for('main.home'))

    used_points = game['used_wagers'].get(team_name, [])
    return render_template('play.html',
                           question=game['current_question'],
                           used_points=used_points)

@main.route('/submit_answer', methods=['POST'])
def submit_answer():
    room_code = session.get('room_code')
    team_name = session.get('team_name')
    selected_answer = request.form.get('answer')
    wager = int(request.form.get('wager', 0))

    game = games.get(room_code)
    correct_answer = game['current_question']['answer']

    if selected_answer == correct_answer:
        game['teams'][team_name] += wager

    game['used_wager'][team_name].append(wager)

    return redirect(url_for('main.play'))

@main.route('/check_status/<room_code>')
def check_status(room_code):
    game = games.get(room_code)
    return {"started": game['started'] if game else False}


'''
@main.route('/test-ai')
def test_ai():
    # This will trigger the LLM!
    question_data = generate_trivia_question("Movies")
    return question_data # This will display the JSON in your browser
'''