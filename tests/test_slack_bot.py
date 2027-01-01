"""Tests for Slack bot module."""
import os
from unittest.mock import MagicMock, patch, AsyncMock

import pytest


class TestSlackBot:
    """Tests for SlackBot class."""

    def test_slack_bot_creation_without_credentials(self):
        """Test that SlackBot is not created without credentials."""
        # Ensure env vars are not set
        os.environ.pop("SLACK_BOT_TOKEN", None)
        os.environ.pop("SLACK_SIGNING_SECRET", None)

        # Need to clear the singleton
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        assert bot is None

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_slack_bot_creation_with_credentials(self, mock_app_class):
        """Test that SlackBot is created with credentials."""
        # Clear singleton
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot, SlackBot
        bot = get_slack_bot()
        assert bot is not None
        assert isinstance(bot, SlackBot)
        mock_app_class.assert_called_once()

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_slack_bot_singleton(self, mock_app_class):
        """Test that get_slack_bot returns the same instance."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot1 = get_slack_bot()
        bot2 = get_slack_bot()
        assert bot1 is bot2
        mock_app_class.assert_called_once()

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_process_command_top(self, mock_app_class):
        """Test processing 'top' command."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._process_command("top")
        assert "text" in response
        assert "blocks" in response

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_process_command_help(self, mock_app_class):
        """Test processing 'help' command."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._process_command("help")
        assert "text" in response
        assert "blocks" in response

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_process_command_timeline(self, mock_app_class):
        """Test processing 'timeline' command."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._process_command("timeline lace")
        assert "text" in response
        assert "blocks" in response

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_process_command_empty(self, mock_app_class):
        """Test processing empty command (defaults to top)."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._process_command("")
        assert "text" in response
        assert "blocks" in response

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_process_command_with_mention(self, mock_app_class):
        """Test processing command with bot mention."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._process_command("<@U12345> top motifs")
        assert "text" in response
        assert "blocks" in response

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_format_top_motifs_empty(self, mock_app_class):
        """Test formatting top motifs when none exist."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._format_top_motifs()
        assert "No motifs found" in response["text"]
        assert len(response["blocks"]) > 0

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_format_motif_timeline_not_found(self, mock_app_class):
        """Test formatting timeline for non-existent motif."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._format_motif_timeline("NonExistentMotif")
        assert "No timeline found" in response["text"]
        assert len(response["blocks"]) > 0

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_format_help(self, mock_app_class):
        """Test formatting help response."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app = MagicMock()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()
        response = bot._format_help()
        assert "text" in response
        assert "blocks" in response
        assert len(response["blocks"]) >= 4


class TestSetupSlackRoutes:
    """Tests for setup_slack_routes function."""

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_setup_slack_routes_adds_routes(self, mock_app_class):
        """Test that setup_slack_routes adds routes to FastAPI app."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        from fastapi import FastAPI

        mock_app = MagicMock()
        mock_handler = MagicMock()
        mock_app.handler = mock_handler
        mock_app_class.return_value = mock_app

        app = FastAPI()
        initial_routes = len(app.routes)

        from src.patternpedia.slack_bot import setup_slack_routes
        setup_slack_routes(app)

        # Should add 3 routes: /slack/events, /slack/commands, /slack/oauth
        assert len(app.routes) == initial_routes + 3

        # Check that the routes have correct paths
        route_paths = {route.path for route in app.routes}
        assert "/slack/events" in route_paths
        assert "/slack/commands" in route_paths
        assert "/slack/oauth" in route_paths

    def test_setup_slack_routes_without_credentials(self):
        """Test that setup_slack_routes does nothing without credentials."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        os.environ.pop("SLACK_BOT_TOKEN", None)
        os.environ.pop("SLACK_SIGNING_SECRET", None)

        from fastapi import FastAPI

        app = FastAPI()
        initial_routes = len(app.routes)

        from src.patternpedia.slack_bot import setup_slack_routes
        setup_slack_routes(app)

        assert len(app.routes) == initial_routes
