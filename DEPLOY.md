# Deploy to Render from GitHub

This project includes a Render Blueprint in render.yaml. The web service runs continuously and stores its learning library on a persistent disk. The included Starter service and disk can incur charges. Check the price shown by Render before creating resources.

1. Create a GitHub repository and push this folder as its root. The repository may be private.
2. In Render, choose New > Blueprint and connect that GitHub repository.
3. Review the service and disk settings, then apply the Blueprint.
4. Open the HTTPS URL Render provides after deployment. The first news collection runs in the background. Use Refresh news if needed.

## Optional AI

In the Render service environment settings, add OPENAI_API_KEY to enable AI ranking and guides. OPENAI_MODEL can override the default. API use may incur separate charges. Never commit a key to Git.

## Hosting behavior

The hosted site is public and its saved guides are shared among visitors. Do not put personal or confidential material in it. LinkedIn text import is disabled in hosted mode. A private Git repository does not make the deployed website private. For private personal learning, choose a hosting arrangement with appropriate access controls before making it available.

The scheduler runs every 24 hours while the service is running. The disk preserves SQLite data across restarts. A single instance is intended. News access depends on external RSS availability. The application does not automatically scrape LinkedIn or retrieve full articles.

## Updates

Push changes to the connected branch to trigger a new deployment if automatic deploys are enabled. Existing local learning history is excluded from Git and is not migrated automatically.
