import streamlit as st
import pandas as pd
from datetime import date
import os

FILE_NAME = "expenses.csv"

CATEGORIES = [
    "Food",
    "Travel",
    "Electric bill",
    "Home maintenance",
    "Home loan",
    "Personal expense",
    "SIP",
    "Others"
]

# ---------- Load or Create Data ----------
def load_data():
    if os.path.exists(FILE_NAME):
        df = pd.read_csv(FILE_NAME)

        # ✅ HARD FIX: always convert Date column to datetime
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

        return df
    else:
        df = pd.DataFrame(columns=["Date", "Amount", "Category", "Reason"])
        df.to_csv(FILE_NAME, index=False)
        return df

def save_data(df):
    df.to_csv(FILE_NAME, index=False)

df = load_data()

# ---------- UI ----------
st.set_page_config(page_title="Expense Tracker", layout="wide")
st.title("💰 Expense Tracker Dashboard")

# ---------- Add Expense ----------
st.subheader("➕ Add New Expense")

with st.form("add_expense_form", clear_on_submit=True):
    col1, col2, col3 = st.columns(3)

    with col1:
        expense_date = st.date_input("Date", date.today())

    with col2:
        amount = st.number_input("Amount", min_value=0.0, step=1.0)

    with col3:
        category = st.selectbox("Category", CATEGORIES)

    reason = st.text_input("Reason for Spending")

    add_btn = st.form_submit_button("Add Expense")

    if add_btn:
        if amount > 0:
            new_row = {
                "Date": pd.to_datetime(expense_date),  # ✅ force datetime
                "Amount": amount,
                "Category": category,
                "Reason": reason
            }

            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data(df)
            st.success("Expense added successfully ✅")
        else:
            st.error("Amount must be greater than zero ❌")

# ---------- Filters ----------
st.subheader("🔍 Filter Expenses")

col1, col2, col3 = st.columns(3)

with col1:
    if not df.empty:
        from_date = st.date_input(
            "From Date", df["Date"].min().date()
        )
        to_date = st.date_input(
            "To Date", df["Date"].max().date()
        )
    else:
        from_date = st.date_input("From Date", date.today())
        to_date = st.date_input("To Date", date.today())

with col2:
    filter_categories = st.multiselect(
        "Select Categories (optional)",
        CATEGORIES
    )

with col3:
    max_amt = int(df["Amount"].max()) if not df.empty else 1000
    min_amount, max_amount = st.slider(
        "Amount Range",
        0,
        max_amt,
        (0, max_amt)
    )

# ---------- Apply Filters ----------
filtered_df = df.copy()

# Date range filter
filtered_df = filtered_df[
    (filtered_df["Date"] >= pd.to_datetime(from_date)) &
    (filtered_df["Date"] <= pd.to_datetime(to_date))
]

# Category filter
if filter_categories:
    filtered_df = filtered_df[
        filtered_df["Category"].isin(filter_categories)
    ]

# Amount filter
filtered_df = filtered_df[
    (filtered_df["Amount"] >= min_amount) &
    (filtered_df["Amount"] <= max_amount)
]

# ---------- Display Data ----------
st.subheader("📊 Expense Records")
st.dataframe(filtered_df, use_container_width=True)

st.markdown(
    f"### 💵 Total Expense (Filtered): **₹ {filtered_df['Amount'].sum():,.2f}**"
)

# ---------- Category-wise Summary ----------
if not filtered_df.empty:
    st.subheader("📌 Category-wise Summary")

    summary = (
        filtered_df
        .groupby("Category")["Amount"]
        .sum()
        .reset_index()
    )

    for _, row in summary.iterrows():
        st.markdown(
            f"**{row['Category']} Total : ₹ {row['Amount']:,.2f}**"
        )
