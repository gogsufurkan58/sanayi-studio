# Günlük TikTok video kiti

Örnek: ../sms_dolandiricilik_tiktok.mp4 (ilk video, referans tarz).

## Akış
1. KONULAR.md'den sıradaki konuyu seç. 35-45 sn'lik konuşma metni yaz (8 bölüm: kanca, 4 madde, özet, ne yapmalı, "takip et/ailene gönder"). Bilgiler doğru ve genel olsun; gerçek marka/kurum taklidi yok, sahte linkleri *** ile maskele.
2. Seslendirme: ElevenLabs (Claude masaüstü uygulamasının dahili tarayıcısında oturum açık), Text to Speech, model Eleven v4, ses "Cavit - Energetic and Fast-Paced". Metni paragraf aralarıyla yaz (sahne geçişleri için duraklama). Generate -> indirme ikonu -> dosya Downloads'a "ElevenLabs_....mp3" olarak iner. device_stage_files ile al.
3. Zamanlama: ffmpeg silencedetect (noise=-30dB, d=0.08-0.25) ile paragraf/cümle sınırlarını bul; sahne kesimlerini konuşma başlamadan ~0.15 sn önceye koy; damga/madde "pop"larını ilgili kelimenin söylendiği ana koy.
4. Kareler: make_frames.py (1080x1920, koyu arka plan #0E1016, Inter Display yazı tipi, kırmızı/sarı/yeşil etiketler, TikTok güvenli alanı: alt ~400px ve sağ ~150px boş). Her "pop" için ara kare (_0, _1...) üret.
5. Ses: make_audio.py müzik (100 BPM, Am-F-C-G) + efektleri üretir; olay zamanlarını yeni videoya göre değiştir.
6. render.py: sahneleri kodlar, birleştirir; ses: voice + müzik (sidechain ile konuşmada kısılır) + efekt; sonra loudnorm I=-14.
7. Kontrol: birkaç kareyi aç ve bak; ses/görüntü süresini ffprobe ile kontrol et.
