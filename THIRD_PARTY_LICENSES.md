# Lisensi pihak ketiga & atribusi

Lisensi skill ini: tanpa lisensi — semua hak cipta dipertahankan oleh pembuatnya (keputusan 25 Nov 2026).
Kebijakan: **tidak ada kode atau teks README yang disalin** dari repo di bawah. Instruksi ditulis ulang dengan kata sendiri dan dilipat ke tahap pipeline. Repo ber-GPL dipanggil hanya sebagai **program eksternal** oleh user. Lisensi diambil dari README/halaman repo yang dibaca 22 Nov 2026 atau dari `inventaris-skill-clipper.md` (diverifikasi 21 Nov 2026).

| # | Alat | Lisensi | Cara skill memakainya | Catatan |
|---|------|---------|-----------------------|---------|
| 01 | yt-dlp | Unlicense | program eksternal (CLI) | rilis biner PyInstaller memuat kode GPLv3+ → bila mendistribusikan biner, ikuti GPLv3+ |
| 02 | OpenCut | MIT | tidak dipakai di core | |
| 03 | OpenCV | Apache-2.0 | pustaka Python (deteksi wajah) | model YuNet dari opencv_zoo: periksa lisensi model terpisah saat mengunduh [T] |
| 04 | OBS Studio | GPL-2.0 | program eksternal (PC user) | |
| 05 | AI-Youtube-Shorts-Generator | MIT | **konsep saja** (kriteria viralitas, chunking, dedupe) ditulis ulang | atribusi: repo asli SamurAIGPT/AI-Youtube-Shorts-Generator |
| 06 | Mediabunny | MPL-2.0 | tidak dipakai | |
| 07 | Whisper (OpenAI) | MIT | cadangan | |
| 08 | whisper.cpp | MIT | program eksternal (`whisper-cli`) | |
| 09 | stable-ts | MIT | kandidat (F3-A) | repo diarsipkan |
| 10 | pyannote.audio | MIT (kode) | opsional (B) | pipeline community-1: syarat pengguna Hugging Face harus disetujui user sendiri |
| 11 | Supervision | MIT | visualisasi debug | |
| 12 | Norfair | BSD-3-Clause | pustaka Python | |
| 13 | DeepFilterNet | MIT atau Apache-2.0 (dual) | opsional | |
| 14 | Demucs | MIT | opsional | repo diarsipkan; pin versi |
| 15 | pysubs2 | MIT | opsional | |
| 16 | libass | ISC | via ffmpeg | |
| 17 | Editly | MIT | **ditolak** | |
| 18 | Kdenlive | GPL-3.0 | program eksternal (PC user) | |
| 19 | Shotcut | GPL-3.0 | program eksternal (PC user) | |
| 20 | Real-ESRGAN | BSD-3-Clause | opsional (B) | bobot diunduh terpisah; periksa lisensi bobot [T] |
| 21 | RIFE | MIT | opsional (B) | bobot diunduh terpisah |
| 22 | PyAV | BSD-3-Clause | pembantu opsional | |
| 23 | AutoClip (zhouxiaoka/autoclip) | MIT | **konsep saja** (gerbang ambang skor + clustering, tata letak caption, rantai speaker crop) ditulis ulang | atribusi: repo asli zhouxiaoka/autoclip; tidak ada kode disalin/dijalankan (v0.10.0) |
| — | Model YuNet `face_detection_yunet_2023mar.onnx` | MIT (© 2020 Shiqi Yu) | berkas model di `models/`, dipakai `speaker_crop.py` via `cv2.FaceDetectorYN` | diunduh dari opencv_zoo (bukan dari repo opencv, bukan dari AutoClip); berkas LICENSE model ada di folder model opencv_zoo |
| — | ffmpeg | LGPL/GPL tergantung build [A] | program eksternal | renderer tunggal; catat opsi build dari `env_check` |
| — | gdown, instagram-cli | [belum diverifikasi — T] | program eksternal | catat lisensi saat pertama dipakai |
| — | skill luar "YouTube highlight clipper" (postingan publik di X; identitas sumber dicatat di `_internal/`) | **TIDAK DIKETAHUI** | **metode saja**, ditulis ulang dengan kata sendiri di `kasus/K3-panjang/K3-panjang.md` | **Tidak ada teks, prompt, perintah, atau struktur bagian yang disalin.** Ide yang dipinjam: rubrik momen, verifikasi gambar vs transkrip lewat contact sheet, kata kunci berwarna, laporan per klip. Bagian yang ditolak/diubah (loudness −14, word timestamp, faster-whisper, overlay default) tercatat di `rencana-pelipatan-K3.md`. Karena lisensi tidak diketahui, jangan menyalin dari sumber itu ke berkas skill ini; bila perlu rujukan baru, baca ulang sumbernya dan tulis ulang |

