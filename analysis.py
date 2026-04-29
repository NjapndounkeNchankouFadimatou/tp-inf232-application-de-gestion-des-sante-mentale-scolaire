"""
analysis.py - StudiaKair
-------------------------
Handles all data analysis using pandas and plotly.
Called by the dashboard route in main.py.

Returns:
  - Key indicators (averages, percentages)
  - Plotly chart HTML strings ready to embed in dashboard.html
  - CSV export of both tables
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# ─────────────────────────────────────────────────────────
# HELPER — Load data from DB into pandas DataFrames
# ─────────────────────────────────────────────────────────
def load_data():
    """
    Imports models here (not at top level) to avoid circular imports.
    Returns two DataFrames: profiles_df and surveys_df.
    If no data exists yet, returns empty DataFrames.
    """
    from model import UserProfile, SurveyResponse

    profiles  = UserProfile.query.all()
    responses = SurveyResponse.query.all()

    if not profiles or not responses:
        return pd.DataFrame(), pd.DataFrame()

    profiles_df  = pd.DataFrame([p.to_dict() for p in profiles])
    surveys_df   = pd.DataFrame([r.to_dict() for r in responses])

    return profiles_df, surveys_df


def merge_data(profiles_df, surveys_df):
    """
    Merges the two tables on user_id → id.
    Returns one full DataFrame for cross-analysis.
    """
    if profiles_df.empty or surveys_df.empty:
        return pd.DataFrame()

    merged = surveys_df.merge(
        profiles_df,
        left_on="user_id",
        right_on="id",
        suffixes=("_survey", "_profile")
    )
    return merged


# ─────────────────────────────────────────────────────────
# SECTION 1 — Key indicators (numbers shown on dashboard)
# ─────────────────────────────────────────────────────────
def get_key_indicators(surveys_df, profiles_df):
    """
    Returns a dict of key numbers for the top cards of the dashboard.
    """
    if surveys_df.empty:
        return {
            "total_responses":   0,
            "avg_stress":        "N/A",
            "avg_sleep":         "N/A",
            "pct_discrimination": "N/A",
            "pct_dropout":       "N/A"
        }

    total   = len(surveys_df)
    avg_stress = round(surveys_df["stress_level"].mean(), 1)
    avg_sleep  = round(surveys_df["sleep_hours"].mean(), 1)

    pct_discrim = round(
        (surveys_df["discrimination"] == "Yes").sum() / total * 100, 1
    )
    pct_dropout = round(
        (surveys_df["dropout_thoughts"] != "Never").sum() / total * 100, 1
    )

    return {
        "total_responses":    total,
        "avg_stress":         avg_stress,
        "avg_sleep":          avg_sleep,
        "pct_discrimination": pct_discrim,
        "pct_dropout":        pct_dropout
    }


# ─────────────────────────────────────────────────────────
# PLOTLY CHART CONFIG — shared style
# ─────────────────────────────────────────────────────────
COLORS = {
    "green":      "#1D9E75",
    "green_light":"#9FE1CB",
    "blue":       "#378ADD",
    "gray":       "#888780",
    "amber":      "#EF9F27",
    "red":        "#E24B4A",
}

LAYOUT_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, Arial, sans-serif", size=11, color="#333333"),
    margin=dict(l=20, r=20, t=40, b=60),
    showlegend=False,
    autosize=True

)


def _empty_chart(message="No data yet"):
    """Returns a simple placeholder chart when there is no data."""
    fig = go.Figure()
    fig.add_annotation(
        text=message, x=0.5, y=0.5,
        xref="paper", yref="paper",
        showarrow=False, font=dict(size=14, color="#999")
    )
    fig.update_layout(**LAYOUT_BASE)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


# ─────────────────────────────────────────────────────────
# SECTION 2 — Mental health charts
# ─────────────────────────────────────────────────────────

def chart_stress_histogram(surveys_df):
    """Q1 — Histogram of stress levels (1-10)."""
    if surveys_df.empty:
        return _empty_chart()

    fig = px.histogram(
        surveys_df, x="stress_level",
        nbins=10, range_x=[1, 10],
        labels={"stress_level": "Stress level (1-10)", "count": "Number of students"},
        color_discrete_sequence=[COLORS["green"]]
    )
    fig.update_layout(title="Stress level distribution (Q1)",height=400, **LAYOUT_BASE)
    fig.update_traces(marker_line_color="white", marker_line_width=1)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


    fig.update_layout(title="Niveau de stress par niveau scolaire", **LAYOUT_BASE)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})
#a ete ajouter

def chart_stress_by_age(surveys_df, profiles_df):
    """Stress level by age range — colored bar chart."""
    if surveys_df.empty or profiles_df.empty:
        return _empty_chart()

    merged = surveys_df.merge(
        profiles_df[["id", "age_range"]],
        left_on="user_id", right_on="id"
    )

    grouped = merged.groupby("age_range")["stress_level"].mean().reset_index()
    grouped.columns = ["age_range", "avg_stress"]
    grouped["avg_stress"] = grouped["avg_stress"].round(1)

    age_order = ["Under 18", "18-21", "22-25", "26+"]
    grouped["age_range"] = pd.Categorical(grouped["age_range"], categories=age_order, ordered=True)
    grouped = grouped.sort_values("age_range")

    fig = px.bar(
        grouped, x="age_range", y="avg_stress",
        color="age_range",
        text="avg_stress",
        labels={"age_range": "Age range", "avg_stress": "Average stress (1-10)"},
        color_discrete_sequence=[COLORS["green"], COLORS["blue"], COLORS["amber"], COLORS["red"]]
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        title="Average stress level by age range",
        yaxis_range=[0, 10],height=400,
        **LAYOUT_BASE
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})



def chart_sleep_histogram(surveys_df):
    """Q2 — Histogram of sleep hours."""
    if surveys_df.empty:
        return _empty_chart()

    fig = px.histogram(
        surveys_df, x="sleep_hours",
        nbins=8,
        labels={"sleep_hours": "Hours of sleep", "count": "Number of students"},
        color_discrete_sequence=[COLORS["blue"]]
    )
    fig.update_layout(title="Sleep hours distribution (Q2)", **LAYOUT_BASE)
    fig.update_traces(marker_line_color="white", marker_line_width=1)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


def chart_concentration_bars(surveys_df):
    """Q3 — Bar chart of concentration difficulty per week."""
    if surveys_df.empty:
        return _empty_chart()

    counts = surveys_df["concentration"].value_counts().sort_index().reset_index()
    counts.columns = ["days_per_week", "count"]

    fig = px.bar(
        counts, x="days_per_week", y="count",
        labels={"days_per_week": "Days per week", "count": "Number of students"},
        color_discrete_sequence=[COLORS["amber"]]
    )
    fig.update_layout(title="Concentration difficulty per week (Q3)", **LAYOUT_BASE)
    fig.update_traces(marker_line_color="white", marker_line_width=1)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


def chart_motivation_bars(surveys_df):
    """Q5 — Bar chart of motivation levels."""
    if surveys_df.empty:
        return _empty_chart()

    counts = surveys_df["motivation"].value_counts().sort_index().reset_index()
    counts.columns = ["motivation", "count"]

    fig = px.bar(
        counts, x="motivation", y="count",
        labels={"motivation": "Motivation level (1-10)", "count": "Number of students"},
        color_discrete_sequence=[COLORS["green_light"]]
    )
    fig.update_layout(title="Motivation level distribution (Q5)", **LAYOUT_BASE)
    fig.update_traces(marker_line_color="white", marker_line_width=1)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


# ─────────────────────────────────────────────────────────
# SECTION 3 — Sociocultural reality charts
# ─────────────────────────────────────────────────────────

"""
def chart_discrimination_pie(surveys_df):
    Q7 — Pie chart of discrimination experience.
    if surveys_df.empty:
        return _empty_chart()

    counts = surveys_df["discrimination"].value_counts().reset_index()
    counts.columns = ["answer", "count"]

    fig = px.pie(
        counts, names="answer", values="count",
        color_discrete_sequence=[COLORS["green"], COLORS["gray"], COLORS["blue"]],
        hole=0.4
    )
    fig.update_layout(title="Experienced discrimination? (Q7)", **LAYOUT_BASE, showlegend=True)
    return fig.to_html(full_html=False, include_plotlyjs=False)
