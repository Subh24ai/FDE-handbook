import json, time, re, unicodedata
import jiwer
from faster_whisper import WhisperModel
import wave, numpy as np
def load(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
meta = json.load(open("meta.json"))
def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    s = re.sub(r"[^\w\s]", " ", s)            # drop punctuation (keeps Devanagari letters and matras)
    return " ".join(s.split())
for size in ["small", "large-v3-turbo"]:
    model = WhisperModel(size, device="cpu", compute_type="int8")
    model.transcribe(load("en0_16k.wav"))            # warm-up
    for path in ["16k", "tel"]:
        for lang in ["en", "hi"]:
            refs, hyps, secs, dur = [], [], 0, 0
            for m in [x for x in meta if x["lang"] == lang]:
                t = time.perf_counter()
                segs, _ = model.transcribe(load(f"{m['id']}_{path}.wav"), language=lang, beam_size=5)
                text = " ".join(s.text for s in segs)
                secs += time.perf_counter() - t; dur += m["dur"]
                refs.append(norm(m["text"])); hyps.append(norm(text))
            wer, cer = jiwer.wer(refs, hyps), jiwer.cer(refs, hyps)
            print(f"{size:15s} {path:4s} {lang}: WER={wer:.3f} CER={cer:.3f}  RTF={secs/dur:.2f}  ({secs/len(refs):.2f}s per {dur/len(refs):.1f}s clip)")
    if size == "small":
        segs, _ = model.transcribe(load("hi5_tel.wav"), language="hi"); print("  sample hi tel:", " ".join(s.text for s in segs)[:120])
