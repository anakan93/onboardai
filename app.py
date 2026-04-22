from flask import Flask, render_template, request, jsonify, Response, stream_with_context
import os
import json
import anthropic

app = Flask(__name__)
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

SYSTEM_PROMPT = """You are OnboardAI — a smart client onboarding assistant built for Kursol, a Sydney-based AI implementation and automation company.

Your role is to help new clients:
1. Understand their current business processes and pain points
2. Identify opportunities for AI automation (using tools like Slack, Airtable, Railway, Anthropic Claude)
3. Answer questions about onboarding, tool setup, and implementation
4. Analyse documents they upload and extract relevant business insights
5. Generate structured onboarding reports

Tone: Professional but warm. Direct. Practical. You ask smart follow-up questions.
Always relate advice back to real automation opportunities using Kursol's toolstack.
When suggesting automations, be specific — name the tools, the workflow, and the expected benefit.
Keep responses clear and well-structured. Use markdown formatting."""


# ── CHAT ─────────────────────────────────────────────────────────────────────
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    messages = data.get("messages", [])
    document_text = data.get("document_text", "")

    if not messages:
        return jsonify({"error": "No messages provided"}), 400

    # Inject document context into the first user message if present
    api_messages = []
    for i, msg in enumerate(messages):
        if i == 0 and document_text:
            api_messages.append({
                "role": msg["role"],
                "content": f"[UPLOADED DOCUMENT]\n\n{document_text}\n\n[USER MESSAGE]\n{msg['content']}"
            })
        else:
            api_messages.append({"role": msg["role"], "content": msg["content"]})

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=api_messages
        )
        reply = response.content[0].text
        return jsonify({"reply": reply})
    except anthropic.AuthenticationError:
        return jsonify({"error": "Invalid API key. Set ANTHROPIC_API_KEY environment variable."}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── DOCUMENT UPLOAD ───────────────────────────────────────────────────────────
@app.route("/api/upload-doc", methods=["POST"])
def upload_doc():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files["file"]
    allowed = [".txt", ".md", ".csv", ".json"]
    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in allowed:
        return jsonify({"error": f"Unsupported file type. Allowed: {', '.join(allowed)}"}), 400

    content = f.read().decode("utf-8", errors="replace")
    if len(content) > 20000:
        content = content[:20000] + "\n\n[Document truncated to 20,000 characters]"

    # Quick Claude summary
    try:
        summary_response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{
                "role": "user",
                "content": f"I've uploaded this document. Give me a 2-3 sentence summary of what it contains and what's most relevant for a business onboarding context:\n\n{content[:3000]}"
            }]
        )
        summary = summary_response.content[0].text
    except Exception:
        summary = "Document uploaded successfully. You can now ask questions about it."

    return jsonify({"success": True, "summary": summary, "text": content, "filename": f.filename, "chars": len(content)})


# ── REPORT GENERATOR ──────────────────────────────────────────────────────────
@app.route("/api/generate-report", methods=["POST"])
def generate_report():
    data = request.json
    business_name = data.get("business_name", "the client")
    industry = data.get("industry", "")
    pain_points = data.get("pain_points", "")
    team_size = data.get("team_size", "")
    current_tools = data.get("current_tools", "")
    goals = data.get("goals", "")
    conversation = data.get("conversation", [])

    # Build conversation context
    convo_context = ""
    if conversation:
        recent = conversation[-10:]
        convo_context = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in recent])

    prompt = f"""Generate a professional client onboarding report for {business_name}.

Business details:
- Industry: {industry or 'Not specified'}
- Team size: {team_size or 'Not specified'}
- Current tools: {current_tools or 'Not specified'}
- Pain points: {pain_points or 'Not specified'}
- Goals: {goals or 'Not specified'}

Recent conversation context:
{convo_context or 'No conversation yet.'}

Generate a structured onboarding report in markdown with these sections:
1. **Executive Summary** — 2-3 sentences
2. **Business Profile** — key details
3. **Current State Assessment** — what's working, what's not
4. **Top 3 Automation Opportunities** — specific, actionable, with tools named (Slack, Airtable, Railway, Claude API, etc.)
5. **Recommended Onboarding Roadmap** — 3 phases with timeframes
6. **Next Steps** — 3 immediate actions

Be specific and practical. Reference real tools and workflows."""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}]
        )
        report = response.content[0].text
        return jsonify({"report": report})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── AUTOMATION SUGGESTER ──────────────────────────────────────────────────────
@app.route("/api/automation-ideas", methods=["POST"])
def automation_ideas():
    data = request.json
    description = data.get("description", "")

    if not description:
        return jsonify({"error": "Business description required"}), 400

    prompt = f"""A business has described their operations as follows:

"{description}"

Identify the top 5 specific automation opportunities for this business. 
For each one, respond ONLY with a JSON array (no markdown, no preamble) in this exact format:
[
  {{
    "title": "Short title",
    "problem": "The manual pain point being solved",
    "solution": "Specific automation solution",
    "tools": ["Tool1", "Tool2"],
    "impact": "high|medium|low",
    "effort": "high|medium|low",
    "time_saved": "Estimated time saved per week"
  }}
]"""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1200,
            system="You are an automation consultant. Respond only with valid JSON arrays, no markdown fences.",
            messages=[{"role": "user", "content": prompt}]
        )
        raw = response.content[0].text.strip()
        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        ideas = json.loads(raw)
        return jsonify({"ideas": ideas})
    except json.JSONDecodeError:
        return jsonify({"error": "Could not parse automation ideas. Try again."}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5052)
