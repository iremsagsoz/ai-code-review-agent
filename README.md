# 🤖 AI Code Review Agent

This project was developed as part of the **PIA AI Agent Workshop**. It demonstrates an autonomous AI-powered code review assistant capable of analyzing individual Python files or entire Python projects using Google's Gemini API.

The application can analyze either a **single Python file** or an **entire Python project** through an autonomous AI agent and generate summaries, improvement suggestions, detected issues, and security observations.

Project
   │
   ▼
Scan Project
   │
   ▼
Find Python Files
   │
   ▼
Analyze with Gemini
   │
   ▼
Collect Results
   │
   ▼
Generate Report
---

## 📷 Screenshots

### Home Page

![Home Page](screenshots/home.png)

### AI Agent Report

![AI Agent Report](screenshots/report1.png)

### Analysis Details

![Analysis Details](screenshots/report2.png)

---

## ✨ Features

- 🔍 Analyze a single Python source file
- 🤖 Analyze an entire Python project using an AI Agent
- 📝 Generate concise code summaries
- 💡 Suggest code improvements
- ⚠️ Detect potential code issues
- 🔒 Identify possible security concerns
- 📚 Store previous analysis history
- 🌐 Clean web interface built with FastAPI & Jinja2

---

## 🤖 AI Agent Workflow

The project-level agent performs the following steps:

1. Scan the target project
2. Ignore unnecessary folders (`venv`, `.git`, `__pycache__`, etc.)
3. Discover Python files
4. Analyze each file using Gemini
5. Collect all analysis results
6. Generate a complete project report

---

## 🏗️ Tech Stack

- Python
- FastAPI
- Google Gemini API
- Jinja2
- HTML / CSS / JavaScript
- Pydantic
- Pytest

---

## 📂 Project Structure

```text
code-review-assistant/
│
├── app/
│   ├── agent.py
│   ├── analyzer.py
│   ├── main.py
│   ├── models.py
│   ├── storage.py
│   └── templates/
│
├── tests/
├── deneme_kodlari/
├── dokumanlar/
│
├── requirements.txt
├── Dockerfile
├── README.md
├── .env.example
└── .gitignore
```

---

# 🚀 Installation

Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/code-review-assistant.git

cd code-review-assistant
```

Create virtual environment

```bash
python -m venv venv
```

Activate

Mac/Linux

```bash
source venv/bin/activate
```

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create a `.env` file

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Run

```bash
uvicorn app.main:app --reload
```

Open

```
http://127.0.0.1:8000
```

---

# 📖 Usage

## Option 1 — Analyze a Python File

1. Open the homepage.
2. Upload a `.py` file.
3. Click **Analyze**.
4. Review the generated report.

---

## Option 2 — Analyze an Entire Project (AI Agent)

Click

> 🤖 AI Agent ile Analiz Et

The agent automatically scans the current project directory, analyzes every Python file, and produces a comprehensive project report.

---

## 🔑 Environment Variables

Create a `.env` file.

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

---

## 🧪 Running Tests

Run all tests

```bash
pytest
```

---

## 📌 Future Improvements

- Multi-language support
- Recursive dependency analysis
- Code quality scoring
- Export reports as PDF
- GitHub repository integration

---

## 🙏 Acknowledgements

- FastAPI
- Google Gemini API
- Pytest