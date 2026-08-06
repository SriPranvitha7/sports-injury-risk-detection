import os
import uuid
from fastapi import UploadFile, File
from video_processor import check_video_quality, process_video
from risk_analyzer import analyze_risk
from biomechanics_report import generate_full_report

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from auth import hash_password, verify_password, create_access_token

from injury_predictor import calculate_risk_score, predict_injury_type
from anomaly_detector import detect_movement_anomalies, detect_asymmetry

from recommendation_engine import generate_recommendations
from dashboard_data import generate_athlete_dashboard, generate_coach_dashboard

app = FastAPI(title="Sports Injury Risk Detection API")

# This allows your React frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary storage (real database comes in next milestone)
fake_users_db = {}

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str  # athlete, coach, physiotherapist, sports_scientist, admin

class LoginRequest(BaseModel):
    email: str
    password: str

@app.get("/")
def home():
    return {"message": "Sports Injury Risk Detection Backend is Running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "project": "Sports Injury Risk Detection"}

@app.post("/register")
def register(user: RegisterRequest):
    if user.email in fake_users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    fake_users_db[user.email] = {
        "username": user.username,
        "email": user.email,
        "password": hash_password(user.password),
        "role": user.role
    }
    return {"message": "User registered successfully", "role": user.role}

@app.post("/login")
def login(user: LoginRequest):
    db_user = fake_users_db.get(user.email)
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token({"sub": user.email, "role": db_user["role"]})
    return {"access_token": token, "token_type": "bearer", "role": db_user["role"]}

class AthleteProfile(BaseModel):
    username: str
    sport_type: str
    position: str
    age: int
    height_cm: float
    weight_kg: float
    injury_history: str
    training_load: str

athlete_profiles_db = {}

@app.post("/athlete/profile")
def create_athlete_profile(profile: AthleteProfile):
    athlete_profiles_db[profile.username] = profile.dict()
    return {"message": "Athlete profile created successfully", "data": profile}

@app.get("/athlete/profile/{username}")
def get_athlete_profile(username: str):
    profile = athlete_profiles_db.get(username)
    if not profile:
        raise HTTPException(status_code=404, detail="Athlete not found")
    return profile

# Folder to save uploaded videos
UPLOAD_FOLDER = "uploaded_videos"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Temporary storage for analysis results
analysis_results_db = {}

@app.post("/video/upload")
async def upload_video(file: UploadFile = File(...)):
    """
    Receives a video file from the frontend.
    Validates the format.
    Saves it to the server.
    Returns a video ID for tracking.
    """
    # Check file format
    allowed_formats = ["video/mp4", "video/quicktime", "video/x-msvideo"]
    if file.content_type not in allowed_formats:
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Please upload MP4, MOV, or AVI."
        )

    # Generate unique ID for this video
    video_id = str(uuid.uuid4())[:8]
    filename = f"{video_id}_{file.filename}"
    file_path = os.path.join(UPLOAD_FOLDER, filename)

    # Save the file
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    return {
        "message": "Video uploaded successfully",
        "video_id": video_id,
        "filename": filename
    }


@app.post("/video/analyze/{video_id}")
def analyze_video(video_id: str):
    """
    Finds the uploaded video.
    Checks quality.
    Runs pose estimation and risk analysis.
    Stores results.
    """
    # Find the video file
    video_file = None
    for f in os.listdir(UPLOAD_FOLDER):
        if f.startswith(video_id):
            video_file = f
            break

    if not video_file:
        raise HTTPException(status_code=404, detail="Video not found")

    video_path  = os.path.join(UPLOAD_FOLDER, video_file)
    output_path = os.path.join(UPLOAD_FOLDER, f"processed_{video_file}")

    # Step 1 — Check video quality
    quality_ok, quality_message = check_video_quality(video_path)
    if not quality_ok:
        raise HTTPException(status_code=400, detail=quality_message)

    # Step 2 — Process video (OpenCV + MediaPipe + NumPy)
    df = process_video(video_path, output_path)

    # Step 3 — Analyze risk (Scikit-learn + XGBoost logic)
    risk_report = analyze_risk(df)

    # Step 4 — Generate full report with charts
    full_report = generate_full_report(df, risk_report)

    # Store results
    analysis_results_db[video_id] = full_report

    return {
        "message": "Analysis complete",
        "video_id": video_id,
        "risk_category": full_report["summary"]["risk_category"],
        "overall_risk_score": full_report["summary"]["overall_risk_score"]
    }