| 23 | hook-master-skill (Liamrjohnston) | MIT | **metode saja**, ditulis ulang (4 kegagalan hook, format kontras, lock-in, panel penonton) | SKILL.md dibaca dari klon riset; skrip repo tidak dijalankan |
| 24 | video-agent-skills — studio-script (Melvynx) | MIT | **metode saja**, ditulis ulang (3 hook dari formula berbeda + skor, re-hook tengah, payoff dulu, humanize) | SKILL.md dibaca dari klon riset |
| 25 | content-skills — viral-hooks + viral-short-form (Vyral) | MIT | **metode saja**, ditulis ulang (hook 3 lapis, batch varian, janji = payoff, anti-pattern) | SKILL.md dibaca dari klon riset |
| 26 | instagram-agent-skill — ig-reel (Jakeschincariol) | MIT | **metode saja**, ditulis ulang (bentuk 0–2 hook / 2–7 taruhan, 3 hook lalu skor, teks layar terpisah) | `hookscore.py`/`beats.py` TIDAK dijalankan |
| 27 | ai-business-skills — 04-script-video-global (abhayekanath/minhnv0807) | MIT | **metode saja**, ditulis ulang (5 tipe hook, struktur timestamp, kalimat ≤15 kata, satu gagasan) | dibaca via GitHub |
| — | writing-youtube-narratives, story-and-shots, creative-writing-craft, dialogue-and-audio, sw-dialogue, sw-scene-craft, sw-series-structure, chekhov-dramaturgy, ozu-screenplay-style, video-prompt-craft, casting_suara (skill lokal) | **TIDAK DIKETAHUI (tanpa lisensi)** | **metode saja**, diparafrase (janji penonton, beat = perubahan, delayed disclosure, tulis untuk telinga, teaser = cerita, value turn, dialog = tindakan, dst.) | **Tidak ada teks yang disalin verbatim.** |

