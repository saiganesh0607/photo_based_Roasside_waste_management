"""
============================================================
app.py — Flask Application Entry Point
Roadside Waste Management System (RoadSafe)
College Major Project — Team of 4
============================================================
Backend Developer Responsibility:
  - REST API routes
  - File upload handling
  - Database communication (MySQL or JSON demo fallback)
  - Officer session management
============================================================
"""

import os
import json
import uuid
import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, flash
)
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

from config import Config

# ── App Setup ─────────────────────────────────────────────
app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ── Demo Mode: JSON flat-file storage ─────────────────────
# When DEMO_MODE=true (no MySQL required), data is stored in
# demo_data.json so the app can run during college presentations
# without a live database.

DEMO_DATA_FILE = os.path.join(os.path.dirname(__file__), 'demo_data.json')

DEMO_COMPLAINTS = [
    {
        "complaint_id": "RWM-2026-00001",
        "citizen_name": "Anil Sharma",
        "citizen_mobile": "9811122233",
        "category": "Garbage",
        "description": "Large pile of garbage dumped near the bus stop. Foul smell. Has been there for 3 days.",
        "image_path": None,
        "latitude": 17.3855,
        "longitude": 78.4872,
        "location_text": "Near Bus Stop, NH-44 Service Road, Zone A",
        "status": "Assigned",
        "priority": "High",
        "assigned_worker": "Suresh Patel",
        "assigned_worker_id": 1,
        "ai_category": None,
        "ai_note": None,
        "officer_notes": "Location verified. Worker dispatched.",
        "created_at": "2026-09-30 09:15:00",
        "updated_at": "2026-10-01 11:00:00",
    },
    {
        "complaint_id": "RWM-2026-00002",
        "citizen_name": "Meena Verma",
        "citizen_mobile": "9833344455",
        "category": "Pothole",
        "description": "Deep pothole on the left side of the road. Dangerous for two-wheelers.",
        "image_path": None,
        "latitude": 17.3902,
        "longitude": 78.4905,
        "location_text": "Market Street, opposite State Bank, Zone B",
        "status": "Reported",
        "priority": "High",
        "assigned_worker": None,
        "assigned_worker_id": None,
        "ai_category": None,
        "ai_note": None,
        "officer_notes": None,
        "created_at": "2026-10-01 10:30:00",
        "updated_at": "2026-10-01 10:30:00",
    },
    {
        "complaint_id": "RWM-2026-00003",
        "citizen_name": "Rajesh Gupta",
        "citizen_mobile": "9855566677",
        "category": "Garbage",
        "description": "Garbage overflowing from the bin. Bin has not been cleared for over a week.",
        "image_path": None,
        "latitude": 17.3805,
        "longitude": 78.4810,
        "location_text": "Gandhi Nagar Road, near School Gate, Zone C",
        "status": "Cleaned",
        "priority": "Medium",
        "assigned_worker": "Kavitha Devi",
        "assigned_worker_id": 3,
        "ai_category": None,
        "ai_note": None,
        "officer_notes": "Cleaned on 02-Oct.",
        "created_at": "2026-09-28 08:00:00",
        "updated_at": "2026-10-02 14:00:00",
    },
    {
        "complaint_id": "RWM-2026-00004",
        "citizen_name": "Sunita Patil",
        "citizen_mobile": "9877788899",
        "category": "Manhole",
        "description": "Open manhole without a cover. Very dangerous. Located in the middle of the footpath.",
        "image_path": None,
        "latitude": 17.3760,
        "longitude": 78.4958,
        "location_text": "Industrial Bypass, Sector 3 Entry, Zone D",
        "status": "In Progress",
        "priority": "High",
        "assigned_worker": "Raju Bhatia",
        "assigned_worker_id": 4,
        "ai_category": None,
        "ai_note": None,
        "officer_notes": None,
        "created_at": "2026-10-02 07:45:00",
        "updated_at": "2026-10-02 13:00:00",
    },
    {
        "complaint_id": "RWM-2026-00005",
        "citizen_name": "Vikram Nair",
        "citizen_mobile": "9899900011",
        "category": "Garbage",
        "description": "Construction debris dumped on the road. Blocking one lane of traffic.",
        "image_path": None,
        "latitude": 17.3875,
        "longitude": 78.4875,
        "location_text": "Old Bus Stand Road, Zone B",
        "status": "Verified",
        "priority": "Medium",
        "assigned_worker": None,
        "assigned_worker_id": None,
        "ai_category": None,
        "ai_note": None,
        "officer_notes": "Verified by officer on site visit.",
        "created_at": "2026-10-02 09:00:00",
        "updated_at": "2026-10-02 12:00:00",
    },
]

