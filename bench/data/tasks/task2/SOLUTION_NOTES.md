# task2 — Korean string/encoding handling (2 places, 1 file)

File: `korean.py`

1. `has_batchim`: final consonant (jongseong) index is `(code - 0xAC00) % 28`, not `% 21` (21 is the medial vowel count). Fix: `% 28 != 0`.
2. `truncate_utf8`: compares/slices by character count, not UTF-8 bytes. Fix: encode, slice to max_bytes, decode with `errors="ignore"` (or loop by char accumulating byte length).

Failing before fix: test_josa_without_batchim, test_josa_various_words, test_truncate_korean_fits_bytes (3 of 6). (test_josa_with_batchim passes by coincidence with % 21.)
