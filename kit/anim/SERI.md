# Galerici Hikâyeleri — animasyonlu araba serisi

Karakterler (özgün, chars.py): Galerici Cemil (mor takım, gözlük, bıyık; ses: "Meftun - Turkish Documentary Narrator"),
Ahmet (kırmızı şapkalı saf alıcı; ses: "Cavit - Energetic and Fast-Paced"),
Bıdık (konuşan eski araba, ipuçlarını anlatır; ses: "Zuhal - Turkish Narrator"). Model: Eleven v4.

Bölüm yapısı (~50-55 sn): Cemil abartılı satış → Ahmet saf yorum → Cemil bahane → Bıdık kameraya fısıltı (close) →
başlık kartı → 3 ipucu (tip1-3, Bıdık anlatır) → Ahmet gerçeği bulur → Cemil komik bahane (ter damlası) →
Bıdık "Yarın: ..." (end) + "TAKİP ET · BÖLÜM N+1". Köşede rozet "GALERİCİ HİKÂYELERİ · BÖLÜM N".

Üretim: her karakterin replikleri tek seferde, paragraf aralarıyla üretilir → silencedetect/RMS ile satırlara bölünür →
lines/<ID>.wav. build2.py'deki SCRIPT, tip çizimleri, rozet ve son kart yeni bölüme göre değiştirilir. music.py timeline.txt'yi okur.
Not (ElevenLabs): editöre \n ile yazmak sadece ilk paragrafı kaydediyor; metni JS ile girin: document.querySelector('.ProseMirror').editor.commands.setContent({type:'doc',content:[{type:'dialogueNode',attrs:<mevcut attrs>,content:[text, hardBreak, hardBreak, text...]}]}). İndirmeler bazen <uuid>.tmp adıyla kalıyor; boyutu tutuyorsa onu stage edin.
Not: ses seçimi/üretimden sonra "credits remaining" upsell penceresi çıkabiliyor → "Remind Me Later" (find ile ref). Sağ paneldeki "Try Studio" kartına tıklamayın (Studio'ya gider).
Ses seçimi: seçicide arama → satırdaki aria-label="Select <ses adı>" düğmesine JS ile .click() (görünen yazısı "Use"). Her üretim 2 varyasyon verir; "Generation 1" kartındaki Download kullanılır.
Uzunluk (B7: Cemil 214 / Ahmet 147 / Bıdık 365 karakter, tümüne atempo 1.04 → 52.5 sn; ~730 kredi. B6: 6 replik ~33 sn ham, atempo Bıdık 1.06 / diğerleri 1.05 → 55.7 sn): Bıdık replikleri ~40 sn tutuyor (B5: 6 kısa replik ~33 sn, atempo Bıdık 1.08 / diğerleri 1.05 → 56 sn); video ~60 sn çıkarsa satırlara atempo 1.1 (ipuçlarına 1.17) uygulandı — metni biraz kısa tutmak daha iyi.
Kredi yetmezse yedek: gen_beeps.py (oyun tarzı bip-konuşma, altyazı balonlarıyla; LINES'ı SCRIPT ile aynı tut, toplam ~55 sn hedefle). Yeni ay/kredi gelince ElevenLabs'e dön.
Sonra: ffmpeg ile voice + (sidechain) müzik + efekt, loudnorm I=-14.

GÖRSEL TARZ (2026-11-24'ten itibaren ZORUNLU): 3D/oyuncak görünüm + akıcı animasyon. Kullanıcı bunu istedi.
- chars.py = 3D sürüm (chars_flat.py'deki çizimleri 2x çizip gölgelendirir; karakterlere esneme/nefes/eğilme animasyonu ekler; altlarına gölge; derinlikli arka plan). Üçünü de (chars.py, chars_flat.py, render3d.py) stage et; numpy + opencv gerekir.
- build2.py'de sadece bölüm içeriğini değiştir (SCRIPT, ipucu çizimleri, rozet, son kart). Render için build2.py'yi değil şunu çalıştır:
  python3 render3d.py <bölüm_klasörü> video3d.mp4   (klasörde build2.py + lines/*.wav olmalı; kamera yakınlaşması ve yumuşak geçişler ekler; ~9 dk sürer)
  Önizleme: python3 render3d.py <klasör> x preview 3 13 30 50  → klasörde p3d_*.png
- Satır kesme: ffmpeg -ss <bas> -to <son> -i ses.mp3 -af atempo=<hız> ... (-ss/-to -i'den ÖNCE olmalı, yoksa atempo ile kayar).
- Ses miksi önceki gibi (music.py + sidechain + loudnorm), video olarak video3d.mp4 kullan.

Bölümler:
- [x] 1 Kilometre düşürme (2026-11-20)
- [x] 2 Boyalı mı, değişen mi? (2026-11-21)
- [x] 3 Hasar kaydı (2026-11-22)
- [x] 4 Motordan gelen şüpheli sesler / soğuk motor kontrolü (2026-11-23)
- [x] 5 Test sürüşünde bakılacaklar (2026-11-24)
- [x] 6 Ekspertiz raporu nasıl okunur (2026-11-25)
- [x] 7 Pazarlık taktikleri (sezon finali: Ahmet Cemil'i alt eder) (2026-11-26)

Sezon 2 (bölüm numaraları devam eder; rozet "BÖLÜM N"):
- [x] 8 Lastikler ne anlatır? (diş derinliği, üretim tarihi kodu, düzensiz aşınma) (2026-11-27, bip-ses; ElevenLabs kredisi bitti)
- [x] 9 Yağ ve sıvı kontrolü (motor yağı çubuğu, soğutma suyu, sızıntı izleri) (2026-11-27, bip-ses; ElevenLabs'te 216 kredi kaldı, bölüm ~730 ister)
- [x] 10 Gösterge panelindeki arıza lambaları (kontak açılınca yanıp sönmeli; sürekli yanan lamba) (2026-11-28, bip-ses; ElevenLabs'te hâlâ 216 kredi, bölüm ~570 ister)
- [x] 11 Fren kontrolü (pedal hissi, ses, direksiyonda titreme) (2026-11-30, bip-ses; ElevenLabs'te hâlâ 216 kredi)
- [x] 12 Alt taraf ve pas kontrolü (şasi, egzoz, eşikler) (2026-11-30, bip-ses; ElevenLabs'te hâlâ 216 kredi)
- [x] 13 Bakım geçmişi ve servis kayıtları (fatura/kayıt iste, düzenli bakım) (2026-12-05, bip-ses; ElevenLabs'te hâlâ 216 kredi, bölüm ~565 ister)
- [x] 14 Kışa hazırlık: akü, silecek, antifriz (sezon 2 finali) (2026-12-07, bip-ses; ElevenLabs'te hâlâ 216 kredi, bölüm ~600 ister)

Sezon 3 (bölüm numaraları devam eder; rozet "BÖLÜM N"):
- [ ] 15 Şasi numarası eşleşiyor mu? (ruhsattaki şasi no = araçtaki şasi no; kurcalanma izi)
- [ ] 16 İlan fotoğraflarının tuzakları (ıslak/filtreli fotoğraf, hep aynı açı, gece çekimi → aracı gün ışığında gör)
- [ ] 17 Hava yastığı ve emniyet kemeri kontrolü (airbag lambası, kemer kilidi/sarma)
- [ ] 18 Klima ve kalorifer kontrolü (soğutma/ısıtma, koku, fan kademeleri)
- [ ] 19 Elektrikler: camlar, farlar, sinyaller, korna (tek tek dene)
- [ ] 20 Kapora tuzağı (aracı görmeden kapora gönderme; dolandırıcılık uyarısı)
- [ ] 21 Satış günü evrak kontrolü (ruhsat-kimlik bilgileri, borç/haciz sorgusu; sezon 3 finali)
