"""
Fake in-memory database for threat action logs
"""

from datetime import datetime
from typing import List, Dict, Optional
import threading

class LogsDatabase:
    """In-memory database for storing threat action logs"""
    
    def __init__(self):
        self.logs = []
        self.log_id_counter = 1
        self.lock = threading.Lock()
        
        # Add some sample data
        self._add_sample_data()
    
    def _add_sample_data(self):
        """Add sample logs for demonstration"""
        sample_logs = [
            {
                'timestamp': '2025-10-11 14:23:15',
                'zone': 'Zone 1 - Mountains',
                'frame_number': 45,
                'video_timestamp': 1.5,
                'coordinates': '34.0522°N, 118.2437°W',
                'detection_type': 'camouflage_soldier',
                'confidence': 87.3,
                'threat_level': 'High',
                'action_type': 'Deploy Unit',
                'assigned_to': 'Drone-2',
                'admin_username': 'admin',
                'notes': 'Enemy soldier detected near perimeter. Deploying recon drone for surveillance.',
                'status': 'Active',
                'drone_id': 'D-002'
            },
            {
                'timestamp': '2025-10-11 13:15:42',
                'zone': 'Zone 2 - Forest',
                'frame_number': 128,
                'video_timestamp': 4.27,
                'coordinates': '34.0525°N, 118.2440°W',
                'detection_type': 'military_vehicle',
                'confidence': 92.1,
                'threat_level': 'Critical',
                'action_type': 'Engage',
                'assigned_to': 'Squad-Alpha',
                'admin_username': 'admin',
                'notes': 'Hostile armored vehicle approaching checkpoint. Squad Alpha engaged.',
                'status': 'Resolved',
                'drone_id': 'D-001'
            },
            {
                'timestamp': '2025-10-11 12:45:03',
                'zone': 'Zone 1 - Mountains',
                'frame_number': 67,
                'video_timestamp': 2.23,
                'coordinates': '34.0518°N, 118.2433°W',
                'detection_type': 'weapon',
                'confidence': 76.4,
                'threat_level': 'Medium',
                'action_type': 'Monitor',
                'assigned_to': 'Drone-1',
                'admin_username': 'admin',
                'notes': 'Weapon cache identified. Monitoring for enemy activity.',
                'status': 'Dismissed',
                'drone_id': 'D-003'
            },
            {
                'timestamp': '2025-10-11 11:30:18',
                'zone': 'Zone 3 - Desert',
                'frame_number': 203,
                'video_timestamp': 6.77,
                'coordinates': '34.0530°N, 118.2445°W',
                'detection_type': 'military_tank',
                'confidence': 95.8,
                'threat_level': 'Critical',
                'action_type': 'Evacuate',
                'assigned_to': 'All Units',
                'admin_username': 'admin',
                'notes': 'Enemy tank battalion detected. Evacuating civilians from sector 7.',
                'status': 'Active',
                'drone_id': 'D-001'
            }
        ]
        
        for log in sample_logs:
            self.logs.insert(0, {
                'id': self.log_id_counter,
                **log
            })
            self.log_id_counter += 1
    
    def add_log(self, log_data: Dict) -> int:
        """Add a new log entry"""
        with self.lock:
            log_entry = {
                'id': self.log_id_counter,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                **log_data
            }
            self.logs.insert(0, log_entry)  # Insert at beginning for newest first
            log_id = self.log_id_counter
            self.log_id_counter += 1
            return log_id
    
    def get_all_logs(self, status_filter: Optional[str] = None, 
                     zone_filter: Optional[str] = None,
                     threat_level_filter: Optional[str] = None) -> List[Dict]:
        """Get all logs with optional filters"""
        with self.lock:
            filtered_logs = self.logs.copy()
            
            if status_filter and status_filter != 'All':
                filtered_logs = [log for log in filtered_logs if log.get('status') == status_filter]
            
            if zone_filter and zone_filter != 'All':
                filtered_logs = [log for log in filtered_logs if log.get('zone') == zone_filter]
            
            if threat_level_filter and threat_level_filter != 'All':
                filtered_logs = [log for log in filtered_logs if log.get('threat_level') == threat_level_filter]
            
            return filtered_logs
    
    def get_log_by_id(self, log_id: int) -> Optional[Dict]:
        """Get a specific log by ID"""
        with self.lock:
            for log in self.logs:
                if log['id'] == log_id:
                    return log.copy()
            return None
    
    def update_log_status(self, log_id: int, new_status: str) -> bool:
        """Update the status of a log entry"""
        with self.lock:
            for log in self.logs:
                if log['id'] == log_id:
                    log['status'] = new_status
                    return True
            return False
    
    def dismiss_threat(self, log_id: int) -> bool:
        """Mark a threat as dismissed"""
        return self.update_log_status(log_id, 'Dismissed')
    
    def get_active_threats_count(self) -> int:
        """Get count of active threats"""
        with self.lock:
            return len([log for log in self.logs if log.get('status') == 'Active'])
    
    def get_stats(self) -> Dict:
        """Get statistics about logs"""
        with self.lock:
            total = len(self.logs)
            active = len([log for log in self.logs if log.get('status') == 'Active'])
            resolved = len([log for log in self.logs if log.get('status') == 'Resolved'])
            dismissed = len([log for log in self.logs if log.get('status') == 'Dismissed'])
            
            threat_levels = {}
            for log in self.logs:
                level = log.get('threat_level', 'Unknown')
                threat_levels[level] = threat_levels.get(level, 0) + 1
            
            return {
                'total': total,
                'active': active,
                'resolved': resolved,
                'dismissed': dismissed,
                'by_threat_level': threat_levels
            }

# Global database instance
logs_db = LogsDatabase()
