# Product Intelligence

A GitHub Pages learning workspace for product managers and product owners.

## How it works

GitHub Actions collects public Google News RSS results daily at approximately 06:15 UTC, removes duplicate titles and builds a static site. Select a topic to see its gist, source, a relevant concept, a hypothetical example, an animated process and a practice exercise. Guides can be downloaded as Markdown. Saved topics and read status are stored in each browser.

Guides use curated explanations and keyword matching. Gists are feed excerpts and may be limited to headlines. The source link gives the original context. There is no live AI research or automatic LinkedIn scraping in this version.

## Publish

1. In this repository open **Settings → Pages**.
2. Under **Build and deployment**, select **GitHub Actions** as the source.
3. Open **Actions → Product briefing and Pages → Run workflow** on main.
4. After the deploy job succeeds, use the Pages URL shown in the deployment.

The workflow also runs on changes to site files and on its daily schedule. GitHub may delay scheduled jobs. If feeds fail, the committed briefing.json provides the last bundled fallback. Update that file to refresh the fallback.

## LinkedIn and other sources

Add authorized public excerpts to posts.json as an array of objects with title, url, gist and optional published (ISO date). These entries are included in the site. Everything committed to this public repository is public. Avoid private posts or personal data.

## Local preview

Run python3 build.py, then python3 -m http.server 8000 --directory _site and open http://localhost:8000.

Browser progress is device-specific. GitHub Pages does not provide account sync. The workflow uses public news feeds without paid API keys. GitHub Actions usage limits and Pages availability depend on your account plan.
