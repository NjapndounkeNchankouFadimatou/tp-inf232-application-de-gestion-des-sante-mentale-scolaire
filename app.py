"""
main.py - StudiaKair
---------------------
Main Flask application file.
Connects all routes to their templates and backend logic.

ROUTES:
  GET  /                    → welcome.html  (personal info form)
  POST /submit-profile      → saves UserProfile, redirects to /form
  GET  /form                → form.html     (10-question survey)
  POST /submit-survey       → saves SurveyResponse, redirects to /thank-you
  GET  /thank-you           → thank_you.html
  GET  /dashboard           → dashboard.html (charts from analysis.py)
  GET  /about               → about.html

  ── Admin routes ──────────────────────────────────────────────────
  GET  /admin/login         → admin_login.html  (enter secret code)
  POST /admin/login         → validates code, sets session
  GET  /admin/logout        → clears session, redirects to /
  GET  /admin/data          → data.html (full table, admin only)
  POST /admin/update/<id>   → updates a UserProfile + SurveyResponse
  POST /admin/delete/<id>   → deletes a UserProfile + its SurveyResponse
  GET  /admin/export-csv    → exports DB to CSV, returns download
"""

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session,
    send_file, jsonify
)
from flask_migrate import Migrate
from db import db
from model import UserProfile, SurveyResponse
from analysis import get_dashboard_data, export_to_csv
from admin import ADMIN_CODE, require_admin, is_admin
import os


# ─────────────────────────────────────────────────────────
# APP SETUP
# ─────────────────────────────────────────────────────────
app = Flask(__name__)

# Secret key for session management (change this in production!)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "studiakair-Fatima")

# SQLite database stored in the instance/ folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///studiakair.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialise DB and migrations
db.init_app(app)
Migrate(app, db)


# ─────────────────────────────────────────────────────────
# CONTEXT PROCESSOR — injects is_admin into every template
# ─────────────────────────────────────────────────────────
@app.context_processor
def inject_admin_status():
    """
    Makes is_admin available in every Jinja2 template automatically.
    Usage in HTML: {% if is_admin %} ... {% endif %}
    """
    return dict(is_admin=is_admin())


# ─────────────────────────────────────────────────────────
# ROUTE 1 — Welcome page (personal info form)
# ─────────────────────────────────────────────────────────
@app.route("/", methods=["GET"])
def welcome():
    """
    Displays the welcome page with the 4-question personal info form.
    Questions: gender, age range, study level, region of origin.
    """
    return render_template("welcome.html")


@app.route("/submit-profile", methods=["POST"])
def submit_profile():
    """
    Receives the personal info form (POST).
    Saves a new UserProfile to the database.
    Stores the new profile's ID in the session so the survey
    can link back to it with a foreign key.
    """
    gender    = request.form.get("gender")
    age_range = request.form.get("age_range")
    level     = request.form.get("level")
    region    = request.form.get("region")

    # Basic validation — all fields required
    if not all([gender, age_range, level, region]):
        flash("Please fill in all fields before continuing.", "error")
        return redirect(url_for("welcome"))

    # Save to database
    profile = UserProfile(gender=gender, age_range=age_range, level=level, region=region)
    db.session.add(profile)
    db.session.commit()

    # Store profile ID in session → used in submit_survey to link tables
    session["profile_id"] = profile.id

    return redirect(url_for("form"))


# ─────────────────────────────────────────────────────────
# ROUTE 2 — Survey form (10 questions)
# ─────────────────────────────────────────────────────────
@app.route("/form", methods=["GET"])
def form():
    """
    Displays the 10-question survey form.
    Requires a profile_id in session (user must have filled welcome form first).
    """
    if "profile_id" not in session:
        flash("Please fill in your personal info first.", "info")
        return redirect(url_for("welcome"))

    return render_template("form.html")

@app.route("/submit-survey", methods=["POST"])
def submit_survey():
    if "profile_id" not in session:
        flash("Session expired. Please start again.", "warning")
        return redirect(url_for("welcome"))

    profile_id = session["profile_id"]

    existing = SurveyResponse.query.filter_by(user_id=profile_id).first()
    if existing:
        flash("You have already submitted the survey.", "info")
        return redirect(url_for("thank_you"))

    stress_level     = request.form.get("stress_level",     type=int)
    sleep_hours      = request.form.get("sleep_hours",      type=float)
    concentration    = request.form.get("concentration",    type=int)
    motivation       = request.form.get("motivation",       type=int)
    dropout_thoughts = request.form.get("dropout_thoughts")
    discrimination   = request.form.get("discrimination")
    discrim_form     = request.form.get("discrim_form")
    ethnicity_impact = request.form.get("ethnicity_impact")
    school_support   = request.form.get("school_support")
    belonging_help   = request.form.get("belonging_help")

    response = SurveyResponse(
        user_id          = profile_id,
        stress_level     = stress_level,
        sleep_hours      = sleep_hours,
        concentration    = concentration,
        motivation       = motivation,
        dropout_thoughts = dropout_thoughts,
        discrimination   = discrimination,
        discrim_form     = discrim_form,
        ethnicity_impact = ethnicity_impact,
        school_support   = school_support,
        belonging_help   = belonging_help
    )
    db.session.add(response)
    db.session.commit()

    export_to_csv(app)
    session.pop("profile_id", None)
    return redirect(url_for("thank_you"))

