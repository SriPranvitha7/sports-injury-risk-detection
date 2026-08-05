# recommendation_engine.py
# This file generates corrective exercise recommendations
# based on which joints have risk and what type of risk

from typing import Dict, List

# Recommendation database
# Maps each joint risk to specific exercises with details
RECOMMENDATIONS_DB = {
    "knee_angle": {
        "HIGH": {
            "exercises": [
                {
                    "name": "Wall Sit",
                    "sets": 3,
                    "reps": "30 seconds hold",
                    "purpose": "Strengthens quadriceps to support knee joint",
                    "instructions": "Stand with back against wall, slide down until knees at 90 degrees, hold position"
                },
                {
                    "name": "Terminal Knee Extension",
                    "sets": 3,
                    "reps": "15 reps",
                    "purpose": "Activates VMO muscle which stabilizes the knee",
                    "instructions": "Use resistance band behind knee, straighten knee from slightly bent position"
                },
                {
                    "name": "Single Leg Balance",
                    "sets": 3,
                    "reps": "30 seconds each leg",
                    "purpose": "Improves knee proprioception and stability",
                    "instructions": "Stand on one leg, maintain balance, progress to eyes closed"
                }
            ],
            "immediate_advice": "Stop high impact activities immediately. Focus on strengthening before returning to sport.",
            "recovery_time": "2 to 4 weeks with proper rehabilitation"
        },
        "MEDIUM": {
            "exercises": [
                {
                    "name": "Bodyweight Squat",
                    "sets": 3,
                    "reps": "12 reps",
                    "purpose": "Builds overall knee strength and stability",
                    "instructions": "Feet shoulder width apart, squat down keeping knees aligned over toes"
                },
                {
                    "name": "Step Ups",
                    "sets": 3,
                    "reps": "10 reps each leg",
                    "purpose": "Strengthens knee in functional movement pattern",
                    "instructions": "Step up onto a box or step, drive through heel, controlled step down"
                }
            ],
            "immediate_advice": "Reduce training intensity. Monitor knee alignment during all movements.",
            "recovery_time": "1 to 2 weeks with modified training"
        },
        "LOW": {
            "exercises": [
                {
                    "name": "Foam Rolling Quadriceps",
                    "sets": 1,
                    "reps": "60 seconds each leg",
                    "purpose": "Maintains muscle flexibility around knee",
                    "instructions": "Lie face down, roll foam roller along front of thigh slowly"
                }
            ],
            "immediate_advice": "Continue training but maintain awareness of knee position.",
            "recovery_time": "No recovery needed — preventive maintenance only"
        }
    },

    "hip_angle": {
        "HIGH": {
            "exercises": [
                {
                    "name": "Hip Flexor Stretch",
                    "sets": 3,
                    "reps": "45 seconds each side",
                    "purpose": "Releases tight hip flexors causing alignment problems",
                    "instructions": "Kneeling lunge position, push hips forward gently, feel stretch in front of hip"
                },
                {
                    "name": "Clamshells",
                    "sets": 3,
                    "reps": "15 reps each side",
                    "purpose": "Strengthens hip abductors for better hip stability",
                    "instructions": "Lie on side with knees bent, open top knee like a clam, keep feet together"
                },
                {
                    "name": "Glute Bridge",
                    "sets": 3,
                    "reps": "15 reps",
                    "purpose": "Activates glutes to support hip joint",
                    "instructions": "Lie on back knees bent, push hips to ceiling squeezing glutes at top"
                }
            ],
            "immediate_advice": "Avoid deep hip flexion movements. Focus on hip mobility and glute strengthening.",
            "recovery_time": "2 to 3 weeks with targeted hip rehabilitation"
        },
        "MEDIUM": {
            "exercises": [
                {
                    "name": "Hip Circles",
                    "sets": 2,
                    "reps": "10 each direction",
                    "purpose": "Improves hip mobility and joint lubrication",
                    "instructions": "Standing, draw large circles with your hip in both directions"
                },
                {
                    "name": "Lateral Band Walks",
                    "sets": 3,
                    "reps": "15 steps each direction",
                    "purpose": "Strengthens hip abductors and improves stability",
                    "instructions": "Resistance band around ankles, walk sideways maintaining slight squat position"
                }
            ],
            "immediate_advice": "Modify training load. Add hip mobility work to warm up routine.",
            "recovery_time": "1 week with mobility focus"
        },
        "LOW": {
            "exercises": [
                {
                    "name": "90/90 Hip Stretch",
                    "sets": 2,
                    "reps": "30 seconds each side",
                    "purpose": "Maintains hip mobility and rotation",
                    "instructions": "Sit with both knees at 90 degrees in front and behind, lean forward gently"
                }
            ],
            "immediate_advice": "Good hip alignment. Maintain current mobility routine.",
            "recovery_time": "No recovery needed"
        }
    },

    "shoulder_angle": {
        "HIGH": {
            "exercises": [
                {
                    "name": "External Rotation with Band",
                    "sets": 3,
                    "reps": "15 reps each arm",
                    "purpose": "Strengthens rotator cuff muscles protecting shoulder",
                    "instructions": "Elbow at 90 degrees against side, rotate forearm outward against resistance"
                },
                {
                    "name": "Shoulder Blade Squeezes",
                    "sets": 3,
                    "reps": "15 reps",
                    "purpose": "Improves scapular stability and shoulder positioning",
                    "instructions": "Sitting or standing, squeeze shoulder blades together and hold 5 seconds"
                }
            ],
            "immediate_advice": "Avoid overhead movements and throwing. Immediate rotator cuff assessment recommended.",
            "recovery_time": "3 to 6 weeks with physiotherapy"
        },
        "MEDIUM": {
            "exercises": [
                {
                    "name": "Pendulum Exercise",
                    "sets": 2,
                    "reps": "30 seconds each direction",
                    "purpose": "Gentle shoulder mobility without loading the joint",
                    "instructions": "Lean forward, let arm hang, swing gently in small circles using body momentum"
                }
            ],
            "immediate_advice": "Reduce overhead loading. Add shoulder stability exercises to routine.",
            "recovery_time": "1 to 2 weeks modified training"
        },
        "LOW": {
            "exercises": [
                {
                    "name": "Doorway Chest Stretch",
                    "sets": 2,
                    "reps": "30 seconds",
                    "purpose": "Maintains shoulder flexibility and posture",
                    "instructions": "Stand in doorway with arms on frame, lean forward gently to stretch chest and shoulder"
                }
            ],
            "immediate_advice": "Shoulder alignment is acceptable. Maintain flexibility routine.",
            "recovery_time": "No recovery needed"
        }
    },

    "spine_angle": {
        "HIGH": {
            "exercises": [
                {
                    "name": "Cat-Cow Stretch",
                    "sets": 3,
                    "reps": "10 reps",
                    "purpose": "Mobilizes spine and reduces compression from poor alignment",
                    "instructions": "On hands and knees, arch back up like a cat then dip belly down like a cow"
                },
                {
                    "name": "Dead Bug",
                    "sets": 3,
                    "reps": "10 reps each side",
                    "purpose": "Strengthens deep core muscles that support spinal alignment",
                    "instructions": "Lie on back, arms and legs in air, slowly lower opposite arm and leg while keeping back flat"
                }
            ],
            "immediate_advice": "Stop heavy loading immediately. Core strengthening and spine mobility are priority.",
            "recovery_time": "3 to 4 weeks with core rehabilitation"
        },
        "MEDIUM": {
            "exercises": [
                {
                    "name": "Bird Dog",
                    "sets": 3,
                    "reps": "10 reps each side",
                    "purpose": "Builds core stability without spinal compression",
                    "instructions": "On hands and knees, extend opposite arm and leg simultaneously keeping back flat"
                }
            ],
            "immediate_advice": "Reduce spinal loading. Focus on core activation in all movements.",
            "recovery_time": "1 to 2 weeks with modified training"
        },
        "LOW": {
            "exercises": [
                {
                    "name": "Child Pose",
                    "sets": 2,
                    "reps": "45 seconds",
                    "purpose": "Gently decompresses spine after training",
                    "instructions": "Kneel, sit back on heels, reach arms forward on floor, breathe deeply"
                }
            ],
            "immediate_advice": "Spinal alignment is acceptable. Include spine mobility in cool down.",
            "recovery_time": "No recovery needed"
        }
    },

    "ankle_angle": {
        "HIGH": {
            "exercises": [
                {
                    "name": "Ankle Alphabet",
                    "sets": 2,
                    "reps": "Full alphabet each foot",
                    "purpose": "Restores ankle mobility and proprioception after strain risk",
                    "instructions": "Seated, lift foot and trace all letters of alphabet with your big toe"
                },
                {
                    "name": "Calf Raises",
                    "sets": 3,
                    "reps": "20 reps",
                    "purpose": "Strengthens calf muscles that support ankle joint",
                    "instructions": "Standing, rise up on toes slowly then lower slowly, progress to single leg"
                }
            ],
            "immediate_advice": "Avoid uneven surfaces and jumping. Ankle stability work is essential before returning to sport.",
            "recovery_time": "2 to 3 weeks with ankle rehabilitation"
        },
        "MEDIUM": {
            "exercises": [
                {
                    "name": "Ankle Circles",
                    "sets": 2,
                    "reps": "10 each direction each foot",
                    "purpose": "Improves ankle mobility and reduces stiffness",
                    "instructions": "Seated, rotate ankle in full circles both directions"
                }
            ],
            "immediate_advice": "Warm up ankles thoroughly before training. Avoid sudden direction changes.",
            "recovery_time": "1 week with mobility focus"
        },
        "LOW": {
            "exercises": [
                {
                    "name": "Standing Calf Stretch",
                    "sets": 2,
                    "reps": "30 seconds each leg",
                    "purpose": "Maintains ankle flexibility and Achilles tendon health",
                    "instructions": "Lean against wall with one leg back, heel on floor, feel stretch in calf"
                }
            ],
            "immediate_advice": "Good ankle range. Maintain flexibility and strength work.",
            "recovery_time": "No recovery needed"
        }
    }
}

