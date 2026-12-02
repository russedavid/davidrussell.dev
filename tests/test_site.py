import unittest
from starlette.testclient import TestClient

from main import app


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_existing_pages_and_removed_routes(self):
        for path in ("/", "/about", "/projects", "/projects/story-copilot", "/projects/career-workbench", "/projects/otsc", "/blog", "/blog/fury-road-redemption", "/public/sun.png"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        for path in ("/.sesskey", "/main.py", "/requirements.txt", "/public/%2e%2e/main.py", "/tools", "/check-aqi", "/projects/frontline", "/projects/qwen-ttrpg", "/projects/ml-compiler-lab", "/projects/tile-accelerator"):
            with self.subTest(removed=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_only_three_selected_projects_and_no_tools_nav(self):
        for path in ("/", "/projects", "/sitemap.xml"):
            text = self.client.get(path).text
            for slug in ("story-copilot", "career-workbench", "otsc"):
                self.assertIn(f"/projects/{slug}", text)
            for excluded in ("/tools", "/projects/frontline", "/projects/qwen-ttrpg", "/projects/ml-compiler-lab", "/projects/tile-accelerator"):
                self.assertNotIn(excluded, text)

    def test_career_project_navigation_and_fictional_walkthrough(self):
        response = self.client.get("/projects/career-workbench")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Career research and resume drafting", response.text)
        self.assertIn("https://github.com/russedavid/career-workbench", response.text)
        self.assertIn("authenticated Codex CLI", response.text)
        self.assertIn("Fixed, self-authored fictional example", response.text)
        fragment = self.client.get("/projects/career-workbench/walkthrough/1", headers={"HX-Request": "true"})
        self.assertIn("Remove the unsupported reduction claim", fragment.text)
        self.assertNotIn("<html", fragment.text)
        self.assertEqual(self.client.get("/projects/career-workbench/walkthrough/9").status_code, 404)
        self.assertIn("Write the contribution that is supported", self.client.get("/projects/career-workbench?step=2").text)
        self.assertIn("Separate the contribution from the team result", self.client.get("/projects/career-workbench?step=bad").text)

    def test_otsc_and_story_copilot_pages(self):
        otsc = self.client.get("/projects/otsc")
        self.assertEqual(otsc.status_code, 200)
        self.assertIn("https://github.com/russedavid/over-the-shoulder", otsc.text)
        fragment = self.client.get("/projects/otsc/walkthrough/1", headers={"HX-Request": "true"})
        self.assertEqual(fragment.status_code, 200)
        self.assertNotIn("<html", fragment.text)
        self.assertEqual(self.client.get("/projects/otsc/walkthrough/9").status_code, 404)

        story = self.client.get("/projects/story-copilot")
        self.assertEqual(story.status_code, 200)
        self.assertIn("https://github.com/russedavid/story-copilot", story.text)
        self.assertNotIn("/projects/qwen-ttrpg", story.text)


if __name__ == "__main__":
    unittest.main()