"""

def chart_discrimination_pie(surveys_df):
    """Q7 — Pie chart of discrimination experience."""
    if surveys_df.empty:
        return _empty_chart()

    counts = surveys_df["discrimination"].value_counts().reset_index()
    counts.columns = ["answer", "count"]

    fig = px.pie(
        counts, names="answer", values="count",
        color_discrete_sequence=[COLORS["green"], COLORS["gray"], COLORS["blue"]],
        hole=0.4
    )

    layout = {**LAYOUT_BASE, "showlegend": True}
    fig.update_layout(title="Experienced discrimination? (Q7)", height=400, **layout)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})

def chart_discrim_form_bars(surveys_df):
    """Q8 — Bar chart of discrimination forms."""
    if surveys_df.empty:
        return _empty_chart()

    # Q8 can have multiple answers separated by commas
    discrim_only = surveys_df[surveys_df["discrim_form"].notna()]["discrim_form"]
    all_forms = []
    for entry in discrim_only:
        all_forms.extend([f.strip() for f in str(entry).split(",")])

    if not all_forms:
        return _empty_chart("No discrimination forms reported")

    form_series = pd.Series(all_forms).value_counts().reset_index()
    form_series.columns = ["form", "count"]

    fig = px.bar(
        form_series, x="count", y="form", orientation="h",
        labels={"count": "Number of students", "form": "Form of discrimination"},
        color_discrete_sequence=[COLORS["red"]]
    )
    fig.update_layout(title="Forms of discrimination (Q8)", **LAYOUT_BASE)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})

"""
def chart_ethnicity_impact_bars(surveys_df):
    Q9 — Bar chart of ethnicity impact on academic opportunities.
    if surveys_df.empty:
        return _empty_chart()

    counts = surveys_df["ethnicity_impact"].value_counts().reset_index()
    counts.columns = ["answer", "count"]

    fig = px.bar(
        counts, x="answer", y="count",
        labels={"answer": "Perceived impact", "count": "Number of students"},
        color_discrete_sequence=[COLORS["blue"]]
    )
    fig.update_layout(title="Ethnicity impact on opportunities (Q9)", **LAYOUT_BASE)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False})