DEMO_WORKERS = [
    {"worker_id": 1, "name": "Suresh Patel",  "mobile": "9000000001", "assigned_area": "Zone A - Main Road",       "availability": "available"},
    {"worker_id": 2, "name": "Mohan Yadav",   "mobile": "9000000002", "assigned_area": "Zone B - Market Area",     "availability": "available"},
    {"worker_id": 3, "name": "Kavitha Devi",  "mobile": "9000000003", "assigned_area": "Zone C - Residential",     "availability": "busy"},
    {"worker_id": 4, "name": "Raju Bhatia",   "mobile": "9000000004", "assigned_area": "Zone D - Industrial Area", "availability": "available"},
    {"worker_id": 5, "name": "Sita Kumari",   "mobile": "9000000005", "assigned_area": "Zone A - Main Road",       "availability": "off_duty"},
]


def load_demo_data():
    """Load complaints from JSON file (demo mode)."""
    if os.path.exists(DEMO_DATA_FILE):
        with open(DEMO_DATA_FILE, 'r') as f:
            return json.load(f)
    return {"complaints": DEMO_COMPLAINTS, "workers": DEMO_WORKERS}


def save_demo_data(data):
    """Persist complaints to JSON file (demo mode)."""
    with open(DEMO_DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2, default=str)


def get_demo_data():
    """Get or initialize demo data."""
    if not os.path.exists(DEMO_DATA_FILE):
        data = {"complaints": DEMO_COMPLAINTS, "workers": DEMO_WORKERS}
        save_demo_data(data)
    return load_demo_data()


# ── Helpers ────────────────────────────────────────────────

def allowed_file(filename):
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return ext in app.config['ALLOWED_EXTENSIONS']


def generate_complaint_id(existing_ids):
    """Generate next sequential complaint ID."""
    year = datetime.datetime.now().year
    nums = []
    for cid in existing_ids:
        try:
            nums.append(int(cid.split('-')[-1]))
        except (ValueError, IndexError):
            pass
    next_num = max(nums) + 1 if nums else 1
    return f"RWM-{year}-{next_num:05d}"


