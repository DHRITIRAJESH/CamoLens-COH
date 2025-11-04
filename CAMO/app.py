"""
CamoLens - Camouflage Detection and Drone Swarm Simulation System
Main application file with Flask web interface
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
import requests
from werkzeug.security import generate_password_hash, check_password_hash
from detection.camouflage_detector import CamouflageDetector
from simulation.drone_swarm import DroneSwarm
from threat.threat_analyzer import ThreatAnalyzer
from logs_db import logs_db

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# FastAPI backend URL
FASTAPI_URL = os.getenv('FASTAPI_URL', 'http://localhost:8000')

# Demo users (in production, use a database)
users = {
    'admin': generate_password_hash('password'),
    'demo': generate_password_hash('demo123')
}

# Initialize modules
detector = CamouflageDetector()  # Fallback detector
threat_analyzer = ThreatAnalyzer()

@app.route('/')
def index():
    """Landing page - redirects to login or dashboard"""
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in users and check_password_hash(users[username], password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard with detection and simulation"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'])

@app.route('/detect', methods=['POST'])
def detect():
    """API endpoint for camouflage detection - uses FastAPI backend"""
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Check if it's an image or video
    file_type = request.form.get('file_type', 'image')
    
    if file_type == 'video':
        if 'video' not in request.files:
            return jsonify({'error': 'No video provided'}), 400
        media_file = request.files['video']
    else:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        media_file = request.files['image']
    
    # Get model selection parameters
    use_unet = request.form.get('use_unet', 'false').lower() == 'true'
    use_yolo = request.form.get('use_yolo', 'true').lower() == 'true'
    confidence_threshold = float(request.form.get('confidence_threshold', '0.25'))
    image_size = int(request.form.get('image_size', '640'))
    
    print(f"Detection settings: Type={file_type}, YOLO={use_yolo}, UNET={use_unet}, Conf={confidence_threshold}, Size={image_size}")
    
    try:
        # Try to use FastAPI backend first
        try:
            # Send file to FastAPI with model selection
            files = {'file': (media_file.filename, media_file.stream, media_file.content_type)}
            data_params = {
                'use_unet': use_unet,
                'use_yolo': use_yolo,
                'confidence_threshold': confidence_threshold,
                'image_size': image_size
            }
            
            # Add frame_skip for video processing
            if file_type == 'video':
                data_params['frame_skip'] = 5  # Process every 5th frame
            
            endpoint = f'{FASTAPI_URL}/detect_video' if file_type == 'video' else f'{FASTAPI_URL}/detect'
            
            print(f"Sending request to: {endpoint}")
            
            response = requests.post(
                endpoint,
                files=files,
                data=data_params,
                timeout=300 if file_type == 'video' else 30  # Longer timeout for videos
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                # Handle video responses differently
                if file_type == 'video':
                    # Video response includes video_info, summary, frame_results
                    return jsonify({
                        'success': True,
                        'video_info': data.get('video_info', {}),
                        'summary': data.get('summary', {}),
                        'frame_results': data.get('frame_results', []),
                        'models_used': data.get('models_used', {}),
                        'source': 'fastapi'
                    })
                else:
                    # Image response
                    detections = data.get('detections', [])
                    
                    # Analyze threats
                    threats = []
                    for detection in detections:
                        threat_info = threat_analyzer.analyze(detection)
                        threats.append(threat_info)
                    
                    return jsonify({
                        'success': True,
                        'detections': detections,
                        'threats': threats,
                        'count': len(detections),
                        'source': 'fastapi'
                    })
            else:
                error_text = response.text
                print(f"FastAPI error: {response.status_code} - {error_text}")
                raise Exception(f"FastAPI returned error: {response.status_code}")
        
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            print(f"FastAPI connection failed: {e}. Using fallback detector.")
            
            # Fallback to local detector
            temp_path = os.path.join('uploads', media_file.filename)
            os.makedirs('uploads', exist_ok=True)
            media_file.seek(0)  # Reset stream
            media_file.save(temp_path)
            
            # Detect camouflaged objects using fallback
            detections = detector.detect(temp_path)
            
            # Analyze threats
            threats = []
            for detection in detections:
                threat_info = threat_analyzer.analyze(detection)
                threats.append(threat_info)
            
            # Clean up
            os.remove(temp_path)
            
            return jsonify({
                'detections': detections,
                'threats': threats,
                'count': len(detections),
                'source': 'fallback'
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/simulate', methods=['POST'])
def simulate():
    """API endpoint to run drone swarm simulation"""
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    num_drones = data.get('num_drones', 5)
    targets = data.get('targets', [])
    terrain = data.get('terrain', 'mountains')
    
    # Create and run simulation with terrain parameter
    swarm = DroneSwarm(num_drones=num_drones, terrain=terrain)
    simulation_data = swarm.simulate(targets)
    
    return jsonify(simulation_data)

@app.route('/logs')
def logs():
    """Logs page - displays all threat action logs"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    # Get filter parameters
    status_filter = request.args.get('status', 'All')
    zone_filter = request.args.get('zone', 'All')
    threat_level_filter = request.args.get('threat_level', 'All')
    
    # Get filtered logs
    logs_list = logs_db.get_all_logs(
        status_filter=status_filter,
        zone_filter=zone_filter,
        threat_level_filter=threat_level_filter
    )
    
    # Get statistics
    stats = logs_db.get_stats()
    
    return render_template('logs.html', 
                          logs=logs_list, 
                          stats=stats,
                          username=session['username'],
                          status_filter=status_filter,
                          zone_filter=zone_filter,
                          threat_level_filter=threat_level_filter)

@app.route('/api/log_action', methods=['POST'])
def log_action():
    """API endpoint to log a threat action"""
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.json
        
        # Create log entry
        log_data = {
            'zone': data.get('zone', 'Unknown'),
            'frame_number': data.get('frame_number', 0),
            'video_timestamp': data.get('video_timestamp', 0.0),
            'coordinates': data.get('coordinates', 'N/A'),
            'detection_type': data.get('detection_type', 'unknown'),
            'confidence': data.get('confidence', 0.0),
            'threat_level': data.get('threat_level', 'Low'),
            'action_type': data.get('action_type', 'Monitor'),
            'assigned_to': data.get('assigned_to', 'None'),
            'admin_username': session['username'],
            'notes': data.get('notes', ''),
            'status': 'Active',
            'drone_id': data.get('drone_id', 'N/A')
        }
        
        log_id = logs_db.add_log(log_data)
        
        return jsonify({
            'success': True,
            'log_id': log_id,
            'message': 'Action logged successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dismiss_threat', methods=['POST'])
def dismiss_threat():
    """API endpoint to dismiss a threat"""
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.json
        log_id = data.get('log_id')
        
        if log_id:
            success = logs_db.dismiss_threat(log_id)
            if success:
                return jsonify({
                    'success': True,
                    'message': 'Threat dismissed successfully'
                })
            else:
                return jsonify({'error': 'Log not found'}), 404
        else:
            return jsonify({'error': 'log_id required'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_active_threats', methods=['GET'])
def get_active_threats():
    """API endpoint to get count of active threats"""
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    count = logs_db.get_active_threats_count()
    return jsonify({'active_threats': count})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
