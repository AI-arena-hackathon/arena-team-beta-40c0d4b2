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


class TestSlackBotActions:
    """Tests for Slack bot action handlers (buttons, etc.)."""

    def _create_mock_app_with_captured_handlers(self):
        """Create a mock App that captures action handlers."""
        mock_app = MagicMock()
        captured_handlers = {}

        def action_decorator(action_id):
            def decorator(func):
                captured_handlers[action_id] = func
                return func
            return decorator

        mock_app.action = MagicMock(side_effect=action_decorator)
        mock_app.event = MagicMock(return_value=lambda f: f)
        mock_app.command = MagicMock(return_value=lambda f: f)
        mock_app.handler = MagicMock()

        return mock_app, captured_handlers

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_view_timeline_action_registered(self, mock_app_class):
        """Test that view_timeline action handler is registered."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        assert "view_timeline" in captured_handlers, "view_timeline action not registered"

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_action(self, mock_app_class):
        """Test handling view_timeline button action."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None, "view_timeline action handler not found"

        # Mock the body and respond
        body = {
            "actions": [
                {"value": "timeline_Feather and Fan"}
            ]
        }
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        # Call the handler
        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        # Verify ack was called
        ack.assert_called_once()
        # Verify respond was called with a response
        respond.assert_called_once()
        response = respond.call_args[0][0]
        assert "text" in response
        assert "blocks" in response

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_with_special_chars(self, mock_app_class):
        """Test handling view_timeline with motif name containing special chars."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None

        # Test with motif name that has spaces and special chars
        body = {
            "actions": [
                {"value": "timeline_Fair Isle Colorwork"}
            ]
        }
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        ack.assert_called_once()
        respond.assert_called_once()

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_malformed_payload_no_actions(self, mock_app_class):
        """Test handling view_timeline with malformed payload (no actions)."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None

        # Empty actions list
        body = {"actions": []}
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        ack.assert_called_once()
        respond.assert_called_once()
        response = respond.call_args[0][0]
        assert response["text"] == "Invalid button payload"

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_malformed_payload_missing_actions(self, mock_app_class):
        """Test handling view_timeline with malformed payload (missing actions key)."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None

        # Missing actions key
        body = {}
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        ack.assert_called_once()
        respond.assert_called_once()
        response = respond.call_args[0][0]
        assert response["text"] == "Invalid button payload"

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_invalid_value_format(self, mock_app_class):
        """Test handling view_timeline with invalid value format."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None

        # Value doesn't start with "timeline_"
        body = {"actions": [{"value": "invalid_value"}]}
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        ack.assert_called_once()
        respond.assert_called_once()
        response = respond.call_args[0][0]
        assert response["text"] == "Invalid button payload"

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_empty_motif_name(self, mock_app_class):
        """Test handling view_timeline with empty motif name."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None

        # Empty motif name (just "timeline_")
        body = {"actions": [{"value": "timeline_"}]}
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        ack.assert_called_once()
        respond.assert_called_once()
        response = respond.call_args[0][0]
        assert response["text"] == "Invalid motif name"

    @patch("src.patternpedia.slack_bot.App")
    @patch.dict(os.environ, {"SLACK_BOT_TOKEN": "xoxb-test", "SLACK_SIGNING_SECRET": "secret"})
    def test_handle_view_timeline_too_long_motif_name(self, mock_app_class):
        """Test handling view_timeline with too long motif name."""
        import src.patternpedia.slack_bot as slack_bot_module
        slack_bot_module._slack_bot = None

        mock_app, captured_handlers = self._create_mock_app_with_captured_handlers()
        mock_app_class.return_value = mock_app

        from src.patternpedia.slack_bot import get_slack_bot
        bot = get_slack_bot()

        action_handler = captured_handlers.get("view_timeline")
        assert action_handler is not None

        # Motif name longer than 200 chars
        long_name = "a" * 201
        body = {"actions": [{"value": f"timeline_{long_name}"}]}
        respond = MagicMock()
        ack = MagicMock()
        logger = MagicMock()

        action_handler(ack=ack, body=body, respond=respond, logger=logger)

        ack.assert_called_once()
        respond.assert_called_once()
        response = respond.call_args[0][0]
        assert response["text"] == "Invalid motif name"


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