def login_required(f):
    """Decorator: redirect to login if officer not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('officer_logged_in'):
            flash('Please log in to access the officer dashboard.', 'info')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def get_dashboard_stats(complaints):
    """Compute dashboard statistics from complaint list."""
    statuses = [c['status'] for c in complaints]
    return {
        'total':       len(complaints),
        'reported':    statuses.count('Reported'),
        'verified':    statuses.count('Verified'),
        'assigned':    statuses.count('Assigned'),
        'in_progress': statuses.count('In Progress'),
        'cleaned':     statuses.count('Cleaned'),
        'closed':      statuses.count('Closed'),
        'pending':     statuses.count('Reported') + statuses.count('Verified'),
    }


# ── Citizen-Facing Routes ──────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/report')
def report():
    return render_template('report.html')


@app.route('/track')
def track():
    return render_template('track.html')


@app.route('/about')
def about():
    return render_template('about.html')


# ── Officer Auth Routes ────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        # Demo credentials — clearly labeled
        # In production: validate against hashed passwords in DB
        DEMO_OFFICER_USER = 'officer'
        DEMO_OFFICER_PASS = 'demo123'

        if username == DEMO_OFFICER_USER and password == DEMO_OFFICER_PASS:
            session['officer_logged_in'] = True
            session['officer_name'] = 'Officer Ramesh Kumar'
            return redirect(url_for('officer_dashboard'))
        else:
            flash('Invalid username or password. Use officer / demo123 for demo.', 'error')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ── Officer Dashboard Routes ───────────────────────────────

@app.route('/officer/dashboard')
@login_required
def officer_dashboard():
    data = get_demo_data()
    complaints = data['complaints']
    stats = get_dashboard_stats(complaints)
    recent = sorted(complaints, key=lambda x: x['created_at'], reverse=True)[:5]
    return render_template('officer/dashboard.html', stats=stats, recent=recent)


@app.route('/officer/complaints')
@login_required
def officer_complaints():
    data = get_demo_data()
    complaints = data['complaints']
    workers = data['workers']
    return render_template('officer/complaints.html', complaints=complaints, workers=workers)


@app.route('/officer/complaint/<complaint_id>')
@login_required
def officer_complaint_detail(complaint_id):
    data = get_demo_data()
    complaint = next((c for c in data['complaints'] if c['complaint_id'] == complaint_id), None)
    if not complaint:
        flash('Complaint not found.', 'error')
        return redirect(url_for('officer_complaints'))
    workers = data['workers']
    return render_template('officer/complaint_detail.html', complaint=complaint, workers=workers)


# ── REST API Endpoints ─────────────────────────────────────

@app.route('/api/submit_complaint', methods=['POST'])
def api_submit_complaint():
    """
    POST /api/submit_complaint
    Accepts multipart/form-data with complaint fields + optional image.
    Returns: { success, complaint_id, message }
    """
    # -- Input validation --
    citizen_name   = request.form.get('citizen_name', '').strip()
    citizen_mobile = request.form.get('citizen_mobile', '').strip()
    category       = request.form.get('category', '').strip()
    description    = request.form.get('description', '').strip()
    latitude       = request.form.get('latitude', '').strip()
    longitude      = request.form.get('longitude', '').strip()
    location_text  = request.form.get('location_text', '').strip()

    errors = {}
    if not citizen_name:
        errors['citizen_name'] = 'Name is required.'
    if not citizen_mobile or not citizen_mobile.isdigit() or len(citizen_mobile) != 10:
        errors['citizen_mobile'] = 'A valid 10-digit mobile number is required.'
    if not category:
        errors['category'] = 'Please select a waste category.'
    if not latitude or not longitude:
        errors['location'] = 'GPS location is required. Please capture your location.'

    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    # -- Handle image upload --
    image_path = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename:
            if not allowed_file(file.filename):
                return jsonify({
                    'success': False,
                    'errors': {'image': 'Only JPG, PNG, or WEBP images are allowed.'}
                }), 422

            safe_name = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4().hex}_{safe_name}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
            file.save(save_path)
            image_path = f"uploads/{unique_name}"

    # -- AI Classification (if module is connected) --
    ai_result   = None
    ai_note     = None
    ai_severity = None
    ai_priority = None
    ai_confidence = None
    ai_features = None

    if image_path:
        try:
            from ai_module.classifier import classify_image
            full_path = os.path.join('static', image_path)
            ai_result     = classify_image(full_path)
            ai_note       = ai_result.get('note', '')
            ai_severity   = ai_result.get('severity')      # int 1-10
            ai_priority   = ai_result.get('priority')      # High/Medium/Low
            ai_confidence = ai_result.get('confidence')    # e.g. "82%"
            ai_features   = ai_result.get('features', {})  # raw feature dict
        except ImportError:
            ai_note = 'AI module not connected.'
        except Exception as e:
            ai_note = f'AI classification skipped: {str(e)}'

    # -- Store complaint --
    data = get_demo_data()
    existing_ids = [c['complaint_id'] for c in data['complaints']]
    complaint_id = generate_complaint_id(existing_ids)

    # If AI suggested a priority, use it as the initial priority
    initial_priority = ai_priority if ai_priority else "Medium"

    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    new_complaint = {
        "complaint_id":     complaint_id,
        "citizen_name":     citizen_name,
        "citizen_mobile":   citizen_mobile,
        "category":         category,
        "description":      description,
        "image_path":       image_path,
        "latitude":         float(latitude),
        "longitude":        float(longitude),
        "location_text":    location_text,
        "status":           "Reported",
        "priority":         initial_priority,
        "assigned_worker":  None,
        "assigned_worker_id": None,
        "ai_category":      ai_result.get('category') if ai_result else None,
        "ai_confidence":    ai_confidence,
        "ai_severity":      ai_severity,
        "ai_priority":      ai_priority,
        "ai_features":      ai_features,
        "ai_note":          ai_note,
        "officer_notes":    None,
        "created_at":       now,
        "updated_at":       now,
    }

    data['complaints'].append(new_complaint)
    save_demo_data(data)

    return jsonify({
        'success':      True,
        'complaint_id': complaint_id,
        'message':      'Complaint submitted successfully.',
        'demo_note':    'This is a demo system. Data is stored locally for presentation purposes.'
    }), 201


@app.route('/api/complaints', methods=['GET'])
def api_complaints():
    """
    GET /api/complaints?status=&category=&search=
    Returns filtered list of complaints.
    """
    data = get_demo_data()
    complaints = data['complaints']

    status_filter   = request.args.get('status', '').strip()
    category_filter = request.args.get('category', '').strip()
    search_query    = request.args.get('search', '').strip().lower()

    if status_filter:
        complaints = [c for c in complaints if c['status'] == status_filter]
    if category_filter:
        complaints = [c for c in complaints if c['category'] == category_filter]
    if search_query:
        complaints = [
            c for c in complaints
            if search_query in c['complaint_id'].lower()
            or search_query in c['citizen_name'].lower()
            or search_query in (c['location_text'] or '').lower()
        ]

    complaints = sorted(complaints, key=lambda x: x['created_at'], reverse=True)
    return jsonify({'success': True, 'complaints': complaints, 'count': len(complaints)})


@app.route('/api/complaint/<complaint_id>', methods=['GET'])
def api_complaint_detail(complaint_id):
    """
    GET /api/complaint/<complaint_id>
    Returns full details for one complaint.
    """
    data = get_demo_data()
    complaint = next((c for c in data['complaints'] if c['complaint_id'] == complaint_id), None)
    if not complaint:
        return jsonify({'success': False, 'message': 'Complaint not found.'}), 404
    return jsonify({'success': True, 'complaint': complaint})


@app.route('/api/complaint/<complaint_id>/status', methods=['PUT'])
def api_update_status(complaint_id):
    """
    PUT /api/complaint/<complaint_id>/status
    Body: { "status": "...", "notes": "..." }
    """
    VALID_STATUSES = ['Reported', 'Verified', 'Assigned', 'In Progress', 'Cleaned', 'Closed']

    body = request.get_json(silent=True) or {}
    new_status = body.get('status', '').strip()
    notes      = body.get('notes', '').strip()

    if new_status not in VALID_STATUSES:
        return jsonify({'success': False, 'message': f'Invalid status. Must be one of: {", ".join(VALID_STATUSES)}'}), 422

    data = get_demo_data()
    updated = False
    for c in data['complaints']:
        if c['complaint_id'] == complaint_id:
            c['status']       = new_status
            c['officer_notes'] = notes or c.get('officer_notes')
            c['updated_at']   = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            updated = True
            break

    if not updated:
        return jsonify({'success': False, 'message': 'Complaint not found.'}), 404

    save_demo_data(data)
    return jsonify({'success': True, 'message': f'Status updated to {new_status}.'})


@app.route('/api/assign', methods=['POST'])
def api_assign():
    """
    POST /api/assign
    Body: { "complaint_id": "...", "worker_id": ..., "worker_name": "..." }
    """
    body        = request.get_json(silent=True) or {}
    complaint_id = body.get('complaint_id', '').strip()
    worker_id   = body.get('worker_id')
    worker_name = body.get('worker_name', '').strip()

    if not complaint_id or not worker_id or not worker_name:
        return jsonify({'success': False, 'message': 'complaint_id, worker_id, and worker_name are required.'}), 422

    data = get_demo_data()
    updated = False
    for c in data['complaints']:
        if c['complaint_id'] == complaint_id:
            c['assigned_worker']    = worker_name
            c['assigned_worker_id'] = worker_id
            c['status']             = 'Assigned'
            c['updated_at']         = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            updated = True
            break

    if not updated:
        return jsonify({'success': False, 'message': 'Complaint not found.'}), 404

    save_demo_data(data)
    return jsonify({'success': True, 'message': f'Complaint assigned to {worker_name}.'})


@app.route('/api/dashboard', methods=['GET'])
def api_dashboard():
    """
    GET /api/dashboard
    Returns summary statistics for the officer dashboard.
    """
    data = get_demo_data()
    stats = get_dashboard_stats(data['complaints'])
    return jsonify({'success': True, 'stats': stats})


@app.route('/api/workers', methods=['GET'])
def api_workers():
    """
    GET /api/workers
    Returns list of all workers.
    """
    data = get_demo_data()
    return jsonify({'success': True, 'workers': data['workers']})


# ── Officer Form Actions (non-API, form-based) ─────────────

@app.route('/officer/complaint/<complaint_id>/update', methods=['POST'])
@login_required
def officer_update_complaint(complaint_id):
    """Handle complaint update from officer detail page form."""
    new_status  = request.form.get('status', '').strip()
    worker_id   = request.form.get('worker_id', '').strip()
    notes       = request.form.get('officer_notes', '').strip()
    priority    = request.form.get('priority', '').strip()

    data = get_demo_data()
    worker_name = None

    if worker_id:
        worker = next((w for w in data['workers'] if str(w['worker_id']) == worker_id), None)
        if worker:
            worker_name = worker['name']

    for c in data['complaints']:
        if c['complaint_id'] == complaint_id:
            if new_status:
                c['status'] = new_status
            if worker_name:
                c['assigned_worker']    = worker_name
                c['assigned_worker_id'] = int(worker_id)
                if c['status'] == 'Reported' or c['status'] == 'Verified':
                    c['status'] = 'Assigned'
            if notes:
                c['officer_notes'] = notes
            if priority:
                c['priority'] = priority
            c['updated_at'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            break

    save_demo_data(data)
    flash('Complaint updated successfully.', 'success')
    return redirect(url_for('officer_complaint_detail', complaint_id=complaint_id))


# ── Run ────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
