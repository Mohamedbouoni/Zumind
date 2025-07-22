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


class RulesetRemoveCodeBlocksTests(TestCase):
    """
    Unit tests for the _remove_code_blocks method in Ruleset class.
    Tests the logic for removing code blocks from message content.
    """

    def setUp(self):
        self.bot_name = "TestBot"
        self.settings_patcher = patch.object(settings, 'BOT_NAME', self.bot_name)
        self.settings_patcher.start()

    def tearDown(self):
        self.settings_patcher.stop()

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


if __name__ == '__main__':
    unittest.main()
