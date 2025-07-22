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
from django.test import TestCase
from django.conf import settings

from botserver.lib.ruleset import Ruleset


class RulesetShouldRespondToMessageTests(TestCase):
    """
    Unit tests for the should_respond_to_message method in Ruleset class.
    Tests the logic for determining if the bot should respond to a message.
    """

    def setUp(self):
        self.bot_name = "TestBot"
        self.settings_patcher = patch.object(settings, 'BOT_NAME', self.bot_name)
        self.settings_patcher.start()

    def tearDown(self):
        self.settings_patcher.stop()

    def test_should_respond_to_private_message(self):
        """Test that bot responds to private messages regardless of mentions."""
        msg = {
            "type"             : "private",
            "display_recipient": [{"id": 1}, {"id": 2}]  # 2 recipients = private
        }
        content = "Hello, how are you?"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_respond_to_plain_mention(self):
        """Test that bot responds to plain @BotName mentions."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"@{self.bot_name} can you help me?"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_respond_to_zulip_mention(self):
        """Test that bot responds to Zulip-style @**BotName** mentions."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"@**{self.bot_name}** can you help me?"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_should_not_respond_to_bold_mention(self):
        """Test that bot does NOT respond to bold formatted **@BotName** mentions."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"**@{self.bot_name}** should not trigger"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertFalse(result)

    def test_should_not_respond_to_no_mention(self):
        """Test that bot does not respond to messages without mentions."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = "This is just a regular message"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertFalse(result)

    def test_should_not_respond_to_mention_in_code(self):
        """Test that bot does not respond to mentions inside code blocks."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"Use `@{self.bot_name}` in your code"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertFalse(result)

    def test_should_respond_to_mention_outside_code(self):
        """Test that bot responds to valid mentions outside code blocks."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"Use `@OtherBot` in code but @{self.bot_name} here is valid"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_group_private_message(self):
        """Test should_respond_to_message with group private messages."""
        msg = {
            "type"             : "private",
            "display_recipient": [{"id": 1}, {"id": 2}, {"id": 3}]  # 3 recipients = group
        }
        content = "Hello everyone"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)  # Should still respond to private messages

    def test_empty_content_with_different_message_types(self):
        """Test behavior with empty content for different message types."""
        # Private message with empty content
        private_msg = {
            "type"             : "private",
            "display_recipient": [{"id": 1}, {"id": 2}]
        }
        result = Ruleset.should_respond_to_message(private_msg, "")
        self.assertTrue(result)  # private messages always get response

        # Stream message with empty content
        stream_msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        result = Ruleset.should_respond_to_message(stream_msg, "")
        self.assertFalse(result)  # stream msg need mention

    def test_case_insensitive_mention_in_stream(self):
        """Test that case insensitive mentions work in stream messages."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"@{self.bot_name.upper()} help me please"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertTrue(result)

    def test_multiline_code_block_mention(self):
        """Test that mentions in multiline code blocks are ignored."""
        msg = {
            "type"             : "stream",
            "display_recipient": "general"
        }
        content = f"```\n@{self.bot_name} this should be ignored\n```"

        result = Ruleset.should_respond_to_message(msg, content)
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()
