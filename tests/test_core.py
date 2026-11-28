import unittest

from tiny_x11_selection_target import (
    MIME_TO_TARGET,
    TARGET_TO_MIME,
    UnknownMimeError,
    UnknownTargetError,
    mime_to_target,
    target_to_mime,
)


class TargetToMimeTests(unittest.TestCase):
    def test_utf8_string(self):
        self.assertEqual(target_to_mime("UTF8_STRING"), "text/plain;charset=utf-8")

    def test_compound_text(self):
        self.assertEqual(
            target_to_mime("COMPOUND_TEXT"), "text/plain;charset=iso-2022-jp"
        )

    def test_text_and_string_share_iso_8859_1(self):
        self.assertEqual(target_to_mime("TEXT"), "text/plain;charset=iso-8859-1")
        self.assertEqual(target_to_mime("STRING"), "text/plain;charset=iso-8859-1")

    def test_unknown_target_raises(self):
        with self.assertRaises(UnknownTargetError):
            target_to_mime("not-a-target")

    def test_lookup_is_case_sensitive(self):
        # X11 atom names are compared byte-for-byte, so a lowercased name is
        # not the same atom and must not silently resolve.
        with self.assertRaises(UnknownTargetError):
            target_to_mime("utf8_string")

    def test_empty_target_raises(self):
        with self.assertRaises(UnknownTargetError):
            target_to_mime("")


class MimeToTargetTests(unittest.TestCase):
    def test_utf8(self):
        self.assertEqual(mime_to_target("text/plain;charset=utf-8"), "UTF8_STRING")

    def test_iso_2022_jp(self):
        self.assertEqual(
            mime_to_target("text/plain;charset=iso-2022-jp"), "COMPOUND_TEXT"
        )

    def test_iso_8859_1_prefers_text(self):
        # Both TEXT and STRING map to this MIME type; TEXT is declared first
        # and therefore wins.
        self.assertEqual(mime_to_target("text/plain;charset=iso-8859-1"), "TEXT")

    def test_unknown_mime_raises(self):
        with self.assertRaises(UnknownMimeError):
            mime_to_target("application/octet-stream")

    def test_bare_text_plain_is_not_special_cased(self):
        # We deliberately do not strip or invent a charset parameter.
        with self.assertRaises(UnknownMimeError):
            mime_to_target("text/plain")

    def test_empty_mime_raises(self):
        with self.assertRaises(UnknownMimeError):
            mime_to_target("")


class TableTests(unittest.TestCase):
    def test_tables_are_consistent(self):
        for target, mime in TARGET_TO_MIME.items():
            self.assertEqual(target_to_mime(target), mime)

    def test_mime_to_target_has_no_extra_keys(self):
        self.assertEqual(set(MIME_TO_TARGET), set(TARGET_TO_MIME.values()))

    def test_round_trip_via_preferred_target(self):
        for mime in MIME_TO_TARGET:
            target = mime_to_target(mime)
            self.assertEqual(target_to_mime(target), mime)


if __name__ == "__main__":
    unittest.main()
