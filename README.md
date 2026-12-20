# Atlas — AI Research Workspace

A responsive AI research web app built with Flask and Google's Gemini API.

## Features
- Responsive dark research dashboard
- Quick, balanced, and deep research modes
- AI-generated structured research reports
- Copy report and download as Markdown
- API key stays on the server (never enter it in frontend code)

## Important free-tier limitation
This version uses Gemini text generation without Google Search grounding so it does not intentionally invoke a separately billed search tool. It can explain topics from the model's knowledge, but it does **not** perform live web searches or provide verified live-web citations. For recent or changing facts, verify with current primary sources.

Google's free API tier has usage and rate limits, and availability can vary by model, account, and region. Google may change these limits. Review the official pricing page before relying on the service:
https://ai.google.dev/gemini-api/docs/pricing

## Run locally
1. Install Python 3.10 or newer.
2. Clone this repository.
3. Install packages: `pip install -r requirements.txt`
4. Create a Gemini API key at https://aistudio.google.com/apikey
5. Set an environment variable named `GEMINI_API_KEY` to that key.
6. Optional: set `GEMINI_MODEL` to a model available to your free-tier account. The default is `gemini-3.8-flash`.
7. Start the app: `python app.py`
8. Open `http://localhost:5000`.

Never commit your API key to GitHub or put it in JavaScript, HTML, or CSS.

## Deploy on Render
1. Connect this GitHub repository to your existing Render Web Service.
2. Keep the build command: `pip install -r requirements.txt`
3. Keep the start command: `gunicorn app:app --workers 2 --threads 4 --timeout 180`
4. In the service's **Environment** settings, add:
   - Key: `GEMINI_API_KEY`
   - Value: your secret key from Google AI Studio
5. Optional: add `GEMINI_MODEL` with a model available to your account.
6. Remove the old `OPENAI_API_KEY` and `OPENAI_MODEL` environment variables from Render after the Gemini version is deployed.
7. Save changes and deploy.

## Health check
Open `/health` on your deployed website. A healthy configuration returns `"status":"ok"` and `"api_configured":true`.

## Hosting note
GitHub stores the source code; Render runs the Flask backend. Render's free hosting may have sleep, usage, or availability limits separate from Gemini's API limits.
