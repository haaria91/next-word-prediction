import streamlit as st
import streamlit.components.v1 as components
import re
from collections import Counter
from nltk.util import ngrams

st.set_page_config(
    page_title="NextWord AI",
    page_icon="✦",
    layout="wide"
)

# ---------------- TRAINING DATA ----------------

sentences = [
    "I love machine learning",
    "I love natural language processing",
    "I love programming",
    "I love Python",
    "Machine learning is interesting",
    "Machine learning is useful",
    "Natural language processing is useful",
    "I am learning Python",
    "Python is easy to learn",
    "Python is a programming language",
    "Artificial intelligence is interesting",
    "I am studying machine learning",
    "Deep learning is powerful",
    "Python is easy",
    "I enjoy learning programming",
    "I love artificial intelligence",
    "Machine learning is powerful",
    "Learning Python is easy",
    "I am interested in AI",
    "Natural language processing is interesting"
]

words = []

for sentence in sentences:
    words.extend(re.findall(r"\b\w+\b", sentence.lower()))

unigrams = Counter(ngrams(words, 1))
bigrams = Counter(ngrams(words, 2))
trigrams = Counter(ngrams(words, 3))


# ---------------- PREDICTION ----------------

def predict_next_word(sentence):
    input_words = re.findall(r"\b\w+\b", sentence.lower())

    if not input_words:
        return [], "None"

    predictions = {}
    model_used = "Bigram"

    if len(input_words) >= 2:
        last_two = tuple(input_words[-2:])

        predictions = {
            gram[2]: count
            for gram, count in trigrams.items()
            if gram[:2] == last_two
        }

        if predictions:
            model_used = "Trigram"

    if not predictions:
        last_word = input_words[-1]

        predictions = {
            gram[1]: count
            for gram, count in bigrams.items()
            if gram[0] == last_word
        }

    total = sum(predictions.values())

    results = [
        (word, count, count / total * 100)
        for word, count in sorted(
            predictions.items(),
            key=lambda x: x[1],
            reverse=True
        )
    ]

    return results, model_used


# ---------------- SESSION STATE ----------------

if "sentence_input" not in st.session_state:
    st.session_state.sentence_input = ""

if "predictions" not in st.session_state:
    st.session_state.predictions = []

if "model_used" not in st.session_state:
    st.session_state.model_used = ""

if "scroll_results" not in st.session_state:
    st.session_state.scroll_results = False


def add_word(word):
    current = st.session_state.sentence_input.strip()
    st.session_state.sentence_input = (
        current + " " + word if current else word
    )
    st.session_state.predictions = []


def clear_all():
    st.session_state.sentence_input = ""
    st.session_state.predictions = []
    st.session_state.model_used = ""
    st.session_state.scroll_results = False


# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #f4f1fa;
    color: #282238;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1100px;
    padding-top: 1.5rem;
    padding-bottom: 1rem;
}

header, footer {
    visibility: hidden;
}

.hero {
    background: #ffffff;
    border: 1px solid #ded5ed;
    border-radius: 18px;
    padding: 25px 30px;
    margin-bottom: 22px;
}

.brand {
    color: #6743a7;
    font-size: 24px;
    font-weight: 800;
}

.hero h1 {
    color: #282238;
    font-size: 36px;
    font-weight: 800;
    margin: 20px 0 5px;
}

.hero p {
    color: #625a70;
    font-size: 15px;
}

h3 {
    color: #302642 !important;
}

.stTextArea textarea {
    background: #ffffff !important;
    color: #292238 !important;
    border: 1.5px solid #c9b9e2 !important;
    border-radius: 10px !important;
    font-size: 16px !important;
}

.stTextArea textarea::placeholder {
    color: #777080 !important;
}

.stButton button {
    background: #6946a9 !important;
    color: #ffffff !important;
    border: 1px solid #6946a9 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 43px;
}

.stButton button:hover {
    background: #503286 !important;
    color: white !important;
}

.stProgress > div > div > div > div {
    background: #7856b9;
}

.result-card {
    background: #ffffff;
    border: 1px solid #ded5ed;
    border-radius: 13px;
    padding: 17px;
    margin-bottom: 8px;
}

.word {
    color: #57358f;
    font-size: 23px;
    font-weight: 800;
}

.muted {
    color: #625a70;
    font-size: 13px;
}

.footer {
    text-align: center;
    color: #625a70;
    margin-top: 30px;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <div class="brand">✦ NextWord AI</div>
    <h1>Next Word Prediction</h1>
    <p>Discover possible next words using NLP and N-gram language models.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- INPUT SECTION ----------------

st.markdown("### Enter your sentence")

user_input = st.text_area(
    "Sentence",
    placeholder="Example: I love",
    height=115,
    label_visibility="collapsed",
    key="sentence_input"
)

c1, c2 = st.columns(2)

with c1:
    predict_clicked = st.button(
        "✦ Predict Next Words",
        use_container_width=True
    )

with c2:
    st.button(
        "Clear",
        on_click=clear_all,
        use_container_width=True
    )

st.caption("Select a suggested word to add it to your sentence and predict again.")


# ---------------- PREDICT ----------------

if predict_clicked:
    if not user_input.strip():
        st.warning("Please enter a sentence.")
        st.session_state.predictions = []
    else:
        results, model_used = predict_next_word(user_input)

        st.session_state.predictions = results
        st.session_state.model_used = model_used
        st.session_state.scroll_results = bool(results)


# ---------------- RESULTS ----------------

if st.session_state.predictions:

    st.markdown('<div id="prediction-results"></div>', unsafe_allow_html=True)

    st.success("Prediction completed! Your suggested next words are ready.")

    st.markdown("## Prediction Results")

    st.caption(
        f"Prediction method: {st.session_state.model_used}"
    )

    results = st.session_state.predictions

    cols = st.columns(3)

    for i, (word, count, probability) in enumerate(results):

        with cols[i % 3]:

            st.markdown(
                f"""
                <div class="result-card">
                    <div class="muted">OPTION {i+1}</div>
                    <div class="word">{word}</div>
                    <div class="muted">{probability:.1f}% relative probability</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.progress(probability / 100)

            st.button(
                f"+ Add {word}",
                key=f"add_{i}_{word}",
                use_container_width=True,
                on_click=add_word,
                args=(word,)
            )

    if st.session_state.scroll_results:
        components.html("""
        <script>
        setTimeout(function() {
            const target = window.parent.document.getElementById(
                'prediction-results'
            );
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        }, 300);
        </script>
        """, height=0)

        st.session_state.scroll_results = False

elif predict_clicked and user_input.strip():
    st.warning("No matching next word found. Try another sentence.")


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    NextWord AI | NLP Mini Project | Python & NLTK
</div>
""", unsafe_allow_html=True)