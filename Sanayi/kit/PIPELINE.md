# Sanayi bölüm üretim hattı (Vast.ai sunucu) — B01 v2 ile doğrulandı

Sunucu: Vast.ai, resmî ComfyUI şablonu (vastai/comfy, CUDA 13.2), 120 GB disk, RTX 5090 (veya en iyi perf/$).
Erişim: Instance Portal → ComfyUI tüneli (trycloudflare) + Jupyter tüneli (Tunnels sayfası). Jupyter API ile dosya yazma/okuma, terminal websocket ile komut.

## Modeller (wget, ~60 GB, ~15 dk)
- Wan 2.2 I2V 14B fp8 high/low + lightx2v 4-step LoRA'lar + wan_2.1_vae + umt5_xxl_fp8 (konuşmasız sahneler, 720x1280, 81 kare, 6 adım: ~3 dk)
- InfiniteTalk: Wan2_1-I2V-14B-480p_fp8_e4m3fn_scaled_KJ + wan2.1_infiniteTalk_single_fp16 + wav2vec2-chinese-base_fp16 + Wan2_1_VAE_bf16 + lightx2v_I2V_14B_480p rank64 (konuşma sahneleri, 720x1280, 6 adım: ~2.5-4 dk)
- FLUX.2 Klein 4B distilled + qwen_3_4b + flux2-vae (kareler, 4 adım, saniyeler)
- FILM (film_net_fp16) kare ara-doldurma x2

## Ses
Chatterbox Multilingual (ayrı venv: /venv/main --system-site-packages, chatterbox-tts --no-deps + librosa s3tokenizer transformers==4.46.3 diffusers==0.29.0 resemble-perth conformer==0.3.2 pykakasi spacy-pkuseg pyloudnorm omegaconf "setuptools<81")
- Referans sesler: rifat_ref.ogg / bayram_ref.ogg (eski ElevenLabs sesleri, 16kbps opus)
- Bayram: exaggeration 0.8, cfg 0.4, temp 0.8; sonra atempo 1.15. Rıfat: exaggeration 0.35, cfg 0.3, temp 0.7
- Her replikten 4 deneme; faster-whisper (CPU int8) ile yazıya döküp en doğru + en kısa olan seçilir
- Sessizlik kırpılır, konuşma sahnesi için baş/son boşluk eklenir; kare sayısı = (süre*25) → 4n+1

## Aktarım
Klipler sunucuda FILM x2 → 30 fps → AV1 (svt-av1 crf 30) ~0.5 MB; Jupyter API'den base64 tek parça çekilir (≤ ~800k karakter).
Kurgu sandbox'ta: overlays.py → sfx.py → music.py (sfx.wav'ı korumak için yedekle) → compose.py <klip klasörü>

## Bitiş
Video sohbete + PC'ye kaydedilir, sonra Vast'te Destroy. B01 v2 maliyeti: ~$0.79 (1h25dk, model kurulumu dahil).
