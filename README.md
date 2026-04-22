# 🤖 OnboardAI — Claude-Powered Client Onboarding Assistant

A full-stack AI web application that uses the Anthropic Claude API to help businesses streamline client onboarding, identify automation opportunities, and generate structured reports.

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-green?style=flat-square&logo=flask)
![Claude](https://img.shields.io/badge/Powered%20by-Claude%20Sonnet-orange?style=flat-square)
![Anthropic](https://img.shields.io/badge/Anthropic-API-black?style=flat-square)

---

## Features

| Feature | Description |
|---|---|
| 💬 **Chat Interface** | Full conversation history with Claude — ask anything about onboarding, tools, or processes |
| 📄 **Document Analysis** | Upload .txt, .md, .csv, or .json files — Claude reads and answers questions about them |
| 📋 **Report Generator** | Fill in client details → Claude generates a structured onboarding report with roadmap |
| ⚡ **Automation Ideas** | Describe any business → Claude identifies the top 5 automation opportunities with tools and time saved |

---

## Tech Stack

- **Backend:** Python 3, Flask
- **AI:** Anthropic Claude Sonnet (`claude-sonnet-4-20250514`)
- **Frontend:** Vanilla JS, HTML5, CSS3 — no framework needed
- **Key library:** `anthropic` Python SDK

---

## Getting Started

### Prerequisites
- Python 3.8+
- An [Anthropic API key](https://console.anthropic.com/)

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/onboardai.git
cd onboardai

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY=your_api_key_here   # Mac/Linux
set ANTHROPIC_API_KEY=your_api_key_here      # Windows

# Run the app
python app.py
```

Open your browser at: **http://localhost:5052**

---

## Usage

### Chat
Ask Claude anything about client onboarding, tools (Slack, Airtable, Railway), or automation processes. Full conversation history is maintained across the session.

### Document Analysis
Upload a `.txt`, `.md`, `.csv`, or `.json` file. Claude will summarise it and allow you to ask questions about its contents in the chat.

### Report Generator
Enter client details (business name, industry, team size, pain points, goals) and Claude generates a structured onboarding report with:
- Executive Summary
- Current State Assessment
- Top 3 Automation Opportunities
- 3-Phase Onboarding Roadmap
- Next Steps

### Automation Ideas
Describe any business in plain language. Claude returns 5 specific automation opportunities with:
- Problem being solved
- Recommended solution
- Tools to use (Slack, Airtable, Railway, Claude API, etc.)
- Impact/effort rating
- Estimated time saved per week

---

## Project Structure

```
onboardai/
├── app.py                  # Flask backend + Anthropic API integration
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Full frontend (single-file)
└── README.md
```

---

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/chat` | POST | Send message, get Claude reply with conversation history |
| `/api/upload-doc` | POST | Upload and analyse a document |
| `/api/generate-report` | POST | Generate structured onboarding report |
| `/api/automation-ideas` | POST | Get top 5 automation ideas for a business |

---

## Learning Outcomes

This project demonstrates:
- Integrating the Anthropic Claude API into a real web application
- Managing multi-turn conversation history with the Claude SDK
- Prompt engineering for structured JSON outputs and professional reports
- Document ingestion and context injection into LLM prompts
- Building production-grade AI-powered tools with Flask

---

## Author

**Andres Vargas**  
Master of Information Technology — ICMS, Sydney (2026)  
Specialization: Cybersecurity & Data Visualization

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?style=flat-square&logo=linkedin)](https://linkedin.com/in/andres-vargas)
[![GitHub](https://img.shields.io/badge/GitHub-Profile-black?style=flat-square&logo=github)](https://github.com/YOUR_USERNAME)
