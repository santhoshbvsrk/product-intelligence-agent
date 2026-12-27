# Product Intelligence

A local product news and learning workspace. Requires Python 3.9 or newer. No third-party Python packages or API keys are required.

## Start

From this folder run:

    python3 app.py

Open http://127.0.0.1:8765 in your browser. Keep the terminal running. Use Ctrl+C to stop. Set PORT to change the port.

## What runs

A coordinator starts a research collector at launch if the last refresh was more than 24 hours ago. It searches Google News RSS for product management, product ownership, strategy and AI topics. The collector deduplicates by URL and stores excerpts in a local SQLite library. The briefing displays recent items. Select one to generate and save a guide, view its animated process and download Markdown. Add a LinkedIn post by pasting text you have permission to use and its source link.

The scheduler runs while the app is open and checks every five minutes. Internet access is needed for news collection. Feed availability and coverage depend on Google News. LinkedIn is not automatically scraped. Guides use deterministic topic templates and feed excerpts, so examples are illustrative and source context may be limited. Full article research and LLM-generated explanations are not included. The source link is provided for verification. News links may redirect through Google News.

## Components

- Coordinator and scheduler: refresh, scheduling and workflow state
- Research collector: RSS discovery and extraction
- Briefing: deduplication by URL and chronological display
- Learning guide: topic-based examples and application steps
- Visuals: animated process diagram
- Library: local SQLite storage and Markdown export

Delete library.sqlite3 while the app is stopped to reset local data.

## Optional AI assistance

Set OPENAI_API_KEY in the environment before starting to enable AI ranking, gists and tailored guides. OPENAI_MODEL optionally overrides the default gpt-4.1-mini. API usage may incur charges. When enabled, topic titles, excerpts and source metadata are sent to OpenAI for ranking and guide generation. Without a key, or if a guide request fails, the app uses local templates. Saved guides remain cached.

Example on macOS:

    export OPENAI_API_KEY='your-key'
    python3 app.py

Avoid committing keys or sharing them. The app never stores the key.

## Related coverage

Open a topic and select **Find related coverage** to search for additional news excerpts and save their links with the guide. With AI enabled, available related excerpts also inform the regenerated guide. The app does not retrieve full article text. The briefing displays up to ten distinct titles.
