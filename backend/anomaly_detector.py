# anomaly_detector.py
import numpy as np
from typing import List, Dict

def detect_movement_anomalies(angle_history: List[Dict]) -> Dict:
    """
    angle_history = list of angle dictionaries from multiple frames
    Example: [{"knee_angle": 170, "hip_angle": 165}, {"knee_angle": 140, ...}, ...]
    
    Detects sudden changes (spikes) and asymmetries
    """
    if len(angle_history) < 3:
        return {"anomalies": [], "message": "Not enough frames to detect anomalies"}
    
    anomalies = []
    
    # Get all joint names from first frame
    joints = list(angle_history[0].keys())
    
    for joint in joints:
        # Extract this joint's angles across all frames
        angles = [frame.get(joint, 0) for frame in angle_history]
        
        # Calculate mean and standard deviation
        mean_angle = np.mean(angles)
        std_angle = np.std(angles)
        
        # Flag any frame where angle deviates more than 2 standard deviations
        # This is called "outlier detection" — standard in statistics
        for i, angle in enumerate(angles):
            if abs(angle - mean_angle) > 2 * std_angle:
                anomalies.append({
                    "frame": i,
                    "joint": joint,
                    "angle": angle,
                    "mean": round(mean_angle, 2),
                    "deviation": round(abs(angle - mean_angle), 2),
                    "type": "sudden_movement_spike"
                })
        
        # Detect sudden consecutive changes (jerk detection)
        for i in range(1, len(angles)):
            change = abs(angles[i] - angles[i-1])
            if change > 25:  # More than 25 degrees change in one frame = dangerous
                anomalies.append({
                    "frame": i,
                    "joint": joint,
                    "change": round(change, 2),
                    "type": "rapid_angle_change",
                    "risk": "Sudden movement detected — high injury risk"
                })
    
    return {
        "total_anomalies": len(anomalies),
        "anomalies": anomalies,
        "risk_assessment": "HIGH" if len(anomalies) > 5 else "MEDIUM" if len(anomalies) > 2 else "LOW"
    }

def detect_asymmetry(left_angles: Dict, right_angles: Dict) -> Dict:
    """
    Compares left vs right side of body
    Asymmetry = one side working much harder than other = injury risk
    Example: left knee at 170° but right knee at 140° = asymmetry
    """
    asymmetries = []
    
    for joint in left_angles:
        if joint in right_angles:
            left = left_angles[joint]
            right = right_angles[joint]
            difference = abs(left - right)
            
            if difference > 15:  # More than 15 degrees difference = significant asymmetry
                asymmetries.append({
                    "joint": joint,
                    "left_angle": left,
                    "right_angle": right,
                    "difference": round(difference, 2),
                    "risk": f"Significant asymmetry in {joint} — compensatory movement detected"
                })
    
    return {
        "asymmetries_found": len(asymmetries),
        "details": asymmetries,
        "overall_symmetry": "POOR" if len(asymmetries) > 2 else "FAIR" if len(asymmetries) > 0 else "GOOD"
    }