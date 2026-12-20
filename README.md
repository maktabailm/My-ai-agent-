# Atlas — AI Research Workspace

A responsive AI research web app built with Flask and the OpenAI Responses API. It can search the live web, prepare structured research reports, show source links, and export reports as Markdown.

## Features
- Responsive dark research dashboard
- Quick, balanced, and deep research modes
- Live web search through the Responses API
- Source links and inline citations in the report
- Copy report and download as Markdown
- API key stays on the server (never enter it in frontend code)

## Run locally
1. Install Python 3.10 or newer.
2. Clone this repository.
3. Install packages: `pip install -r requirements.txt`
4. Set your API key as an environment variable named `OPENAI_API_KEY`.
5. Optional: set `OPENAI_MODEL` to a model available in your API account. The default is `gpt-6.3-astra`.
6. Start the app: `python app.py`
7. Open `http://localhost:5000`.

Never commit your API key to GitHub or put it in JavaScript, HTML, or CSS.

## Deploy on Render
1. Create a new **Web Service** at https://render.com and connect this GitHub repository.
2. Choose the Python runtime. Render detects the included Procfile; if it asks for commands, use:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app --workers 2 --threads 4 --timeout 180`
3. In the service's **Environment** settings, add `OPENAI_API_KEY` with your secret API key.
4. Optional: add `OPENAI_MODEL` if you want a different model that your API account supports.
5. Deploy. Your live app URL will be shown by Render.

## Important
- GitHub stores the source code; it does not run this Python backend.
- A separate backend host such as Render is required.
- OpenAI API usage is billed separately from a ChatGPT subscription. Check API billing and model access before using the research feature.
- Do not expose your API key in a public repository.
