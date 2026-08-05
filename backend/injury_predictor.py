# injury_predictor.py
import numpy as np
from typing import Dict, List

# Safe angle thresholds based on sports biomechanics research
# These are the boundaries — if an angle goes beyond these, risk increases
SAFE_THRESHOLDS = {
    "knee_angle": {"min": 160, "max": 180},      # Knee should not bend too sharply
    "hip_angle": {"min": 150, "max": 180},         # Hip alignment
    "shoulder_angle": {"min": 70, "max": 180},     # Shoulder rotation
    "spine_angle": {"min": 160, "max": 180},       # Spine should stay relatively straight
    "ankle_angle": {"min": 70, "max": 110}         # Ankle dorsiflexion
}

def calculate_risk_score(angles: Dict[str, float]) -> Dict:
    """
    Takes joint angles and returns a risk score
    angles = {"knee_angle": 145, "hip_angle": 160, ...}
    """
    risk_scores = {}
    total_risk = 0
    violations = []

    for joint, angle in angles.items():
        if joint in SAFE_THRESHOLDS:
            threshold = SAFE_THRESHOLDS[joint]
            
            # How far outside the safe range is this angle?
            if angle < threshold["min"]:
                deviation = threshold["min"] - angle
                risk_scores[joint] = min(deviation / 30 * 100, 100)  # Scale to 0-100
                violations.append({
                    "joint": joint,
                    "angle": angle,
                    "issue": "below safe minimum",
                    "safe_min": threshold["min"]
                })
            elif angle > threshold["max"]:
                deviation = angle - threshold["max"]
                risk_scores[joint] = min(deviation / 30 * 100, 100)
                violations.append({
                    "joint": joint,
                    "angle": angle,
                    "issue": "above safe maximum",
                    "safe_max": threshold["max"]
                })
            else:
                risk_scores[joint] = 0  # Within safe range = no risk
    
    # Overall risk = average of all joint risks
    if risk_scores:
        total_risk = np.mean(list(risk_scores.values()))
    
    # Classify overall risk level
    if total_risk >= 70:
        risk_level = "HIGH"
        risk_color = "red"
    elif total_risk >= 40:
        risk_level = "MEDIUM"
        risk_color = "orange"
    else:
        risk_level = "LOW"
        risk_color = "green"
    
    return {
        "overall_risk_score": round(total_risk, 2),
        "risk_level": risk_level,
        "risk_color": risk_color,
        "joint_scores": risk_scores,
        "violations": violations
    }

def predict_injury_type(violations: List[Dict]) -> List[str]:
    """
    Based on which joints are at risk, predict what type of injury might occur
    This maps joint violations to common sports injuries
    """
    injury_predictions = []
    
    for violation in violations:
        joint = violation["joint"]
        
        if joint == "knee_angle":
            injury_predictions.append("ACL/MCL strain risk — knee angle outside safe range")
        elif joint == "hip_angle":
            injury_predictions.append("Hip flexor strain risk — hip alignment compromised")
        elif joint == "shoulder_angle":
            injury_predictions.append("Rotator cuff strain risk — shoulder overextension detected")
        elif joint == "spine_angle":
            injury_predictions.append("Lower back strain risk — spinal alignment deviation detected")
        elif joint == "ankle_angle":
            injury_predictions.append("Ankle sprain risk — ankle dorsiflexion outside safe range")
    
    return injury_predictions if injury_predictions else ["No specific injury risk detected"]