import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import requests


sublime = MagicMock()
with patch.dict(sys.modules, sublime=sublime,
                sublime_plugin=SimpleNamespace(WindowCommand=object)):
    import avrae


class TransportTests(unittest.TestCase):
    def setUp(self):
        avrae._cached_request.cache_clear()
        sublime.reset_mock()

    def test_connection_error_allows_retry(self):
        response = SimpleNamespace(status_code=200)
        with patch("requests.request", side_effect=[requests.ConnectionError(), response]):
            self.assertEqual(avrae.avraeREST("GET", "example"), (None, 0))
            self.assertIn("ConnectionError", sublime.status_message.call_args[0][0])
            self.assertEqual(avrae.avraeREST("GET", "example"), (response, 200))

    def test_http_error(self):
        for status in (403, 404):
            response = SimpleNamespace(status_code=status)
            with patch("requests.request", return_value=response):
                result = avrae.avraeREST("GET", str(status))
            self.assertEqual(result, (response, status))
            self.assertIn(str(status), sublime.status_message.call_args[0][0])

    def test_timeout_leaves_editor_untouched(self):
        command = avrae.gvarGetCommand()
        command.window = MagicMock()
        with patch("requests.request", side_effect=requests.Timeout()):
            command.on_done("00000000-0000-0000-0000-000000000000")
        command.window.new_file.assert_not_called()
        command.window.active_view.return_value.run_command.assert_not_called()
