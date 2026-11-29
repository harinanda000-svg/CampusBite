
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from pathlib import Path
from html import escape

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="CampusBite | Student Dashboard",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "DATA" / "cafeteria_sales.csv"
DB_PATH = BASE_DIR / "ratings.db"

BLUE = "#62A8E5"
DARK_BLUE = "#2878B8"
TEXT = "#263B50"
MUTED = "#52677D"


# =====================================================
# 2. LIGHT THEME AND TEXT VISIBILITY
# =====================================================

st.markdown("""
<style>

/* MAIN PAGE */

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #F1F8FF !important;
    color: #263B50 !important;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* HEADINGS AND TEXT */

h1, h2, h3, h4, h5 {
    color: #2878B8 !important;
}

p, label, li {
    color: #263B50 !important;
}

[data-testid="stMarkdownContainer"] p {
    color: #263B50 !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] * {
    color: #52677D !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background-color: #E1F0FF !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #263B50 !important;
}

/* WIDGET LABELS */

[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] * {
    color: #263B50 !important;
}

/* DATE INPUT */

div[data-testid="stDateInput"] {
    background-color: transparent !important;
}

div[data-testid="stDateInput"] input {
    background-color: #FFFFFF !important;
    color: #263B50 !important;
    -webkit-text-fill-color: #263B50 !important;
    border: 1px solid #A8D1F2 !important;
    border-radius: 8px !important;
    caret-color: #263B50 !important;
}

div[data-testid="stDateInput"] button {
    background-color: #FFFFFF !important;
    color: #2878B8 !important;
    border-color: #A8D1F2 !important;
}

/* SELECT BOX AND MULTISELECT */

div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #A8D1F2 !important;
}

div[data-baseweb="select"] input,
div[data-baseweb="select"] span {
    color: #263B50 !important;
    -webkit-text-fill-color: #263B50 !important;
}

/* SELECTED MULTISELECT ITEMS */

div[data-baseweb="tag"] {
    background-color: #D6EBFF !important;
    border: 1px solid #A8D1F2 !important;
}

div[data-baseweb="tag"] *,
div[data-baseweb="tag"] span {
    color: #173D60 !important;
    -webkit-text-fill-color: #173D60 !important;
}

/* DROPDOWN OPTIONS */

div[data-baseweb="popover"],
div[data-baseweb="menu"] {
    background-color: #FFFFFF !important;
}

[role="option"] {
    background-color: #FFFFFF !important;
    color: #263B50 !important;
}

[role="option"]:hover {
    background-color: #E1F0FF !important;
}

/* TEXT INPUTS */

input, textarea {
    background-color: #FFFFFF !important;
    color: #263B50 !important;
    -webkit-text-fill-color: #263B50 !important;
    border-color: #A8D1F2 !important;
}

/* KPI METRICS */

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CFE5F8 !important;
    border-radius: 14px !important;
    padding: 18px !important;
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
    color: #52677D !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #2878B8 !important;
}

/* KPI DELTA */

div[data-testid="stMetricDelta"] {
    background-color: #E1F5EC !important;
    border-radius: 20px !important;
    padding: 3px 8px !important;
}

div[data-testid="stMetricDelta"],
div[data-testid="stMetricDelta"] * {
    color: #176B45 !important;
    -webkit-text-fill-color: #176B45 !important;
}

/* ALERT BOXES */

div[data-testid="stAlert"] {
    background-color: #E4F2FF !important;
    border: 1px solid #A8D1F2 !important;
    border-radius: 12px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div {
    color: #173D60 !important;
    -webkit-text-fill-color: #173D60 !important;
}

/* TABLES */

div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CFE5F8 !important;
    border-radius: 10px !important;
}

/* BUTTONS */

.stButton button,
.stFormSubmitButton button {
    background-color: #62A8E5 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 650 !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #2878B8 !important;
    color: #FFFFFF !important;
}

/* SLIDER */

div[data-testid="stSlider"] label,
div[data-testid="stSlider"] p {
    color: #263B50 !important;
}

/* DIVIDERS */

hr {
    border-color: #CFE5F8 !important;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. COMMON HTML CARD FUNCTIONS
# =====================================================

def info_card(message):
    st.markdown(
        f"""
        <div style="
            background-color:#E4F2FF;
            color:#173D60;
            border:1px solid #A8D1F2;
            border-radius:12px;
            padding:16px 20px;
            font-size:15px;
            line-height:1.7;
            margin:8px 0 16px 0;
        ">
            {message}
        </div>
        """,
        unsafe_allow_html=True
    )


def metric_card(title, value, subtitle=""):
    st.markdown(
        f"""
        <div style="
            background-color:#FFFFFF;
            border:1px solid #CFE5F8;
            border-radius:14px;
            padding:18px;
            min-height:125px;
        ">
            <div style="
                color:#52677D;
                font-size:14px;
                font-weight:600;
                margin-bottom:10px;
            ">
                {escape(str(title))}
            </div>
            <div style="
                color:#2878B8;
                font-size:27px;
                font-weight:750;
                overflow-wrap:anywhere;
            ">
                {escape(str(value))}
            </div>
            <div style="
                color:#176B45;
                background:#E1F5EC;
                display:inline-block;
                padding:4px 9px;
                margin-top:8px;
                border-radius:20px;
                font-size:12px;
            ">
                {escape(str(subtitle))}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# 4. COMMON CHART STYLING
# =====================================================

def style_chart(fig, height=420):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=height,
        font=dict(
            family="Arial, sans-serif",
            size=13,
            color=TEXT
        ),
        title_font=dict(
            size=19,
            color=DARK_BLUE
        ),
        legend=dict(
            font=dict(color=TEXT),
            bgcolor="#FFFFFF"
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font=dict(color=TEXT)
        ),
        margin=dict(
            l=45,
            r=35,
            t=70,
            b=45
        )
    )

    fig.update_xaxes(
        color=TEXT,
        title_font=dict(color=TEXT),
        tickfont=dict(color=TEXT),
        gridcolor="#E5EEF7"
    )

    fig.update_yaxes(
        color=TEXT,
        title_font=dict(color=TEXT),
        tickfont=dict(color=TEXT),
        gridcolor="#E5EEF7"
    )

    return fig


