import os
from flask import Flask, jsonify, render_template, request
from openai import OpenAI

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

SYSTEM_INSTRUCTIONS = """You are Atlas, a careful AI research assistant.
Research the user's question using web search when useful. Prefer primary and authoritative sources.
Write a clear, structured report with:
1. Executive summary
2. Key findings (use headings and bullets)
3. Important context, evidence, dates and figures
4. Limitations or disagreements in available evidence
5. Conclusion
6. Sources
Be factual. Never invent sources, quotations, statistics, or URLs. Distinguish verified facts from estimates and uncertainty.
Use inline citations supplied by web search. If the topic is not time-sensitive, still explain the date/context of important claims.
Do not provide professional medical, legal, or financial advice; explain when expert advice is needed."""

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"status": "ok", "api_configured": bool(os.getenv("OPENAI_API_KEY"))})

@app.post("/api/research")
def research():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    depth = data.get("depth", "standard")
    if len(question) < 8:
        return jsonify({"error": "Please enter a research question with a little more detail."}), 400
    if len(question) > 4000:
        return jsonify({"error": "Your question is too long. Please keep it under 4,000 characters."}), 400
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return jsonify({"error": "The server is not connected to an OpenAI API key yet. Add OPENAI_API_KEY in your hosting provider's Environment Variables."}), 503

    depth_instruction = {
        "quick": "Keep the report concise and focused. Use a small number of high-quality sources.",
        "standard": "Provide a balanced, well-supported research report with several useful sources.",
        "deep": "Investigate the question in depth. Compare multiple credible sources, explain disagreements, and include useful detail."
    }.get(depth, "Provide a balanced, well-supported research report.")

    try:
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-6.3-astra"),
            instructions=SYSTEM_INSTRUCTIONS + "\n" + depth_instruction,
            tools=[{"type": "web_search", "search_context_size": "medium"}],
            input=question,
            max_output_tokens=5000
        )
        answer = response.output_text or "The research request completed but returned no text."
        sources = []
        seen = set()
        for item in response.output:
            if getattr(item, "type", None) != "message":
                continue
            for part in getattr(item, "content", []):
                for annotation in getattr(part, "annotations", []) or []:
                    citation = getattr(annotation, "url_citation", None)
                    if citation:
                        url = getattr(citation, "url", "")
                        if url and url not in seen:
                            seen.add(url)
                            sources.append({
                                "title": getattr(citation, "title", "") or url,
                                "url": url
                            })
        return jsonify({"answer": answer, "sources": sources})
    except Exception as exc:
        app.logger.exception("Research request failed")
        message = str(exc)
        if "authentication" in message.lower() or "api key" in message.lower():
            message = "The API key was rejected. Check the OPENAI_API_KEY environment variable."
        else:
            message = "The research request failed. Check the server logs and API account/model access, then try again."
        return jsonify({"error": message}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
