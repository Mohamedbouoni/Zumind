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
from unittest.mock import patch
from django.test import TestCase, override_settings
from django.conf import settings

from botserver.lib.ruleset import Ruleset


class RulesetIsBotMentionedTests(TestCase):
    """
    Unit tests for the _is_bot_mentioned method in Ruleset class.
    Tests the logic for detecting bot mentions within message content.
    """

    def setUp(self):
        self.bot_name = "TestBot"
        self.settings_patcher = patch.object(settings, 'BOT_NAME', self.bot_name)
        self.settings_patcher.start()

    def tearDown(self):
        self.settings_patcher.stop()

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
        self.assertTrue(result)  # should be True due to plain and Zulip mentions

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


if __name__ == '__main__':
    unittest.main()
