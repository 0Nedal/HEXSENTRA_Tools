import hashlib
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from ai_Assistant import CTFAssistant
from file_Hash import calculate_file_hash, verify_hash
from hash_Cracker import (
    crack_with_mask,
    crack_with_wordlist,
    generate_mask_candidates,
    identify_hash,
    parse_mask,
)
from password_Generator import generate_password, strength_checker
from result_Exporter import save_result


class ToolkitTests(unittest.TestCase):
    def test_hash_identification(self):
        self.assertEqual(identify_hash(hashlib.md5(b"hello").hexdigest()), "MD5")
        self.assertEqual(identify_hash("not-a-hash"), "Unknown")

    def test_file_hash_and_verification(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.txt"
            path.write_text("hello", encoding="utf-8")
            value, error = calculate_file_hash(path, "sha256")
            self.assertIsNone(error)
            self.assertTrue(verify_hash(path, value)[0])

    def test_wordlist_cracker(self):
        expected = hashlib.md5(b"admin").hexdigest()
        self.assertEqual(crack_with_wordlist(expected, hash_type="MD5"), "admin")

    def test_mask_parsing_and_escaping(self):
        self.assertEqual(parse_mask("?l?u?d?s??"), ["?l", "?u", "?d", "?s", "?"])

    def test_mask_candidate_generation(self):
        candidates = list(generate_mask_candidates("a?d", max_candidates=20))
        self.assertEqual(candidates, ["a0", "a1", "a2", "a3", "a4",
                                      "a5", "a6", "a7", "a8", "a9"])

    def test_bounded_mask_cracker(self):
        expected = hashlib.md5(b"ab7").hexdigest()
        self.assertEqual(
            crack_with_mask(expected, "?l?l?d", max_candidates=26 * 26 * 10),
            "ab7",
        )

    def test_mask_limits(self):
        with self.assertRaises(ValueError):
            list(generate_mask_candidates("?a?a", max_candidates=10))
        with self.assertRaises(ValueError):
            list(generate_mask_candidates("?l?l?l", max_length=2))
        expected = hashlib.md5(b"a").hexdigest()
        self.assertIsNone(crack_with_mask(expected, "?l", timeout=0))
        self.assertIsNone(crack_with_mask(expected, "?u?l?l?l?l"))

    def test_password_generation(self):
        password = generate_password(24)
        self.assertEqual(len(password), 24)
        self.assertIn(strength_checker(password)[0], ("Strong", "Very Strong"))

    def test_assistant_suggests_tools(self):
        assistant = CTFAssistant()
        self.assertEqual(assistant.suggest_tool("scan a website")[0], "web scanner")
        self.assertEqual(assistant.suggest_tool("generate a password")[0], "password generator")

    def test_json_export(self):
        with tempfile.TemporaryDirectory() as folder:
            output = save_result("test", {"ok": True}, Path(folder) / "report.json")
            self.assertTrue(output.is_file())
            self.assertIn('"ok": true', output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
