import json, sys, subprocess
from vieneu import Vieneu
tts = Vieneu(); L = json.load(open(sys.argv[1])); out = sys.argv[2]
for i, (t, txt) in enumerate(L):
    a = tts.infer(txt, voice=(sys.argv[3] if len(sys.argv) > 3 else "Adam"), temperature=0.8); f = f"{out}/v{i:02d}.wav"; tts.save(a, f)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
    print(i, t, round(d,2), round(t+d,2), txt, flush=True)
