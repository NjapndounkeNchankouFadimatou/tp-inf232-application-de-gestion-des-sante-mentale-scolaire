"""
model.py - StudiaKair
---------------------
Contains TWO tables linked by a foreign key:

  1. UserProfile  → stores personal info (welcome form)
  2. SurveyResponse → stores the 10 survey answers (form page)

Relationship:
  One UserProfile  ──▶  One SurveyResponse
  (one user fills one survey)

Both tables are exported to CSV for data analysis.
"""

from db import db

# ──────────────────────────────────────────────
# TABLE 1 — Personal info 
# ──────────────────────────────────────────────
class UserProfile(db.Model):
    __tablename__ = "user_profile"

    id         = db.Column(db.Integer, primary_key=True)
    gender     = db.Column(db.String(30),  nullable=False)          
    age_range  = db.Column(db.String(30),  nullable=False)          
    level      = db.Column(db.String(50),  nullable=False)     
    region     = db.Column(db.String(50),  nullable=False)
    # One-to-one relationship: each profile links to one survey response
    survey = db.relationship("SurveyResponse", backref="profile", uselist=False) #profile or user profile

    def __init__(self, gender, age_range, level, region):
        self.gender    = gender
        self.age_range = age_range
        self.level     = level
        self.region    = region

    def to_dict(self):
        """Returns a dict — used to export to CSV."""
        return {
            "id":         self.id,
            "gender":     self.gender,
            "age_range":  self.age_range,
            "level":      self.level,
            "region":     self.region
        }

    def __repr__(self):
        return f"<UserProfile {self.id} | {self.gender} | {self.region}>"


# ──────────────────────────────────────────────
# TABLE 2 — Survey answers (form.html)
# ──────────────────────────────────────────────
class SurveyResponse(db.Model):
    __tablename__ = "survey_response"

    id  = db.Column(db.Integer,  primary_key=True)
    user_id = db.Column(db.Integer,  db.ForeignKey("user_profile.id"), nullable=False, unique=True)
    stress_level = db.Column(db.Integer,  nullable=True)
    sleep_hours = db.Column(db.Float,    nullable=False)
    concentration  = db.Column(db.Integer,  nullable=True)

    # Q5 : Motivation level (scale 1–10)
    motivation = db.Column(db.Integer,  nullable=True)

    # Q6 : Number of times thought about dropping out
    dropout_thoughts = db.Column(db.String(30), nullable=False)     # categorical: "never","1-2","3-5",">5"

    # ── Qualitative questions (categorical) ───────────────────────
    # Q7 : Experienced discrimination? (Yes / No / Prefer not to say)
    discrimination   = db.Column(db.String(30),  nullable=False)

    # Q8 : Form of discrimination (can be multiple — stored as comma-separated string)
    discrim_form     = db.Column(db.String(200), nullable=True)      # null if Q7 = No

    # Q9 : Influence of ethnicity on academic opportunities
    ethnicity_impact = db.Column(db.String(50),  nullable=False)

    # Q12 : Does the school system care about student wellbeing?
    school_support   = db.Column(db.String(30),  nullable=False)

    # Q14 : Sense of ethnic belonging as academic support
    belonging_help   = db.Column(db.String(50),  nullable=False)

    def __init__(self, user_id, stress_level, sleep_hours, concentration,
                 motivation, dropout_thoughts, discrimination, discrim_form,
                 ethnicity_impact, school_support, belonging_help):
        self.user_id          = user_id
        self.stress_level     = stress_level
        self.sleep_hours      = sleep_hours
        self.concentration    = concentration
        self.motivation       = motivation
        self.dropout_thoughts = dropout_thoughts
        self.discrimination   = discrimination
        self.discrim_form     = discrim_form
        self.ethnicity_impact = ethnicity_impact
        self.school_support   = school_support
        self.belonging_help   = belonging_help

    def to_dict(self):
        """Returns a dict — used to export to CSV."""
        return {
            "id":               self.id,
            "user_id":          self.user_id,
            "stress_level":     self.stress_level,
            "sleep_hours":      self.sleep_hours,
            "concentration":    self.concentration,
            "motivation":       self.motivation,
            "dropout_thoughts": self.dropout_thoughts,
            "discrimination":   self.discrimination,
            "discrim_form":     self.discrim_form,
            "ethnicity_impact": self.ethnicity_impact,
            "school_support":   self.school_support,
            "belonging_help":   self.belonging_help,
        }

    def __repr__(self):
        return f"<SurveyResponse {self.id} | user={self.user_id} | stress={self.stress_level}>"
