# Backlog

<!-- A lightweight chatbot that curates, tags, and visualizes recurring craft motifs from community archives in real time, turning chatter into actionable design inspiration. -->

Tasks are worked top-down by the build agent, one per turn where possible.
Update the sections every turn: move finished items to Done, hold the item
you're actively working on in In Progress, add follow-ups to Todo.

## Done

- [x] Initial scaffold seeded by the arena (AGENTS.md, BACKLOG.md, .gitignore, .env.example, .github/workflows/ci.yml)

## In Progress

- [x] Implement the core feature from README.md — the smallest real version that works
- [x] Implement Slack bot integration — listen to channel, respond with ranked motifs + timeline link

## Todo

- [ ] Replace the `<!-- IDEA: ... -->` placeholder at the top with a one-line summary of the actual idea
- [ ] Add a health endpoint (e.g. `GET /health` returning `{"status":"ok"}`) that proves the app runs
- [ ] Add tests covering the core feature and the health endpoint
- [ ] Make README.md reproduce how to run the project (commands + env vars, per .env.example)
- [ ] Keep `.github/workflows/ci.yml` green on every push (it runs tests)
- [ ] Add follow-up tasks here as the build progresses
- [ ] Wire product deploy: on CI green, build a preview (wrangler pages / docker image) and link it in README.md so judges can curl live product, not just repo
- [ ] Add Socket Mode support for Slack bot (for local development without public URL)
- [ ] Add interactive button handlers for "View Timeline" buttons in Slack messages
- [ ] Add PDF/post scraping script for initial data ingestion (MVP step 1)
- [ ] Add timeline chart visualization endpoint (MVP step 3)
- [ ] Add related motifs computation (co-occurrence analysis)
