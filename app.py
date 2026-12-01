
import os
import hashlib
import sqlite3
import html

import pandas as pd
import streamlit as st

from data_loader import load_dataset
from data_profiler import profile_dataset
from data_insights import generate_data_description
from dashboard_generator import generate_dashboard_config
from dashboard_engine import calculate_kpis, generate_charts
from assistant import ask_database


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="DataVision AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. CUSTOM DESIGN AND COLOURFUL THEME
# ==================================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background: linear-gradient(
        135deg,
        #F4F3FC,
        #F9F6FF,
        #F0F8FF
    );
}

/* Main headings */

h1 {
    color: #25234F !important;
    font-weight: 800 !important;
}

h2 {
    color: #393477 !important;
    font-weight: 750 !important;
}

h3 {
    color: #51438E !important;
    font-weight: 700 !important;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #201C45,
        #49347A
    );
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Sidebar divider */

[data-testid="stSidebar"] hr {
    border-color: #70659C;
}

/* KPI cards */

.kpi-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 20px;
    min-height: 112px;
    box-shadow: 0 4px 15px rgba(40, 30, 90, 0.07);
    border-left: 5px solid #6558D3;
    margin-bottom: 12px;
}

.kpi-card.purple {
    border-left-color: #6558D3;
    background: linear-gradient(135deg, #FFFFFF, #F0EDFF);
}

.kpi-card.teal {
    border-left-color: #18A6A6;
    background: linear-gradient(135deg, #FFFFFF, #E9FAF8);
}

.kpi-card.orange {
    border-left-color: #F28C65;
    background: linear-gradient(135deg, #FFFFFF, #FFF2EB);
}

.kpi-card.pink {
    border-left-color: #D85D91;
    background: linear-gradient(135deg, #FFFFFF, #FFF0F6);
}

.kpi-label {
    color: #77718F;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 10px;
}

.kpi-value {
    color: #30265F;
    font-size: 25px;
    font-weight: 800;
}

/* Section containers */

.section-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(40, 30, 90, 0.05);
    margin-bottom: 15px;
}

/* About the Data */

.about-card {
    background: linear-gradient(
        120deg,
        #FFFFFF,
        #F1EDFF
    );
    border: 1px solid #E3DAFF;
    border-radius: 16px;
    padding: 22px;
    color: #45415E;
    line-height: 1.8;
}

/* Upload area */

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 2px dashed #9988DC;
    border-radius: 14px;
    padding: 12px;
}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(
        90deg,
        #6655D9,
        #A052C7
    );
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 20px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #4935A0;
    color: white !important;
}

/* Charts */

[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border-radius: 15px;
    padding: 10px;
    box-shadow: 0 3px 12px rgba(54, 42, 110, 0.05);
}

/* Dataframes */

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border-radius: 12px;
}

/* Text input */

[data-testid="stTextInput"] input {
    border-radius: 10px;
    border: 1px solid #D9D1F0;
}

/* Dividers */

