"""Run python -m unittest -v without a live API key."""
import unittest
from unittest.mock import patch

import qa


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.chunks = qa.load_chunks()

    def test_policy_files(self):
        self.assertEqual(len(self.chunks), 7)
        self.assertEqual({c["source"] for c in self.chunks},
                         {"damage_claims.txt", "delivery.txt", "returns.txt"})

    def test_synonyms(self):
        self.assertEqual(qa.get_keywords("My shipment shattered!"), {"parcel", "damaged"})

    def test_top_results(self):
        for query, source, evidence in [
            ("How long does express delivery take?", "delivery.txt", "1 to 2"),
            ("How do I request a return pickup?", "returns.txt", "7 calendar"),
            ("How do I report a damaged parcel?", "damage_claims.txt", "48 hours"),
            ("When do tracking updates appear?", "delivery.txt", "12 hours"),
        ]:
            with self.subTest(query=query):
                result = qa.retrieve(query, self.chunks)[0]
                self.assertEqual(result["source"], source)
                self.assertIn(evidence, result["text"])

    def test_limit_and_unique_words(self):
        ranked = qa.retrieve("parcel parcel delivery", self.chunks)
        self.assertEqual(len(ranked), 3)
        self.assertEqual([r["score"] for r in ranked], [2, 1, 1])

    @patch("qa.OpenAI")
    def test_no_results_skip_model(self, client):
        result = qa.retrieve("Cryptocurrency wallets?", self.chunks)
        self.assertEqual(result, [])
        self.assertIn("couldn't find", qa.generate_answer("Cryptocurrency wallets?", result))
        client.assert_not_called()

    @patch("qa.OpenAI")
    def test_prompt_contains_evidence(self, client):
        create = client.return_value.chat.completions.create
        create.return_value.choices[0].message.content = "See delivery.txt"
        question = "Express delivery?"
        results = qa.retrieve(question, self.chunks, limit=1)
        self.assertEqual(qa.generate_answer(question, results), "See delivery.txt")
        prompt = create.call_args.kwargs["messages"][1]["content"]
        self.assertIn("delivery.txt", prompt)
        self.assertIn(results[0]["text"], prompt)
        self.assertIn(question, prompt)


if __name__ == "__main__":
    unittest.main()
