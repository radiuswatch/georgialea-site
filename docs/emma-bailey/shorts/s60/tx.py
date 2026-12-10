# Sandbox: transcribe narrations with word timings (n*.wav -> n*.json).
import sys, json, os
from faster_whisper import WhisperModel
m = WhisperModel('small', compute_type='int8')
for f in sys.argv[1:]:
    out = f.replace('.wav', '.json')
    if os.path.exists(out): continue
    segs, _ = m.transcribe(f, word_timestamps=True)
    W = [{'w': w.word, 's': round(w.start, 2), 'e': round(w.end, 2)} for s in segs for w in s.words]
    json.dump(W, open(out, 'w'))
    print(os.path.basename(f), ' '.join(x['w'].strip() for x in W)[:300], flush=True)