hr {
    border-color: #E3DDF3;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("# ✨ DataVision AI")

    st.caption("YOUR INTELLIGENT DATA ANALYST")

    st.divider()

    st.markdown("### 📂 Upload Dataset")

    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    st.divider()

    st.markdown("### 🚀 Explore Features")

    st.markdown("""
    📌 About the Data

    📊 Automated Dashboard

    📈 Interactive Visualizations

    💬 Ask Your Data
    """)

    st.divider()

    st.markdown("### ⚙️ Technology")

    st.caption("""
    Groq LLM

    Python & Pandas

    SQLite

    Plotly

    Streamlit
    """)

    st.divider()

    st.caption("DataVision AI | Version 1.0")


# ==================================================
# 4. SESSION STATE
# ==================================================

if "processed_file" not in st.session_state:
    st.session_state.processed_file = None

if "dataset_ready" not in st.session_state:
    st.session_state.dataset_ready = False


# ==================================================
# 5. MAIN HEADER
# ==================================================

st.title("✨ AI Data Analytics Assistant")

st.markdown(
    "### Turn your data into meaningful insights."
)

st.caption(
    "Upload  •  Understand  •  Visualize  •  Ask"
)


# ==================================================
# 6. PROCESS UPLOADED DATASET
# ==================================================

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    file_key = hashlib.md5(file_bytes).hexdigest()

    if st.session_state.processed_file != file_key:

        os.makedirs("data", exist_ok=True)

        extension = os.path.splitext(uploaded_file.name)[1].lower()

        file_path = os.path.join(
            "data",
            "uploaded_dataset" + extension
        )

        db_path = "data/uploaded_data.db"

        with open(file_path, "wb") as file:
            file.write(file_bytes)

        st.session_state.dataset_ready = False

        try:

            with st.spinner(
                "✨ Understanding your dataset and building your dashboard..."
            ):

                # Load the uploaded file into SQLite

                tables = load_dataset(
                    file_path,
                    db_path
                )

                if not tables:
                    raise ValueError(
                        "No usable tables found in the uploaded file."
                    )

                # Profile the dataset

                profile = profile_dataset(file_path)

                # Read the first imported table

                connection = sqlite3.connect(db_path)

                try:

                    table_name = tables[0]

                    quoted_table = (
                        '"' + table_name.replace('"', '""') + '"'
                    )

                    df = pd.read_sql_query(
                        f"SELECT * FROM {quoted_table}",
                        connection
                    )

                finally:
                    connection.close()

                # Generate About the Data

                description = generate_data_description(
                    profile
                )

                # Generate dashboard recommendations

                dashboard_config = generate_dashboard_config(
                    profile
                )

                # Calculate KPI values

                kpis = calculate_kpis(
                    df,
                    dashboard_config
                )

                # Generate charts

                charts = generate_charts(
                    df,
                    dashboard_config
                )

                # Store everything in session state

                st.session_state.profile = profile

                st.session_state.description = description

                st.session_state.dashboard_config = dashboard_config

                st.session_state.kpis = kpis

                st.session_state.charts = charts

                st.session_state.df = df

                st.session_state.db_path = db_path

                st.session_state.tables = tables

                st.session_state.processed_file = file_key

                st.session_state.dataset_ready = True

        except Exception as e:

            st.error(
                f"Unable to analyse the dataset: {e}"
            )


# ==================================================
# 7. DISPLAY DATASET ANALYSIS
# ==================================================

if st.session_state.dataset_ready:

    profile = st.session_state.profile

    st.success(
        f"Successfully analysed: {uploaded_file.name}"
    )

    # --------------------------------------------------
    # ABOUT THE DATA
    # --------------------------------------------------

    st.divider()

    st.header("📌 About the Data")

    st.markdown(
        f"""
        <div class="about-card">
            {html.escape(st.session_state.description)}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(
        f"📁 {profile['file_name']}  |  "
        f"📊 {profile['total_rows']:,} rows  |  "
        f"📋 {profile['total_columns']} columns"
    )

    # --------------------------------------------------
    # DATASET INFORMATION
    # --------------------------------------------------

    with st.expander("🔍 Explore Dataset Information"):

        st.subheader("Column Details")

        st.dataframe(
            pd.DataFrame(profile["columns"]),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Sample Records")

        st.dataframe(
            st.session_state.df.head(5),
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------------------
    # AUTOMATED DASHBOARD
    # --------------------------------------------------

    st.divider()

    st.header("📊 Automated Dashboard")

    st.markdown("#### Key Performance Indicators")

    kpis = st.session_state.kpis

    colors = [
        "purple",
        "teal",
        "orange",
        "pink"
    ]

    if kpis:

        columns = st.columns(4)

        for index, kpi in enumerate(kpis):

            value = kpi["value"]

            if pd.isna(value):
                display_value = "N/A"

            elif isinstance(value, (int, float)):

                if abs(value) >= 1_000_000_000:
                    display_value = (
                        f"{value / 1_000_000_000:,.2f}B"
                    )

                elif abs(value) >= 1_000_000:
                    display_value = (
                        f"{value / 1_000_000:,.2f}M"
                    )

                elif abs(value) >= 1_000:
                    display_value = f"{value:,.2f}"

                else:
                    display_value = f"{value:,.2f}"

            else:
                display_value = str(value)

            color = colors[index % len(colors)]

            with columns[index % 4]:

                st.markdown(
                    f"""
                    <div class="kpi-card {color}">
                        <div class="kpi-label">
                            {html.escape(str(kpi["title"]))}
                        </div>
                        <div class="kpi-value">
                            {html.escape(display_value)}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # --------------------------------------------------
    # DATA VISUALIZATIONS
    # --------------------------------------------------

    st.divider()

    st.subheader("📈 Data Visualizations")

    charts = st.session_state.charts

    if charts:

        for index in range(0, len(charts), 2):

            chart_columns = st.columns(2)

            for offset, column in enumerate(chart_columns):

                chart_index = index + offset

                if chart_index < len(charts):

                    with column:

                        st.plotly_chart(
                            charts[chart_index],
                            use_container_width=True
                        )

    else:

        st.info(
            "No suitable visualizations were generated "
            "for this dataset."
        )

    # --------------------------------------------------
    # ASK YOUR DATA
    # --------------------------------------------------

    st.divider()

    st.header("💬 Ask Your Data")

    st.markdown(
        "Ask questions about your uploaded dataset "
        "in natural language."
    )

    with st.form("question_form"):

        question = st.text_input(
            "Your question",
            placeholder=(
                "Example: Which category has the highest average value?"
            )
        )

        submitted = st.form_submit_button(
            "✨ Ask AI"
        )

    if submitted:

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

        else:

            with st.spinner(
                "Analysing your question..."
            ):

                try:

                    sql_query, result = ask_database(
                        question,
                        st.session_state.db_path
                    )
                    if sql_query is None:

                        st.warning(
                            "This question cannot be answered using "
                            "the uploaded dataset. Please ask a "
                            "question related to the available data."
                        )
                    else:

                        st.subheader("Generated SQL")

                        st.code(
                            sql_query,
                            language="sql"
                        )

                        st.subheader("📋 Query Results")

                        if result.empty:

                            st.info(
                                "No records found."
                            )

                        else:

                            st.dataframe(
                                result,
                                use_container_width=True,
                                hide_index=True
                            )

                            csv_data = result.to_csv(
                                index=False
                            ).encode("utf-8")

                            st.download_button(
                                label="⬇️ Download Results",
                                data=csv_data,
                                file_name="query_results.csv",
                                mime="text/csv"
                            )

                except Exception as e:

                    st.error(
                        f"Unable to answer the question: {e}"
                    )


# ==================================================
# 8. INITIAL EMPTY STATE
# ==================================================

else:

    st.divider()

    st.markdown(
        """
        <div class="about-card">
            <h3>👋 Welcome to DataVision AI!</h3>
            <p>
                Your intelligent data analysis companion.
                Upload a CSV or Excel dataset using the
                sidebar to automatically discover insights,
                generate visualizations and ask questions
                about your data.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
