import base64
import unittest

from app import (
    DEFAULT_FRICTION,
    DEFAULT_SPARK,
    SCOPES,
    _markdown_download_link,
    blueprint_markdown,
    make_concept,
)


class MakeConceptTests(unittest.TestCase):
    def test_default_fusion_is_stable_and_uses_both_ingredients(self):
        first = make_concept(DEFAULT_SPARK, DEFAULT_FRICTION)
        second = make_concept(DEFAULT_SPARK, DEFAULT_FRICTION)

        self.assertEqual(first, second)
        self.assertIn(DEFAULT_SPARK, first["shape"])
        self.assertIn(DEFAULT_FRICTION, first["shape"])

    def test_build_outline_matches_selected_scope(self):
        concept = make_concept(
            "night markets",
            "forgetting to take breaks",
            scope="Big vision",
        )

        self.assertEqual(concept["scope"], "Big vision")
        self.assertEqual(concept["build"], (
            ("Design the first-time journey", "Help each person understand where to begin."),
            ("Grow a useful library", "Make community contributions easy to explore."),
            ("Close the feedback loop", "Learn what helps while minimizing personal data."),
        ))

    def test_empty_ingredients_are_rejected(self):
        with self.assertRaises(ValueError):
            make_concept("   ", DEFAULT_FRICTION)

    def test_ingredients_longer_than_64_characters_are_rejected(self):
        with self.assertRaises(ValueError):
            make_concept("x" * 65, DEFAULT_FRICTION)

    def test_invalid_options_are_rejected(self):
        with self.assertRaises(ValueError):
            make_concept(DEFAULT_SPARK, DEFAULT_FRICTION, scope="Sometime")

    def test_blueprint_contains_the_demo_and_build_checklist(self):
        concept = make_concept(DEFAULT_SPARK, DEFAULT_FRICTION, scope=SCOPES[0])

        blueprint = blueprint_markdown(concept)

        self.assertIn(f"# {concept['name']}", blueprint)
        self.assertIn("## The 30-second demo", blueprint)
        first_title, first_description = concept["build"][0]
        self.assertIn(f"- [ ] **{first_title}:** {first_description}", blueprint)

    def test_download_link_has_markdown_filename_and_exact_content(self):
        markdown = "# Soft Signal\n\nA small idea.\n"
        link = _markdown_download_link(markdown, "soft-signal-build-card.md")

        self.assertIn('download="soft-signal-build-card.md"', link)
        encoded = link.split(
            'href="data:text/markdown;charset=utf-8;base64,', 1
        )[1].split('"', 1)[0]
        self.assertEqual(base64.b64decode(encoded).decode("utf-8"), markdown)


if __name__ == "__main__":
    unittest.main()
