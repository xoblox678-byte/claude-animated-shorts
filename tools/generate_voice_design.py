#!/usr/bin/env python3
"""Generate continuous narration directly with Qwen3-TTS VoiceDesign; no reference audio or cloning."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path

SCRIPT_START = "<!-- SCRIPT:START -->"
SCRIPT_END = "<!-- SCRIPT:END -->"
MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"
VOICE_INSTRUCTION = (
    "A young adult male American storyteller with a naturally rich, slightly gritty voice. "
    "Extremely expressive, charismatic and emotionally dynamic. Delivers stories with "
    "explosive excitement, dramatic suspense, sharp comedic timing and strong vocal emphasis. "
    "Rapid but crystal-clear speech. Sounds like a real enthusiastic human narrator, never "
    "flat, synthetic or monotonous. Use dramatic pitch variation and natural conversational "
    "texture. Keep the delivery energetic and emotionally engaging throughout."
)

def extract_script(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    start, end = source.find(SCRIPT_START), source.find(SCRIPT_END)
    if start < 0 or end < 0 or end <= start:
        raise ValueError(f"{path}: expected script markers")
    text = re.sub(r"\[[^\]]*\]", " ", source[start + len(SCRIPT_START):end])
    text = " ".join(text.split())
    if not text:
        raise ValueError(f"{path}: script block is empty")
    return text

def self_test():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "test.md"
        p.write_text(f"{SCRIPT_START}\nWait... WHAT?! [shocked] That's impossible—right?\n{SCRIPT_END}")
        assert extract_script(p) == "Wait... WHAT?! That's impossible—right?"
    print("generate_voice_design.py self-test: PASS")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--script", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--language", default="English")
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if a.script is None or a.out is None:
        ap.error("--script and --out are required")
    if not a.script.is_file():
        ap.error(f"script file not found: {a.script}")
    sidecar = a.out.with_suffix(".json")
    if (a.out.exists() or sidecar.exists()) and not a.force:
        ap.error(f"output already exists for {a.out}; choose another path or use --force")
    try:
        import numpy as np
        import soundfile as sf
        import torch
        from qwen_tts import Qwen3TTSModel
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU required; use a free GPU-backed Colab session when available.")
        narration = extract_script(a.script)
        model = Qwen3TTSModel.from_pretrained(
            MODEL_ID, device_map=a.device, dtype=torch.float16, attn_implementation="sdpa"
        )
        wavs, sr = model.generate_voice_design(
            text=narration, language=a.language, instruct=VOICE_INSTRUCTION
        )
        if not wavs:
            raise RuntimeError("Qwen3-TTS returned no audio")
        samples = np.asarray(wavs[0], dtype=np.float32).reshape(-1)
        if not samples.size or not np.isfinite(samples).all() or float(np.max(np.abs(samples))) < 1e-5:
            raise RuntimeError("Generated audio is empty, invalid, or silent")
        a.out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(a.out, samples, sr, subtype="PCM_16")
        duration = len(samples) / sr
        metadata = {
            "version": 1, "engine": "qwen3-tts", "model": MODEL_ID,
            "voiceId": "qwen3_official_narrator", "mode": "voice_design_no_reference_audio",
            "language": a.language, "voiceInstruction": VOICE_INSTRUCTION,
            "voiceInstructionSha256": hashlib.sha256(VOICE_INSTRUCTION.encode()).hexdigest(),
            "sampleRate": int(sr), "channels": 1, "durationSeconds": round(duration, 3),
            "script": str(a.script), "scriptSha256": hashlib.sha256(narration.encode()).hexdigest(),
            "output": str(a.out)
        }
        sidecar.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        print(f"Saved {a.out} ({duration:.2f}s, {sr} Hz mono PCM-16)")
        print(f"Saved {sidecar}")
        return 0
    except Exception as exc:
        print(f"Qwen VoiceDesign generation failed: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
