from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import numpy as np
import pickle

from models import db, User
from config import Config
import google.generativeai as genai

genai.configure(api_key=("YOUR_API_KEY_HERE"))

model = genai.GenerativeModel(model_name="models/gemini-2.5-flash")


# ================= APP CONFIG ================= #

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# ================= LOGIN SETUP ================= #

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ================= LOAD MODEL ================= #
import pickle

crop_model = pickle.load(open("rf_model.pkl", "rb"))
scaler = pickle.load(open("scaler.pkl", "rb"))
encoder = pickle.load(open("encoder.pkl", "rb"))

# ================= FERTILIZER LOGIC ================= #

def fertilizer_recommendation(N, P, K):
    if N < 50:
        return "Use Nitrogen-rich fertilizer (Urea)"
    elif P < 50:
        return "Use Phosphorus fertilizer (DAP)"
    elif K < 50:
        return "Use Potassium fertilizer (MOP)"
    else:
        return "Balanced fertilizer recommended (NPK Mix)"

# ================= ROUTES ================= #

@app.route("/")
def home():
    return render_template("home.html")

# -------- REGISTER -------- #
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if User.query.filter_by(email=email).first():
            flash("Email already exists!", "danger")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        new_user = User(name=name, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful!", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

# -------- LOGIN -------- #
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials!", "danger")

    return render_template("login.html")

# -------- DASHBOARD -------- #
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", name=current_user.name)

@app.route("/chat", methods=["POST"])
@login_required
def chat():
    try:
        data = request.get_json()
        user_msg = data.get("message")

        if not user_msg:
            return {"reply": "Please enter a message"}

        prompt = f"""
        You are a smart agriculture assistant.
        Give short and simple farming-related answers only.

        User Question: {user_msg}
        """

        response = model.generate_content(prompt)

        return {"reply": response.text}

    except Exception as e:
        print("Chatbot Error:", e)
        return {"reply": "AI service not working"}
# -------- PREDICT CROP -------- #
@app.route("/predict_crop", methods=["POST"])
@login_required
def predict_crop():
    try:
        # Get input
        N = float(request.form.get("N"))
        P = float(request.form.get("P"))
        K = float(request.form.get("K"))
        temperature = float(request.form.get("temperature"))
        humidity = float(request.form.get("humidity"))
        ph = float(request.form.get("ph"))
        rainfall = float(request.form.get("rainfall"))

        # ================= VALIDATION ================= #
        if not (0 <= N <= 150):
            raise ValueError("Nitrogen must be between 0-150")

        if not (0 <= P <= 150):
            raise ValueError("Phosphorus must be between 0-150")

        if not (0 <= K <= 150):
            raise ValueError("Potassium must be between 0-150")

        if not (0 <= temperature <= 60):
            raise ValueError("Temperature must be between 0-60°C")

        if not (0 <= humidity <= 100):
            raise ValueError("Humidity must be between 0-100%")

        if not (0 <= ph <= 14):
            raise ValueError("pH must be between 0-14")

        if not (0 <= rainfall <= 500):
            raise ValueError("Rainfall must be between 0-500 mm")

        # ================= MODEL PREDICTION ================= #

        input_data = np.array([[N, P, K, temperature, humidity, ph, rainfall]])
        input_scaled = scaler.transform(input_data)

        prediction = crop_model.predict(input_scaled)
        result = encoder.inverse_transform(prediction)[0]

        fertilizer = fertilizer_recommendation(N, P, K)

        return render_template(
            "dashboard.html",
            name=current_user.name,
            result=result,
            fertilizer=fertilizer,
            N=N, P=P, K=K,
            temperature=temperature,
            humidity=humidity,
            rainfall=rainfall
        )

    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("dashboard"))

# -------- LOGOUT -------- #
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully!", "info")
    return redirect(url_for("login"))

# ================= RUN ================= #

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)