"""
Threat Analysis Module
Analyzes detected camouflaged objects and assigns threat levels
"""

import numpy as np
from typing import Dict, List

class ThreatAnalyzer:
    """Analyzes threats from detected camouflaged objects"""
    
    def __init__(self):
        self.threat_levels = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
        
    def analyze(self, detection: Dict) -> Dict:
        """
        Analyze a detection and determine threat level
        
        Args:
            detection: Detection dictionary from CamouflageDetector
            
        Returns:
            Threat analysis dictionary with level, score, and recommendations
        """
        # Extract detection features
        confidence = detection.get('confidence', 0)
        area = detection.get('area', 0)
        bbox = detection.get('bbox', [0, 0, 0, 0])
        center = detection.get('center', [0, 0])
        
        # Calculate threat score (0-100)
        threat_score = self._calculate_threat_score(confidence, area, bbox)
        
        # Determine threat level
        threat_level = self._get_threat_level(threat_score)
        
        # Generate threat characteristics
        characteristics = self._analyze_characteristics(detection, threat_score)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(threat_level, characteristics)
        
        return {
            'detection_id': detection.get('id', 0),
            'threat_level': threat_level,
            'threat_score': float(threat_score),
            'confidence': float(confidence),
            'characteristics': characteristics,
            'recommendations': recommendations,
            'priority': self._get_priority(threat_level),
            'location': center
        }
    
    def _calculate_threat_score(self, confidence: float, area: float, 
                                bbox: List[int]) -> float:
        """Calculate numerical threat score"""
        # Base score from detection confidence
        score = confidence * 50
        
        # Size factor: larger objects are potentially more threatening
        # Normalize area (assume max area is 100000 pixels)
        size_factor = min(area / 100000.0, 1.0) * 30
        score += size_factor
        
        # Aspect ratio factor: unusual shapes may indicate equipment/vehicles
        if len(bbox) == 4:
            width = bbox[2]
            height = bbox[3]
            if height > 0:
                aspect_ratio = width / height
                # Flag unusual aspect ratios (very wide or very tall)
                if aspect_ratio > 3 or aspect_ratio < 0.33:
                    score += 10
        
        # Random environmental factors (simplified)
        import random
        environmental_factor = random.uniform(0, 10)
        score += environmental_factor
        
        # Clamp to 0-100
        return min(max(score, 0), 100)
    
    def _get_threat_level(self, threat_score: float) -> str:
        """Convert threat score to categorical level"""
        if threat_score < 25:
            return 'LOW'
        elif threat_score < 50:
            return 'MEDIUM'
        elif threat_score < 75:
            return 'HIGH'
        else:
            return 'CRITICAL'
    
    def _analyze_characteristics(self, detection: Dict, 
                                threat_score: float) -> List[str]:
        """Identify threat characteristics"""
        characteristics = []
        
        confidence = detection.get('confidence', 0)
        area = detection.get('area', 0)
        
        # Camouflage quality
        if confidence > 0.8:
            characteristics.append('High-quality camouflage detected')
        elif confidence > 0.6:
            characteristics.append('Moderate camouflage effectiveness')
        else:
            characteristics.append('Low camouflage effectiveness')
        
        # Size assessment
        if area > 50000:
            characteristics.append('Large object - possible vehicle or structure')
        elif area > 10000:
            characteristics.append('Medium-sized object - possible equipment or personnel')
        else:
            characteristics.append('Small object - possible equipment or device')
        
        # Threat indicators
        if threat_score > 60:
            characteristics.append('Active concealment detected')
        
        if threat_score > 40:
            characteristics.append('Strategic positioning possible')
        
        return characteristics
    
    def _generate_recommendations(self, threat_level: str, 
                                 characteristics: List[str]) -> List[str]:
        """Generate action recommendations based on threat"""
        recommendations = []
        
        if threat_level == 'CRITICAL':
            recommendations.extend([
                'IMMEDIATE ACTION REQUIRED',
                'Deploy additional surveillance drones',
                'Alert security personnel',
                'Establish safety perimeter',
                'Request backup and specialist assessment'
            ])
        elif threat_level == 'HIGH':
            recommendations.extend([
                'Maintain continuous monitoring',
                'Deploy drone swarm for detailed scan',
                'Notify command center',
                'Prepare response team'
            ])
        elif threat_level == 'MEDIUM':
            recommendations.extend([
                'Continue periodic surveillance',
                'Document and track movement',
                'Conduct threat assessment',
                'Monitor for changes'
            ])
        else:  # LOW
            recommendations.extend([
                'Log detection for records',
                'Schedule routine follow-up',
                'Continue normal operations'
            ])
        
        return recommendations
    
    def _get_priority(self, threat_level: str) -> int:
        """Get numerical priority (1-4, higher is more urgent)"""
        priority_map = {
            'LOW': 1,
            'MEDIUM': 2,
            'HIGH': 3,
            'CRITICAL': 4
        }
        return priority_map.get(threat_level, 1)
    
    def generate_report(self, threats: List[Dict]) -> Dict:
        """Generate a comprehensive threat report"""
        if not threats:
            return {
                'total_threats': 0,
                'summary': 'No threats detected',
                'threat_breakdown': {}
            }
        
        # Count threats by level
        threat_breakdown = {
            'LOW': 0,
            'MEDIUM': 0,
            'HIGH': 0,
            'CRITICAL': 0
        }
        
        for threat in threats:
            level = threat.get('threat_level', 'LOW')
            threat_breakdown[level] += 1
        
        # Calculate average threat score
        avg_score = np.mean([t.get('threat_score', 0) for t in threats])
        
        # Determine overall status
        if threat_breakdown['CRITICAL'] > 0:
            status = 'CRITICAL - Immediate action required'
        elif threat_breakdown['HIGH'] > 0:
            status = 'HIGH ALERT - Enhanced monitoring required'
        elif threat_breakdown['MEDIUM'] > 0:
            status = 'MODERATE - Continue surveillance'
        else:
            status = 'LOW - Normal operations'
        
        return {
            'total_threats': len(threats),
            'average_threat_score': float(avg_score),
            'threat_breakdown': threat_breakdown,
            'status': status,
            'highest_priority_threats': sorted(
                threats, 
                key=lambda x: x.get('threat_score', 0), 
                reverse=True
            )[:3]  # Top 3 threats
        }