@app.get("/video/results/{video_id}")
def get_results(video_id: str):
    """
    Returns the full analysis report for a video.
    """
    if video_id not in analysis_results_db:
        raise HTTPException(status_code=404, detail="Results not found. Please analyze the video first.")

    return analysis_results_db[video_id]


# Endpoint — Predict injury risk from angles
@app.post("/api/predict-risk")
async def predict_risk(angles: dict):
    """
    Receives joint angles and returns risk prediction
    Frontend sends: {"knee_angle": 145, "hip_angle": 160, ...}
    """
    try:
        risk_result = calculate_risk_score(angles)
        injury_predictions = predict_injury_type(risk_result["violations"])
        
        return {
            "status": "success",
            "risk_analysis": risk_result,
            "injury_predictions": injury_predictions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint— Detect anomalies from frame history
@app.post("/api/detect-anomalies")
async def detect_anomalies(data: dict):
    """
    Receives list of angle readings across frames
    Frontend sends: {"angle_history": [{...}, {...}, ...]}
    """
    try:
        angle_history = data.get("angle_history", [])
        anomaly_result = detect_movement_anomalies(angle_history)
        
        return {
            "status": "success",
            "anomaly_analysis": anomaly_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Temporary storage for risk history (replaces with PostgreSQL in Milestone 4)
risk_history_db = {}

@app.post("/api/recommendations")
def get_recommendations(risk_result: dict):
    """
    Why this endpoint:
    After risk is predicted, athlete needs to know what
    exercises to do. This returns specific corrective exercises
    based on which joints are at risk and how severe.
    """
    try:
        recommendations = generate_recommendations(risk_result)
        return {
            "status": "success",
            "recommendations": recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/dashboard/athlete/{username}")
def get_athlete_dashboard(username: str):
    """
    Why this endpoint:
    The athlete dashboard page in React calls this to get
    all data it needs to display — risk history, trends,
    alerts, recommendations all in one response.
    """
    profile = athlete_profiles_db.get(username)
    if not profile:
        raise HTTPException(status_code=404, detail="Athlete profile not found")

    history = risk_history_db.get(username, [])

    # Sample recommendations if no analysis done yet
    sample_recommendations = {
        "overall_advice": "Complete a video analysis session to get personalized recommendations.",
        "overall_risk_level": "Unknown",
        "joint_recommendations": []
    }

    dashboard = generate_athlete_dashboard(
        athlete_username=username,
        risk_history=history,
        athlete_profile=profile,
        latest_recommendations=sample_recommendations
    )

    return {
        "status": "success",
        "dashboard": dashboard
    }


@app.get("/api/dashboard/coach")
def get_coach_dashboard():
    """
    Why this endpoint:
    Coaches need to see entire team risk overview at once.
    This returns all athletes with their current risk levels
    so coach can quickly identify who needs attention.
    """
    team_athletes = list(athlete_profiles_db.keys())

    athlete_risk_data = []
    for username in team_athletes:
        history = risk_history_db.get(username, [])
        if history:
            latest = history[-1]
            athlete_risk_data.append({
                "username": username,
                "risk_level": latest.get("risk_level", "LOW"),
                "risk_score": latest.get("overall_risk_score", 0)
            })
        else:
            athlete_risk_data.append({
                "username": username,
                "risk_level": "No data",
                "risk_score": 0
            })

    coach_data = generate_coach_dashboard(team_athletes, athlete_risk_data)

    return {
        "status": "success",
        "coach_dashboard": coach_data
    }