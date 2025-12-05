import streamlit as st
import pandas as pd

# ==========================================================
# CONFIG
# ==========================================================
EXCEL_FILE_PATH = "sample_college_data.xlsx"   # use your new file

st.set_page_config(page_title="College Recommendation Bot", page_icon="🎓")


# ==========================================================
# LOAD DATA
# ==========================================================
@st.cache_data
def load_college_data(path: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(path)

        # Clean column names (remove extra spaces)
        df.columns = [c.strip() for c in df.columns]

        return df

    except Exception as e:
        st.error(f"Error loading Excel file: {e}")
        return pd.DataFrame()


college_df = load_college_data(EXCEL_FILE_PATH)


# ==========================================================
# SEARCH LOGIC
# ==========================================================
def search_colleges_by_interest(interest: str, df: pd.DataFrame) -> pd.DataFrame:
    """
    Search primarily in Course and Program columns.
    If they don't exist, search all text columns.
    """
    if df.empty:
        return df

    interest = interest.lower().strip()

    # Preferred search columns
    search_cols = []
    for col in ["Course", "Program"]:
        if col in df.columns:
            search_cols.append(col)

    if not search_cols:
        # fallback: search in all columns
        search_cols = list(df.columns)

    mask = pd.Series(False, index=df.index)

    for col in search_cols:
        mask |= df[col].astype(str).str.lower().str.contains(interest, na=False)

    return df[mask]


def pick_display_columns(df: pd.DataFrame):
    """
    Choose nicest columns to display in order.
    """
    preferred_order = [
        "College Name", "College", "College_Name",
        "Course", "Program",
        "State",
        "Duration", "Course Duration",
        "Fees",
        "Rank",
        "Website",
        "Eligibility",
        "Description",
    ]

    cols = [c for c in preferred_order if c in df.columns]

    if not cols:
        cols = list(df.columns)

    return cols


# ==========================================================
# CHATBOT UI
# ==========================================================
st.title("🎓 College Recommendation Chatbot")
st.write(
    "Hi! I'm your **College Bot**. "
    "Tell me your **career interest** and I'll suggest matching colleges from the Excel file."
)

if college_df.empty:
    st.warning(
        "No data loaded. Make sure `sample_college_data.xlsx` is in the same folder as `chatbot.py` "
        "and not open in another program."
    )
else:
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "👋 Hello! What is your **career interest**? "
                           "(e.g., B.Tech CSE, BCA, MBA, Nursing, MCA...)"
            }
        )

    # Show previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input box
    user_input = st.chat_input("Type your career interest here...")

    if user_input:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Bot response
        with st.chat_message("assistant"):
            interest = user_input.strip()
            st.markdown(f"Searching for colleges related to **{interest}**...")

            results = search_colleges_by_interest(interest, college_df)

            if results.empty:
                reply = (
                    f"😕 I couldn't find any colleges for **{interest}**.\n\n"
                    "Try using a simpler keyword like just `B.Tech`, `BCA`, `MBA`, `MCA`, or `Nursing`."
                )
                st.markdown(reply)
            else:
                st.markdown("### 🎯 Matching Colleges")
                display_cols = pick_display_columns(results)
                st.dataframe(results[display_cols].reset_index(drop=True))

                reply = f"I found **{len(results)}** matching college option(s) for **{interest}**."

            # Save final reply to history
            st.session_state.messages.append({"role": "assistant", "content": reply})
