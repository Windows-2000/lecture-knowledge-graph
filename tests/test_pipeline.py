import unittest

from build_wiki import build
from extractor import parse_video_id
from synthesizer import merge


class PipelineTests(unittest.TestCase):
    def test_rejects_lookalike_url(self):
        with self.assertRaises(ValueError):
            parse_video_id("https://youtube.com.evil.example/watch?v=abcdefghijk")

    def test_drops_edges_to_missing_nodes(self):
        part = {"summary": "s", "snippets": [],
                "notes": [{"seconds": 999, "heading": "h", "points": []}],
                "nodes": [{"name": "Stack", "definition": "d", "category": "concept"}],
                "edges": [{"source": "Stack", "target": "Ghost", "relation": "uses"}]}
        result = merge([part], duration=100)
        self.assertEqual(result["edges"], [])
        self.assertEqual(result["notes"][0]["seconds"], 100)

    def test_html_is_escaped(self):
        bad = "</script><img src=x onerror=alert(1)>"
        lecture = {"video_id": "abcdefghijk", "title": bad, "channel": bad,
                   "summary": bad, "notes": [], "snippets": [], "edges": [],
                   "nodes": [{"name": bad, "definition": bad, "category": "concept"}]}
        self.assertNotIn("<img", build({"lectures": [lecture]}))


if __name__ == "__main__":
    unittest.main()
