# CamoLens - Enhanced Features

## 🎨 New Military Theme
- **Dark tactical color scheme**: Military greens, browns, and blacks
- **Courier New font**: Monospace military-style typography
- **Camouflage pattern overlay**: Subtle diagonal striping in background
- **High-contrast UI**: Lime green (#d4e157) on dark backgrounds
- **Military-grade borders**: All elements have tactical green borders

## 🗺️ Terrain Selection System
Choose from 3 different operational terrains:

### ⛰️ Mountains
- Darker gray/blue color palette
- Mountain peak obstacles
- 80% drone speed (challenging terrain)
- 45m scan radius

### 🌲 Forest
- Dark green color scheme
- Tree cluster obstacles  
- 90% drone speed (moderate difficulty)
- 40m scan radius

### 🏜️ Desert
- Sand/tan color palette
- Sand dune obstacles
- 120% drone speed (open terrain advantage)
- 60m scan radius (better visibility)

## 🎯 Map Visualization
- **Grid coordinate system**: 50-unit grid with labeled coordinates
- **Compass indicator**: North arrow in top-right corner
- **Terrain features**: Dynamic obstacles based on selected terrain
- **Flight path trails**: Dotted lines showing drone movement history
- **Target markers**: Pulsing red indicators with threat radius
- **Real-time positioning**: All drones show exact coordinates

## 🚁 Drone Confidence Levels
Each drone displays:
- **Individual ID**: D1, D2, D3, etc.
- **Confidence percentage**: 60-98% range with color coding
  - Green (>80%): High confidence
  - Yellow (60-80%): Medium confidence  
  - Red (<60%): Low confidence
- **Status indicators**: Patrolling, Scanning, Investigating
- **Dynamic updates**: Confidence changes based on activity
- **Visual progress bars**: Gradient-filled confidence meters

## 🎮 Enhanced Visualization
- **Drone shadows**: Realistic depth effect
- **Propeller animations**: 4-point rotating props
- **Scan radius effects**: Pulsing circular scanning area
- **Label overlays**: Drone IDs and confidence on map
- **Color-coded status**: Different colors for each drone state
- **Smooth animations**: 50ms frame rate for fluid motion

## 🔐 Updated Login
- Military-themed login page
- Default credentials:
  - **Admin**: `admin` / `password`
  - **Demo**: `demo` / `demo123`

## 📊 Dashboard Features
1. **Upload & Detect**: Analyze images for camouflaged objects
2. **Terrain Selector**: Choose operating environment
3. **Drone Configuration**: Set number of drones (1-20)
4. **Live Simulation**: Watch drones patrol and investigate
5. **Confidence Panel**: Monitor each drone's status
6. **Threat Assessment**: View detailed threat analysis

## 🚀 How to Use

1. **Start the application**: Navigate to http://127.0.0.1:5000
2. **Login**: Use admin/password
3. **Select terrain**: Click Mountains, Forest, or Desert
4. **Configure drones**: Set desired number (5 recommended)
5. **Upload image** (optional): Click upload area to add targets
6. **Start Mission**: Click "START MISSION" button
7. **Monitor**: Watch the map and drone confidence levels

## 🎯 Technical Details
- Flask web framework with session management
- OpenCV-based camouflage detection
- Real-time swarm simulation with boids algorithm
- Canvas-based map rendering
- Dynamic terrain parameters affecting drone behavior
- WebSocket-ready architecture for future enhancements

---

**Version**: 2.0 Enhanced Military Edition
**Last Updated**: October 11, 2025
