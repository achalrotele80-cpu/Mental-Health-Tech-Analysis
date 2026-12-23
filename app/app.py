
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Mental Health in Tech Analytics",
    page_icon="🧠",
    layout="wide"
)

# ---------------------------------
# LOAD DATA
# ---------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "outputs" / "cleaned_mental_health_survey.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH)
    data["Age"] = pd.to_numeric(data["Age"], errors="coerce")
    return data

if not DATA_PATH.exists():
    st.error("Cleaned dataset not found. Please export it from your EDA notebook first.")
    st.stop()

df = load_data()

# ---------------------------------
# CUSTOM STYLING
# ---------------------------------

st.markdown("""
<style>
.main {
    background-color: #F8F9FC;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1 {
    color: #33245B;
}
.metric-card {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5E1F0;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------
# DASHBOARD HEADER
# ---------------------------------

st.title("🧠 Mental Health in Tech")
st.subheader("Employee Wellbeing & Workplace Analytics")

st.markdown(
    "An interactive exploration of mental health experiences, "
    "employee attitudes and organizational support in the technology workplace."
)

st.caption("Dataset: Mental Health in Tech Survey (2014)")

st.divider()

# ---------------------------------
# SIDEBAR FILTERS
# ---------------------------------

st.sidebar.title("Dashboard Filters")

countries = ["All"] + sorted(
    df["Country"].dropna().unique().tolist()
)

selected_country = st.sidebar.selectbox(
    "Select Country",
    countries
)

genders = ["All"] + sorted(
    df["Gender"].dropna().unique().tolist()
)

selected_gender = st.sidebar.selectbox(
    "Select Gender",
    genders
)

remote_options = ["All"] + sorted(
    df["remote_work"].dropna().unique().tolist()
)

selected_remote = st.sidebar.selectbox(
    "Remote Work",
    remote_options
)

# Apply filters
filtered_df = df.copy()

if selected_country != "All":
    filtered_df = filtered_df[
        filtered_df["Country"] == selected_country
    ]

if selected_gender != "All":
    filtered_df = filtered_df[
        filtered_df["Gender"] == selected_gender
    ]

if selected_remote != "All":
    filtered_df = filtered_df[
        filtered_df["remote_work"] == selected_remote
    ]

st.sidebar.divider()
st.sidebar.write(f"Filtered responses: {len(filtered_df):,}")

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------------------------------
# KPI METRICS
# ---------------------------------

total_responses = len(filtered_df)

treatment_data = filtered_df["treatment"].dropna()
treatment_rate = (
    treatment_data.eq("Yes").mean() * 100
    if len(treatment_data) else 0
)

avg_age = filtered_df["Age"].mean()

family_data = filtered_df["family_history"].dropna()
family_rate = (
    family_data.eq("Yes").mean() * 100
    if len(family_data) else 0
)

st.markdown("### Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Responses", f"{total_responses:,}")
c2.metric("Treatment Rate", f"{treatment_rate:.1f}%")
c3.metric("Average Age", f"{avg_age:.1f}" if pd.notna(avg_age) else "N/A")
c4.metric("Family History", f"{family_rate:.1f}%")

st.divider()

# ---------------------------------
# TABS
# ---------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "Demographics",
    "Mental Health",
    "Workplace Support",
    "Data Explorer"
])

# ---------------------------------
# TAB 1: DEMOGRAPHICS
# ---------------------------------

with tab1:

    st.markdown("### Respondent Demographics")

    col1, col2 = st.columns(2)

    with col1:
        age_data = filtered_df["Age"].dropna()

        fig = px.histogram(
            x=age_data,
            nbins=25,
            title="Age Distribution",
            labels={"x": "Age", "y": "Respondents"},
            color_discrete_sequence=["#8064A2"]
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        gender_data = (
            filtered_df["Gender"]
            .value_counts()
            .reset_index()
        )
        gender_data.columns = ["Gender", "Count"]

        fig = px.pie(
            gender_data,
            names="Gender",
            values="Count",
            hole=0.45,
            title="Gender Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    country_data = (
        filtered_df["Country"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    country_data.columns = ["Country", "Count"]

    fig = px.bar(
        country_data,
        x="Count",
        y="Country",
        orientation="h",
        title="Top 10 Countries by Participation",
        color_discrete_sequence=["#8064A2"]
    )

    fig.update_layout(yaxis={"categoryorder": "total ascending"})

    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------
# TAB 2: MENTAL HEALTH
# ---------------------------------

with tab2:

    st.markdown("### Mental Health Analysis")

    col1, col2 = st.columns(2)

    with col1:
        treatment_data = (
            filtered_df["treatment"]
            .value_counts()
            .reset_index()
        )
        treatment_data.columns = ["Treatment", "Count"]

        fig = px.pie(
            treatment_data,
            names="Treatment",
            values="Count",
            hole=0.45,
            title="Mental Health Treatment"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        family_data = (
            filtered_df["family_history"]
            .value_counts()
            .reset_index()
        )
        family_data.columns = ["Family History", "Count"]

        fig = px.bar(
            family_data,
            x="Family History",
            y="Count",
            title="Family History of Mental Illness",
            color="Family History"
        )

        st.plotly_chart(fig, use_container_width=True)

    work_data = (
        filtered_df["work_interfere"]
        .value_counts()
        .reset_index()
    )
    work_data.columns = ["Work Interference", "Count"]

    fig = px.bar(
        work_data,
        x="Work Interference",
        y="Count",
        title="Mental Health Impact on Work",
        color_discrete_sequence=["#8064A2"]
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------
# TAB 3: WORKPLACE SUPPORT
# ---------------------------------

with tab3:

    st.markdown("### Workplace Support & Employee Attitudes")

    support_columns = [
        "benefits",
        "care_options",
        "wellness_program",
        "seek_help"
    ]

    support_labels = {
        "benefits": "Mental Health Benefits",
        "care_options": "Care Options Awareness",
        "wellness_program": "Wellness Program",
        "seek_help": "Employer Help Resources"
    }

    support_records = []

    for column in support_columns:
        for response, count in filtered_df[column].value_counts().items():
            support_records.append({
                "Workplace Factor": support_labels[column],
                "Response": response,
                "Count": count
            })

    support_df = pd.DataFrame(support_records)

    fig = px.bar(
        support_df,
        x="Workplace Factor",
        y="Count",
        color="Response",
        barmode="group",
        title="Employer Mental Health Support"
    )

    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(
            filtered_df,
            x="mental_health_consequence",
            color="mental_health_consequence",
            title="Perceived Mental Health Stigma"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.histogram(
            filtered_df,
            x="leave",
            color="leave",
            title="Mental Health Medical Leave Accessibility"
        )

        st.plotly_chart(fig, use_container_width=True)

    fig = px.histogram(
        filtered_df,
        x="mental_vs_physical",
        color="mental_vs_physical",
        title="Mental vs Physical Health Perceptions"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------
# TAB 4: DATA EXPLORER
# ---------------------------------

with tab4:

    st.markdown("### Explore Survey Records")

    st.write("View the filtered survey dataset.")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Dataset",
        data=csv_data,
        file_name="filtered_mental_health_data.csv",
        mime="text/csv"
    )

# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.markdown("""
**Project:** Mental Health in Tech Survey Analysis

**Tools:** Python | Pandas | Seaborn | Plotly | Streamlit

**Purpose:** Explore employee mental health experiences and
workplace support patterns.

*This analysis is based on survey responses and does not establish
causal relationships or represent every technology employee.*
""")
