# audio: narasi + pad lembut
SR=48000;n=np.fromfile('n.f32',np.float32);N=int(DUR*SR);n=np.pad(n,(0,max(0,N-len(n))))[:N]
tt=np.arange(N)/SR;pad=sum(np.sin(2*np.pi*f*tt) for f in(130.8,196,261.6,329.6))*(.5+.5*np.sin(2*np.pi*tt/9)**2)
env=np.convolve(np.abs(n[::480]),np.ones(60)/60,'same');env=np.interp(tt,tt[::480],env)
pad*=.012*(1-np.clip(env*8,0,.6));pad*=np.clip(tt/1,0,1)*np.clip((DUR-tt)/2,0,1)
(n+pad).astype(np.float32).tofile('mix.f32')
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -f f32le -ar {SR} -ac 1 -i mix.f32 -af loudnorm=I=-14:TP=-2 -ar 48000 -c:v libx264 -crf 21 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest lokasi-hotel-sektor-tenda-jemaah-haji-indonesia.mp4".split(),stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait()
