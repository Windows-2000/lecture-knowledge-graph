# YouTube & Lecture Knowledge-Graph Agent

Live site: https://lecture-knowledge-graph.netlify.app

## Architecture
YouTube URL(s) -> extractor.py -> synthesizer.py (Gemini, JSON schema)
-> data/knowledge_base.json -> build_wiki.py -> site/ -> GitHub -> Netlify

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # add your key
    python synthesizer.py "YOUTUBE_URL"
    python build_wiki.py
    python -m unittest discover -s tests -t .

## Graph schema
Node: name, definition, category. Edge: source, target, relation.
Concepts with the same name are merged across lectures.

## Security
Keys stay in .env. All model and web text is escaped. A Content Security
Policy and a script integrity hash limit what the page can run.

## Credits
- https://www.youtube.com/watch?v=h5Gc1n8ZuU8 (CS50 Week 2 - Arrays)
- https://www.youtube.com/watch?v=6Svu_ae5ebk (CS50 Week 3 - Algorithms)
- https://www.youtube.com/watch?v=R8_veQiYBjI (Github Actions - TechWorld with Nana)
- https://www.thepcmanwebsite.com/free_css_templates.shtml (CSS Template)
  
## Limitations
AI notes can be wrong. Synonyms are not merged. Unofficial transcript access can break. Rate limits can occur; wait a few minutes or hours to retry.

## Reflection
- Because synthesizer.py and extractor.py calls on Gemini's free models, it often throws the 503 error, or the 504 error, due to the demand the servers needs for the client's request. This cannot be fixed on the programmer's end or the client's end. The only workaround to this is to wait for a few minutes and try again. 
- To locally test if the webpage with the graph works, run the build_wiki.py file to create an index.html file. Next, in the terminal, run `python -m http.server 8000` to host the html file locally, and give it a few seconds to initialise. After that, on a browser tab, go to https://localhost:8000/site, and from there, you could see the page load locally from your computer!

## Video Link
[Video Demo & Overview](https://youtu.be/tAySyXrYqhE) 
