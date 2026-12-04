
import streamlit as st
import pandas as pd
import joblib
import sqlite3
from datetime import datetime
from sklearn.preprocessing import LabelEncoder
from huggingface_hub import hf_hub_download
# =========================================
# 1. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Car Price Prediction",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================
# 2. LOAD MODEL AND DATASET
# =========================================

@st.cache_resource
def load_resources():

    model_path = hf_hub_download(
        repo_id="Manjuthangavell/car-price-prediction-model",
        filename="car_price_model.pkl"
    )

    model = joblib.load(model_path)
    data = pd.read_csv("featured_data.csv")

    encoders = {}

    columns = [
        "brand",
        "fuel",
        "seller_type",
        "transmission",
        "owner"
    ]

    for col in columns:
        encoder = LabelEncoder()
        encoder.fit(data[col].astype(str))
        encoders[col] = encoder

    return model, data, encoders


model, data, encoders = load_resources()

model, data, encoders = load_resources()
# =====================================
# SQLITE DATABASE
# =====================================

# =====================================
# SQLITE DATABASE
# =====================================

def create_database():

    conn = sqlite3.connect("prediction_history.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT,
            year INTEGER,
            kilometers INTEGER,
            fuel TEXT,
            transmission TEXT,
            estimated_price REAL,
            prediction_date TEXT
        )
    """)

    # Check existing database columns
    cursor.execute("PRAGMA table_info(predictions)")

    columns = [column[1] for column in cursor.fetchall()]

# Add missing prediction_date column
    if "prediction_date" not in columns:
        cursor.execute("""
            ALTER TABLE predictions
            ADD COLUMN prediction_date TEXT
    """) 
   

    # Check whether prediction_date column exists
    cursor.execute("PRAGMA table_info(predictions)")

    columns = [column[1] for column in cursor.fetchall()]

    if "prediction_date" not in columns:

        cursor.execute("""
            ALTER TABLE predictions
            ADD COLUMN prediction_date TEXT
        """)

    conn.commit()
    conn.close()


create_database()
 
# =====================================
# SAVE PREDICTION TO DATABASE
# =====================================

def save_prediction(brand, year, km_driven, fuel,
                    transmission, prediction):

    conn = sqlite3.connect("prediction_history.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO predictions
        (brand, year, kilometers, fuel, transmission,
         estimated_price, prediction_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        brand,
        year,
        km_driven,
        fuel,
        transmission,
        prediction,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()
# =========================================
# 3. PREDICTION HISTORY STORAGE
# =========================================

if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []


# =========================================
# 4. CUSTOM CSS DESIGN
# =========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

/* GLOBAL */

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif !important;
}

.stApp {
    background: linear-gradient(135deg, #0B1120, #172554) !important;
    color: #FFFFFF !important;
}

/* TOP HEADER */

header[data-testid="stHeader"],
.stAppHeader {
    background: #0B1120 !important;
}

div[data-testid="stToolbar"] {
    background: transparent !important;
}

div[data-testid="stDecoration"] {
    background: #2563EB !important;
}

/* SIDEBAR ARROW */

button[data-testid="stSidebarCollapseButton"],
button[data-testid="stSidebarExpandButton"] {
    color: #FFFFFF !important;
    background-color: #1E3A8A !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 8px !important;
    opacity: 1 !important;
}

button[data-testid="stSidebarCollapseButton"] svg,
button[data-testid="stSidebarExpandButton"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    stroke: #FFFFFF !important;
    opacity: 1 !important;
}

button[data-testid="stSidebarCollapseButton"]:hover,
button[data-testid="stSidebarExpandButton"]:hover {
    background-color: #2563EB !important;
}

/* MAIN CONTAINER */

.block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 2rem !important;
    max-width: 1250px;
}

/* GENERAL TEXT */

h1, h2, h3, h4, p, label {
    color: #FFFFFF !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #111827 !important;
    border-right: 1px solid #334155;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 0.2rem !important;
}

section[data-testid="stSidebar"] h1 {
    color: #60A5FA !important;
    font-size: 24px !important;
    font-weight: 800 !important;
}

section[data-testid="stSidebar"] p {
    color: #CBD5E1 !important;
}

section[data-testid="stSidebar"] label {
    color: #FFFFFF !important;
}

/* HERO HEADER */

.hero {
    background: linear-gradient(120deg, #1E3A8A, #2563EB);
    padding: 32px 38px;
    border-radius: 18px;
    margin-top: 35px;
    margin-bottom: 28px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.25);
}

.hero h1 {
    font-size: 38px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #DBEAFE !important;
    font-size: 15px;
}

/* SECTION TITLE */

.section-title {
    font-size: 27px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 8px;
}

/* FORM CARD */

div[data-testid="stForm"] {
    background: #172554;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #3B82F6;
    box-shadow: 0 5px 20px rgba(0,0,0,0.15);
}

/* NUMBER INPUT */

div[data-testid="stNumberInput"] input {
    background-color: #E2E8F0 !important;
    color: #111827 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    border: 1px solid #CBD5E1 !important;
}

/* SELECT BOX */

div[data-baseweb="select"] > div {
    background-color: #E2E8F0 !important;
    color: #111827 !important;
    border-radius: 10px !important;
}

div[data-baseweb="select"] input {
    color: #111827 !important;
}

div[data-baseweb="select"] svg {
    fill: #111827 !important;
}

/* BUTTONS */

div.stButton > button,
div.stFormSubmitButton > button {
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 12px !important;
    padding: 13px 22px !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    transition: 0.3s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #1D4ED8 !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(37,99,235,0.4);
}

/* SIDEBAR INFO CARD */

.sidebar-card {
    background: linear-gradient(135deg, #172554, #1E40AF);
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #3B82F6;
    color: #FFFFFF !important;
    font-weight: 600;
    line-height: 1.8;
    margin-top: 15px;
}

/* PREDICTION RESULT */

.result-card {
    background: linear-gradient(135deg, #172554, #1E3A8A);
    border: 1px solid #3B82F6;
    padding: 35px;
    border-radius: 20px;
    text-align: center;
    margin-top: 28px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.2);
}

.result-card h2 {
    font-size: 25px;
    font-weight: 700;
}

.price {
    color: #60A5FA;
    font-size: 42px;
    font-weight: 800;
    margin: 15px 0;
}

/* METRIC CARDS */

div[data-testid="stMetric"] {
    background: #172554;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #334155;
}

/* HISTORY COUNT - DARK BLUE CARD */

.history-count {
    background: linear-gradient(120deg, #172554, #1E3A8A) !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 12px !important;
    padding: 17px 20px !important;
    margin: 15px 0 18px 0 !important;
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

.history-count span {
    color: #60A5FA !important;
    font-size: 22px !important;
    font-weight: 800 !important;
}

/* CUSTOM SUCCESS MESSAGE */

.custom-success {
    background: #172554 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    margin-top: 18px !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* INFO MESSAGE */

div[data-testid="stAlert"] {
    background: #172554 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 12px !important;
}

div[data-testid="stAlert"] p {
    color: #FFFFFF !important;
}

/* DOWNLOAD BUTTON */

div[data-testid="stDownloadButton"] button {
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 45px !important;
}

div[data-testid="stDownloadButton"] button p {
    color: #FFFFFF !important;
}

div[data-testid="stDownloadButton"] button:hover {
    background: #1D4ED8 !important;
}

/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid #3B82F6;
    border-radius: 12px;
    overflow: hidden;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #94A3B8;
    padding: 25px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =========================================
# 5. HERO HEADER
# =========================================

st.markdown("""
<div class="hero">
    <h1>🚗 CAR PRICE PREDICTION</h1>
    <p>Smart Car Price Prediction Using Machine Learning</p>
    <p>Discover your car's estimated market value instantly.</p>
