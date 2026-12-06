#!/usr/bin/env python3
r"""
align_words.py - turn a voice recording and its script into words.json (times in SECONDS).

Steps:
  1. ffmpeg converts the recording to a 16 kHz mono WAV (any common phone format works).
  2. faster-whisper (free, runs on the CPU) listens and returns every word with start/end times.
  3. The recognised words are matched onto the words of YOUR script, so words.json keeps your
     spelling ("seventy", not "70"). Words Whisper missed get times interpolated between their
     neighbours and are listed in the report.
  4. validate_words.py checks the result. A problem makes this script exit with code 1.

Outputs (in --out-dir): words.json and align_report.md. If the result is not trusted (too few words matched,
or the validator found errors) the words are saved as words.rejected.json instead, so nothing uses them by
accident. The recording itself is never copied or stored.

Usage:
  python tools/align_words.py --audio recording.m4a --script production/scripts/test10.md --out-dir outputs/test10

Debug / test mode (skips Whisper; feed pre-made recognised words):
  python tools/align_words.py --recognized-json rec.json --audio-seconds 10 \
      --script production/scripts/test10.md --out-dir outputs/test10

Self-test (needs neither ffmpeg nor Whisper):
  python tools/align_words.py --self-test

Needs: Python 3.12, ffmpeg on PATH (only when --audio is used), and "pip install -r tools/requirements.txt"
(only when Whisper is used).

Exit codes: 0 = ok, 1 = alignment or validation problem, 2 = usage or file problem.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_words import MIN_WORD_SECONDS, norm, read_script, script_tokens, validate_words  # noqa: E402

MIN_MATCH_RATIO = 0.80      # below this share of matched script words the result is not trusted
LOW_PROBABILITY = 0.50      # words Whisper was unsure about are listed in the report


# ---------------------------------------------------------------- audio
def convert_to_wav(src: str, dst: str, rate: int = 16000) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(rate), "-c:a", "pcm_s16le", dst],
        check=True,
    )


def wav_seconds(path: str) -> float:
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def recognize(wav_path: str, model_name: str, language: str, threads: int) -> list:
    """Run faster-whisper on the CPU. Returns [{"word","start","end","probability"}, ...]."""
    from faster_whisper import WhisperModel  # imported here so the tests do not need it

    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=threads)
    segments, _info = model.transcribe(
        wav_path,
        language=language,
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,                     # remove long silent regions that can destabilize word timestamps
        condition_on_previous_text=False,
        # Do not feed the full script as an initial prompt: it caused Whisper to hallucinate
        # script-like words that were not actually present in the audio.
    )
    out = []
    for seg in segments:                     # segments is a generator: this runs the model
        for w in seg.words or []:
            out.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end),
                        "probability": float(getattr(w, "probability", 1.0))})
    return out


# ---------------------------------------------------------------- alignment
def _spread(indices: list, tokens: list, t0: float, t1: float, times: list) -> None:
    """Share the time span t0..t1 between the script words in `indices` (longer words get more)."""
    n = len(indices)
    if t1 - t0 < MIN_WORD_SECONDS * n:
        t1 = t0 + MIN_WORD_SECONDS * n       # no room: give every word the minimum (the validator may complain)
    weights = [len(norm(tokens[i])) + 1 for i in indices]
    total = float(sum(weights))
    cursor = t0
    for i, wt in zip(indices, weights):
        span = (t1 - t0) * wt / total
        times[i] = (cursor, cursor + span)
        cursor += span


def _repair_order(times: list, tokens: list) -> int:
    """Whisper can report several words with the SAME (or a backwards) start time, usually zero-length
    words next to a silence trimmed by the VAD filter. Captions need strictly increasing starts, so each
    such run of words is re-spread over the time the run really occupies (the run's first start up to
    the next trustworthy start). Nothing is dropped and the audio span is never extended past the next
    word. Returns how many words were moved."""
    n, moved, a = len(times), 0, 1
    while a < n:
        if times[a][0] >= times[a - 1][0] + MIN_WORD_SECONDS - 1e-9:
            a += 1
            continue
        first = a - 1                                    # the run starts at the word BEFORE the first bad start
        b = a
        while b < n and times[b][0] < times[b - 1][0] + MIN_WORD_SECONDS - 1e-9:
            b += 1
        t0 = times[first][0]
        t1 = max(times[k][1] for k in range(first, b))
        if b < n and times[b][0] > t0:
            t1 = min(t1, times[b][0]) if times[b][0] - t0 >= MIN_WORD_SECONDS * (b - first) else t1
        _spread(list(range(first, b)), tokens, t0, t1, times)
        moved += b - first
        a = b
    return moved


_ONES = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen".split())}
_TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
_PLAIN_INT = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")


def _number_from_words(word: str):
    """0-99 written as ONE word ('seventy', 'nineteen', 'twentyone'), or None. norm() has already
    removed the hyphen of 'twenty-one'. Longer numbers are several words, so they never get here."""
    if word in _ONES:
        return _ONES[word]
    if word in _TENS:
        return _TENS[word]
    for tens, value in _TENS.items():
        if word.startswith(tens):
            rest = word[len(tens):]
            if rest in _ONES and 1 <= _ONES[rest] <= 9:
                return value + _ONES[rest]
    return None


def _number_from_digits(raw: str):
    """A plain whole number such as '70' or '1,000' (surrounding punctuation ignored), else None.
    Decimals ('3.5'), percentages ('50%'), money ('$20') and ordinals ('2nd') are NOT plain numbers."""
    t = raw.strip(".,;:!?\"'()[]")
    return int(t.replace(",", "")) if _PLAIN_INT.fullmatch(t) else None


def _similar(a: str, b: str, raw_a=None, raw_b=None) -> bool:
    """Is the recognised word plausibly the script word? (a, b are normalised; raw_a, raw_b are the
    original tokens, which are needed to tell '70' from '7.0' or '70%'.)

    Numbers are matched by VALUE only: '70' matches 'seventy', but not '71', 'seventeen' or 'soldiers'.
    Anything that contains a digit but is not a plain whole number never matches.
    Ordinary words match when their letters are similar enough ('soldier' / 'soldiers')."""
    raw_a = a if raw_a is None else raw_a
    raw_b = b if raw_b is None else raw_b
    a_digits = any(ch.isdigit() for ch in raw_a)
    b_digits = any(ch.isdigit() for ch in raw_b)
    if a_digits or b_digits:
        va = _number_from_digits(raw_a) if a_digits else _number_from_words(a)
        vb = _number_from_digits(raw_b) if b_digits else _number_from_words(b)
        if va is not None and vb is not None:
            return va == vb
        # Preserve identical decimals, percentages, money, and ordinals when only
        # surrounding punctuation differs. Do not normalize internal punctuation:
        # 3.5 must still never match 35.
        if a_digits and b_digits:
            clean_a = raw_a.strip(".,;:!?\\\"'()[]")
            clean_b = raw_b.strip(".,;:!?\\\"'()[]")
            return clean_a == clean_b
        return False
    va, vb = _number_from_words(a), _number_from_words(b)
    if va is not None or vb is not None:                 # a number word is only ever matched to the same number
        return va is not None and vb is not None and va == vb
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.5


def _group_value(words: list):
    """0-999 spoken as several words ('one hundred and five', 'twenty three'), or None."""
    value = 0
    rest = words
    if len(words) >= 2 and words[1] == "hundred" and words[0] in _ONES and 1 <= _ONES[words[0]] <= 9:
        value = _ONES[words[0]] * 100
        rest = words[2:]
        if rest and rest[0] == "and":
            rest = rest[1:]
            if not rest:
                return None                                  # a dangling "and"
        elif not rest:
            return value
    if len(rest) == 1:
        v = _number_from_words(rest[0])
        if v is None or (value and v == 0):
            return None
        return value + v
    if len(rest) == 2 and rest[0] in _TENS and rest[1] in _ONES and 1 <= _ONES[rest[1]] <= 9:
        return value + _TENS[rest[0]] + _ONES[rest[1]]
    return None


def _number_from_word_sequence(words: list):
    """A standard whole number up to 999,999,999 spoken as words ('one thousand', 'two thousand and
    twenty four'), or None. Years spoken in pairs ('eighteen thirty one') are NOT supported."""
    if not words:
        return None
    rest = list(words)
    total = 0
    for name, scale in (("million", 1_000_000), ("thousand", 1000)):
        if name in rest:
            k = rest.index(name)
            left = _group_value(rest[:k])
            if not left:
                return None
            total += left * scale
            rest = rest[k + 1:]
            if len(rest) > 1 and rest[0] == "and":
                rest = rest[1:]
    if not rest:
        return total or None
    tail = _group_value(rest)
    return None if tail is None else total + tail


def _group_number(norm_words: list, raw_words: list):
    """Numeric value of a group of words: one plain number written in digits ('1,000'), or number words."""
    if len(raw_words) == 1 and any(ch.isdigit() for ch in raw_words[0]):
        return _number_from_digits(raw_words[0])
    if any(ch.isdigit() for tok in raw_words for ch in tok):
        return None                                          # digits mixed with other words
    return _number_from_word_sequence(norm_words)


def _group_matches(s_norm: list, s_raw: list, r_norm: list, r_raw: list) -> bool:
    """Do several script words and a DIFFERENT number of recognised words plausibly say the same thing?
    ('Everything' / 'every thing', or '1,000' / 'one thousand'.) Anything unrelated is rejected."""
    sv, rv = _group_number(s_norm, s_raw), _group_number(r_norm, r_raw)
    if sv is not None or rv is not None:                     # numbers: only the same value matches
        return sv is not None and rv is not None and sv == rv
    if any(ch.isdigit() for tok in s_raw + r_raw for ch in tok):
        return False                                         # digits that are not a plain whole number
    joined_script, joined_heard = "".join(s_norm), "".join(r_norm)
    return difflib.SequenceMatcher(None, joined_script, joined_heard).ratio() >= 0.8


def align(tokens: list, recognized: list, audio_seconds=None) -> dict:
    """Match recognised words onto script tokens. Returns times plus statistics."""
    n = len(tokens)
    s_norm = [norm(t) for t in tokens]
    r_norm = [norm(r["word"]) for r in recognized]
    matcher = difflib.SequenceMatcher(a=s_norm, b=r_norm, autojunk=False)

    times: list = [None] * n
    kind = [""] * n
    prob: list = [None] * n
    dropped = 0

    def take(i, j, label):
        times[i] = (float(recognized[j]["start"]), float(recognized[j]["end"]))
        kind[i] = label
        prob[i] = recognized[j].get("probability")

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                si, rj = i1 + k, j1 + k
                # norm() removes punctuation, including decimal points. Do not let
                # different digit-bearing tokens such as "3.5" and "35" become equal.
                raw_script, raw_heard = tokens[si], recognized[rj]["word"]
                if (raw_script != raw_heard
                        and (any(ch.isdigit() for ch in raw_script)
                             or any(ch.isdigit() for ch in raw_heard))
                        and not _similar(s_norm[si], r_norm[rj], raw_script, raw_heard)):
                    dropped += 1
                else:
                    take(si, rj, "exact")
        elif tag == "replace":
            if (i2 - i1) == (j2 - j1):                       # same count: usually the same word, heard or spelled differently
                for k in range(i2 - i1):
                    a, b = s_norm[i1 + k], r_norm[j1 + k]
                    if _similar(a, b, tokens[i1 + k], recognized[j1 + k]["word"]):
                        take(i1 + k, j1 + k, "fuzzy")
                    else:
                        dropped += 1                         # an unrelated word (for example "uh"): the script word is interpolated
            else:                                            # different count: a split or a merge of the SAME words?
                s_idx, r_idx = range(i1, i2), range(j1, j2)
                if _group_matches([s_norm[i] for i in s_idx], [tokens[i] for i in s_idx],
                                  [r_norm[j] for j in r_idx], [recognized[j]["word"] for j in r_idx]):
                    _spread(list(s_idx), tokens, float(recognized[j1]["start"]), float(recognized[j2 - 1]["end"]), times)
                    for i in s_idx:
                        kind[i] = "spread"
                else:                                        # unrelated words: the script words are interpolated instead
                    dropped += j2 - j1
        elif tag == "insert":
            dropped += j2 - j1                               # extra words Whisper heard that are not in the script
        # "delete" = script words Whisper missed: filled in below

    # fill the remaining gaps between neighbours
    i = 0
    while i < n:
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < n and times[j] is None:
            j += 1
        left = times[i - 1][1] if i > 0 else 0.0
        if j < n:
            right = times[j][0]
        else:
            right = audio_seconds if audio_seconds is not None else left + 0.4 * (j - i)
        _spread(list(range(i, j)), tokens, left, right, times)
        for k in range(i, j):
            kind[k] = "interpolated"
        i = j

    order_repaired = _repair_order(times, tokens)

    # tidy: trim tiny overlaps, then round
    words = []
    for i in range(n):
        start, end = times[i]
        if i + 1 < n and end > times[i + 1][0]:
            end = max(start + MIN_WORD_SECONDS, times[i + 1][0])
        words.append([start, max(end, start + MIN_WORD_SECONDS)])
    out = []
    for i, (start, end) in enumerate(words):
        start, end = round(start, 3), round(end, 3)
        if end <= start:
            end = round(start + MIN_WORD_SECONDS, 3)
        out.append({"text": tokens[i], "start": start, "end": end})

    matched = sum(1 for k in kind if k in ("exact", "fuzzy"))
    return {
        "words": out,
        "kinds": kind,
        "probabilities": prob,
        "stats": {
            "script_words": n,
            "recognized_words": len(recognized),
            "exact": kind.count("exact"),
            "fuzzy": kind.count("fuzzy"),
            "spread": kind.count("spread"),
            "interpolated": kind.count("interpolated"),
            "dropped_extra_words": dropped,
            "order_repaired": order_repaired,
            "match_ratio": round(matched / n, 3) if n else 0.0,
        },
    }


# ---------------------------------------------------------------- report
def build_report(result: dict, validation: dict, model: str, language: str) -> str:
    st = result["stats"]
    lines = [
        "# Alignment report",
        "",
        "No audio is stored here. Times are in seconds.",
        "",
        f"- Model: `{model}` (language `{language}`)",
        f"- Script words: {st['script_words']}   |   words Whisper heard: {st['recognized_words']}",
        f"- Exact matches: {st['exact']}   |   fuzzy matches (spelled differently): {st['fuzzy']}",
        f"- Spread over a span: {st['spread']}   |   interpolated (missed by Whisper): {st['interpolated']}",
        f"- Extra words dropped: {st['dropped_extra_words']}   |   words re-spread to fix non-increasing starts: {st['order_repaired']}   |   match ratio: {st['match_ratio']}",
        "",
    ]
    check = [(w, k, p) for w, k, p in zip(result["words"], result["kinds"], result["probabilities"])
             if k not in ("exact",) or (p is not None and p < LOW_PROBABILITY)]
    if check:
        lines.append("## Words to check by ear")
        for w, k, p in check:
            note = k if p is None else f"{k}, confidence {p:.2f}"
            lines.append(f"- \"{w['text']}\" at {w['start']}-{w['end']} s ({note})")
        lines.append("")
    lines.append("## Validation")
    for e in validation["errors"]:
        lines.append(f"- ERROR: {e}")
    for w in validation["warnings"]:
        lines.append(f"- WARNING: {w}")
    if not validation["errors"] and not validation["warnings"]:
        lines.append("- No errors, no warnings.")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- self-test
def _run_self_test() -> int:
    """Built-in tests. They need neither ffmpeg nor faster-whisper."""
    import io
    from contextlib import redirect_stdout

    tests = []

    def test(fn):
        tests.append(fn)
        return fn

    @test
    def numbers_that_are_equal_are_accepted():
        cases = [("seventy", "70", "seventy", "70"), ("70", "seventy", "70", "seventy"),
                 ("twentyone", "21", "twenty-one", "21"), ("21", "twentyone", "21", "twenty-one"),
                 ("zero", "0", "zero", "0"), ("nineteen", "19", "nineteen", "19."),
                 ("fortyfive", "45", "forty-five", "45"), ("seven", "7", "seven", "7")]
        for a, b, ra, rb in cases:
            assert _similar(a, b, ra, rb), (a, b)

    @test
    def numbers_that_differ_are_rejected():
        cases = [("seventy", "71"), ("seventy", "17"), ("seventy", "seventeen"), ("thirteen", "thirty"),
                 ("seven", "70"), ("fifty", "fifteen"), ("twentyone", "12"), ("1831", "eighteen")]
        for a, b in cases:
            assert not _similar(a, b, a, b), (a, b)

    @test
    def a_digit_never_matches_an_ordinary_word():
        for a, b in [("soldiers", "70"), ("70", "soldiers"), ("it", "5"), ("bridge", "2"), ("march", "1831")]:
            assert not _similar(a, b, a, b), (a, b)

    @test
    def decimals_percentages_money_and_ordinals_are_not_whole_numbers():
        cases = [("seven", "7.5", "seven", "7.5"), ("three", "35", "three", "3.5"), ("fifty", "50", "fifty", "50%"),
                 ("twenty", "20", "twenty", "$20"), ("second", "2nd", "second", "2nd"), ("two", "2", "two", "2.0")]
        for a, b, ra, rb in cases:
            assert not _similar(a, b, ra, rb), (ra, rb)

    @test
    def a_number_word_is_not_matched_to_a_non_number_word():
        for a, b in [("two", "to"), ("one", "won"), ("seventy", "seventh"), ("ten", "tent")]:
            assert not _similar(a, b, a, b), (a, b)

    @test
    def ordinary_words_still_match_by_letters():
        for a, b in [("soldiers", "soldier"), ("color", "colour"), ("rhythm", "rythm")]:
            assert _similar(a, b, a, b), (a, b)
        for a, b in [("it", "uh"), ("bridge", "solid"), ("what", "everything")]:
            assert not _similar(a, b, a, b), (a, b)

    def one(tokens, heard):
        rec = [{"word": w, "start": 0.5 * i, "end": 0.5 * i + 0.4, "probability": 0.9} for i, w in enumerate(heard)]
        return align(tokens, rec, 10.0)

    @test
    def number_word_sequences():
        f = _number_from_word_sequence
        ok = {("one", "hundred"): 100, ("one", "hundred", "and", "five"): 105, ("one", "thousand"): 1000,
              ("two", "thousand", "and", "twenty", "four"): 2024, ("twenty", "three"): 23, ("seventy",): 70,
              ("three", "hundred", "twentyone"): 321, ("two", "million", "five"): 2000005}
        for words, value in ok.items():
            assert f(list(words)) == value, (words, f(list(words)))
        for words in [("eighteen", "thirty", "one"), ("one", "one"), ("hundred",), ("one", "hundred", "and"),
                      ("thousand",), ("one", "thousand", "thousand"), ("twenty", "twenty"), ("every", "thing")]:
            assert f(list(words)) is None, (words, f(list(words)))

    @test
    def a_split_word_is_still_spread():
        r = one(["What", "Everything."], ["what", "every", "thing"])
        assert r["kinds"] == ["exact", "spread"] and r["stats"]["dropped_extra_words"] == 0, r["kinds"]

    @test
    def a_merged_word_is_still_spread():
        r = one(["every", "thing", "now"], ["everything", "now"])
        assert r["kinds"] == ["spread", "spread", "exact"], r["kinds"]

    @test
    def unrelated_words_of_a_different_count_are_rejected():
        r = one(["Then", "seventy", "soldiers"], ["then", "hello", "world", "soldiers"])
        assert r["kinds"] == ["exact", "interpolated", "exact"], r["kinds"]
        assert r["stats"]["dropped_extra_words"] == 2, r["stats"]
        r = one(["this", "bridge"], ["foo", "bar", "baz"])
        assert r["kinds"] == ["interpolated", "interpolated"] and r["stats"]["dropped_extra_words"] == 3, r
        r = one(["Everything.", "now"], ["nothing", "to", "see", "now"])
        assert r["kinds"] == ["interpolated", "exact"], r["kinds"]

    @test
    def a_number_split_into_words_matches_only_the_same_value():
        for digits, words in (("1,000", ["one", "thousand"]), ("100", ["one", "hundred"]),
                              ("2024", ["two", "thousand", "and", "twenty", "four"]), ("21", ["twenty", "one"])):
            r = one(["Then", digits, "soldiers"], ["then"] + words + ["soldiers"])
            assert r["kinds"] == ["exact", "spread", "exact"], (digits, r["kinds"])
        for digits, words in (("1,001", ["one", "thousand"]), ("200", ["one", "hundred"]),
                              ("1831", ["eighteen", "thirty", "one"]), ("3.5", ["three", "and", "a", "half"])):
            r = one(["Then", digits, "soldiers"], ["then"] + words + ["soldiers"])
            assert r["kinds"] == ["exact", "interpolated", "exact"], (digits, r["kinds"])
            assert r["stats"]["dropped_extra_words"] == len(words), (digits, r["stats"])

    @test
    def several_script_words_against_unrelated_words_are_rejected():
        r = one(["perfect", "rhythm", "now"], ["perfect", "x", "y", "z", "now"])
        assert r["kinds"] == ["exact", "interpolated", "exact"] and r["stats"]["dropped_extra_words"] == 3, r

    @test
    def align_matches_seventy_with_70():
        r = one(["Then", "seventy", "soldiers"], ["then", "70", "soldiers"])
        assert r["kinds"] == ["exact", "fuzzy", "exact"], r["kinds"]

    @test
    def equal_normalized_decimal_and_integer_are_not_confused():
        r = one(["Then", "3.5", "soldiers"], ["then", "35", "soldiers"])
        assert r["kinds"] == ["exact", "interpolated", "exact"], r["kinds"]
        assert r["stats"]["dropped_extra_words"] == 1, r["stats"]
        r = one(["Then", "3.5", "soldiers"], ["then", "3.5", "soldiers"])
        assert r["kinds"] == ["exact", "exact", "exact"], r["kinds"]

    @test
    def numeric_tokens_match_when_only_surrounding_punctuation_differs():
        for script_word, heard_word in (("3.5,", "3.5"), ("50%,", "50%"), ("$20.", "$20"), ("2nd,", "2nd")):
            r = one(["Then", script_word, "soldiers"], ["then", heard_word, "soldiers"])
            assert r["kinds"] == ["exact", "exact", "exact"], (script_word, heard_word, r["kinds"])
        r = one(["Then", "3.5", "soldiers"], ["then", "35", "soldiers"])
        assert r["kinds"] == ["exact", "interpolated", "exact"], r["kinds"]

    @test
    def align_does_not_match_seventy_with_seventeen_or_71():
        for wrong in ("seventeen", "71"):
            r = one(["Then", "seventy", "soldiers"], ["then", wrong, "soldiers"])
            assert r["kinds"] == ["exact", "interpolated", "exact"], (wrong, r["kinds"])
            assert r["stats"]["dropped_extra_words"] == 1

    @test
    def align_does_not_let_70_steal_an_unrelated_word():
        r = one(["across", "it", "in"], ["across", "70", "in"])
        assert r["kinds"] == ["exact", "interpolated", "exact"], r["kinds"]

    @test
    def align_ignores_an_extra_uh_and_recovers_a_missed_word():
        r = one(["across", "it", "in"], ["across", "uh", "in"])
        assert r["kinds"] == ["exact", "interpolated", "exact"] and r["stats"]["dropped_extra_words"] == 1, r

    @test
    def align_spreads_a_word_heard_as_two():
        r = one(["What", "Everything."], ["what", "every", "thing"])
        assert r["kinds"] == ["exact", "spread"], r["kinds"]

    @test
    def bad_alignment_is_saved_as_rejected_and_good_as_words_json():
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp, "s.md")
            script.write_text("<!-- SCRIPT:START -->\nThis bridge looks solid.\n<!-- SCRIPT:END -->\n", encoding="utf-8")
            good = [{"word": w, "start": 0.4 * i, "end": 0.4 * i + 0.3, "probability": 0.9}
                    for i, w in enumerate(["this", "bridge", "looks", "solid"])]
            bad = [{"word": w, "start": 0.4 * i, "end": 0.4 * i + 0.3, "probability": 0.9} for i, w in enumerate(["x", "y", "z"])]
            for name, rec, code in (("good", good, 0), ("bad", bad, 1)):
                Path(tmp, name + ".json").write_text(json.dumps(rec), encoding="utf-8")
                with redirect_stdout(io.StringIO()):
                    got = main(["--recognized-json", str(Path(tmp, name + ".json")), "--audio-seconds", "3",
                                "--script", str(script), "--out-dir", str(Path(tmp, "out_" + name))])
                assert got == code, (name, got)
            assert Path(tmp, "out_good", "words.json").exists()
            assert Path(tmp, "out_bad", "words.rejected.json").exists() and not Path(tmp, "out_bad", "words.json").exists()

    @test
    def repeated_start_times_are_repaired_not_dropped():
        # Whisper-style output: "the man bought" all reported at the same instant
        rec = [{"word": w, "start": st, "end": en, "probability": 0.9} for w, st, en in
               [("the", 0.30, 0.30), ("man", 0.30, 0.30), ("bought", 0.30, 0.90), ("a", 0.90, 1.00), ("ticket", 1.00, 1.50)]]
        r = align(["The", "man", "bought", "a", "ticket"], rec, 3.0)
        w = r["words"]
        assert [x["text"] for x in w] == ["The", "man", "bought", "a", "ticket"]
        assert all(b["start"] > a["start"] for a, b in zip(w, w[1:])), w
        assert all(a["end"] <= b["start"] + 1e-6 for a, b in zip(w, w[1:])), w
        assert w[0]["start"] == 0.3 and w[2]["end"] <= 0.9 + 1e-6, w
        assert r["stats"]["order_repaired"] == 3, r["stats"]
        assert not validate_words({"words": w}, "The man bought a ticket", 3.0)["errors"]

    @test
    def backwards_start_time_is_repaired():
        rec = [{"word": w, "start": st, "end": en, "probability": 0.9} for w, st, en in
               [("this", 1.0, 1.3), ("bridge", 0.9, 1.5), ("looks", 1.5, 1.8)]]
        w = align(["This", "bridge", "looks"], rec, 3.0)["words"]
        assert all(b["start"] > a["start"] for a, b in zip(w, w[1:])), w
        assert not validate_words({"words": w}, "This bridge looks", 3.0)["errors"]

    @test
    def clean_timings_are_left_untouched():
        r = one(["a", "b", "c"], ["a", "b", "c"])
        assert r["stats"]["order_repaired"] == 0
        assert [(x["start"], x["end"]) for x in r["words"]] == [(0.0, 0.4), (0.5, 0.9), (1.0, 1.4)], r["words"]

    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {fn.__name__}: {exc}")
    print(f"\n{len(tests) - failed} passed, {failed} failed")
    return 1 if failed else 0


