# Production-Ready AI Agents: Official Code Repository

This is the official code repository for the book **"Production-Ready AI Agents: A Developer's Guide to Building Scalable, Reliable, and Observable AI Agents with LangGraph"** by Igor Bobriakov.

This repository contains the complete source code for the "AI Codebase Analyst" agent, built step-by-step throughout the book.

## 📖 About the Book

This is not another book of AI demos. This is a playbook for building professional, production-grade AI systems. Inside, you will master the "Three Pillars" of modern AI engineering as you build a complete AI agent from scratch using the official, production-ready LangGraph framework.

You will learn how to architect for:
*   **Observability:** Gain "glass box" visibility into your agent's reasoning with end-to-end tracing.
*   **Reliability:** Enforce structured outputs with Pydantic and ground your agent in facts with RAG.
*   **Security & Scalability:** Harden your agent against attacks, manage cost and performance, and deploy it to the cloud.

**[➡️ Get Your Copy of the Book Here](https://www.amazon.com/dp/B0G43PPDSP)**

---

## 🚀 Quick Start: Running the Final Project

Follow these steps to get the final, deployed version of the AI Codebase Analyst running on your local machine.

### 1. Clone the Repository
```
git clone https://github.com/ai-builders-group/book-production-ready-ai-agents.git
cd book-production-ready-ai-agents
```

### 2. Set Up the Python Environment
It is a critical best practice to use a virtual environment to isolate project dependencies.
```
# Create the virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
All required libraries are listed in `requirements.txt`.
```
pip install -r requirements.txt
```

### 4. Configure API Keys
The application requires API keys for OpenRouter and LangSmith.

1.  Make a copy of the template file:
```cp .env.template .env```
2.  Open the new `.env` file in your editor.
3.  Add your actual API keys from [OpenRouter](https://openrouter.ai/keys) and [LangSmith](https://smith.langchain.com/settings).

### 5. Run the Application
The final application is an interactive chat interface built with Chainlit.
```chainlit run app.py -w```

Open your browser to `http://localhost:8000` to start interacting with your AI Codebase Analyst!

---

## 🗺️ Navigating the Code: Chapter by Chapter

This repository is tagged to match the book's chapters, allowing you to check out the exact state of the code at the end of each chapter.

*   The `main` branch contains the final, completed code from the end of the book.
*   To see the code as it was at the end of Chapter 5, for example, you can use the command:
```git checkout ch05```
*   To return to the final version, simply check out the main branch:
```git checkout main```
---

## 💬 Community & Support

*   **Have questions or want to share what you've built?** Join our free AI Builders HQ community at [hq.aibuildersgroup.ai](https://hq.aibuildersgroup.ai).
*   **Found a bug or have a suggestion for the code?** Please open an issue on this GitHub repository.

## License
This project is licensed under the MIT License.