</div>
""", unsafe_allow_html=True)


# =========================================
# 6. SIDEBAR NAVIGATION
# =========================================

st.sidebar.title("🚘 CAR PRICE PREDICTION")

st.sidebar.caption("Smart Vehicle Price Estimator")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Price Prediction",
        "Prediction History",
        "About Project",
        "Model Performance"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("""
<div class="sidebar-card">
    ⚡ Powered by Random Forest
    <br>
    Machine Learning
</div>
""", unsafe_allow_html=True)

st.sidebar.caption("AI Based Used Car Price Estimator")


# =========================================
# 7. PRICE PREDICTION PAGE
# =========================================

def new_func(prediction):
    st.markdown(
                f"""
<div class="result-card">
    <h2>✨ Estimated Car Selling Price</h2>
    <div class="price">₹ {prediction:,.0f}</div>
    <p>Predicted by Random Forest Machine Learning Model</p>
</div>
""",
                unsafe_allow_html=True
            )

    st.markdown("""
            <div class="custom-success">
                ✓ Prediction saved to History successfully!
            </div>
            """, unsafe_allow_html=True)

if page == "Price Prediction":

    st.markdown("""
    <div class="section-title">
        🚘 Enter Your Car Details
    </div>
    """, unsafe_allow_html=True)

    st.write(
        "Fill in your vehicle details to estimate its selling price."
    )

    with st.form("car_prediction_form"):

        col1, col2 = st.columns(2)

        with col1:

            brand = st.selectbox(
                "Car Brand",
                sorted(data["brand"].dropna().astype(str).unique())
            )

            year = st.number_input(
                "Manufacturing Year",
                min_value=int(data["year"].min()),
                max_value=int(data["year"].max()),
                value=min(2020, int(data["year"].max()))
            )

            km_driven = st.number_input(
                "Kilometers Driven",
                min_value=0,
                max_value=1000000,
                value=45000
            )

            fuel = st.selectbox(
                "Fuel Type",
                sorted(data["fuel"].dropna().astype(str).unique())
            )

            seller_type = st.selectbox(
                "Seller Type",
                sorted(data["seller_type"].dropna().astype(str).unique())
            )

        with col2:

            transmission = st.selectbox(
                "Transmission",
                sorted(data["transmission"].dropna().astype(str).unique())
            )

            owner = st.selectbox(
                "Owner Type",
                sorted(data["owner"].dropna().astype(str).unique())
            )

            mileage = st.number_input(
                "Mileage (km/l)",
                min_value=0.1,
                max_value=100.0,
                value=19.4
            )

            engine = st.number_input(
                "Engine Capacity (CC)",
                min_value=100,
                max_value=10000,
                value=1248
            )

            max_power = st.number_input(
                "Maximum Power (bhp)",
                min_value=1.0,
                max_value=2000.0,
                value=81.83
            )

        seats = st.selectbox(
            "Number of Seats",
            sorted(data["seats"].dropna().astype(int).unique())
        )

        submitted = st.form_submit_button(
            "✨ PREDICT CAR PRICE",
            use_container_width=True
        )

    # PREDICTION LOGIC

    # PREDICTION LOGIC
    if submitted:
        try:
            input_data = pd.DataFrame([{
                "brand": encoders["brand"].transform([brand])[0],
                "year": year,
                "km_driven": km_driven,
                "fuel": encoders["fuel"].transform([fuel])[0],
                "seller_type": encoders["seller_type"].transform([seller_type])[0],
                "transmission": encoders["transmission"].transform([transmission])[0],
                "owner": encoders["owner"].transform([owner])[0],
                "mileage": mileage,
                "engine": engine,
                "max_power": max_power,
                "seats": seats
            }])

            prediction = model.predict(input_data)[0]

            # SAVE TO DATABASE
            save_prediction(
                brand,
                year,
                km_driven,
                fuel,
                transmission,
                round(prediction)
            )

            # SAVE TO SESSION HISTORY
            st.session_state.prediction_history.append({
                "Date & Time": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "Brand": brand,
                "Year": year,
                "Kilometers": km_driven,
                "Fuel": fuel,
                "Transmission": transmission,
                "Estimated Price": round(prediction)
                
            })

            # DISPLAY RESULT
            new_func(prediction)

        except Exception as e:
            st.exception(e)


# =========================================
# 8. PREDICTION HISTORY PAGE
# =========================================

elif page == "Prediction History":

    st.header("📋 Prediction History")

    history = st.session_state.prediction_history

    if history:
        history_df = pd.DataFrame(history)

        st.markdown(
            f"""
            <div class="history-count">
                Total Predictions:
                <span>{len(history_df)}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = history_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download History as CSV",
            data=csv_data,
            file_name="car_prediction_history.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.write("")

        if st.button("🗑️ Clear History"):
            st.session_state.prediction_history = []
            st.rerun()

    else:
        st.info(
            "No prediction history available. "
            "Go to Price Prediction and predict a car first."
        )