def generate_recommendations(risk_result: Dict) -> Dict:
    """
    Takes the risk result from injury_predictor.py
    and generates specific exercise recommendations for each at-risk joint.

    Why this function exists:
    The risk_result tells us WHAT is wrong.
    This function tells the athlete WHAT TO DO about it.
    """
    recommendations = []
    general_advice = []

    joint_scores = risk_result.get("joint_scores", {})
    risk_level = risk_result.get("risk_level", "LOW")

    for joint, score in joint_scores.items():
        # Determine risk level for this specific joint
        if score >= 70:
            joint_risk = "HIGH"
        elif score >= 40:
            joint_risk = "MEDIUM"
        else:
            joint_risk = "LOW"

        # Get recommendations for this joint and risk level
        if joint in RECOMMENDATIONS_DB:
            joint_recs = RECOMMENDATIONS_DB[joint][joint_risk]
            recommendations.append({
                "joint": joint,
                "risk_level": joint_risk,
                "risk_score": round(score, 2),
                "exercises": joint_recs["exercises"],
                "immediate_advice": joint_recs["immediate_advice"],
                "recovery_time": joint_recs["recovery_time"]
            })
            general_advice.append(joint_recs["immediate_advice"])

    # Overall training advice based on total risk
    if risk_level == "HIGH":
        overall_advice = "STOP training immediately. Consult a physiotherapist before returning to sport. Focus only on rehabilitation exercises listed below."
    elif risk_level == "MEDIUM":
        overall_advice = "REDUCE training intensity by 50 percent. Monitor symptoms. If pain occurs stop immediately. Follow corrective exercises below."
    else:
        overall_advice = "Continue training with awareness. Add the preventive exercises below to your routine to maintain joint health."

    return {
        "overall_advice": overall_advice,
        "overall_risk_level": risk_level,
        "joint_recommendations": recommendations,
        "total_joints_at_risk": len([r for r in recommendations if r["risk_level"] != "LOW"])
    }