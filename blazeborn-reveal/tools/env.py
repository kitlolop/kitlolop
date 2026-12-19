import sys, subprocess, numpy as np
f, step = sys.argv[1], float(sys.argv[2])
raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32)/32768
n = int(8000*step)
out=[]
for i in range(0, len(x), n):
    r = np.sqrt(np.mean(x[i:i+n]**2)+1e-12); out.append(f"{i/8000:.1f}:{20*np.log10(r):.0f}")
print(f, ' '.join(out))
