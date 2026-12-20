import os
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

SYSTEM_INSTRUCTIONS = """You are Atlas, a careful AI research assistant.
Important: You do not have live web-search access in this free configuration.
Do not claim that you searched the internet or checked current webpages.
Never invent citations, source URLs, quotations, statistics, or publication dates.
If the answer depends on current events or changing facts, clearly say that it needs
verification from up-to-date sources. If the user provides source text or URLs in
their question, analyze only what is actually provided and distinguish it from
your general knowledge.

Write a clear, structured report with:
1. Executive summary
2. Key findings (use headings and bullets)
3. Important context, evidence, dates and figures (only when known reliably)
4. Limitations or disagreements in available knowledge
5. Conclusion
6. Sources to consult (name reputable publications or institutions only when you
   are confident they exist; do not invent URLs).

Be factual. Distinguish verified established knowledge from estimates and uncertainty.
Do not provide professional medical, legal, or financial advice; explain when
expert advice is needed."""

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "api_configured": bool(os.getenv("GEMINI_API_KEY")),
        "provider": "Google Gemini"
    })

@app.post("/api/research")
def research():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    depth = data.get("depth", "standard")

    if len(question) < 8:
        return jsonify({"error": "Please enter a research question with a little more detail."}), 400
    if len(question) > 4000:
        return jsonify({"error": "Your question is too long. Please keep it under 4,000 characters."}), 400

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({
            "error": "The server is not connected to a Gemini API key yet. Add GEMINI_API_KEY in Render Environment settings."
        }), 503

    depth_instruction = {
        "quick": "Keep the report concise and focused.",
        "standard": "Provide a balanced, well-explained research report.",
        "deep": "Explore the topic thoroughly, explain important distinctions and competing interpretations, and include useful detail. Do not pretend to have performed live web research."
    }.get(depth, "Provide a balanced, well-explained research report.")

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTIONS + "\n\n" + depth_instruction,
                temperature=0.35,
                max_output_tokens=5000
            )
        )

        answer = response.text or "The research request completed but returned no text."
        return jsonify({
            "answer": answer,
            "sources": [],
            "research_mode": "AI knowledge (live web search is not enabled in the free configuration)"
        })

    except Exception as exc:
        app.logger.exception("Gemini research request failed")
        detail = str(exc).lower()

        if any(term in detail for term in ("429", "resource_exhausted", "quota", "rate limit")):
            return jsonify({
                "error": "The free Gemini usage limit has been reached. Wait until the limit resets, then try again. No payment is required."
            }), 429
        if any(term in detail for term in ("401", "403", "api key", "unauthorized", "permission denied")):
            return jsonify({
                "error": "Google rejected the Gemini API key. Check that GEMINI_API_KEY in Render matches the key from Google AI Studio."
            }), 401

        return jsonify({
            "error": "Gemini could not complete the request. Check the Render logs for details and confirm the selected model is available to your free-tier API key."
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
