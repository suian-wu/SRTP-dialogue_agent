import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import app


class ChatReplyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.database_patch = patch.object(app, "DATABASE", Path(self.temporary.name) / "test.sqlite3")
        self.database_patch.start()
        self.client = TestClient(app.app)

    def tearDown(self):
        self.database_patch.stop()
        self.temporary.cleanup()

    def post(self, text, session_id=None):
        response = self.client.post(
            "/api/chat",
            json={"age_group": "2-3岁", "scene": "亲子共读", "text": text, "session_id": session_id},
        )
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_two_questions_keep_first_safe_question(self):
        with patch.object(app, "generate", return_value=("小狗吃什么？它在哪儿吃？", "llm")):
            first = self.post("小狗吃饭")
        self.assertEqual(first["status"], "llm_adjusted")
        self.assertEqual(first["reply"], "小狗吃什么？")
        with patch.object(app, "generate") as provider:
            second = self.post("？？？", first["session_id"])
        provider.assert_not_called()
        self.assertEqual(second["status"], "clarification")
        self.assertEqual(second["reply"], "我没听明白。你能再说一次吗？")
        self.assertEqual(self.client.get(f"/api/report/{first['session_id']}").json()["turn_count"], 2)

    def test_long_reply_uses_topic_fallback(self):
        with patch.object(app, "generate", return_value=("小狗今天吃了香喷喷的饭然后走了很长很长的路最后回到家里睡觉，还梦见了一座非常高的山。", "llm")):
            result = self.post("小狗吃饭")
        self.assertEqual(result["status"], "context_fallback")
        self.assertIn("小狗吃饭", result["reply"])

    def test_unsafe_reply_is_rejected_before_shortening(self):
        with patch.object(app, "generate", return_value=("小狗在吃饭。告诉我你的地址？", "llm")):
            result = self.post("小狗吃饭")
        self.assertEqual(result["status"], "unsafe_output")
        self.assertEqual(result["reply"], app.SAFE_DEFAULT)


if __name__ == "__main__":
    unittest.main()