# =========================================
# 9. ABOUT PROJECT PAGE
# =========================================
elif page == "About Project":

    st.header("🚗 About Car Price Prediction")

    st.write("""
    This project predicts the selling price of used cars
    using Machine Learning techniques.

    The main objective is to help users estimate the
    market value of a used car based on its features.
    """)

    st.subheader("🎯 Project Objectives")
    st.write("""
    - Predict used car selling prices.
    - Understand important factors affecting car prices.
    - Build a simple and user-friendly prediction system.
    """)

    st.subheader("📊 Dataset Information")
    st.write("""
    - Dataset: CarDekho Vehicle Dataset
    - Original records: 8,128
    - Records after cleaning: 6,926
    - Target variable: Selling Price
    """)

    st.subheader("🛠️ Technologies Used")
    st.write("""
    - Python
    - Pandas and NumPy
    - Scikit-learn
    - Streamlit
    - Matplotlib and Seaborn
    """)

    st.subheader("🤖 Machine Learning Algorithm")
    st.write("Random Forest Regressor")

# =========================================
# 10. MODEL PERFORMANCE PAGE
# =========================================
elif page == "Model Performance":

    st.header("📈 Model Performance")

    st.write("Comparison of Machine Learning Models")

    performance = pd.DataFrame({
        "Model": [
            "Linear Regression",
            "Decision Tree",
            "Random Forest"
        ],
        "MAE": [
            172961.95,
            95574.70,
            74273.64
        ],
        "R2 Score": [
            0.5689,
            0.8642,
            0.9212
        ]
    })

    st.dataframe(
        performance,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("🏆 Best Performing Model")
    
st.markdown("""
<div style="
    background: linear-gradient(90deg, #1e3a8a, #2563eb);
    color: white;
    padding: 20px;
    border-radius: 12px;
    font-size: 18px;
    font-weight: bold;
    border: 1px solid #60a5fa;
">
    🏆 Random Forest Regressor
</div>
""", unsafe_allow_html=True)


st.metric(
        "R² Score",
        "92.12%"
    )

st.metric(
        "Mean Absolute Error",
        "₹74,273.64"
    )
   
