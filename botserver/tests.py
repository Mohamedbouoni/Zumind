# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================

import unittest
from unittest.mock import patch, MagicMock
from django.test import TestCase, override_settings
from django.conf import settings

from botserver.lib.ruleset import Ruleset


class RulesetBotMentionTests(TestCase):
    """
    Unit tests for the bot mention feature in Ruleset class.
    Tests the logic for detecting when the bot should respond to mentions.
    """

    def setUp(self):
        """set up test fixtures before each test method."""
        # Mock bot name for consistent testing
        self.bot_name = "TestBot"
        self.settings_patcher = patch.object(settings, 'BOT_NAME', self.bot_name)
        self.settings_patcher.start()

    def tearDown(self):
        """clean up after each test method."""
        self.settings_patcher.stop()

    # Tests for should_respond_to_message method
    def test_should_respond_to_private_message(self):
        """Test that bot responds to private messages regardless of mentions."""
        msg = {
            "type": "private",
            "display_recipient": [{"id": 1}, {"id": 2}]  # 2 recipients = private
        }
        content = "Hello, how are you?"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_respond_to_ai_command(self):
        """Test that bot responds to /ai commands."""
        msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        content = "/ai help me with something"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_respond_to_ai_command_with_whitespace(self):
        """Test that bot responds to /ai commands with leading whitespace."""
        msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        content = "  /ai help me with something"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_respond_to_plain_mention(self):
        """test that bot responds to plain @BotName mentions."""
        msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        content = f"@{self.bot_name} can you help me?"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_respond_to_zulip_mention(self):
        """Test that bot responds to Zulip-style @**BotName** mentions."""
        msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        content = f"@**{self.bot_name}** can you help me?"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_not_respond_to_bold_mention(self):
        """Test that bot does NOT respond to bold formatted **@BotName** mentions."""
        msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        content = f"**@{self.bot_name}** should not trigger"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertFalse(result)

    def test_should_not_respond_to_no_mention(self):
        """Test that bot does not respond to messages without mentions."""
        msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        content = "This is just a regular message"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertFalse(result)

    # Tests for _is_bot_mentioned method
    def test_is_bot_mentioned_plain_mention(self):
        """Test detection of plain @BotName mentions."""
        content = f"Hey @{self.bot_name}, how are you?"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    def test_is_bot_mentioned_case_insensitive(self):
        """Test that bot mention detection is case insensitive."""
        content = f"Hey @{self.bot_name.lower()}, how are you?"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    def test_is_bot_mentioned_zulip_style(self):
        """Test detection of Zulip-style @**BotName** mentions."""
        content = f"Hey @**{self.bot_name}**, how are you?"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    def test_is_bot_mentioned_multiple_plain_mentions(self):
        """Test detection with multiple plain mentions."""
        content = f"@{self.bot_name} and @{self.bot_name} again"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    def test_is_bot_mentioned_mixed_valid_mentions(self):
        """Test detection with mixed valid mention types."""
        content = f"@{self.bot_name} and @**{self.bot_name}** both valid"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    def test_is_bot_mentioned_bold_mention_only(self):
        """Test that bold formatted mentions alone are ignored."""
        content = f"**@{self.bot_name}** should not trigger"

        result = Ruleset._is_bot_mentioned(content)
        self.assertFalse(result)

    def test_is_bot_mentioned_plain_overrides_bold(self):
        """Test that plain mentions take precedence over bold mentions."""
        content = f"@{self.bot_name} and **@{self.bot_name}** mixed"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    def test_is_bot_mentioned_no_mention(self):
        """Test that no mention returns False."""
        content = "This message has no bot mentions"

        result = Ruleset._is_bot_mentioned(content)
        self.assertFalse(result)

    def test_is_bot_mentioned_inside_inline_code(self):
        """Test that mentions inside inline code blocks are ignored."""
        content = f"Use `@{self.bot_name}` in your code"

        result = Ruleset._is_bot_mentioned(content)
        self.assertFalse(result)

    def test_is_bot_mentioned_inside_multiline_code(self):
        """Test that mentions inside multiline code blocks are ignored."""
        content = f"```\n@{self.bot_name} should not trigger\n```"

        result = Ruleset._is_bot_mentioned(content)
        self.assertFalse(result)

    def test_is_bot_mentioned_mixed_code_and_valid(self):
        """Test mention detection with both code blocks and valid mentions."""
        content = f"Use `@{self.bot_name}` in code but @{self.bot_name} here is valid"

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)

    # Tests for _remove_code_blocks method
    def test_remove_code_blocks_inline_code(self):
        """Test removal of inline code blocks."""
        content = f"This has `@{self.bot_name}` in code"
        expected = f"This has  in code"

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, expected)

    def test_remove_code_blocks_multiline_code(self):
        """Test removal of multiline code blocks."""
        content = f"Before\n```\n@{self.bot_name} in code\n```\nAfter"
        expected = "Before\n\nAfter"

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, expected)

    def test_remove_code_blocks_multiple_inline(self):
        """Test removal of multiple inline code blocks."""
        content = f"First `@{self.bot_name}` and second `@{self.bot_name}` code"
        expected = "First  and second  code"

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, expected)

    def test_remove_code_blocks_mixed_code_types(self):
        """Test removal of both inline and multiline code blocks."""
        content = f"Inline `@{self.bot_name}` and\n```\nmultiline @{self.bot_name}\n```\nend"
        expected = "Inline  and\n\nend"

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, expected)

    def test_remove_code_blocks_no_code(self):
        """Test that content without code blocks remains unchanged."""
        content = f"Normal text with @{self.bot_name} mention"

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, content)

    def test_remove_code_blocks_empty_string(self):
        """Test removal with empty string."""
        content = ""

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, "")

    def test_remove_code_blocks_only_code(self):
        """Test removal when content is only code blocks."""
        content = f"```@{self.bot_name} only code```"
        expected = ""

        result = Ruleset._remove_code_blocks(content)
        self.assertEqual(result, expected)

    # Edge cases and integration tests
    def test_complex_message_with_all_mention_types(self):
        """Test a complex message with all types of mentions."""
        content = f"""
        Regular @{self.bot_name} mention,
        `@{self.bot_name}` in code should be ignored,
        **@{self.bot_name}** bold mention should be ignored,
        @**{self.bot_name}** Zulip mention should work,
        ```
        @{self.bot_name} in multiline code ignored
        ```
        Another @{self.bot_name} mention at the end.
        """

        result = Ruleset._is_bot_mentioned(content)
        self.assertTrue(result)  # Should be True due to plain and Zulip mentions

    def test_case_insensitive_mention_variations(self):
        """Test various case combinations of bot mentions."""
        test_cases = [
            f"@{self.bot_name.upper()}",
            f"@{self.bot_name.lower()}",
            f"@{self.bot_name.capitalize()}",
            f"@**{self.bot_name.upper()}**",
            f"@**{self.bot_name.lower()}**"
        ]

        for content in test_cases:
            with self.subTest(content=content):
                result = Ruleset._is_bot_mentioned(content)
                self.assertTrue(result, f"Failed for: {content}")

    def test_special_characters_in_bot_name(self):
        """Test bot mention detection with special characters in bot name."""
        special_bot_name = "Test-Bot_123"
        with patch.object(settings, 'BOT_NAME', special_bot_name):
            content = f"@{special_bot_name} hello"

            result = Ruleset._is_bot_mentioned(content)
            self.assertTrue(result)

    def test_group_message_with_multiple_users(self):
        """Test should_respond_to_message with group messages (more than 2 recipients)."""
        msg = {
            "type": "private",
            "display_recipient": [{"id": 1}, {"id": 2}, {"id": 3}]  # 3 recipients = group
        }
        content = "Hello everyone"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)  # Should still respond to private messages

    def test_empty_content_with_different_message_types(self):
        """Test behavior with empty content for different message types."""
        # Private message with empty content
        private_msg = {
            "type": "private",
            "display_recipient": [{"id": 1}, {"id": 2}]
        }
        result = Ruleset.should_respond_to_message(private_msg, "")
        self.assertTrue(result)  # private messages always get response

        # Stream message with empty content
        stream_msg = {
            "type": "stream",
            "display_recipient": "general"
        }
        result = Ruleset.should_respond_to_message(stream_msg, "")
        self.assertFalse(result)  # stream msg need mention or command


if __name__ == '__main__':
    unittest.main()