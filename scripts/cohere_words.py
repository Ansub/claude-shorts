#!/usr/bin/env python3
"""Word-level transcription of many wav files with Cohere Transcribe 2 (verbatim: um/uh and repeats kept).

Usage (run with the Cohere env's python, see python_path()):
  cohere_words.py <list.json> <out.json>
    list.json  ["a.wav", "b.wav", ...]
    out.json   {"a.wav": [{"text": " word", "offsets": {"from": ms, "to": ms}}, ...], ...}
               (same shape as `whisper-cli -ml 1 -sow -oj`, so callers keep their parsing)

Optional upgrade over whisper.cpp, used automatically when its env exists (ASR=whisper turns it off).
Tested 2026-12-07 on real talking-head takes against whisper.cpp large-v3: word times within 50 ms of a
forced aligner for 91% of words (whisper: 11%), no made-up words over silence or room tone, fillers kept,
same accuracy as whisper turbo. Needs Python 3.11+ and PyTorch; fast on Apple silicon or an NVIDIA GPU.

Model loads once per call (~5 s), then each chunk takes a few tens of ms on Apple silicon.
Env: COHERE_MODEL (default CohereLabs/cohere-transcribe-2.0; the -nano model is near-identical and lighter),
     COHERE_BATCH (default 16).
Setup, once:  uv venv --python=3.11 ~/.local/share/asr/cohere-env
              uv pip install --python ~/.local/share/asr/cohere-env/bin/python \
                "transformers[torch,audio] @ git+https://github.com/huggingface/transformers@b11ef225d51d27a4638f58061ba2c5a26b0a43d2"
"""
import json, os, subprocess, sys, tempfile

ENV_PY = os.path.expanduser(os.environ.get("COHERE_PYTHON", "~/.local/share/asr/cohere-env/bin/python"))


def python_path():
    """The Cohere env's python, or None when it isn't installed (callers then fall back to whisper)."""
    if os.environ.get("ASR", "").lower() == "whisper": return None
    return ENV_PY if os.path.isfile(ENV_PY) else None


def run(wavs):
    """Transcribe wavs in one model load. Returns {wav: whisper-style word segments}. Raises if it fails."""
    py = python_path()
    if not py: raise RuntimeError("Cohere env not installed")
    with tempfile.TemporaryDirectory() as td:
        lst, out = os.path.join(td, "in.json"), os.path.join(td, "out.json")
        json.dump(list(wavs), open(lst, "w"))
        subprocess.run([py, "-I", os.path.abspath(__file__), lst, out], check=True, stderr=subprocess.DEVNULL)
        return json.load(open(out))


def _main(lst, out):
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor
    mid = os.environ.get("COHERE_MODEL", "CohereLabs/cohere-transcribe-2.0")
    bs = int(os.environ.get("COHERE_BATCH", "16"))
    dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float32 if dev == "cpu" else torch.float16
    proc = AutoProcessor.from_pretrained(mid)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(mid, dtype=dtype).to(dev)
    wavs = json.load(open(lst)); res = {}
    for i in range(0, len(wavs), bs):
        batch = wavs[i:i + bs]
        inp = proc.apply_transcription_request(batch, language="en", transcript_mode="verbatim").to(dev, dtype=model.dtype)
        with torch.inference_mode():
            o = model.generate(**inp, return_alignment_logits=True)
        txt = proc.decode(o.sequences, skip_special_tokens=True)
        ts = proc.align_word_timestamps(txt, o.alignment_logits, inp["attention_mask"], language="en",
                                        audio_chunk_index=inp["audio_chunk_index"])
        for wav, t in zip(batch, ts):
            res[wav] = [{"text": " " + c["text"], "offsets": {"from": int(round(c["timestamp"][0] * 1000)),
                                                             "to": int(round(c["timestamp"][1] * 1000))}}
                        for c in t["chunks"] if c["text"].strip()]
    json.dump(res, open(out, "w"))


if __name__ == "__main__":
    _main(sys.argv[1], sys.argv[2])
