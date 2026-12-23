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

    def test_falls_back_to_github_models_without_key(self):
        env = {
            "USER_LLM_API_KEY": "",
            "USER_LLM_BASE_URL": "",
            "USER_LLM_MODEL": "",
        }
        with patch.dict(os.environ, env, clear=False):
            key, base_url, model = issue_fixer.resolve_llm_config("gh-token")
        self.assertEqual(key, "gh-token")
        self.assertEqual(base_url, issue_fixer.GITHUB_MODELS_BASE_URL)
        self.assertEqual(model, issue_fixer.GITHUB_MODELS_DEFAULT_MODEL)


if __name__ == "__main__":
    unittest.main()
