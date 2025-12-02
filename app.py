import streamlit as st
import csv
from datetime import datetime
from pathlib import Path

STORAGE_CSV = "responses.csv"
PASSAGES_FILE = "passages.txt"


def load_passages(path: str = PASSAGES_FILE):
    """Load passages from a text file separated by a line containing exactly ---."""
    file_path = Path(path)
    if not file_path.exists():
        return []
    text = file_path.read_text(encoding="utf-8")
    parts = [p.strip() for p in text.split("\n---\n") if p.strip()]
    return parts


def default_tone_options():
    return [
        "Serious",
        "Humorous",
        "Ironic",
        "Sarcastic",
        "Sympathetic",
        "Angry",
        "Neutral",
        "Reflective",
        "Optimistic",
        "Pessimistic",
    ]


def default_purpose_options():
    return [
        "To inform",
        "To persuade",
        "To entertain",
        "To describe",
        "To explain",
    ]


def default_style_options():
    return [
        "Formal",
        "Informal",
        "Academic",
        "Journalistic",
        "Conversational",
        "Poetic",
        "Technical",
    ]


def save_response(row, path: str = STORAGE_CSV):
    header = [
        "timestamp",
        "student_name",
        "passage_index",
        "tone",
        "tone_evidence",
        "purpose",
        "purpose_evidence",
        "style",
        "style_evidence",
        "self_comments",
    ]
    file_exists = Path(path).exists()
    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
        writer.writerow(row)


# --------------- Streamlit UI ---------------

st.set_page_config(
    page_title="Reading for Tone, Purpose & Style — Activity",
    layout="centered",
)

st.title("Reading Activity — Identify Author's Tone, Purpose, and Style")
st.markdown(
    """
This activity helps university students practice **reading skills** by focusing on:

- the author's **tone** (attitude),
- the author's **purpose** (reason for writing),
- and the **style** (formal/informal, academic, conversational, etc.).

Teachers can edit `passages.txt` to add or change passages.  
Student responses are saved in `responses.csv`.
"""
)

passages = load_passages()

if not passages:
    st.error(
        f"No passages found in `{PASSAGES_FILE}`.

"
        "Please create the file and add passages separated by a line containing exactly `---`.
"
        "Example:

"
        "Passage 1 text...
"
        "---
"
        "Passage 2 text..."
    )
    st.stop()

col1, col2 = st.columns([3, 1])

with col1:
    passage_index = st.selectbox(
        "Choose a passage",
        options=list(range(1, len(passages) + 1)),
        index=0,
        format_func=lambda x: f"Passage {x}",
    )
    st.write("---")
    st.subheader(f"Passage {passage_index}")
    st.write(passages[passage_index - 1])

with col2:
    st.markdown("### Teacher tools")
    try:
        with open(PASSAGES_FILE, "rb") as f:
            st.download_button(
                "Download passages.txt",
                data=f.read(),
                file_name="passages.txt",
                mime="text/plain",
            )
    except FileNotFoundError:
        st.info("`passages.txt` not found on server.")

    # Download the app file (works when this file is named app.py on server)
    try:
        with open("app.py", "rb") as f:
            st.download_button(
                "Download app.py",
                data=f.read(),
                file_name="app.py",
                mime="text/x-python",
            )
    except FileNotFoundError:
        st.caption("Note: `app.py` download works when the file is present on the server.")

    if Path(STORAGE_CSV).exists():
        with open(STORAGE_CSV, "rb") as f:
            st.download_button(
                "Download responses.csv",
                data=f.read(),
                file_name="responses.csv",
                mime="text/csv",
            )

st.write("### Student response form")

with st.form("response_form"):
    student_name = st.text_input("Your name (optional)")
    tone = st.selectbox(
        "Select the author's tone (choose one)", options=default_tone_options()
    )
    tone_evidence = st.text_area(
        "Give 1–2 short quotations or references from the passage that show this tone",
        height=80,
    )

    purpose = st.selectbox(
        "Select the author's purpose (choose one)", options=default_purpose_options()
    )
    purpose_evidence = st.text_area(
        "Give 1–2 short quotations or paraphrases that support the purpose",
        height=80,
    )

    style = st.selectbox(
        "Select the author's style (choose one)", options=default_style_options()
    )
    style_evidence = st.text_area(
        "Give 1–2 observations about word choice, sentence structure, or vocabulary that show this style",
        height=80,
    )

    self_comments = st.text_area(
        "Reflection (optional): How confident are you? What made this easy or difficult?",
        height=60,
    )

    submitted = st.form_submit_button("Submit response")

    if submitted:
        timestamp = datetime.utcnow().isoformat()
        row = [
            timestamp,
            student_name,
            passage_index,
            tone,
            tone_evidence,
            purpose,
            purpose_evidence,
            style,
            style_evidence,
            self_comments,
        ]
        save_response(row)
        st.success("Response saved. Your teacher can now see it in the summary section.")
        st.balloons()

st.write("---")
st.header("Teacher: Quick class summary")

if Path(STORAGE_CSV).exists():
    import pandas as pd

    df = pd.read_csv(STORAGE_CSV)
    st.write(f"Total responses: {len(df)}")
    st.dataframe(df.tail(20))

    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download all responses (CSV)",
        data=csv_bytes,
        file_name="responses.csv",
        mime="text/csv",
    )
else:
    st.info("No student responses yet. They will appear here after students submit the form.")

st.write("### How to use this app on GitHub / Streamlit Cloud")
st.markdown(
    """
1. Put **`app.py`** and **`passages.txt`** in the same GitHub repository.
2. Install Streamlit locally with: `pip install streamlit`
3. Run the app locally: `streamlit run app.py`
4. Or deploy on **Streamlit Cloud** and point it to your GitHub repo.
5. Edit `passages.txt` to add more passages — separate each passage with a line containing exactly `---`.
"""
)
