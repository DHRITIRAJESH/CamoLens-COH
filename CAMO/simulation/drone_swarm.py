"""
Drone Swarm Simulation Module
Simulates a swarm of drones scanning for and responding to camouflaged objects
"""

import numpy as np
import random
from typing import List, Dict, Tuple

class Drone:
    """Individual drone in the swarm"""
    
    def __init__(self, drone_id: int, position: Tuple[float, float]):
        self.id = drone_id
        self.position = np.array(position, dtype=float)
        self.velocity = np.array([random.uniform(-1, 1), random.uniform(-1, 1)])
        self.target = None
        self.scan_radius = 50
        self.speed = 2.0
        self.status = 'patrolling'
        
    def update(self, targets: List[Dict], other_drones: List['Drone'], 
               bounds: Tuple[int, int]) -> None:
        """Update drone position and behavior"""
        # Find nearest unassigned target
        if self.status == 'patrolling' and targets:
            nearest_target = self._find_nearest_target(targets)
            if nearest_target:
                self.target = nearest_target
                self.status = 'investigating'
        
        # Move towards target or patrol
        if self.status == 'investigating' and self.target:
            self._move_to_target()
            
            # Check if reached target
            distance = np.linalg.norm(self.position - np.array(self.target['center']))
            if distance < self.scan_radius:
                self.status = 'scanning'
        elif self.status == 'scanning':
            # Hover and scan
            self.velocity *= 0.9  # Slow down
            # After scanning, mark as complete (simplified)
            if random.random() < 0.1:  # 10% chance per frame to finish
                self.status = 'patrolling'
                self.target = None
        else:
            # Patrol with swarm behavior
            self._patrol(other_drones)
        
        # Apply velocity
        self.position += self.velocity
        
        # Keep within bounds
        self.position[0] = np.clip(self.position[0], 0, bounds[0])
        self.position[1] = np.clip(self.position[1], 0, bounds[1])
    
    def _find_nearest_target(self, targets: List[Dict]) -> Dict:
        """Find the nearest unscanned target"""
        if not targets:
            return None
        
        min_distance = float('inf')
        nearest = None
        
        for target in targets:
            if target.get('assigned', False):
                continue
            
            target_pos = np.array(target['center'])
            distance = np.linalg.norm(self.position - target_pos)
            
            if distance < min_distance:
                min_distance = distance
                nearest = target
        
        if nearest:
            nearest['assigned'] = True
        
        return nearest
    
    def _move_to_target(self) -> None:
        """Move towards the assigned target"""
        if not self.target:
            return
        
        target_pos = np.array(self.target['center'])
        direction = target_pos - self.position
        distance = np.linalg.norm(direction)
        
        if distance > 0:
            direction = direction / distance  # Normalize
            self.velocity = direction * self.speed
    
    def _patrol(self, other_drones: List['Drone']) -> None:
        """Patrol behavior with swarm cohesion"""
        # Separation: avoid other drones
        separation = np.array([0.0, 0.0])
        for other in other_drones:
            if other.id != self.id:
                diff = self.position - other.position
                distance = np.linalg.norm(diff)
                if distance < 50 and distance > 0:
                    separation += diff / distance
        
        # Cohesion: move towards center of nearby drones
        cohesion = np.array([0.0, 0.0])
        nearby_count = 0
        for other in other_drones:
            if other.id != self.id:
                distance = np.linalg.norm(self.position - other.position)
                if distance < 100:
                    cohesion += other.position
                    nearby_count += 1
        
        if nearby_count > 0:
            cohesion = cohesion / nearby_count - self.position
        
        # Alignment: match velocity with nearby drones
        alignment = np.array([0.0, 0.0])
        for other in other_drones:
            if other.id != self.id:
                distance = np.linalg.norm(self.position - other.position)
                if distance < 100:
                    alignment += other.velocity
        
        if nearby_count > 0:
            alignment = alignment / nearby_count
        
        # Combine behaviors with random wandering
        wander = np.array([random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5)])
        
        self.velocity = (separation * 1.5 + cohesion * 0.01 + 
                        alignment * 0.05 + wander * 0.3)
        
        # Limit speed
        speed = np.linalg.norm(self.velocity)
        if speed > self.speed:
            self.velocity = (self.velocity / speed) * self.speed


class DroneSwarm:
    """Manages a swarm of drones for camouflage detection"""
    
    def __init__(self, num_drones: int = 5, area_size: Tuple[int, int] = (800, 500), 
                 terrain: str = 'mountains'):
        self.num_drones = num_drones
        self.area_size = area_size
        self.terrain = terrain
        self.drones = []
        self.frame_count = 0
        
        # Terrain-specific parameters
        self.terrain_params = {
            'mountains': {'speed_modifier': 0.8, 'scan_radius': 45},
            'forest': {'speed_modifier': 0.9, 'scan_radius': 40},
            'desert': {'speed_modifier': 1.2, 'scan_radius': 60}
        }
        
        # Initialize drones at random positions
        for i in range(num_drones):
            position = (random.randint(0, area_size[0]), 
                       random.randint(0, area_size[1]))
            drone = Drone(i, position)
            
            # Apply terrain modifiers
            if terrain in self.terrain_params:
                drone.speed *= self.terrain_params[terrain]['speed_modifier']
                drone.scan_radius = self.terrain_params[terrain]['scan_radius']
            
            self.drones.append(drone)
    
    def simulate(self, targets: List[Dict], num_frames: int = 100) -> Dict:
        """
        Run the drone swarm simulation
        
        Args:
            targets: List of detected camouflaged objects with 'center' positions
            num_frames: Number of simulation frames to run
            
        Returns:
            Dictionary with simulation data including drone paths and events
        """
        simulation_data = {
            'frames': [],
            'targets': targets,
            'events': []
        }
        
        for frame in range(num_frames):
            self.frame_count = frame
            
            # Update all drones
            for drone in self.drones:
                drone.update(targets, self.drones, self.area_size)
                
                # Record events
                if drone.status == 'scanning' and random.random() < 0.05:
                    simulation_data['events'].append({
                        'frame': frame,
                        'drone_id': drone.id,
                        'type': 'target_scanned',
                        'target': drone.target,
                        'position': drone.position.tolist()
                    })
            
            # Record frame data (sample every 5 frames to reduce data size)
            if frame % 5 == 0:
                frame_data = {
                    'frame': frame,
                    'drones': [
                        {
                            'id': d.id,
                            'position': d.position.tolist(),
                            'status': d.status,
                            'velocity': d.velocity.tolist()
                        }
                        for d in self.drones
                    ]
                }
                simulation_data['frames'].append(frame_data)
        
        return simulation_data
    
    def get_swarm_status(self) -> Dict:
        """Get current status of the swarm"""
        return {
            'num_drones': self.num_drones,
            'drones': [
                {
                    'id': d.id,
                    'position': d.position.tolist(),
                    'status': d.status
                }
                for d in self.drones
            ]
        }
