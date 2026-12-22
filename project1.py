
import streamlit as st
import sqlite3
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Database setup
conn = sqlite3.connect("history.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    answer TEXT
)
""")

st.title("Smart AI Document Assistant")
st.write("Upload a PDF and ask questions about it.")

uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])

if uploaded_file:
    reader = PdfReader(uploaded_file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    # Split document into chunks
    chunks = [
        text[i:i+500]
        for i in range(0, len(text), 400)
        if text[i:i+500].strip()
    ]

    st.success("Document uploaded successfully!")

    question = st.text_input("Ask a question")

    if st.button("Find Answer") and question.strip():

        if not chunks:
            st.error("No readable text found in this PDF.")
        else:
            vectorizer = TfidfVectorizer()
            vectors = vectorizer.fit_transform(chunks + [question])

            scores = cosine_similarity(
                vectors[-1],
                vectors[:-1]
            ).flatten()

            best_index = scores.argmax()

            if scores[best_index] == 0:
                answer = "No relevant information found in the document."
            else:
                answer = chunks[best_index]

            st.subheader("Relevant Answer")
            st.write(answer)

            conn.execute(
                "INSERT INTO questions (question, answer) VALUES (?, ?)",
                (question, answer)
            )
            conn.commit()

# Display previous questions
st.subheader("Question History")

history = conn.execute(
    "SELECT question, answer FROM questions ORDER BY id DESC LIMIT 10"
).fetchall()

for q, a in history:
    with st.expander(q):
        st.write(a)
