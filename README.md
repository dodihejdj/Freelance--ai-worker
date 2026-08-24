# Freelance AI Worker — Cloud V1

This is the first cloud-ready worker.

Features:
- Job scoring / matcher
- Proposal draft
- CSV cleaning API
- Mobile web dashboard

Deploy on Render using the included `render.yaml`.

Important:
- This does not log into freelance platforms.
- It does not scrape sites or auto-submit proposals.
- Add an authorized platform/API integration only when the platform permits it.
- For production, add authentication, persistent storage, file-size limits, logging, and an AI provider API key.

Current cloud architecture:
Mobile app/browser -> FastAPI Worker -> job analyzer / file worker
