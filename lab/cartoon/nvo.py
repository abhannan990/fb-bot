from kokoro_onnx import Kokoro; import soundfile as sf, json, numpy as np
k=Kokoro('/root/kok/kokoro.onnx','/root/kok/voices.bin')
L=[(0.4,"Normandy. Nineteen forty-four.",0.9),(3.0,"I was alone on watch...",0.88),(5.1,"when I heard it.",0.88),(8.3,"One click... from the dark field.",0.85),(11.6,"And I had no idea who was out there.",0.9)]
SR=24000; out=np.zeros(int(15*SR)); caps=[]
for t,txt,sp in L:
    a,sr=k.create(txt,voice='am_michael',speed=sp,lang='en-us'); s=int(t*SR); out[s:s+len(a)]+=a[:len(out)-s]; caps.append([t,t+len(a)/sr+0.25,txt])
sf.write('nvo.wav',out,SR); json.dump(caps,open('n_lines.json','w')); print(caps)
