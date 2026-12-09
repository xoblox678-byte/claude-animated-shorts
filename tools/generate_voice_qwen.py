#!/usr/bin/env python3
"""Generate one continuous narration take with the approved Qwen3-TTS voice prompt.

The .pt prompt is created from the user's approved Qwen VoiceDesign audition using
the official Qwen3-TTS Base demo's Save Voice feature. Keep that prompt private;
never commit it to this public repository.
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
MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"


def read_script(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    start = source.find(SCRIPT_START)
    end = source.find(SCRIPT_END)
    if start < 0 or end < 0 or end <= start:
        raise ValueError(f"{path}: expected {SCRIPT_START} ... {SCRIPT_END} markers")
    text = source[start + len(SCRIPT_START):end]
    # Remove production-only bracketed directions, but preserve punctuation:
    # Qwen uses punctuation and pauses to shape expressive delivery.
    text = re.sub(r"\[[^\]]*\]", " ", text)
    text = " ".join(text.split())
    if not text:
        raise ValueError(f"{path}: script block is empty")
    return text


def self_test() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "script.md"
        path.write_text(
            f"{SCRIPT_START}\nWait... WHAT?! [shocked] That's impossible—right?\n{SCRIPT_END}",
            encoding="utf-8",
        )
        assert read_script(path) == "Wait... WHAT?! That's impossible—right?"
        path.write_text("No markers", encoding="utf-8")
        try:
            read_script(path)
        except ValueError:
            pass
        else:
            raise AssertionError("missing markers should fail")
    print("generate_voice_qwen.py self-test: PASS")


def load_prompt(path: Path):
    import torch
    from qwen_tts import VoiceClonePromptItem

    payload = torch.load(path, map_location="cpu", weights_only=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list) or not payload["items"]:
        raise ValueError("Invalid Qwen voice prompt file: expected a non-empty 'items' list")

    items = []
    for raw in payload["items"]:
        if not isinstance(raw, dict):
            raise ValueError("Invalid Qwen voice prompt item")
        ref_code = raw.get("ref_code")
        if ref_code is not None and not torch.is_tensor(ref_code):
            ref_code = torch.tensor(ref_code)
        ref_spk = raw.get("ref_spk_embedding")
        if ref_spk is None:
            raise ValueError("Qwen voice prompt is missing ref_spk_embedding")
        if not torch.is_tensor(ref_spk):
            ref_spk = torch.tensor(ref_spk)
        items.append(
            VoiceClonePromptItem(
                ref_code=ref_code,
                ref_spk_embedding=ref_spk,
                x_vector_only_mode=bool(raw.get("x_vector_only_mode", False)),
                icl_mode=bool(raw.get("icl_mode", not bool(raw.get("x_vector_only_mode", False)))),
                ref_text=raw.get("ref_text"),
            )
        )
    return items


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", type=Path)
    parser.add_argument("--voice-prompt", type=Path, help="Private .pt file saved by Qwen3-TTS Base demo")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--language", default="English")
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return 0
    if args.script is None or args.voice_prompt is None or args.out is None:
        parser.error("--script, --voice-prompt, and --out are required")
    if not args.script.is_file():
        parser.error(f"script file not found: {args.script}")
    if not args.voice_prompt.is_file():
        parser.error(f"voice prompt file not found: {args.voice_prompt}")
    sidecar = args.out.with_suffix(".json")
    if (args.out.exists() or sidecar.exists()) and not args.force:
        parser.error(f"output already exists for {args.out}; use --force only to intentionally replace it")

    try:
        import numpy as np
        import soundfile as sf
        import torch
        from qwen_tts import Qwen3TTSModel

        if not torch.cuda.is_available():
            raise RuntimeError("A CUDA GPU is required. Run this script in a GPU-backed free Colab session.")
        text = read_script(args.script)
        prompt_items = load_prompt(args.voice_prompt)

        print(f"Loading {MODEL_ID} on {args.device} (float16, SDPA)...", flush=True)
        model = Qwen3TTSModel.from_pretrained(
            MODEL_ID,
            device_map=args.device,
            dtype=torch.float16,
            attn_implementation="sdpa",
        )
        print("Generating one continuous narration take...", flush=True)
        wavs, sample_rate = model.generate_voice_clone(
            text=text,
            language=args.language,
            voice_clone_prompt=prompt_items,
            non_streaming_mode=True,
        )
        if not wavs:
            raise RuntimeError("Qwen3-TTS returned no audio")
        samples = np.asarray(wavs[0], dtype=np.float32).reshape(-1)
        if not samples.size or not np.isfinite(samples).all():
            raise RuntimeError("Generated audio is empty or contains invalid samples")
        peak = float(np.max(np.abs(samples)))
        if peak < 1e-5:
            raise RuntimeError("Generated audio is silent")

        args.out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(args.out, samples, sample_rate, subtype="PCM_16")
        duration = len(samples) / sample_rate
        metadata = {
            "version": 1,
            "engine": "qwen3-tts",
            "model": MODEL_ID,
            "voiceId": "qwen3_official_narrator",
            "mode": "saved_voice_design_prompt",
            "language": args.language,
            "sampleRate": int(sample_rate),
            "channels": 1,
            "durationSeconds": round(duration, 3),
            "script": str(args.script),
            "scriptSha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "voicePromptSha256": hashlib.sha256(args.voice_prompt.read_bytes()).hexdigest(),
            "output": str(args.out),
        }
        sidecar.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        print(f"Saved {args.out} ({duration:.2f}s, {sample_rate} Hz mono PCM-16)")
        print(f"Saved {sidecar}")
        return 0
    except Exception as exc:
        print(f"Qwen narration generation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