"""
def chart_ethnicity_by_region(surveys_df, profiles_df):
    """Ethnicity impact on opportunities by region."""
    if surveys_df.empty or profiles_df.empty:
        return _empty_chart()

    merged = surveys_df.merge(
        profiles_df[["id", "region"]],
        left_on="user_id", right_on="id"
    )

    grouped = merged.groupby(["region", "ethnicity_impact"]).size().reset_index(name="count")

    fig = px.bar(
        grouped,
        x="region",
        y="count",
        color="ethnicity_impact",
        barmode="group",
        labels={
            "region":           "Region",
            "count":            "Number of students",
            "ethnicity_impact": "Perceived impact"
        },
        color_discrete_sequence=[COLORS["green"], COLORS["blue"], COLORS["amber"], COLORS["red"]]
    )
    layout = {**LAYOUT_BASE, "showlegend": True, "margin": dict(l=40, r=40, t=50, b=120)}
    fig.update_layout(
        title="Ethnicity impact on opportunities by region",
        height=500,
        xaxis_tickangle=-45,
        **layout
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


# ─────────────────────────────────────────────────────────
# SECTION 4 — Cross-analysis charts
# ─────────────────────────────────────────────────────────

def chart_stress_by_discrimination(surveys_df):
    if surveys_df.empty:
        return _empty_chart()

    # Garde uniquement Yes et No
    filtered = surveys_df[surveys_df["discrimination"].isin(["Yes", "No"])]
    grouped  = filtered.groupby("discrimination")["stress_level"].mean().reset_index()
    grouped.columns = ["discrimination", "avg_stress"]
    grouped["avg_stress"] = grouped["avg_stress"].round(1)

    fig = px.bar(
        grouped, x="discrimination", y="avg_stress",
        text="avg_stress",
        labels={"discrimination": "Experienced discrimination", "avg_stress": "Average stress (1-10)"},
        color="discrimination",
        color_discrete_map={"Yes": COLORS["red"], "No": COLORS["green"]}
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        title="Average stress by discrimination experience",
        yaxis_range=[0, 10],height=400,
        **LAYOUT_BASE
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


def chart_motivation_by_discrimination(surveys_df):
    if surveys_df.empty:
        return _empty_chart()

    filtered = surveys_df[surveys_df["discrimination"].isin(["Yes", "No"])]
    grouped  = filtered.groupby("discrimination")["motivation"].mean().reset_index()
    grouped.columns = ["discrimination", "avg_motivation"]
    grouped["avg_motivation"] = grouped["avg_motivation"].round(1)

    fig = px.bar(
        grouped, x="discrimination", y="avg_motivation",
        text="avg_motivation",
        labels={"discrimination": "Experienced discrimination", "avg_motivation": "Average motivation (1-10)"},
        color="discrimination",
        color_discrete_map={"Yes": COLORS["red"], "No": COLORS["green"]}
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        title="Average motivation by discrimination experience",
        yaxis_range=[0, 10],height=400,
        **LAYOUT_BASE
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})


"""
def chart_stress_by_discrimination(surveys_df):
    if surveys_df.empty:
        return _empty_chart()

    grouped = surveys_df.groupby("discrimination")["stress_level"].mean().reset_index()
    grouped.columns = ["discrimination", "avg_stress"]
    grouped["avg_stress"] = grouped["avg_stress"].round(1)

    fig = px.bar(
        grouped, x="discrimination", y="avg_stress",
        labels={"discrimination": "Experienced discrimination", "avg_stress": "Average stress (1-10)"},
        color_discrete_sequence=[COLORS["green"], COLORS["gray"], COLORS["blue"]],
        text="avg_stress"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(title="Average stress by discrimination experience", yaxis_range=[0, 10], **LAYOUT_BASE)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False})