# =====================================================
# 5. DATABASE FUNCTIONS
# =====================================================

def initialize_database():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT,
                cafeteria TEXT,
                food_item TEXT,
                rating INTEGER,
                review TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_review(name, cafeteria, food, rating, review):

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            INSERT INTO reviews
            (student_name, cafeteria, food_item, rating, review)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            cafeteria,
            food,
            rating,
            review
        ))


def load_reviews():

    with sqlite3.connect(DB_PATH) as conn:

        return pd.read_sql_query(
            "SELECT * FROM reviews",
            conn
        )


initialize_database()


# =====================================================
# 6. LOAD DATASET
# =====================================================

@st.cache_data
def load_data():

    if not DATA_PATH.exists():
        return None

    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "Date",
        "Cafeteria_ID",
        "Cafeteria_Name",
        "Food_Item",
        "Category",
        "Meal_Type",
        "Time_Slot",
        "Prepared_Qty",
        "Sold_Qty",
        "Leftover_Qty",
        "Discarded_Qty",
        "Retained_Qty",
        "Price",
        "Revenue"
    ]

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing dataset columns: {missing}"
        )

    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )

    numeric_columns = [
        "Prepared_Qty",
        "Sold_Qty",
        "Leftover_Qty",
        "Discarded_Qty",
        "Retained_Qty",
        "Price",
        "Revenue"
    ]

    for col in numeric_columns:

        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    data = data.dropna(
        subset=[
            "Date",
            "Cafeteria_Name",
            "Food_Item",
            "Category",
            "Time_Slot",
            "Price",
            "Sold_Qty"
        ]
    )

    return data


try:

    df = load_data()

    if df is None:

        st.error(
            "Dataset not found. Place cafeteria_sales.csv "
            "inside the DATA folder."
        )

        st.stop()

except Exception as error:

    st.error(f"Dataset loading error: {error}")
    st.stop()


# =====================================================
# 7. HEADER
# =====================================================

st.markdown("""
<h1 style="
    color:#62A8E5 !important;
    font-size:44px;
    font-weight:850;
    margin-bottom:0;
">
    🍽️ CampusBite
</h1>
""", unsafe_allow_html=True)

st.markdown("""
<p style="
    color:#52677D !important;
    font-size:17px;
    margin-top:4px;
">
    Student Cafeteria Discovery & Food Analytics Dashboard
</p>
""", unsafe_allow_html=True)

