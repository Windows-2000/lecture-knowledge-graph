# YouTube & Lecture Knowledge-Graph Agent

***Turn YouTube videos and lecture content into structured knowledge graphs.***

This Python application processes YouTube videos and lecture material, uses Google Gemini to identify key concepts, entities, and relationships, and generates an interactive knowledge graph for visual exploration.

---

## How It Works:
1. **Collects Source Material:** It ingests YouTube video content/transcripts and lecture inputs for processing.
2. **Extracts Concepts & Links:** It identifies core topics, entities, and how ideas connect across the material.
3. **Structures the Graph:** Google Gemini organizes the extracted information into nodes and relationships (edges) in a structured format.
4. **Renders the Knowledge Graph:** The application builds an interactive graph view so you can explore topics and connections visually.

---

## Demo & Live Preview
- **Live App:** *(Add Netlify deployment URL here)*
- **Demo Video:** *(Add YouTube walkthrough link here, if available)*

---

## System Architecture

```text
[YouTube Video / Lecture Input]
              │
              ▼
[Content Ingestion & Prep] ──► Extracts/prepares transcript and lecture text
              │
              ▼
[Intelligence Layer] ────────► Google AI Studio (Gemini API)
              │                 • Identifies key concepts & entities
              │                 • Maps relationships between topics
              │                 • Outputs structured graph data
              ▼
[Graph & Web Layer] ─────────► Renders interactive nodes and edges
              │                 
              ▼
[Deployment] ────────────────► Hosted on Netlify
```

## Key Features & Engineering Design Decisions
- Concept & Relationship Extraction: Converts raw lecture and video explanations into structured nodes and connections rather than plain text summaries.

- Gemini AI Integration: Uses Google Gemini (GEMINI_API_KEY) to parse lecture material and map relationships between concepts.

- Interactive Graph Exploration: Presents connected topics visually so learners can trace how ideas relate across a lecture or video.

- Web Deployment: Configured for hosting on Netlify for straightforward sharing and browser access.

## Tech Stack
- Language: Python 3.14

- AI Model: Google Gemini API

- Hosting / Deployment: Netlify

- Version Control: Git & GitHub

## Project Structure

```text
lecture-knowledge-graph/
├── .env.example        # Template for required environment variables
├── .gitignore          # Excludes .env, .venv, __pycache__, and local build artifacts
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
└── ...                 # Application source code, graph logic, and frontend/static files
```

## Local Setup & Installation

**1. Clone the repository** 
```bash
git clone [https://github.com/windows-2000/lecture-knowledge-graph.git](https://github.com/windows-2000/lecture-knowledge-graph.git)
cd lecture-knowledge-graph
```
**2. Create and activate a virtual environment**
```bash
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows (Command Prompt):
.venv\Scripts\activate.bat
```
**3.Install dependencies**
```bash
pip install -r requirements.txt
```
**4.Configure environment variables**
Copy the example environment file and add your credentials:
```bash
cp .env.example .env
```
Open .env and without quotes, fill in your values.
```env
GEMINI_API_KEY=YourGoogleAIStudioApiKey
```
**5. Run the project locally**
```bash
python extractor.py "youtube.com/watch?v=VideoURLHereQuoted"
python synthesizer.py "YT link here; you can put as many links as you want as argument variables, as long as they're individually quoted"
python build_wiki.py
python -m http.server 8000
```
Whilst the local server is activated, on your browser, open `localhost:8000`.

## Netlify Deployment
To deploy this project on Netlify:

- Push your changes to GitHub (windows-2000/lecture-knowledge-graph).

- Import the repository into Netlify.

- Go to Site configuration → Environment variables and add GEMINI_API_KEY (plus any other required environment variables).

- Set your Build command and Publish directory in Netlify's build settings, then deploy.

## Known Limitations
- Transcript & Input Quality: Graph accuracy depends on clear audio/transcripts or well-structured lecture text; noisy captions or missing context can produce incomplete links.

- LLM Extraction Variability: Model-generated concept labels and edge relationships may occasionally group broad topics or miss subtle distinctions and require review. 

- Large Lectures: Long videos or multi-part lectures can hit token or processing limits unless split or chunked.

- As this is a free model of Gemini, it is very possible for errors 503 and 429 to occur. Wait for a few minutes to try again.

## What I Learned
- Prompting for Structured Graph Data: Guiding an LLM to return consistent concepts and relationships makes it much easier to render nodes and edges reliably.

- Environment & Secret Handling: Keeping API keys in .env locally and in Netlify environment variables prevents secrets from being committed to GitHub.

- Turning Unstructured Media into Visual Maps: Transforming linear video/lecture content into a graph highlights core ideas and dependencies faster than reading notes alone.

- Future Improvements (V2 Roadmap)
Add timestamp jump links on graph nodes so clicking a concept opens the relevant moment in the YouTube video.

- Support exporting knowledge graphs (such as JSON, PNG, or Markdown study notes) for offline review.

- Add filtering or search to highlight specific topics or subgraphs in dense lectures.