| 28 | video-sound (GrowKaz, skill lokal terpasang) | **TIDAK DIKETAHUI (tanpa lisensi)** | **metode saja**, diparafrase (taksonomi SFX, ducking sidechain, stem mixer) | Angka −14 LUFS TIDAK dilipat (lock skill −18 menang). |
| 29 | sound-effects (Barty-Bart/motion-graphics) | MIT | **metode saja**, ditulis ulang (cue-dari-potongan → 1 SFX per cue, mix terukur, pustaka CC0 Kenney + Freesound) | Angka −16 LUFS TIDAK dilipat (lock skill −18 menang). |
| 30 | openverse-sfx (Varnan-Tech/opendirectory) | MIT | **metode saja**, ditulis ulang (Openverse API + filter lisensi wajib cc0/by/pdm + credits.txt + ukur, bukan rasa) | — |
| 31 | fetch-assets (Naveen-S6/EditorThambi) | **TIDAK DITEMUKAN** | **distilasi kata sendiri saja**, jangan salin (pilihan Pixabay/Mixkit/Freesound sudah terverifikasi independen di musik-sfx.md §2) | — |
| 32 | cappus (nsudy-code/cappus) | MIT | **dicatat sebagai metode saja** (musik/SFX digenerate programatik = tanpa masalah hak cipta), TIDAK dilipat (tergantung CapCut) | — |
| 33 | clipping-rewards v1.1.0 (skill pemberian Skipper; zip diterima 13 Des 2026) | **MIT diklaim, tak terverifikasi, tanpa berkas LICENSE** (frontmatter menyebut `license: MIT`; tidak ada berkas LICENSE, tidak ada nama pemegang hak cipta) | **metode saja**, ditulis ulang dengan kata sendiri di `lapisan/campaign/campaign-rewards.md` (peta platform, discovery publik, ranking expected $/clip + views-to-pay, hard gate aturan, pre-upload fail-closed, multi-channel, retention-first, submit + earnings; fakta operasional tambahan v0.12.2). Script `campaign_rules_check.py`, `campaign_tracker.py`, `campaign_rank.py` (v0.12.2) ditulis sendiri dari metode, bukan dari kode sumber | **Kode dan memori operasional pemilik asli tidak disalin** (satu-satunya script sumber ditolak; nama channel/akun, cron, dashboard, aturan bertanggal tidak dibawa). Karena klaim MIT tak terverifikasi, perlakukan sebagai lisensi tidak diketahui: jangan salin teks/kode dari sumber itu ke repo ini; bila perlu rujukan baru, baca ulang dan tulis ulang. Skill sumber juga merangkum repo pihak ketiga tanpa lisensi masing-masing — tidak dilipat ke sini. Berkas sumber tidak ikut repo ini |
| 34 | beegnyc-editing-taste (repo skill milik pemilik) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` dan `scripts/render-qc/taste_check.py` (skill 01, 02, 04–08, 15, 17, 18, 20, 24, 26–29, 31, 34, 37) | Tidak ada teks/kode disalin. Angkanya opini editor/usulan uji, dipakai sebagai WARN |
| 35 | claude-shorts-skills (fork dari `fahniazz/shorts-studio-skills`) | MIT | **angka saja**: jeda kartu 0,30 dtk, area aman | Atribusi ke repo asal. Tidak ada kode disalin; animasi dan TTS-nya tidak dipakai |
| 36 | reel-skills | MIT (asal repo perlu dicek: README mengarah ke akun lain) | **angka/metode saja**: jeda 0,60 dtk, area aman, kontras 4,5:1, cek gambar beku | Tidak ada kode disalin. −14 LUFS dan SFX sintetisnya TIDAK dilipat |
| 37 | short-form-clip-system (Nobir11) | MIT | **metode saja**, ditulis ulang (hook score berbobot 0–100, kalibrasi rubrik dari hasil posting) di §2a | Tidak ada teks/kode disalin; angka luar tidak dipakai |
| 38 | instagram-tiktok-agent-skill (andrew4522-cr) | MIT | **metode saja**, ditulis ulang (hook Said/Seen/Text Overlay + penyelarasan janji) di §2a | Tidak ada teks/kode disalin |
| 39 | unslop (Nishchay-Bhudia) references/psychology.md | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode saja**, diparafrase (curiosity gap spesifik, arousal dan sharing) di §2a | Tidak ada teks disalin |
| 40 | trimer-clip highlight-scanner (akrindev) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **sinyal saja** (tawa/emosi/scene sebagai penanda kandidat momen) di §2a | Bobot persennya TIDAK dipakai; tidak ada kode disalin |
| 41 | PySceneDetect 0.7.4 | BSD-3-Clause | **alat eksternal**, dipanggil `scripts/materi/shots_detect.py` bila terpasang; tidak dibundel | Pasang sendiri: pip install scenedetect |
| 42 | LeanScene 0.2.0 (lucasjacks0n) | MIT | **alat eksternal**, backend ONNX bobot resmi dipanggil `scripts/materi/shots_detect.py` bila terpasang; tidak dibundel | Pasang sendiri: pip install --no-deps leanscene==0.2.0 onnxruntime |
| — | Pustaka musik/SFX (Pixabay, Mixkit, Incompetech CC-BY 4.0, Uppbeat, Bensound, FMA, YouTube Audio Library, Zapsplat, Freesound, Sonniss GDC, Kenney CC0) | Lisensi konten masing-masing (dibaca Nov 2026) | dipakai sebagai sumber aset, bukan kode; lisensi dicatat per aset di production.json (lock #43) | **Cek ulang lisensi pada hari unduh — lisensi bisa berubah.** |

Catatan: nama model/font/musik yang dipakai produksi punya lisensi sendiri; catat sumber tiap aset di `sources.json`.
| 43 | librosa 1.0.1 | ISC | **alat eksternal**, beat/onset `scripts/materi/cut_signals.py` bila terpasang; tidak dibundel | Pasang sendiri: pip install librosa |
| 44 | OpenCV | Apache-2.0 | **alat eksternal**, optical flow `scripts/materi/cut_signals.py`; tidak dibundel | Pasang sendiri: pip install opencv-python |
| 45 | Nolan Labs, J-cuts and L-cuts: how many frames (https://nolanlabs.io/blog/j-cut-and-l-cut) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 46 | Valmera, J-Cut vs L-Cut (https://valmera.io/glossary/j-cut-and-l-cut) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 47 | AxiomStory, J Cut and L Cut (https://axiomstory.com/blog/j-cut) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 48 | Grain Photo, Film Editing Terms (https://grain.photo/blog/film-editing-terms) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 49 | EditAtlas, Cuts & editorial (https://edit.trysometh.ing/techniques/family/cuts-editorial) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 50 | Domer, Video Transitions That Feel Invisible (https://domer.io/blog/video-transitions-that-feel-invisible) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 51 | Nikon Europe, Cut to the chase (https://prod.dxp.nikoneurope.com/en/learn-and-explore/magazine/tips-and-tricks/cut-to-the-chase-10-tricks-to-add-pace-and-energy-to-your-edits) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 52 | MovieLang Scene, Sound Bridge (https://movielang.pages.dev/techniques/sound-bridge/) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 53 | FlashBoards, Sound Bridge in Film (https://flashboards.yaroflasher.com/learn/sound/sound-bridge/) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 54 | SceneOS, Shot transitions (https://sceneos.io/kb/shot-transitions/) | **TIDAK TERLIHAT** saat dibaca 27 Des 2026 | **metode/angka saja**, ditulis ulang di `references/editing-hook-cut-transisi.md` §3d/§3e v0.20.0 | Tidak ada teks disalin; timing artikel = [T] belum tervalidasi produksi kita |
| 55 | script-forge, repo pemilik `redoctrine-sys/atlas-chronicle-v2` (`skill/01-script/script-forge/`) | repo pemilik sendiri, dibaca 28 Des 2026 atas perintah pemilik | **metode saja**, disadur/ditulis ulang untuk klip produk di `references/naskah-produk.md` v0.29.0 | Tidak ada teks disalin utuh; aturan episode dokumenter tidak diambil |
| 56 | beegnyc-editing-taste, repo pemilik `redoctrine-sys/beegnyc-editing-taste` (tree-case 01/02/03/11, skill 05/23/24/39) | repo pemilik sendiri, dibaca 28 Des 2026 atas perintah pemilik; status sumber di registry repo asal | **metode saja**, disadur/ditulis ulang di `references/naskah-produk.md` v0.29.0 | Tidak ada teks disalin utuh; angka platform = titik mulai [T], bukan gerbang |
