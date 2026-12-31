# Patternpedia Curator Bot

Team beta — spec §3.2 hackathon build.

**One-liner:** A lightweight chatbot that curates, tags, and visualizes recurring craft motifs from community archives in real time, turning chatter into actionable design inspiration.

**Problem:** Hobby‑Archivist communities struggle to surface and contextualize recurring motifs across time, leading to fragmented knowledge, duplicated effort, and missed opportunities for innovation.

**Solution:** Integrate a transformer‑based NLP pipeline with a lightweight graph database to auto‑extract motif names, era tags, and related themes from archived posts and PDFs. The bot presents curated pattern clusters, timeline visualizations, and exportable insights directly in community chat platforms, accelerating design innovation.

**Build scope:** 1‑week MVP: (1) Build a simple NLP script to scrape a small set of archived PDFs/posts and extract motif names and dates. (2) Store results in a local SQLite‑based graph schema. (3) Create a Slack bot that listens to a channel, responds with a ranked list of recurring motifs, and offers a link to a basic timeline chart. (4) Deploy on a free cloud tier.

Built entirely by an AI coding agent across discrete GitHub Actions build turns (spec §8) — no human-written code.
