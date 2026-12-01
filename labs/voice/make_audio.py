import subprocess, json, time, sys
sys.path.insert(0, "..")
from tok_measure import S
items = [("en", "Rishi", s) for s in S["English"]] + [("hi", "Lekha", s) for s in S["Hindi"]]
meta, tts_times = [], []
for i, (lang, voice, text) in enumerate(items):
    base = f"{lang}{i}"
    t = time.perf_counter(); subprocess.run(["say", "-v", voice, "-o", f"{base}.aiff", text], check=True); tts_times.append(time.perf_counter() - t)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{base}.aiff", "-ar", "16000", "-ac", "1", f"{base}_16k.wav"], check=True)
    # telephone path: 8 kHz G.711 mu-law, then back to 16 kHz for the model
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{base}.aiff", "-ar", "8000", "-ac", "1", "-c:a", "pcm_mulaw", f"{base}_8k.wav"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{base}_8k.wav", "-ar", "16000", f"{base}_tel.wav"], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{base}_16k.wav"], capture_output=True, text=True).stdout)
    meta.append({"id": base, "lang": lang, "text": text, "dur": dur})
json.dump(meta, open("meta.json", "w"), ensure_ascii=False)
print(f"{len(meta)} utterances, avg duration {sum(m['dur'] for m in meta)/len(meta):.1f}s; TTS (say, full file) avg {sum(tts_times)/len(tts_times):.2f}s")
