# CamoLens - Camouflage Detection & Drone Swarm System

A comprehensive web application for detecting camouflaged objects using computer vision and simulating drone swarm responses with threat assessment.

## Features

- **🔐 Login System**: Secure authentication with session management
- **🔍 Camouflage Detection**: Advanced computer vision algorithms to detect camouflaged objects
- **🚁 Drone Swarm Simulation**: Realistic swarm behavior with autonomous target investigation
- **⚠️ Threat Assessment**: Intelligent threat level classification and recommendations
- **📊 Real-time Visualization**: Interactive dashboard with live simulation display

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## Demo Credentials

- **Admin Account**: 
  - Username: `admin`
  - Password: `admin123`

- **Demo Account**:
  - Username: `demo`
  - Password: `demo123`

## Project Structure

```
camolens/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── detection/
│   ├── __init__.py
│   └── camouflage_detector.py     # Camouflage detection module
├── simulation/
│   ├── __init__.py
│   └── drone_swarm.py             # Drone swarm simulation
├── threat/
│   ├── __init__.py
│   └── threat_analyzer.py         # Threat assessment system
└── templates/
    ├── login.html                  # Login page
    └── dashboard.html              # Main dashboard
```

## Usage

### 1. Login
- Access the login page and use the demo credentials
- Session-based authentication keeps you logged in

### 2. Camouflage Detection
- Click the upload area to select an image
- Click "Analyze Image" to detect camouflaged objects
- View detection results with confidence scores and positions

### 3. Drone Swarm Simulation
- Set the number of drones (1-20)
- Click "Start Simulation" to watch drones autonomously scan targets
- Green drones are patrolling, yellow are investigating, red are scanning

### 4. Threat Assessment
- After detection, view comprehensive threat analysis
- See threat levels: LOW, MEDIUM, HIGH, CRITICAL
- Get actionable recommendations based on threat level

## Detection Algorithm

The camouflage detector uses multiple computer vision techniques:
- **Edge Detection**: Canny edge detection for boundary identification
- **Texture Analysis**: Laplacian filtering for texture patterns
- **Color Variance**: Local color variance analysis
- **Morphological Operations**: Noise reduction and region refinement

## Drone Swarm Behavior

Drones exhibit realistic swarm intelligence:
- **Separation**: Avoid collisions with other drones
- **Cohesion**: Stay together as a group
- **Alignment**: Match velocity with neighbors
- **Target Seeking**: Autonomously investigate detected objects
- **Scanning**: Detailed analysis when hovering over targets

## Threat Classification

Threat levels are determined by:
- Detection confidence
- Object size and characteristics
- Camouflage effectiveness
- Spatial positioning
- Environmental factors

## Future Enhancements

- Deep learning models for improved detection
- Real-time video stream analysis
- Multi-camera fusion
- 3D trajectory planning for drones
- Database integration for user management
- Export reports in PDF format
- Integration with real drone APIs

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Computer Vision**: OpenCV
- **Numerical Computing**: NumPy
- **Visualization**: Matplotlib, HTML5 Canvas
- **Frontend**: HTML5, CSS3, JavaScript

## License

MIT License - Feel free to use and modify for your projects!

## Author

CamoLens Development Team - 2025
