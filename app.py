
import json
from pathlib import Path

import requests
import streamlit as st
from difflib import SequenceMatcher

# Page settings
st.set_page_config(
    page_title="PackAssist AI",
    page_icon="📦",
    layout="centered"
)

# Ollama local AI model
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"

# Load FAQ knowledge base
FAQ_FILE = Path(__file__).parent / "faqs.json"

with open(FAQ_FILE, "r", encoding="utf-8") as file:
    faqs = json.load(file)


def retrieve_faqs(user_question, top_k=3):
    """Find relevant FAQs using questions and alternative questions."""

    question = user_question.lower().strip()
    scored_faqs = []

    for faq in faqs:
        possible_questions = [faq["question"]]

        possible_questions.extend(
            faq.get("alternate_questions", [])
        )

        best_score = max(
            SequenceMatcher(
                None,
                question,
                faq_question.lower()
            ).ratio()
            for faq_question in possible_questions
        )

        scored_faqs.append((best_score, faq))

    scored_faqs.sort(key=lambda item: item[0], reverse=True)

    if scored_faqs and scored_faqs[0][0] >= 0.30:
        return [
            faq for score, faq in scored_faqs[:top_k]
            if score >= 0.30
        ]

    return []



def generate_answer(user_question):
    """Generate an answer using the most relevant FAQs."""

    relevant_faqs = retrieve_faqs(user_question)

    if not relevant_faqs:
        return (
            "I couldn't find a relevant answer in my FAQ "
            "knowledge base. Please contact the sales team "
            "to confirm."
        )

    # Return the original FAQ answer for a very close match.

    possible_questions = [
        relevant_faqs[0]["question"]
]

    possible_questions.extend(
        relevant_faqs[0].get("alternate_questions", [])
)
    best_match_score = max(
    SequenceMatcher(
        None,
        user_question.lower().strip(),
        faq_question.lower().strip()
    ).ratio()
    for faq_question in possible_questions
)

    if best_match_score >= 0.75:
        return relevant_faqs[0]["answer"]
    
    faq_context = "\n\n".join(
        f"Question: {faq['question']}\nAnswer: {faq['answer']}"
        for faq in relevant_faqs
    )

    system_prompt = f"""
You are PackAssist AI, a packaging customer-support assistant.

Use only the relevant FAQ entries below to answer the customer.

RELEVANT FAQ ENTRIES:
{faq_context}

Rules:
- Use only facts explicitly supported by these FAQ entries.
- You may rephrase the FAQ answers, but do not add new company facts.
- Do not invent products, services, prices, quantities, or policies.
- Do not promise quotes, discounts, or delivery dates.
- If the entries do not answer the question, say:
  "I don't have confirmed information about that.
  Please contact the sales team to confirm."
- Never invent contact details or website instructions.
- Keep your answer concise and professional.
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_question}
                ],
                "stream": False,
                "options": {"temperature": 0.1}
            },
            timeout=120
        )

        response.raise_for_status()
        return response.json()["message"]["content"]

    except requests.exceptions.ConnectionError:
        return (
            "I can't connect to the local AI model. "
            "Please make sure Ollama is running."
        )

    except requests.exceptions.Timeout:
        return "The AI model took too long to respond. Please try again."

    except requests.exceptions.RequestException:
        return "Sorry, I couldn't generate an answer right now."


# PACKASSIST AI - CHAT INTERFACE

st.markdown("""
<style>

/* Full-screen application */
.stApp {
    background: #F4F7FA !important;
}

[data-testid="stAppViewContainer"] {
    height: 100vh;
    overflow: hidden;
}

/* Compact main layout */
.main .block-container {
    max-width: 1000px;
    height: calc(100vh - 105px);
    padding-top: 12px;
    padding-bottom: 10px;
    overflow-y: auto;
}

/* Make all normal text readable */
.main p,
.main li,
.main [data-testid="stMarkdownContainer"] p {
    color: #263445 !important;
}

/* Header */
.main-header {
    background: linear-gradient(120deg, #102B46, #176B68);
    padding: 20px 26px;
    border-radius: 14px;
    margin-bottom: 14px;
}

.main-header h1 {
    color: #FFFFFF !important;
    font-size: 27px;
    margin: 0;
}

.main-header p {
    color: #E5F1F2 !important;
    font-size: 14px;
    margin: 6px 0 0 0;
}

/* Status */
.status {
    color: #16845B !important;
    font-weight: 600;
    margin: 5px 0 !important;
}

/* Intro text */
.intro-text {
    color: #263445 !important;
    font-size: 14px;
    margin: 5px 0 12px 0;
}

/* Chat cards */
div[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid #E0E7EF;
    border-radius: 12px;
    padding: 10px 14px;
    margin-bottom: 8px;
}

div[data-testid="stChatMessage"] p {
    color: #263445 !important;
    font-size: 14px;
}

/* Chat input */
div[data-testid="stChatInput"] {
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 12px !important;
}

div[data-testid="stChatInput"] textarea {
    color: #263445 !important;
    -webkit-text-fill-color: #263445 !important;
    caret-color: #176B68 !important;
    background-color: #FFFFFF !important;
    font-size: 15px !important;
    opacity: 1 !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #718096 !important;
    -webkit-text-fill-color: #718096 !important;
    opacity: 1 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #102B46 !important;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

section[data-testid="stSidebar"] button {
    background: #1A3B56;
    border: 1px solid #426078;
    border-radius: 9px;
}

section[data-testid="stSidebar"] button:hover {
    background: #176B68;
}

</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## 📦 PackAssist AI")
    st.caption("Customer Support Assistant")

    st.markdown("---")
    st.markdown("### Suggested questions")

    sample_questions = [
        "What products do you offer?",
        "Can I customize packaging with my logo?",
        "Can I request a product sample?",
        "What is the minimum order quantity?",
        "How long does delivery take?"
    ]

    for question in sample_questions:
        if st.button(question, use_container_width=True):
            st.session_state.selected_question = question

    st.markdown("---")

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Welcome to PackAssist AI! "
                    "How can I help you today?"
                )
            }
        ]
        st.rerun()

    st.caption("Powered by Ollama • Llama 3.2")

# Main header
st.markdown("""
<div class="main-header">
    <h1>📦 PackAssist AI</h1>
    <p>Your intelligent packaging product and customer support assistant.</p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    '<p class="status">● AI Assistant</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="intro-text">Ask about packaging products, '
    'customization, samples, orders and customer support.</div>',
    unsafe_allow_html=True
)

# Initialize conversation
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! Welcome to PackAssist AI. \n\n"
                "I'm here to help you with packaging products "
                "and customer support. What would you like to know?"
            )
        }
    ]

# Display conversation
for message in st.session_state.messages:
    with st.chat_message(
        message["role"],
        avatar="📦" if message["role"] == "assistant" else "👤"
    ):
        st.markdown(message["content"])

# Handle suggested question or typed question
user_question = None

if "selected_question" in st.session_state:
    user_question = st.session_state.pop("selected_question")

typed_question = st.chat_input(
    "Type your message here..."
)

if typed_question:
    user_question = typed_question

# Generate response
if user_question:
    st.session_state.messages.append(
        {"role": "user", "content": user_question}
    )

    with st.chat_message("user", avatar="👤"):
        st.markdown(user_question)

    with st.chat_message("assistant", avatar="📦"):
        with st.spinner("PackAssist AI is preparing your answer..."):
            answer = generate_answer(user_question)

        st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