info_card(
    "Explore cafeteria food, compare prices, discover popular "
    "items and share your food experience. "
    "<strong>Sales information is historical simulated data, "
    "not live inventory.</strong>"
)

st.divider()


# =====================================================
# 8. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("""
<h2 style="color:#2878B8 !important;">
    🔎 Explore & Filter
</h2>
<p style="color:#52677D !important;">
    Customize your food discovery experience.
</p>
""", unsafe_allow_html=True)

cafeterias = sorted(
    df["Cafeteria_Name"].dropna().unique().tolist()
)

selected_cafeteria = st.sidebar.selectbox(
    "Select Cafeteria",
    ["All Cafeterias"] + cafeterias
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

time_slots = sorted(
    df["Time_Slot"].dropna().unique().tolist()
)

selected_time = st.sidebar.multiselect(
    "Select Time Slot",
    time_slots,
    default=time_slots
)

categories = sorted(
    df["Category"].dropna().unique().tolist()
)

selected_category = st.sidebar.multiselect(
    "Food Category",
    categories,
    default=categories
)

food_items = sorted(
    df["Food_Item"].dropna().unique().tolist()
)

selected_foods = st.sidebar.multiselect(
    "Select Food Items",
    food_items,
    default=food_items
)

min_price = float(df["Price"].min())
max_price = float(df["Price"].max())

price_range = st.sidebar.slider(
    "Food Price Range (₹)",
    min_value=min_price,
    max_value=max_price,
    value=(min_price, max_price)
)


# =====================================================
# 9. APPLY FILTERS
# =====================================================

filtered_df = df.copy()

if selected_cafeteria != "All Cafeterias":

    filtered_df = filtered_df[
        filtered_df["Cafeteria_Name"] == selected_cafeteria
    ]

if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date) &
        (filtered_df["Date"].dt.date <= end_date)
    ]

filtered_df = filtered_df[
    filtered_df["Time_Slot"].isin(selected_time)
]

filtered_df = filtered_df[
    filtered_df["Category"].isin(selected_category)
]

filtered_df = filtered_df[
    filtered_df["Food_Item"].isin(selected_foods)
]

filtered_df = filtered_df[
    filtered_df["Price"].between(
        price_range[0],
        price_range[1]
    )
]

if filtered_df.empty:

    info_card(
        "No records match your selected filters. "
        "Please change your filter selections."
    )

    st.stop()


# =====================================================
# 10. STUDENT DASHBOARD OVERVIEW
# =====================================================

st.subheader("📊 Student Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    metric_card(
        "Total Cafeterias",
        filtered_df["Cafeteria_Name"].nunique(),
        "Cafeterias found"
    )

with col2:
    metric_card(
        "Food Items",
        filtered_df["Food_Item"].nunique(),
        "Different food items"
    )

with col3:
    metric_card(
        "Historical Portions Sold",
        f"{filtered_df['Sold_Qty'].sum():,.0f}",
        "Recorded portions"
    )

with col4:
    metric_card(
        "Average Food Price",
        f"₹{filtered_df['Price'].mean():.2f}",
        "Average price"
    )

st.divider()


# =====================================================
# 11. CAFETERIA FOOD EXPLORER
# =====================================================

st.subheader("🍱 Explore Cafeteria Food")

st.caption(
    "Food items recorded in the selected historical dataset."
)

food_explorer = (
    filtered_df.groupby(
        ["Cafeteria_Name", "Food_Item", "Category"]
    )
    .agg(
        Average_Price=("Price", "mean"),
        Total_Sold=("Sold_Qty", "sum"),
        Total_Revenue=("Revenue", "sum")
    )
    .reset_index()
)

food_explorer["Average_Price"] = (
    food_explorer["Average_Price"].round(2)
)

st.dataframe(
    food_explorer.sort_values(
        "Total_Sold",
        ascending=False
    ),
    width="stretch",
    hide_index=True
)

st.divider()


# =====================================================
# 12. STUDENT BUDGET EXPLORER
# =====================================================

st.subheader("💰 Student Budget Explorer")

budget = st.slider(
    "Maximum Food Budget (₹)",
    min_value=min_price,
    max_value=max_price,
    value=min(100.0, max_price)
)

budget_food = filtered_df[
    filtered_df["Price"] <= budget
]

if budget_food.empty:

    info_card(
        "No matching food items within this budget."
    )

else:

    budget_summary = (
        budget_food.groupby(
            ["Cafeteria_Name", "Food_Item", "Category"]
        )
        .agg(
            Average_Price=("Price", "mean"),
            Historical_Sales=("Sold_Qty", "sum")
        )
        .reset_index()
        .sort_values(
            "Historical_Sales",
            ascending=False
        )
    )

    st.dataframe(
        budget_summary,
        width="stretch",
        hide_index=True
    )

st.divider()


# =====================================================
# 13. FOOD POPULARITY ANALYSIS
# =====================================================

st.subheader("🏆 Most and Least Selling Foods")

food_sales = (
    filtered_df.groupby("Food_Item")["Sold_Qty"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("**🏆 Top 5 Best-Selling Foods**")

    st.dataframe(
        food_sales.head(5),
        width="stretch",
        hide_index=True
    )

with col2:

    st.markdown("**📉 Five Least-Selling Foods**")

    st.dataframe(
        food_sales.tail(5).sort_values("Sold_Qty"),
        width="stretch",
        hide_index=True
    )

top_foods = food_sales.head(10).sort_values(
    "Sold_Qty",
    ascending=True
)

fig_bar = px.bar(
    top_foods,
    x="Sold_Qty",
    y="Food_Item",
    orientation="h",
    title="Top 10 Best-Selling Food Items",
    labels={
        "Sold_Qty": "Total Portions Sold",
        "Food_Item": "Food Item"
    },
    color="Sold_Qty",
    color_continuous_scale="Blues"
)

fig_bar.update_layout(
    coloraxis_showscale=False
)

style_chart(fig_bar, 500)

st.plotly_chart(
    fig_bar,
    width="stretch"
)

st.divider()


# =====================================================
# 14. PEAK HOUR AND RUSH PERIOD ANALYSIS
# =====================================================

st.subheader("⏰ Peak Hour & Rush Period Analysis")

info_card(
    "Discover which recorded time slot has the highest demand, "
    "which cafeteria sells the most during each period, and "
    "which periods have comparatively lower demand."
)

# Demand by time slot

slot_demand = (
    filtered_df.groupby("Time_Slot", as_index=False)["Sold_Qty"]
    .sum()
    .sort_values("Sold_Qty", ascending=False)
)

# Demand by cafeteria and time slot

peak_data = (
    filtered_df.groupby(
        ["Cafeteria_Name", "Time_Slot"],
        as_index=False
    )["Sold_Qty"]
    .sum()
)

# Find peak periods

busiest_slot = slot_demand.iloc[0]
least_busy_slot = slot_demand.iloc[-1]

busiest_pair = peak_data.loc[
    peak_data["Sold_Qty"].idxmax()
]

# KPI cards

k1, k2, k3 = st.columns(3)

with k1:
    metric_card(
        "Busiest Time Slot",
        busiest_slot["Time_Slot"],
        f"{busiest_slot['Sold_Qty']:,.0f} portions sold"
    )

with k2:
    metric_card(
        "Highest-Demand Cafeteria",
        busiest_pair["Cafeteria_Name"],
        f"{busiest_pair['Time_Slot']} | "
        f"{busiest_pair['Sold_Qty']:,.0f} portions"
    )

with k3:
    metric_card(
        "Lowest-Demand Time Slot",
        least_busy_slot["Time_Slot"],
        f"{least_busy_slot['Sold_Qty']:,.0f} portions sold"
    )

# Rush-hour chart

st.markdown(
    "**1. Which time slot has the highest demand?**"
)

fig_rush = px.bar(
    slot_demand.sort_values(
        "Sold_Qty",
        ascending=True
    ),
    x="Sold_Qty",
    y="Time_Slot",
    orientation="h",
    text="Sold_Qty",
    color="Sold_Qty",
    color_continuous_scale="Blues",
    title="Total Historical Demand by Time Slot",
    labels={
        "Sold_Qty": "Historical Portions Sold",
        "Time_Slot": "Recorded Time Slot"
    }
)

fig_rush.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="outside",
    cliponaxis=False
)

fig_rush.update_layout(
    coloraxis_showscale=False
)

style_chart(fig_rush, 380)

st.plotly_chart(
    fig_rush,
    width="stretch"
)

# Heatmap

st.markdown(
    "**2. Which cafeteria has higher demand at each time slot?**"
)

ordered_slots = sorted(
    df["Time_Slot"].dropna().unique().tolist()
)

heatmap_data = peak_data.pivot(
    index="Cafeteria_Name",
    columns="Time_Slot",
    values="Sold_Qty"
).reindex(
    columns=ordered_slots
).fillna(0)

fig_heatmap = px.imshow(
    heatmap_data,
    text_auto=".0f",
    aspect="auto",
    color_continuous_scale="Blues",
    title="Cafeteria vs Time Slot Demand Heatmap",
    labels={
        "x": "Time Slot",
        "y": "Cafeteria",
        "color": "Portions Sold"
    }
)

style_chart(
    fig_heatmap,
    max(480, 48 * len(heatmap_data))
)

fig_heatmap.update_layout(
    yaxis=dict(autorange="reversed")
)

st.plotly_chart(
    fig_heatmap,
    width="stretch"
)

# Top ten combinations

st.markdown(
    "**3. Ten Busiest Cafeteria and Time-Slot Combinations**"
)

ranked_pairs = (
    peak_data.sort_values(
        "Sold_Qty",
        ascending=False
    )
    .head(10)
    .rename(
        columns={
            "Cafeteria_Name": "Cafeteria",
            "Time_Slot": "Time Slot",
            "Sold_Qty": "Historical Portions Sold"
        }
    )
)

st.dataframe(
    ranked_pairs,
    width="stretch",
    hide_index=True
)

info_card(
    "<strong>Important:</strong> Higher recorded sales indicate "
    "greater historical demand and a potentially busier period. "
    "This dataset does not contain queue counts, arrival timestamps "
    "or service-duration records. Actual waiting time in minutes "
    "cannot be calculated."
)

st.divider()


# =====================================================
# 15. DAILY FOOD DEMAND TREND
# =====================================================

st.subheader("📈 Daily Food Demand Trend")

daily_sales = (
    filtered_df.groupby(
        filtered_df["Date"].dt.date
    )["Sold_Qty"]
    .sum()
    .reset_index()
)

daily_sales.columns = [
    "Date",
    "Total_Sold"
]

fig_line = px.line(
    daily_sales,
    x="Date",
    y="Total_Sold",
    markers=True,
    title="Daily Historical Food Demand",
    labels={
        "Date": "Date",
        "Total_Sold": "Portions Sold"
    }
)

fig_line.update_traces(
    line=dict(color=BLUE, width=3),
    marker=dict(color=DARK_BLUE, size=6)
)

fig_line.update_layout(
    hovermode="x unified"
)

style_chart(fig_line, 420)

st.plotly_chart(
    fig_line,
    width="stretch"
)

st.divider()


# =====================================================
# 16. FOOD PRICE DISTRIBUTION
# =====================================================

st.subheader("💵 Food Price Distribution")

fig_hist = px.histogram(
    filtered_df,
    x="Price",
    nbins=15,
    title="Distribution of Food Prices",
    labels={
        "Price": "Price per Portion (₹)",
        "count": "Number of Records"
    },
    color_discrete_sequence=[BLUE]
)

fig_hist.update_layout(
    bargap=0.12
)

style_chart(fig_hist, 420)

st.plotly_chart(
    fig_hist,
    width="stretch"
)

st.divider()


# =====================================================
# 17. FOOD CATEGORY DISTRIBUTION
# =====================================================

st.subheader("🍽️ Food Category Distribution")

category_data = (
    filtered_df.groupby("Category")["Sold_Qty"]
    .sum()
    .reset_index()
)

fig_donut = px.pie(
    category_data,
    names="Category",
    values="Sold_Qty",
    hole=0.5,
    title="Share of Historical Sales by Food Category"
)

fig_donut.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

style_chart(fig_donut, 480)

st.plotly_chart(
    fig_donut,
    width="stretch"
)

st.divider()


# =====================================================
# 18. FOOD PRICE VS SALES DEMAND
# =====================================================

st.subheader("🔍 Food Price vs Sales Demand")

food_price_sales = (
    filtered_df.groupby("Food_Item")
    .agg(
        Average_Price=("Price", "mean"),
        Total_Sold=("Sold_Qty", "sum")
    )
    .reset_index()
)

fig_scatter = px.scatter(
    food_price_sales,
    x="Average_Price",
    y="Total_Sold",
    hover_name="Food_Item",
    size="Total_Sold",
    color="Average_Price",
    color_continuous_scale="Blues",
    title="Relationship Between Food Price and Sales Demand",
    labels={
        "Average_Price": "Average Price (₹)",
        "Total_Sold": "Total Portions Sold"
    }
)

style_chart(fig_scatter, 480)

st.plotly_chart(
    fig_scatter,
    width="stretch"
)

st.divider()


# =====================================================
# 19. STUDENT RATINGS AND REVIEWS
# =====================================================

st.subheader("⭐ Student Ratings & Reviews")

reviews_df = load_reviews()

if not reviews_df.empty:

    col1, col2 = st.columns(2)

    with col1:
        metric_card(
            "Total Student Reviews",
            len(reviews_df),
            "Submitted reviews"
        )

    with col2:
        metric_card(
            "Overall Average Rating",
            f"{reviews_df['rating'].mean():.2f} / 5",
            "Student rating average"
        )

    rating_food = (
        reviews_df.groupby("food_item")
        .agg(
            Average_Rating=("rating", "mean"),
            Total_Reviews=("rating", "count")
        )
        .reset_index()
    )

    rating_food["Average_Rating"] = (
        rating_food["Average_Rating"].round(2)
    )

    st.markdown("**Food Rating Summary**")

    st.dataframe(
        rating_food.sort_values(
            "Average_Rating",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )

    fig_rating = px.bar(
        rating_food.sort_values(
            "Average_Rating",
            ascending=True
        ),
        x="Average_Rating",
        y="food_item",
        orientation="h",
        title="Average Student Rating by Food",
        labels={
            "Average_Rating": "Average Rating",
            "food_item": "Food Item"
        },
        color="Average_Rating",
        color_continuous_scale="Blues"
    )

    fig_rating.update_layout(
        xaxis=dict(range=[0, 5]),
        coloraxis_showscale=False
    )

    style_chart(fig_rating, 480)

    st.plotly_chart(
        fig_rating,
        width="stretch"
    )

    st.markdown("**Recent Student Reviews**")

    st.dataframe(
        reviews_df.sort_values(
            "created_at",
            ascending=False
        ).head(10),
        width="stretch",
        hide_index=True
    )

else:

    info_card(
        "No student reviews have been submitted yet. "
        "Be the first to rate a food item!"
    )

st.divider()


# =====================================================
# 20. SUBMIT STUDENT REVIEW
# =====================================================

st.subheader("✍️ Share Your Food Experience")

st.caption(
    "Submit your genuine experience and help other students."
)

review_cafeteria = st.selectbox(
    "Choose Cafeteria",
    cafeterias,
    key="review_cafeteria"
)

review_foods = sorted(
    df[
        df["Cafeteria_Name"] == review_cafeteria
    ]["Food_Item"].unique()
)

with st.form("student_review_form"):

    student_name = st.text_input(
        "Your Name (Optional)"
    )

    review_food = st.selectbox(
        "Choose Food Item",
        review_foods
    )

    rating = st.select_slider(
        "Give Your Rating",
        options=[1, 2, 3, 4, 5],
        value=5
    )

    review_text = st.text_area(
        "Write Your Review",
        placeholder="Share your experience with this food..."
    )

    submit_review = st.form_submit_button(
        "Submit Review"
    )

    if submit_review:

        if not review_text.strip():

            st.error(
                "Please write a short review before submitting."
            )

        else:

            save_review(
                student_name.strip() or "Anonymous",
                review_cafeteria,
                review_food,
                rating,
                review_text.strip()
            )

            st.success(
                "Your rating and review have been submitted!"
            )

            st.rerun()


# =====================================================
# 21. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="
    background-color:#E1F0FF;
    padding:20px;
    border-radius:12px;
    text-align:center;
">
    <h3 style="color:#62A8E5 !important;">
        🍽️ CampusBite
    </h3>
    <p style="color:#52677D !important;">
        Student Cafeteria Discovery & Food Analytics
    </p>
    <p style="color:#52677D !important;font-size:12px;">
        Historical simulated data. Not live inventory.
    </p>
</div>
""", unsafe_allow_html=True)
