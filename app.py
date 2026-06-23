from flask import Flask, render_template, request, redirect, url_for, flash
import os, json, uuid
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'subatvc2025secret'
UPLOAD_FOLDER = os.path.join('static', 'uploads')
DATA_FILE = 'data.json'
WINNERS_FILE = 'winners.json'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"positions": [], "candidates": []}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def load_winners():
    if os.path.exists(WINNERS_FILE):
        with open(WINNERS_FILE) as f:
            return json.load(f)
    return {}

def save_winners(winners):
    with open(WINNERS_FILE, 'w') as f:
        json.dump(winners, f, indent=2)

@app.route('/')
def index():
    data = load_data()
    return render_template('index.html', positions=data['positions'], candidates=data['candidates'])

# ── POSITIONS ──────────────────────────────────────────────────────────────────
@app.route('/positions', methods=['GET', 'POST'])
def positions():
    data = load_data()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        requires_running_mate = 'requires_running_mate' in request.form
        if name:
            data['positions'].append({
                'id': str(uuid.uuid4()),
                'name': name,
                'requires_running_mate': requires_running_mate
            })
            save_data(data)
            flash(f'Position "{name}" added successfully.', 'success')
        return redirect(url_for('positions'))
    return render_template('positions.html', positions=data['positions'])

@app.route('/positions/delete/<pid>')
def delete_position(pid):
    data = load_data()
    data['positions'] = [p for p in data['positions'] if p['id'] != pid]
    data['candidates'] = [c for c in data['candidates'] if c['position_id'] != pid]
    save_data(data)
    flash('Position deleted.', 'info')
    return redirect(url_for('positions'))

# ── CANDIDATES ─────────────────────────────────────────────────────────────────
@app.route('/candidates', methods=['GET', 'POST'])
def candidates():
    data = load_data()
    if request.method == 'POST':
        position_id = request.form.get('position_id', '').strip()
        name = request.form.get('name', '').strip()
        department = request.form.get('department', '').strip()
        year = request.form.get('year', '').strip()
        motto = request.form.get('motto', '').strip()
        rm_name = request.form.get('rm_name', '').strip()
        rm_department = request.form.get('rm_department', '').strip()

        if not name or not position_id:
            flash('Name and position are required.', 'danger')
            return redirect(url_for('candidates'))

        photo = ''
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = secure_filename(f"{uuid.uuid4()}.{ext}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                photo = filename

        rm_photo = ''
        if 'rm_photo' in request.files:
            file = request.files['rm_photo']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = secure_filename(f"{uuid.uuid4()}.{ext}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                rm_photo = filename

        position = next((p for p in data['positions'] if p['id'] == position_id), None)
        running_mate = None
        if position and position.get('requires_running_mate') and rm_name:
            running_mate = {
                'name': rm_name,
                'department': rm_department,
                'photo': rm_photo
            }

        data['candidates'].append({
            'id': str(uuid.uuid4()),
            'position_id': position_id,
            'name': name,
            'department': department,
            'year': year,
            'motto': motto,
            'photo': photo,
            'running_mate': running_mate
        })
        save_data(data)
        flash(f'Candidate "{name}" added successfully.', 'success')
        return redirect(url_for('candidates'))

    return render_template('candidates.html', positions=data['positions'], candidates=data['candidates'])

@app.route('/candidates/delete/<cid>')
def delete_candidate(cid):
    data = load_data()
    data['candidates'] = [c for c in data['candidates'] if c['id'] != cid]
    save_data(data)
    flash('Candidate removed.', 'info')
    return redirect(url_for('candidates'))

# ── BALLOT PREVIEW ─────────────────────────────────────────────────────────────
@app.route('/ballot')
def ballot():
    data = load_data()
    selected_pos_id = request.args.get('position_id', '')
    grouped = {}
    for pos in data['positions']:
        if not selected_pos_id or pos['id'] == selected_pos_id:
            grouped[pos['id']] = {
                'position': pos,
                'candidates': [c for c in data['candidates'] if c['position_id'] == pos['id']]
            }
    year = datetime.now().year
    return render_template('ballot.html', grouped=grouped, year=year,
                           positions=data['positions'], selected_pos_id=selected_pos_id)

# ── WINNERS & CERTIFICATES ────────────────────────────────────────────────────
@app.route('/winners', methods=['GET', 'POST'])
def winners():
    data = load_data()
    winners = load_winners()
    if request.method == 'POST':
        for pos in data['positions']:
            winner_id = request.form.get(f'winner_{pos["id"]}', '')
            if winner_id:
                winners[pos['id']] = winner_id
        save_winners(winners)
        flash('Winners saved successfully.', 'success')
        return redirect(url_for('winners'))
    # Build grouped data for display
    grouped = []
    for pos in data['positions']:
        pos_candidates = [c for c in data['candidates'] if c['position_id'] == pos['id']]
        grouped.append({
            'position': pos,
            'candidates': pos_candidates,
            'winner_id': winners.get(pos['id'], '')
        })
    return render_template('winners.html', grouped=grouped)

@app.route('/certificates')
def certificates():
    data = load_data()
    winners = load_winners()
    cert_list = []
    for pos in data['positions']:
        winner_id = winners.get(pos['id'])
        if winner_id:
            candidate = next((c for c in data['candidates'] if c['id'] == winner_id), None)
            if candidate:
                cert_list.append({'position': pos, 'candidate': candidate})
    year = datetime.now().year
    return render_template('certificates.html', cert_list=cert_list, year=year)

@app.route('/certificate/<candidate_id>')
def certificate(candidate_id):
    data = load_data()
    candidate = next((c for c in data['candidates'] if c['id'] == candidate_id), None)
    if not candidate:
        flash('Candidate not found.', 'danger')
        return redirect(url_for('certificates'))
    position = next((p for p in data['positions'] if p['id'] == candidate['position_id']), None)
    year = datetime.now().year
    return render_template('certificate_single.html', candidate=candidate, position=position, year=year)

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
