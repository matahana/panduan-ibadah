import certifi, os, asyncio, subprocess, json
certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import edge_tts, numpy as np
S={ # scene: sentences (text, rate, pitch)
'hook':["Armuzna. Seberapa jauh sebenarnya jemaah haji bergerak?","Ikuti perjalanannya, tanggal delapan sampai empat belas Zulhijah."],
'peta':["Dari Masjidil Haram, Mina sekitar delapan kilometer. Arafah sekitar dua puluh kilometer.","Muzdalifah ada di antara keduanya."],
'd8':["Tanggal delapan, hari Tarwiyah. Jemaah Indonesia umumnya naik bus dari Makkah, langsung ke Arafah.","Yang mengerjakan sunnah Tarwiyah, bermalam dulu di Mina."],
'd9':["Tanggal sembilan, wukuf di Arafah. Ini rukun haji. Tubuh banyak diam, tapi panasnya berat. Minumlah sesuai anjuran dokter."],
'd9m':["Selepas magrib, bergerak ke Muzdalifah, sekitar tujuh kilometer, untuk mabit.","Lansia dan risiko tinggi bisa ikut murur, melintas tanpa turun."],
'd10':["Tanggal sepuluh, Iduladha. Lanjut ke Mina, sekitar lima kilometer.","Lontar jumrah Aqabah, lalu tahalul."],
'd11':["Tanggal sebelas dan dua belas, hari Tasyrik. Lontar tiga jumrah.","Dari tenda ke Jamarat, pergi pulang bisa empat setengah sampai sembilan kilometer sehari. Di sinilah jantung paling banyak bekerja."],
'd12':["Tanggal dua belas, nafar awal: kembali ke Makkah sebelum magrib.","Tanggal tiga belas, nafar sani: melontar sekali lagi, baru kembali."],
'd14':["Tanggal empat belas, Armuzna sudah selesai. Pulihkan tenaga.","Bila belum tawaf ifadah, kerjakan dengan tenang. Tawaf wada dilakukan saat akan meninggalkan Makkah."],
'bahaya':["Nyeri dada, sesak, berdebar, atau mau pingsan? Berhenti. Cari teduh. Segera panggil petugas.","Jangan paksakan melontar. Tanyakan pembimbing soal badal."],
'cta':["Kalau membantu, tekan like.","Ada pertanyaan soal perjalanan Armuzna? Tulis di komentar, nanti saya jawab secara umum.","Ikuti, dan bagikan ke keluarga yang akan berhaji, supaya tidak salah mengatur tenaga."],
}
SR=48000
async def one(t,r,p,f):
    await edge_tts.Communicate(t,"id-ID-ArdiNeural",rate=r,pitch=p,proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(f)
rng=np.random.default_rng(3)
audio=[np.zeros(int(.2*SR),np.float32)];t=.2;meta=[]
for k,L in S.items():
    st=t;subs=[]
    for i,s in enumerate(L):
        asyncio.run(one(s,"%+d%%"%rng.integers(-1,8),"%+dHz"%rng.integers(-3,5),"c.mp3"))
        x=np.frombuffer(subprocess.run("ffmpeg -v error -i c.mp3 -af silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse -f f32le -ac 1 -ar 48000 -".split(),capture_output=True).stdout,np.float32)
        gap=.55 if i==len(L)-1 else .3
        subs.append((t,t+len(x)/SR+gap,s));t+=len(x)/SR+gap
        audio+=[x,np.zeros(int(gap*SR),np.float32)]
    meta.append((k,st,t,subs))
audio.append(np.zeros(int(5.5*SR),np.float32));meta.append(('end',t,t+5.5,[]))
np.concatenate(audio).tofile('n.f32');json.dump(meta,open('m.json','w'))
print(t+5.5,[(m[0],round(m[1],1)) for m in meta])
