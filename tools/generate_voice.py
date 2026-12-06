#!/usr/bin/env python3
"""Generate a narration WAV from a marked Markdown script using local Kokoro TTS.

No API key or paid service is used. Model weights are downloaded by Hugging Face
on first run and cached outside the repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SCRIPT_START = "<!-- SCRIPT:START -->"
SCRIPT_END = "<!-- SCRIPT:END -->"
SAMPLE_RATE = 24_000


def read_script(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    start = source.find(SCRIPT_START)
    end = source.find(SCRIPT_END)
    if start < 0 or end < 0 or end <= start:
        raise ValueError(
            f"{path}: expected {SCRIPT_START} ... {SCRIPT_END} markers"
        )
    text = source[start + len(SCRIPT_START):end]
    # Bracketed directions are production notes, never spoken narration.
    text = re.sub(r"\[[^\]]*\]", " ", text)
    # Treat dashes and ellipses as word boundaries for TTS/token alignment.
    text = re.sub(r"[\u2010-\u2015\u2212-]", " ", text)
    text = re.sub(r"(?:\.{2,}|\u2026)", " ", text)
    # Preserve paragraph boundaries so Kokoro synthesizes manageable sentence groups.
    paragraphs = [" ".join(part.split()) for part in re.split(r"\n\s*\n", text.strip()) if part.strip()]
    text = "\n".join(paragraphs)
    if not text:
        raise ValueError(f"{path}: script block is empty")
    return text


def self_test() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "script.md"
        path.write_text(
            f"Header\n{SCRIPT_START}\nHello, world.\n{SCRIPT_END}\nFooter",
            encoding="utf-8",
        )
        assert read_script(path) == "Hello, world."
        path.write_text(f"{SCRIPT_START}Hello [shocked] world—not Sicily… really.{SCRIPT_END}", encoding="utf-8")
        assert read_script(path) == "Hello world not Sicily really."
        path.write_text(f"{SCRIPT_START}First sentence.\\n\\nSecond sentence.{SCRIPT_END}", encoding="utf-8")
        assert read_script(path) == "First sentence.\\nSecond sentence."
        path.write_text("No markers", encoding="utf-8")
        try:
            read_script(path)
        except ValueError:
            pass
        else:
            raise AssertionError("missing markers should fail")
    print("generate_voice.py self-test: PASS")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", type=Path, help="Markdown file with SCRIPT markers")
    parser.add_argument("--out", type=Path, help="Output WAV path")
    parser.add_argument("--voice", help="Override video.config.json voiceName")
    parser.add_argument("--speed", type=float, help="Override video.config.json voice speed")
    parser.add_argument("--force", action="store_true", help="Replace existing output files")
    parser.add_argument("--self-test", action="store_true", help="Run tests without loading Kokoro")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return 0
    if args.script is None or args.out is None:
        parser.error("--script and --out are required unless --self-test is used")
    config_path = Path(__file__).resolve().parents[1] / "video.config.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
        voice_config = config["voice"]
        voice = args.voice or voice_config["voiceName"]
        speed = args.speed if args.speed is not None else float(voice_config["speed"])
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f"cannot read voice settings from {config_path}: {exc}")
    if not 0.5 <= speed <= 2.0:
        parser.error("--speed must be between 0.5 and 2.0")
    if not re.fullmatch(r"[a-z]{2}_[a-z0-9_]+", voice):
        parser.error("--voice must be a Kokoro voice name such as af_heart")
    if not args.script.is_file():
        parser.error(f"script file not found: {args.script}")
    sidecar = args.out.with_suffix(".json")
    if (args.out.exists() or sidecar.exists()) and not args.force:
        parser.error(f"output or metadata already exists for {args.out} (use --force to replace it)")

    try:
        text = read_script(args.script)
        print(f"Loading Kokoro voice {voice} on CPU...", flush=True)
        from kokoro import KPipeline
        import numpy as np
        import soundfile as sf

        pipeline = KPipeline(lang_code="a")
        chunks = []
        for _graphemes, _phonemes, audio in pipeline(
            text, voice=voice, speed=speed, split_pattern=r"\n+"
        ):
            if audio is None:
                continue
            if hasattr(audio, "detach"):
                audio = audio.detach().cpu().numpy()
            chunk = np.asarray(audio, dtype=np.float32).reshape(-1)
            if chunk.size:
                chunks.append(chunk)

        if not chunks:
            raise RuntimeError("Kokoro returned no audio")
        samples = np.concatenate(chunks)
        if not np.isfinite(samples).all():
            raise RuntimeError("generated audio contains NaN or infinite samples")
        peak = float(np.max(np.abs(samples)))
        if peak < 1e-5:
            raise RuntimeError("generated audio is silent")

        args.out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(args.out, samples, SAMPLE_RATE, subtype="PCM_16")
        duration = len(samples) / SAMPLE_RATE
        metadata = {
            "version": 1,
            "engine": "kokoro",
            "voice": voice,
            "language": "en-US",
            "speed": speed,
            "sampleRate": SAMPLE_RATE,
            "channels": 1,
            "durationSeconds": round(duration, 3),
            "script": str(args.script),
            "scriptSha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "output": str(args.out),
        }
        sidecar.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        print(f"Saved {args.out} ({duration:.2f}s, 24 kHz mono PCM-16)")
        print(f"Saved {sidecar}")
        return 0
    except Exception as exc:
        print(f"voice generation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