# ─────────────────────────────────────────────────────────
# ROUTE 3 — Thank you page (a supprimer)
# ─────────────────────────────────────────────────────────
@app.route("/thank-you", methods=["GET"])
def thank_you():
    """Simple confirmation page shown after survey submission."""
    return render_template("thank_you.html")


# ─────────────────────────────────────────────────────────
# ROUTE 4 — Dashboard (charts and analysis)
# ─────────────────────────────────────────────────────────
@app.route("/dashboard", methods=["GET"])
def dashboard():
    """
    Calls analysis.py to compute all charts and indicators.
    Passes them to dashboard.html as Jinja2 variables.
    Charts are Plotly HTML strings embedded directly in the page.
    """
    data = get_dashboard_data()
    return render_template("dashboard.html", **data)


# ─────────────────────────────────────────────────────────
# ROUTE 5 — About page
# ─────────────────────────────────────────────────────────
@app.route("/about", methods=["GET"])
def about():
    """Information page about the app and the research project."""
    return render_template("about.html")


# ─────────────────────────────────────────────────────────
# ADMIN ROUTES
# ─────────────────────────────────────────────────────────
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """
    GET  → shows the admin login page (a simple code input form)
    POST → checks the code:
             correct → sets session["is_admin"] = True, redirects to /admin/data
             wrong   → flashes an error, stays on login page
    """
    if request.method == "POST":
        code = request.form.get("admin_code", "")
        if code == ADMIN_CODE:
            session["is_admin"] = True
            flash("Welcome, admin!", "success")
            return redirect(url_for("data"))
        else:
            flash("Incorrect code. Access denied.", "error")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    """Clears admin session and redirects to home."""
    session.pop("is_admin", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("welcome"))


@app.route("/admin/data", methods=["GET"])
@require_admin
def data():
    """
    Admin-only: displays all entries from both tables in a full table.
    Also provides search, update and delete controls.
    """
    search_query = request.args.get("search", "").strip()

    if search_query:
        # Search by region or gender
        profiles = UserProfile.query.filter(
            (UserProfile.region.ilike(f"%{search_query}%")) |
            (UserProfile.gender.ilike(f"%{search_query}%")) |
            (UserProfile.level.ilike(f"%{search_query}%"))
        ).all()
    else:
        profiles = UserProfile.query.order_by(UserProfile.id.desc()).all()

    return render_template("data.html", profiles=profiles, search_query=search_query)


@app.route("/admin/update/<int:profile_id>", methods=["POST"])
@require_admin
def admin_update(profile_id):
    """
    Updates a UserProfile entry.
    Called from the popup/modal in data.html via a form POST.
    """
    profile = UserProfile.query.get_or_404(profile_id)

    profile.gender    = request.form.get("gender",    profile.gender)
    profile.age_range = request.form.get("age_range", profile.age_range)
    profile.level     = request.form.get("level",     profile.level)
    profile.region    = request.form.get("region",    profile.region)

    # Update linked survey response if it exists
    survey = profile.survey
    if survey:
        survey.stress_level     = request.form.get("stress_level",     survey.stress_level,    type=int)   or survey.stress_level
        survey.sleep_hours      = request.form.get("sleep_hours",      survey.sleep_hours,     type=float) or survey.sleep_hours
        survey.concentration    = request.form.get("concentration",    survey.concentration,   type=int)   or survey.concentration
        survey.motivation       = request.form.get("motivation",       survey.motivation,      type=int)   or survey.motivation
        survey.dropout_thoughts = request.form.get("dropout_thoughts", survey.dropout_thoughts)
        survey.discrimination   = request.form.get("discrimination",   survey.discrimination)
        survey.discrim_form     = request.form.get("discrim_form",     survey.discrim_form)
        survey.ethnicity_impact = request.form.get("ethnicity_impact", survey.ethnicity_impact)
        survey.school_support   = request.form.get("school_support",   survey.school_support)
        survey.belonging_help   = request.form.get("belonging_help",   survey.belonging_help)

    db.session.commit()
    export_to_csv(app)
    flash(f"Entry #{profile_id} updated successfully.", "success")
    return redirect(url_for("data"))


@app.route("/admin/delete/<int:profile_id>", methods=["POST"])
@require_admin
def admin_delete(profile_id):
    """
    Deletes a UserProfile and its linked SurveyResponse (cascade).
    Called from the popup/modal in data.html.
    """
    profile = UserProfile.query.get_or_404(profile_id)

    # Delete linked survey first (foreign key constraint)
    if profile.survey:
        db.session.delete(profile.survey)

    db.session.delete(profile)
    db.session.commit()
    export_to_csv(app)
    flash(f"Entry #{profile_id} deleted.", "success")
    return redirect(url_for("data"))


@app.route("/admin/export-csv")
@require_admin
def admin_export_csv():
    """
    Triggers a CSV export and returns a JSON response
    with the path of the exported files.
    """
    export_dir = export_to_csv(app)
    flash(f"CSV files exported to {export_dir}", "success")
    return redirect(url_for("data"))


# ─────────────────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)