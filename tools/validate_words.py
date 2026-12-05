#!/usr/bin/env python3
r"""
validate_words.py - check a words.json file (and optionally a shot plan) before it is used.

words.json format. ALL TIMES ARE IN SECONDS:
{
  "version": 1,
  "language": "en",
  "words": [ {"text": "This", "start": 0.35, "end": 0.55}, ... ]
}

Uses only the Python standard library (no install needed).

Usage:
  python tools/validate_words.py --words production/voice/test10/words.sample.json \
      --script production/scripts/test10.md --audio-seconds 10 \
      --shotplan production/shotplans/test10.json
  python tools/validate_words.py --self-test

Exit codes: 0 = no errors (warnings are allowed), 1 = validation errors, 2 = usage or file problem.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

# ---- limits (seconds) ----
MIN_WORD_SECONDS = 0.02          # every word must last at least this long
MAX_WORD_SECONDS = 2.0           # longer words only produce a warning
MAX_GAP_SECONDS = 3.0            # longer silences only produce a warning
MIN_WORDS_PER_SECOND = 1.0       # speaking-rate sanity check (warning)
MAX_WORDS_PER_SECOND = 6.0
OVERLAP_TOLERANCE = 1e-6
AUDIO_TAIL_TOLERANCE = 0.25      # last word may end this long after the audio ends
SCRIPT_START = "<!-- SCRIPT:START -->"
SCRIPT_END = "<!-- SCRIPT:END -->"


class PlanError(Exception):
    """A problem in the shot plan (for example an anchor word that is not in words.json)."""


# ---------------------------------------------------------------- helpers
def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def to_frame(seconds: float, fps: float) -> int:
    """Seconds -> frame number. Same rounding as JavaScript Math.round for positive numbers
    (Python's round() would round halves to even, which can differ by one frame)."""
    return int(math.floor(seconds * fps + 0.5))


def norm(token: str) -> str:
    """Lower-case a word and remove punctuation, so 'solid.' matches 'solid'."""
    return re.sub(r"[^\w']+", "", token.lower()).strip("'")


def read_script(path) -> str:
    """Read the script text between the SCRIPT:START and SCRIPT:END markers of a markdown file."""
    text = Path(path).read_text(encoding="utf-8")
    a = text.find(SCRIPT_START)
    b = text.find(SCRIPT_END)
    if a < 0 or b < 0 or b < a:
        raise ValueError(f"{path}: missing the {SCRIPT_START} ... {SCRIPT_END} markers")
    text = text[a + len(SCRIPT_START):b]
    # Remove bracketed delivery notes and split punctuation that can merge caption tokens.
    text = re.sub(r"\\[[^\\]]*\\]", " ", text)
    text = re.sub(r"[\\u2010-\\u2015\\u2212-]", " ", text)
    text = re.sub(r"(?:\\.{2,}|\\u2026)", " ", text)
    return " ".join(text.split())


def script_tokens(script_text: str) -> list:
    # read_script() already removes stage notes and separates dash/ellipsis boundaries.
    return script_text.split()


# ---------------------------------------------------------------- words.json
def validate_words(data, script_text=None, audio_seconds=None) -> dict:
    """Return {"errors": [...], "warnings": [...], "stats": {...}, "words": [clean words]}."""
    errors: list = []
    warnings: list = []
    stats: dict = {}
    result = {"errors": errors, "warnings": warnings, "stats": stats, "words": []}

    if not isinstance(data, dict):
        errors.append('the top level must be an object like {"words": [...]}')
        return result
    raw = data.get("words")
    if not isinstance(raw, list):
        errors.append('missing the "words" list')
        return result
    if not raw:
        errors.append('the "words" list is empty')
        return result

    words = []
    used_word_key = 0
    for i, item in enumerate(raw, 1):
        label = f"word #{i}"
        if not isinstance(item, dict):
            errors.append(f"{label}: not an object")
            continue
        if isinstance(item.get("text"), str):
            text = item["text"]
        elif isinstance(item.get("word"), str):
            text = item["word"]
            used_word_key += 1
        else:
            text = ""
        text = " ".join(text.split())
        if not text:
            errors.append(f"{label}: empty or missing text")
            continue
        label = f'{label} ("{text}")'
        start, end = item.get("start"), item.get("end")
        if not is_number(start) or not is_number(end):
            errors.append(f"{label}: start and end must be numbers (seconds)")
            continue
        if start < 0:
            errors.append(f"{label}: start is negative")
            continue
        if end < start + MIN_WORD_SECONDS - 1e-9:
            errors.append(f"{label}: end must be at least {MIN_WORD_SECONDS}s after start (start={start}, end={end})")
            continue
        words.append({"text": text, "start": float(start), "end": float(end), "index": i})

    if used_word_key:
        warnings.append(f'{used_word_key} word(s) use the key "word"; the standard key is "text"')
    if not words:
        errors.append("no usable words")
        return result

    # order and overlaps
    for a, b in zip(words, words[1:]):
        if b["start"] <= a["start"]:
            errors.append(f'word #{b["index"]} ("{b["text"]}"): start times must increase')
        elif a["end"] > b["start"] + OVERLAP_TOLERANCE:
            errors.append(
                f'word #{a["index"]} ("{a["text"]}") overlaps the next word '
                f'(ends {a["end"]}, next starts {b["start"]})'
            )

    # units and audio length
    last_end = max(w["end"] for w in words)
    stats["words"] = len(words)
    stats["last_end_seconds"] = round(last_end, 3)
    if audio_seconds is not None:
        stats["audio_seconds"] = round(audio_seconds, 3)
        if last_end > audio_seconds + AUDIO_TAIL_TOLERANCE:
            hint = " The values look like milliseconds, but seconds are required." if last_end > 20 * audio_seconds else ""
            errors.append(f"the last word ends at {last_end:.2f}s but the audio is only {audio_seconds:.2f}s.{hint}")
    elif last_end > 3600:
        errors.append("times above one hour: the values look like milliseconds, but seconds are required")

    # warnings: pace, long words, long silences
    spoken = sum(w["end"] - w["start"] for w in words)
    stats["speaking_seconds"] = round(spoken, 2)
    wps = len(words) / spoken if spoken > 0 else 0.0
    stats["words_per_second_while_speaking"] = round(wps, 2)
    if wps < MIN_WORDS_PER_SECOND or wps > MAX_WORDS_PER_SECOND:
        warnings.append(f"speaking rate {wps:.2f} words/s is unusual (expected about {MIN_WORDS_PER_SECOND}-{MAX_WORDS_PER_SECOND})")
    for w in words:
        if w["end"] - w["start"] > MAX_WORD_SECONDS:
            warnings.append(f'word #{w["index"]} ("{w["text"]}") lasts {w["end"] - w["start"]:.2f}s')
    for a, b in zip(words, words[1:]):
        if b["start"] - a["end"] > MAX_GAP_SECONDS:
            warnings.append(f'{b["start"] - a["end"]:.2f}s of silence between "{a["text"]}" and "{b["text"]}"')

    # script match
    if script_text is not None:
        tokens = script_tokens(script_text)
        stats["script_words"] = len(tokens)
        if len(tokens) != len(words):
            errors.append(f"the script has {len(tokens)} words but words.json has {len(words)}")
        else:
            bad = [(i + 1, t, w["text"]) for i, (t, w) in enumerate(zip(tokens, words)) if norm(t) != norm(w["text"])]
            for pos, expected, got in bad[:5]:
                errors.append(f'word #{pos}: the script says "{expected}" but words.json says "{got}"')
            if len(bad) > 5:
                errors.append(f"... and {len(bad) - 5} more script mismatches")

    result["words"] = words
    return result


# ---------------------------------------------------------------- shot plan
def anchor_frame(words, anchor, fps) -> int:
    """Frame of an anchor word: floor(start * fps + 0.5) + offsetFrames."""
    target = norm(str(anchor.get("word", "")))
    occurrence = int(anchor.get("occurrence", 1))
    offset = int(anchor.get("offsetFrames", 0))
    hits = [w for w in words if norm(w["text"]) == target]
    if not target or occurrence < 1 or len(hits) < occurrence:
        raise PlanError(f'anchor word "{anchor.get("word")}" (occurrence {occurrence}) was not found in words.json')
    return to_frame(hits[occurrence - 1]["start"], fps) + offset


def check_shotplan(plan, words, fps) -> dict:
    """Resolve the plan's word anchors into frames and check them. Returns errors, warnings, rows."""
    errors: list = []
    warnings: list = []
    rows: list = []
    result = {"errors": errors, "warnings": warnings, "rows": rows}
    try:
        total = int(plan["durationFrames"])
        segments = plan["segments"]
        if not isinstance(segments, list) or not segments:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        errors.append('the shot plan needs "durationFrames" and a non-empty "segments" list')
        return result
    if "fps" in plan and int(plan["fps"]) != int(fps):
        errors.append(f'the shot plan says {plan["fps"]} fps but {fps} fps was requested')

    starts = []
    for idx, seg in enumerate(segments):
        sid = seg.get("id", f"#{idx + 1}")
        try:
            if seg.get("cutOn"):
                starts.append(anchor_frame(words, seg["cutOn"], fps))
            elif idx == 0:
                starts.append(int(seg.get("testStart", 0)))
            else:
                raise PlanError(f"segment {sid}: every segment after the first needs a cutOn anchor")
        except PlanError as exc:
            errors.append(f"segment {sid}: {exc}" if not str(exc).startswith("segment") else str(exc))
            starts.append(None)
    if errors:
        return result
    if starts[0] != 0:
        errors.append(f"the first segment must start at frame 0 (it starts at {starts[0]})")

    for idx, seg in enumerate(segments):
        sid = seg.get("id", f"#{idx + 1}")
        start = starts[idx]
        end = starts[idx + 1] if idx + 1 < len(starts) else total
        length = end - start
        if length <= 0:
            errors.append(f"segment {sid}: no length (cuts are out of order or past the end)")
            continue
        try:
            align = seg.get("alignInternal")
            if align:
                af = anchor_frame(words, {"word": align["toWord"], "occurrence": align.get("occurrence", 1),
                                          "offsetFrames": align.get("offsetFrames", 0)}, fps)
                source_start = int(align["sourceFrame"]) - (af - start)
            else:
                source_start = int(seg["sourceStart"])
        except (PlanError, KeyError, TypeError, ValueError) as exc:
            errors.append(f"segment {sid}: cannot work out sourceStart ({exc})")
            continue
        rng = seg.get("sourceShotRange")
        if rng and (source_start < rng[0] or source_start + length > rng[1]):
            errors.append(
                f"segment {sid}: source frames {source_start}-{source_start + length} leave the original shot "
                f"range {rng[0]}-{rng[1]}"
            )
        before = seg.get("sourceMustEndBefore")
        if before is not None and source_start + length > before:
            errors.append(f"segment {sid}: source frames end at {source_start + length}, but must end before {before}")
        row = {"id": sid, "testStart": start, "length": length, "sourceStart": source_start}
        sample = seg.get("sample")
        row["matches_sample"] = (sample == {"testStart": start, "length": length, "sourceStart": source_start}) if sample else None
        if sample and not row["matches_sample"]:
            warnings.append(f"segment {sid}: differs from the sample timing {sample} (expected with a real recording)")
        rows.append(row)
    return result


# ---------------------------------------------------------------- self-test
_SAMPLE = [("This", .35, .55), ("bridge", .55, .88), ("looks", .88, 1.15), ("totally", 1.15, 1.62),
           ("solid.", 1.62, 2.12), ("Then", 2.52, 2.72), ("seventy", 2.72, 3.22), ("soldiers", 3.22, 3.75),
           ("march", 3.75, 4.10), ("across", 4.10, 4.50), ("it", 4.50, 4.62), ("in", 4.62, 4.74),
           ("perfect", 4.74, 5.16), ("rhythm.", 5.16, 5.70), ("What", 6.05, 6.25), ("could", 6.25, 6.45),
           ("possibly", 6.45, 6.90), ("go", 6.90, 7.05), ("wrong?", 7.05, 7.55), ("Everything.", 8.40, 9.20)]
_SCRIPT = ("This bridge looks totally solid. Then seventy soldiers march across it in perfect rhythm. "
           "What could possibly go wrong? Everything.")


def _data(rows=_SAMPLE):
    return {"version": 1, "language": "en", "words": [{"text": t, "start": s, "end": e} for t, s, e in rows]}


def _run_self_test() -> int:
    plan_path = Path(__file__).resolve().parent.parent / "production" / "shotplans" / "test10.json"
    tests = []

    def test(fn):
        tests.append(fn)
        return fn

    @test
    def frame_rounding_matches_javascript():
        assert [to_frame(x, 30) for x in (0.35, 2.52, 6.05, 8.4, 0.0)] == [11, 76, 182, 252, 0]

    @test
    def sample_passes():
        r = validate_words(_data(), _SCRIPT, 10.0)
        assert r["errors"] == [] and r["warnings"] == [], r

    @test
    def milliseconds_are_rejected():
        r = validate_words(_data([(t, s * 1000, e * 1000) for t, s, e in _SAMPLE]), _SCRIPT, 10.0)
        assert any("milliseconds" in e for e in r["errors"]), r["errors"]

    @test
    def overlap_is_rejected():
        rows = list(_SAMPLE)
        rows[1] = ("bridge", 0.50, 0.88)
        assert any("overlaps" in e for e in validate_words(_data(rows), _SCRIPT, 10.0)["errors"])

    @test
    def decreasing_start_is_rejected():
        rows = list(_SAMPLE)
        rows[2], rows[3] = rows[3], rows[2]
        assert any("must increase" in e for e in validate_words(_data(rows), _SCRIPT, 10.0)["errors"])

    @test
    def end_not_after_start_is_rejected():
        rows = list(_SAMPLE)
        rows[0] = ("This", 0.35, 0.35)
        assert validate_words(_data(rows), None, 10.0)["errors"]

    @test
    def bad_structure_is_rejected():
        for bad in (None, [], {}, {"words": []}, {"words": "x"}):
            assert validate_words(bad)["errors"], bad

    @test
    def string_times_are_rejected():
        assert validate_words({"words": [{"text": "a", "start": "1", "end": "2"}]})["errors"]

    @test
    def script_mismatch_is_rejected():
        assert any("script" in e for e in validate_words(_data(_SAMPLE[:-1]), _SCRIPT, 10.0)["errors"])
        rows = list(_SAMPLE)
        rows[6] = ("70", 2.72, 3.22)
        assert any("seventy" in e for e in validate_words(_data(rows), _SCRIPT, 10.0)["errors"])

    @test
    def audio_shorter_than_words_is_rejected():
        assert any("audio is only" in e for e in validate_words(_data(), _SCRIPT, 8.0)["errors"])

    @test
    def word_key_is_accepted_with_warning():
        r = validate_words({"words": [{"word": " Hi", "start": 0.1, "end": 0.4}]})
        assert not r["errors"] and any('"word"' in w for w in r["warnings"]), r

    if plan_path.exists():
        @test
        def shot_plan_matches_sample():
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            res = check_shotplan(plan, validate_words(_data())["words"], 30)
            assert res["errors"] == [] and res["warnings"] == [], res
            assert [r["matches_sample"] for r in res["rows"]] == [True, True, True, True], res["rows"]
            assert [(r["testStart"], r["length"], r["sourceStart"]) for r in res["rows"]] == [
                (0, 74, 140), (74, 106, 534), (180, 70, 850), (250, 50, 1037)]

        @test
        def shot_plan_rejects_missing_anchor_word():
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            words = [w for w in validate_words(_data())["words"] if norm(w["text"]) != "then"]
            assert check_shotplan(plan, words, 30)["errors"]

        @test
        def shot_plan_rejects_source_outside_original_shot():
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            # "What ..." starts 0.5 s later, so segment S2 grows to 121 frames and would run past the
            # end of original shot 5 (frame 643)
            rows = [(t, s + (0.5 if i >= 14 else 0), e + (0.5 if i >= 14 else 0)) for i, (t, s, e) in enumerate(_SAMPLE)]
            res = check_shotplan(plan, validate_words(_data(rows))["words"], 30)
            assert any("S2" in e and "original shot range" in e for e in res["errors"]), res

    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {fn.__name__}: {exc}")
    if not plan_path.exists():
        print("SKIP  shot plan tests (production/shotplans/test10.json not found)")
    print(f"\n{len(tests) - failed} passed, {failed} failed")
    return 1 if failed else 0


# ---------------------------------------------------------------- command line
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate words.json (times in seconds) and an optional shot plan.")
    parser.add_argument("--words", help="path to words.json")
    parser.add_argument("--script", help="path to the script markdown file (checks the words match)")
    parser.add_argument("--audio-seconds", type=float, help="length of the audio in seconds")
    parser.add_argument("--fps", type=float, default=30, help="video frame rate (default 30)")
    parser.add_argument("--shotplan", help="path to a shot plan JSON to resolve and check")
    parser.add_argument("--self-test", action="store_true", help="run the built-in tests and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        return _run_self_test()
    if not args.words:
        parser.error("--words is required (or use --self-test)")
    try:
        data = json.loads(Path(args.words).read_text(encoding="utf-8"))
        script_text = read_script(args.script) if args.script else None
        plan = json.loads(Path(args.shotplan).read_text(encoding="utf-8")) if args.shotplan else None
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2

    report = validate_words(data, script_text, args.audio_seconds)
    errors, warnings = list(report["errors"]), list(report["warnings"])
    print("words.json:", ", ".join(f"{k}={v}" for k, v in report["stats"].items()) or "(no stats)")
    if plan is not None and report["words"]:
        plan_report = check_shotplan(plan, report["words"], args.fps)
        errors += plan_report["errors"]
        warnings += plan_report["warnings"]
        for row in plan_report["rows"]:
            print(f"  segment {row['id']}: test frames {row['testStart']}-{row['testStart'] + row['length']} "
                  f"({row['length']} f) <- original frame {row['sourceStart']}"
                  + ("  [matches sample]" if row["matches_sample"] else ""))
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    print("RESULT:", "FAILED" if errors else "OK", f"({len(errors)} error(s), {len(warnings)} warning(s))")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