def chart_motivation_by_discrimination(surveys_df):
    if surveys_df.empty:
        return _empty_chart()

    grouped = surveys_df.groupby("discrimination")["motivation"].mean().reset_index()
    grouped.columns = ["discrimination", "avg_motivation"]
    grouped["avg_motivation"] = grouped["avg_motivation"].round(1)

    fig = px.bar(
        grouped, x="discrimination", y="avg_motivation",
        labels={"discrimination": "Experienced discrimination", "avg_motivation": "Average motivation (1-10)"},
        color_discrete_sequence=[COLORS["green"], COLORS["gray"], COLORS["blue"]],
        text="avg_motivation"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(title="Average motivation by discrimination experience", yaxis_range=[0, 10], **LAYOUT_BASE)
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False})
"""
def chart_dropout_by_discrimination(surveys_df):
    """Cross: dropout thoughts grouped by discrimination experience."""
    if surveys_df.empty:
        return _empty_chart()

    grouped = surveys_df.groupby(["discrimination", "dropout_thoughts"]).size().reset_index(name="count")

    fig = px.bar(
        grouped, x="discrimination", y="count", color="dropout_thoughts",
        barmode="group",
        labels={
            "discrimination":   "Experienced discrimination",
            "count":            "Number of students",
            "dropout_thoughts": "Dropout thoughts"
        },
        color_discrete_sequence=[COLORS["green"], COLORS["green_light"], COLORS["amber"], COLORS["red"]]
    )
    """
    fig.update_layout(
        title="Dropout thoughts by discrimination experience",
        **LAYOUT_BASE, showlegend=True
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)
"""
    layout = {**LAYOUT_BASE, "showlegend": True}
    fig.update_layout(
        title="Dropout thoughts by discrimination experience",height=400,
        **layout
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False, 'responsive': True})
# ─────────────────────────────────────────────────────────
# CSV EXPORT
# ─────────────────────────────────────────────────────────
def export_to_csv(app):
    """
    Exports both tables to CSV files in the instance/ folder.
    Called manually or automatically after each form submission.
    """
    from model import UserProfile, SurveyResponse

    export_dir = os.path.join(app.instance_path, "exports")
    os.makedirs(export_dir, exist_ok=True)

    profiles  = UserProfile.query.all()
    responses = SurveyResponse.query.all()

    if profiles:
        df_profiles = pd.DataFrame([p.to_dict() for p in profiles])
        df_profiles.to_csv(os.path.join(export_dir, "user_profiles.csv"), index=False)

    if responses:
        df_responses = pd.DataFrame([r.to_dict() for r in responses])
        df_responses.to_csv(os.path.join(export_dir, "survey_responses.csv"), index=False)

    return export_dir


# ─────────────────────────────────────────────────────────
# MAIN FUNCTION — called by the dashboard route
# ─────────────────────────────────────────────────────────
def get_dashboard_data():
    """
    Master function called by the /dashboard route in main.py.
    Returns a dict containing all charts and indicators
    ready to be passed to dashboard.html via Jinja2.
    """
    profiles_df, surveys_df = load_data()

    return {
        # Section 1 — Key indicators
        "indicators": get_key_indicators(surveys_df, profiles_df),

        # Section 2 — Mental health
        "chart_stress":        chart_stress_histogram(surveys_df),
        #"chart_motivation":    chart_motivation_bars(surveys_df),
        "chart_stress_by_age": chart_stress_by_age(surveys_df, profiles_df),

        # Section 3 — Sociocultural realities
        "chart_discrim_pie":    chart_discrimination_pie(surveys_df),
       # "chart_ethnicity":      chart_ethnicity_impact_bars(surveys_df),
       "chart_ethnicity": chart_ethnicity_by_region(surveys_df, profiles_df),

        # Section 4 — Cross-analysis
        "chart_stress_x_discrim":    chart_stress_by_discrimination(surveys_df),
        "chart_motiv_x_discrim":     chart_motivation_by_discrimination(surveys_df),
        "chart_dropout_x_discrim":   chart_dropout_by_discrimination(surveys_df),
    }
