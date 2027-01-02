"""Slack bot integration for Patternpedia Curator Bot."""
import os
from typing import Optional

from slack_bolt import App
from slack_bolt.adapter.fastapi import SlackRequestHandler

from .config import get_settings
from .database import get_top_motifs, get_motif_timeline


class SlackBot:
    """Slack bot that responds to mentions with motif insights."""

    def __init__(self):
        settings = get_settings()
        self.app = App(
            token=os.environ.get("SLACK_BOT_TOKEN", ""),
            signing_secret=os.environ.get("SLACK_SIGNING_SECRET", ""),
        )
        self.handler = SlackRequestHandler(self.app)
        self._register_handlers()

    def _register_handlers(self) -> None:
        """Register Slack event handlers."""

        @self.app.event("app_mention")
        def handle_mention(event, say, logger):
            """Handle @bot mentions."""
            text = event.get("text", "")
            channel = event.get("channel", "")
            user = event.get("user", "")

            logger.info(f"Mention from {user} in {channel}: {text}")

            # Parse command from mention
            response = self._process_command(text)
            say(response)

        @self.app.command("/motifs")
        def handle_motifs_command(ack, respond, command):
            """Handle /motifs slash command."""
            ack()
            text = command.get("text", "")
            response = self._process_command(text)
            respond(response)

        @self.app.action("view_timeline")
        def handle_view_timeline(ack, body, respond, logger):
            """Handle 'View Timeline' button clicks."""
            ack()

            # Defensive: validate payload structure
            actions = body.get("actions")
            if not actions or not isinstance(actions, list) or len(actions) == 0:
                logger.warning("view_timeline action received with no actions payload")
                respond({"text": "Invalid button payload", "blocks": []})
                return

            action = actions[0]
            value = action.get("value", "")
            if not value.startswith("timeline_"):
                logger.warning(f"view_timeline action received with unexpected value format: {value}")
                respond({"text": "Invalid button payload", "blocks": []})
                return

            # value format: "timeline_{motif_name}"
            motif_name = value.replace("timeline_", "", 1)
            if not motif_name or len(motif_name) > 200:
                logger.warning(f"view_timeline action received with invalid motif name: {motif_name}")
                respond({"text": "Invalid motif name", "blocks": []})
                return

            logger.info(f"Timeline button clicked for motif: {motif_name}")
            response = self._format_motif_timeline(motif_name)
            respond(response)

    def _process_command(self, text: str) -> dict:
        """Process a command and return a formatted response."""
        text = text.lower().strip()

        # Remove bot mention if present
        if text.startswith("<@"):
            text = text.split(">", 1)[1].strip()

        if "top" in text or "rank" in text or "list" in text:
            return self._format_top_motifs()
        elif "timeline" in text or "history" in text:
            # Extract motif name after "timeline" or "history"
            parts = text.split()
            motif_name = None
            for i, part in enumerate(parts):
                if part in ("timeline", "history") and i + 1 < len(parts):
                    motif_name = " ".join(parts[i + 1:])
                    break
            if motif_name:
                return self._format_motif_timeline(motif_name)
            return self._format_top_motifs()
        elif "help" in text or text == "":
            return self._format_help()
        else:
            # Default: show top motifs
            return self._format_top_motifs()

    def _format_top_motifs(self, limit: int = 10) -> dict:
        """Format top motifs response for Slack."""
        motifs = get_top_motifs(limit)

        if not motifs:
            return {
                "text": "No motifs found yet. Process some content first!",
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "📭 *No motifs found yet.* Process some content first using the `/process` endpoint or mention me with craft-related text."
                        }
                    }
                ]
            }

        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "🏆 Top Recurring Motifs"
                }
            },
            {
                "type": "divider"
            }
        ]

        for i, motif in enumerate(motifs, 1):
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{i}. {motif['name']}*\n{motif['description']}\n📊 Frequency: {motif['frequency']} | 📅 First seen: {motif['first_seen']} | 🕐 Last seen: {motif['last_seen']}"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "View Timeline"
                    },
                    "value": f"timeline_{motif['name']}",
                    "action_id": "view_timeline"
                }
            })

        blocks.append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "Use `/motifs timeline <name>` to see a motif's history, or mention me with craft text to extract motifs."
                }
            ]
        })

        return {
            "text": f"Top {len(motifs)} motifs",
            "blocks": blocks
        }

    def _format_motif_timeline(self, motif_name: str) -> dict:
        """Format motif timeline response for Slack."""
        timeline = get_motif_timeline(motif_name)

        if not timeline:
            return {
                "text": f"No timeline found for motif '{motif_name}'",
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"🔍 *No timeline found for '{motif_name}'.* Try `/motifs top` to see available motifs."
                        }
                    }
                ]
            }

        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"📈 Timeline: {motif_name}"
                }
            },
            {
                "type": "divider"
            }
        ]

        for entry in timeline:
            posted_at = entry.get("posted_at", "Unknown date")
            source = entry.get("source", "Unknown source")
            context = entry.get("context", "")
            confidence = entry.get("confidence", 1.0)

            context_preview = context[:200] + "..." if len(context) > 200 else context

            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"📅 *{posted_at}* from `{source}` (confidence: {confidence:.0%})\n> {context_preview}"
                }
            })

        blocks.append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": f"Showing {len(timeline)} occurrences. Use `/motifs top` to see all motifs."
                }
            ]
        })

        return {
            "text": f"Timeline for {motif_name} ({len(timeline)} entries)",
            "blocks": blocks
        }

    def _format_help(self) -> dict:
        """Format help response for Slack."""
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "🤖 Patternpedia Curator Bot Help"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "I analyze craft community discussions to find recurring motifs, patterns, and techniques."
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Commands:*\n• `@Patternpedia top` — Show top recurring motifs\n• `@Patternpedia timeline <name>` — Show history of a motif\n• `/motifs top` — Slash command for top motifs\n• `/motifs timeline <name>` — Slash command for timeline\n• `@Patternpedia help` — Show this help"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*How it works:*\n1. Send craft-related messages in channels I'm in\n2. I extract motifs (lace, cables, colorwork, stitches, etc.)\n3. I track frequency and timeline across conversations\n4. Query me anytime for insights!"
                }
            }
        ]

        return {
            "text": "Patternpedia Curator Bot Help",
            "blocks": blocks
        }


# Global bot instance
_slack_bot: Optional[SlackBot] = None


def get_slack_bot() -> Optional[SlackBot]:
    """Get or create the Slack bot instance."""
    global _slack_bot
    if _slack_bot is None:
        token = os.environ.get("SLACK_BOT_TOKEN")
        signing_secret = os.environ.get("SLACK_SIGNING_SECRET")
        if token and signing_secret:
            _slack_bot = SlackBot()
    return _slack_bot


def setup_slack_routes(fastapi_app) -> None:
    """Add Slack routes to the FastAPI app."""
    bot = get_slack_bot()
    if bot:
        fastapi_app.post("/slack/events")(bot.handler.handle)
        fastapi_app.post("/slack/commands")(bot.handler.handle)
        fastapi_app.get("/slack/oauth")(bot.handler.handle)
