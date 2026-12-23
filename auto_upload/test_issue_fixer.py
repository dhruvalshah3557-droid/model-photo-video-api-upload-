#!/usr/bin/env python3
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import issue_fixer


class IssueFixerConfigTests(unittest.TestCase):
    def test_uses_user_llm_key_when_present(self):
        with patch.dict(os.environ, {
            "USER_LLM_API_KEY": "sk-test",
            "USER_LLM_BASE_URL": "https://example.test/v1",
            "USER_LLM_MODEL": "custom-model",
        }, clear=False):
            key, base_url, model = issue_fixer.resolve_llm_config("gh-token")
        self.assertEqual(key, "sk-test")
        self.assertEqual(base_url, "https://example.test/v1")
        self.assertEqual(model, "custom-model")

    def test_no_key_returns_empty_config(self):
        env = {
            "USER_LLM_API_KEY": "",
            "USER_LLM_BASE_URL": "",
            "USER_LLM_MODEL": "",
        }
        with patch.dict(os.environ, env, clear=False):
            key, base_url, model = issue_fixer.resolve_llm_config("gh-token")
        self.assertIsNone(key)
        self.assertIsNone(base_url)
        self.assertIsNone(model)

    def test_deterministic_resolution_matches_no_healthy_candidate(self):
        issue = {
            "title": "[auto-fix] 2026-12-04 No healthy candid",
            "body": (
                "Error signature:\n"
                "2026-12-04 03:32:09 [WARNING] No healthy candidate for "
                "enabled account FB-ISR (facebook) in bounded sample of "
                "300/1512 account jobs"
            ),
        }
        note = issue_fixer.deterministic_resolution(issue)
        self.assertIsNotNone(note)
        self.assertIn("copy drift", note)

    def test_deterministic_resolution_ignores_unknown_signature(self):
        issue = {
            "title": "[auto-fix] something else",
            "body": "Traceback: KeyError 'foo'",
        }
        self.assertIsNone(issue_fixer.deterministic_resolution(issue))


if __name__ == "__main__":
    unittest.main()