# ---------------------------------------------------------------- command line
def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Recording + script -> words.json (seconds) and a report.")
    p.add_argument("--audio", help="the recording (m4a, wav, mp3, opus, ...)")
    p.add_argument("--script", help="script markdown file with SCRIPT:START/END markers")
    p.add_argument("--out-dir", help="folder for words.json and align_report.md")
    p.add_argument("--model", default="small", help="faster-whisper model (default: small)")
    p.add_argument("--language", default="en")
    p.add_argument("--threads", type=int, default=0, help="CPU threads (0 = all)")
    p.add_argument("--recognized-json", help="test mode: use these recognised words instead of running Whisper")
    p.add_argument("--audio-seconds", type=float, help="audio length (needed with --recognized-json and no --audio)")
    p.add_argument("--self-test", action="store_true", help="run the built-in tests and exit")
    args = p.parse_args(argv)

    if args.self_test:
        return _run_self_test()
    if not args.script or not args.out_dir:
        p.error("--script and --out-dir are required (or use --self-test)")

    try:
        script_text = read_script(args.script)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read the script: {exc}", file=sys.stderr)
        return 2
    tokens = script_tokens(script_text)
    if not tokens:
        print("ERROR: the script is empty", file=sys.stderr)
        return 2
    if not args.audio and not args.recognized_json:
        print("ERROR: give --audio (normal use) or --recognized-json (test mode)", file=sys.stderr)
        return 2

    audio_seconds = args.audio_seconds
    recognized = None
    try:
        if args.recognized_json:
            raw = json.loads(Path(args.recognized_json).read_text(encoding="utf-8"))
            recognized = raw["words"] if isinstance(raw, dict) else raw
        with tempfile.TemporaryDirectory() as tmp:
            if args.audio:
                if not Path(args.audio).is_file():
                    print("ERROR: the audio file was not found", file=sys.stderr)
                    return 2
                wav = os.path.join(tmp, "audio16k.wav")
                convert_to_wav(args.audio, wav)
                audio_seconds = wav_seconds(wav)
                if recognized is None:
                    threads = args.threads or (os.cpu_count() or 2)
                    recognized = recognize(wav, args.model, args.language, threads)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    result = align(tokens, recognized, audio_seconds)
    if os.environ.get("ALIGN_DEBUG") == "1":
        print("WHISPER TRANSCRIPT: " + " ".join(str(item.get("word", "")) for item in recognized), flush=True)
    data = {"version": 1, "language": args.language, "generator": "tools/align_words.py", "words": result["words"]}
    validation = validate_words(data, script_text, audio_seconds)

    st = result["stats"]
    # only a trusted result is called words.json; anything else is saved as words.rejected.json so that
    # nothing downstream can pick it up by accident
    trusted = st["match_ratio"] >= MIN_MATCH_RATIO and not validation["errors"]
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / ("words.json" if trusted else "words.rejected.json")).write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = build_report(result, validation, args.model, args.language)
    if not trusted:
        report = report.replace("# Alignment report\n", "# Alignment report - REJECTED (saved as words.rejected.json)\n", 1)
    (out / "align_report.md").write_text(report, encoding="utf-8")

    print(f"words: {st['script_words']} | exact {st['exact']} fuzzy {st['fuzzy']} spread {st['spread']} "
          f"interpolated {st['interpolated']} | dropped extras {st['dropped_extra_words']} | match ratio {st['match_ratio']}")
    for e in validation["errors"]:
        print(f"ERROR: {e}")
    for w in validation["warnings"]:
        print(f"WARNING: {w}")
    if st["match_ratio"] < MIN_MATCH_RATIO:
        print(f"ERROR: only {st['match_ratio']:.0%} of the script words were matched (minimum {MIN_MATCH_RATIO:.0%}); "
              "check the recording and the script")
        return 1
    return 1 if validation["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())