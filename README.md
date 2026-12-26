# PackAssist AI – Product & Customer Support Chatbot

PackAssist AI is an AI-powered product and customer support chatbot built using Python, Streamlit, and Ollama. It helps users get answers to common food packaging product and customer service questions.

The project uses FAQ-based information retrieval combined with a locally running Large Language Model (LLM) to generate relevant responses while reducing unsupported answers.

## Features

- Answers common food packaging and customer support questions.
- Retrieves relevant information from a custom FAQ knowledge base.
- Uses Ollama with the Llama 3.2 (1B) model for response generation.
- Handles questions about product customization, samples, delivery, order tracking, and more.
- Avoids providing unverified prices, policies, or product information.
- Includes suggested questions and an interactive chat interface.

## Technologies Used

- Python
- Streamlit
- Ollama
- Llama 3.2 (1B)
- Requests
- JSON
- Similarity-based FAQ retrieval

## How It Works

1. The user enters a question through the Streamlit chat interface.
2. The application compares the question with the FAQ knowledge base.
3. Relevant FAQ information is retrieved using text similarity.
4. A matching FAQ answer is returned directly when appropriate.
5. For other relevant questions, the retrieved information is passed to the local LLM to generate a response.
6. If sufficient information is unavailable, the chatbot provides a safe fallback response.

## Project Structure

```text
PackAssist-AI/
│
├── app.py
├── faqs.json
├── requirements.txt
└── README.md
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PackAssist-AI
```

**2. Create and activate a virtual environment**

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Install Ollama and download the model**

```bash
ollama pull llama3.2:1b
```

**5. Run the application**

```bash
python -m streamlit run app.py
```

## Testing

The chatbot was tested with questions covering:

- Product information
- Custom packaging and logo printing
- Order quantities and pricing enquiries
- Sample requests
- Delivery and order tracking
- Out-of-scope questions

The tests focused on response relevance and avoiding unsupported information.

## Future Improvements

- Expand the FAQ knowledge base.
- Add multilingual support.
- Integrate verified product catalog information.
- Improve question retrieval using semantic search.
- Add conversation history and feedback features.

## Author

Fathimath Zuhara P M
MCA Graduate | Python | Data Science | AI/ML