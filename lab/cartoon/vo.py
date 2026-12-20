from kokoro_onnx import Kokoro; import soundfile as sf, json
k=Kokoro('/root/kok/kokoro.onnx','/root/kok/voices.bin')
L=[('SGT','am_onyx',"Stay down, kid!",1.05),('PVT','am_liam',"Sarge, my lucky coin! I lost it!",1.15),('SGT','am_onyx',"Forget the coin. Get DOWN!",1.1),
   ('PVT','am_liam',"Sarge... your helmet.",1.0),('SGT','am_onyx',"Huh. Found your coin, kid.",0.95),('PVT','am_liam',"It stopped the shrapnel?!",1.1)]
out=[]
for i,(w,v,t,sp) in enumerate(L):
    a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); sf.write(f'v{i}.wav',a,sr); out.append([w,t,len(a)/sr])
json.dump(out,open('lines.json','w')); print(out)
