import certifi, os, asyncio, subprocess, json
certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import edge_tts, numpy as np
S=json.load(open('s.json'))
SR=48000
async def one(t,r,p,f):
    await edge_tts.Communicate(t,"id-ID-ArdiNeural",rate=r,pitch=p,proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(f)
rng=np.random.default_rng(3)
audio=[np.zeros(int(.2*SR),np.float32)];t=.2;meta=[]
for k,L in S.items():
    st=t;subs=[]
    for i,(s,disp) in enumerate(L):
        asyncio.run(one(s,"%+d%%"%rng.integers(-1,8),"%+dHz"%rng.integers(-3,5),"c.mp3"))
        x=np.frombuffer(subprocess.run("ffmpeg -v error -i c.mp3 -af silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse -f f32le -ac 1 -ar 48000 -".split(),capture_output=True).stdout,np.float32)
        gap=.55 if i==len(L)-1 else .3
        subs.append((t,t+len(x)/SR+gap,disp));t+=len(x)/SR+gap
        audio+=[x,np.zeros(int(gap*SR),np.float32)]
    meta.append((k,st,t,subs))
audio.append(np.zeros(int(5.5*SR),np.float32));meta.append(('end',t,t+5.5,[]))
np.concatenate(audio).tofile('n.f32');json.dump(meta,open('m.json','w'))
print(t+5.5,[(m[0],round(m[1],1)) for m in meta])
