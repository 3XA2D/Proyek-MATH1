import hashlib
import os
import shutil
import struct
import wave
from contextlib import contextmanager

import numpy as np
from manim import *

# =============================================================================
# KONFIGURASI VOICEOVER REKAMAN SENDIRI (COCOK UNTUK ENVIRONMENT UV)
# =============================================================================
# Pilih mode voiceover:
#   "file" -> Membaca rekaman audio Anda sendiri dari folder `voiceover/`
#             (format didukung: .wav, .mp3, .m4a, .ogg, .flac).
#             Direkomendasikan di `uv` karena tidak butuh kompilasi PyAudio/PortAudio.
#   "mic"  -> Merekam langsung lewat mikrofon di terminal saat render berjalan
#             (butuh: `uv add "manim-voiceover[recorder]"`).
MODE_VOICEOVER = "file"
FOLDER_VOICEOVER = "voiceover"
EKSTENSI_AUDIO_DIDUKUNG = (".wav", ".mp3", ".m4a", ".ogg", ".flac")

# =============================================================================
# IMPORT MANIM VOICEOVER
# =============================================================================
try:
    from manim_voiceover import VoiceoverScene
    from manim_voiceover.helper import remove_bookmarks
    from manim_voiceover.services.base import SpeechService

    HAS_MANIM_VOICEOVER = True
except ImportError:
    VoiceoverScene = MovingCameraScene
    HAS_MANIM_VOICEOVER = False

try:
    from manim_voiceover.services.recorder import RecorderService

    HAS_RECORDER = True
except ImportError:
    HAS_RECORDER = False


# =============================================================================
# DAFTAR NASKAH & ID KLIP VOICEOVER (OTOMATIS DIEKSPOR KE CUE SHEET)
# =============================================================================
DAFTAR_KLIP_VOICEOVER = [
    (
        "01_konteks_fisika",
        "Pernahkah kamu mendorong meja yang beratnya konstan? "
        "Di sisi kiri, menghitung usahanya gampang banget! Tinggal kalikan gaya 20 Newton "
        "dengan jarak 5 meter, langsung ketemu 100 Joule. "
        "Tapi di dunia rekayasa nyata—seperti saat menarik pegas progresif, "
        "menggerakkan aktuator solenoida, atau lengan robot—gayanya tidak pernah diam! "
        "Besar gaya F dari x terus berubah di setiap titik posisi x!",
    ),
    (
        "02_rumus_gaya_berubah",
        "Akibatnya, rumus klasik W sama dengan F dikali delta x langsung gugur! "
        "Lantas, bagaimana cara menghitung total usahanya secara akurat? "
        "Di sinilah kalkulus berperan! Kita menjumlahkan setiap potongan usaha kecil "
        "F dari x dx, melalui integral tentu dari posisi awal a sampai posisi akhir b, "
        "dalam satuan Joule!",
    ),
    (
        "03_perkenalan_identitas",
        "Halo semuanya! Perkenalkan, saya Arya Aditya Adiaksa, "
        "dengan NRP 2126600032, dari kelas 1 D4 Eb, "
        "Program Studi Sarjana Terapan Teknik Elektronika, "
        "Politeknik Elektronika Negeri Surabaya. "
        "Pada proyek akhir Matematika 1 ini, yuk kita bedah bareng "
        "bagaimana integral tentu bekerja menghitung usaha mekanik "
        "pada sistem gaya yang terus berubah, lengkap dalam satuan Joule!",
    ),
    (
        "04_teorema_usaha_energi",
        "Kita mulai dari fondasi fisikanya dulu. "
        "Setiap geseran super kecil dx menghasilkan elemen usaha dW sebesar F dari x dx. "
        "Menariknya, lewat aturan rantai Hukum kedua Newton di panel kiri, "
        "integral usaha ini terbukti persis sama dengan perubahan energi kinetik benda! "
        "Nah, sekarang lihat studi kasus di panel kanan: "
        "sebuah aktuator menarik pegas progresif dari posisi 0 sampai 2 meter, "
        "melawan gaya F dari x sama dengan 15 x ditambah 6 x kuadrat Newton, "
        "yang melonjak dari 0 Newton hingga 54 Newton!",
    ),
    (
        "05_turunan_dan_linearitas",
        "Sebelum langsung mengintegralkan, yuk intip perilaku kurva gayanya lewat turunan! "
        "Turunan pertama dF per dx menunjukkan kekakuan pegas yang makin mengeras, "
        "dari 15 menjadi 39 Newton per meter. Turunan keduanya positif 12, "
        "artinya kurva menanjak cekung ke atas! "
        "Lalu berkat sifat linearitas integral di panel kanan, kita bisa memecahnya rapi: "
        "30 Joule dari pegas linear, ditambah 16 Joule dari komponen non-linear!",
    ),
    (
        "06_limit_riemann",
        "Secara visual, usaha itu tidak lain adalah luas daerah di bawah kurva gaya! "
        "Coba lihat satu potongan pias kecil ini: pada lebar delta x yang sempit, "
        "gayanya bisa kita anggap hampir konstan. "
        "Nah, sekarang bayangkan jika jumlah potongannya kita perbanyak terus "
        "sampai tak hingga! Makin tipis, makin rapat, hingga celah kasarnya lenyap "
        "dan tepat menjelma menjadi luas mulus integral tentu!",
    ),
    (
        "07_setup_simulasi_pegas",
        "Sekarang, yuk kita saksikan langsung simulasinya! "
        "Di sisi kiri ada balok bermassa m yang ditarik melawan pegas progresif "
        "dari posisi 0 menuju 2 meter. "
        "Perhatikan panah gaya merah muda dan telemetri di bawahnya yang terus "
        "memantau posisi, gaya, kekakuan, dan akumulasi usaha secara real-time!",
    ),
    (
        "08_gerak_simulasi_realtime",
        "Lihat titik emas di grafik kanan saat bergerak! "
        "Pada satu meter pertama, gaya baru 21 Newton dan usahanya masih 9,5 Joule. "
        "Tapi begitu masuk meter kedua, gaya melonjak drastis hingga 54 Newton, "
        "dan arsiran luas usahanya langsung melejit sampai 46 Joule!",
    ),
    (
        "09_evaluasi_integral_tentu",
        "Mari kita buktikan angka tersebut secara analitik! "
        "Antiturunan dari 15 x ditambah 6 x kuadrat adalah 7,5 x kuadrat ditambah 2 x pangkat tiga. "
        "Masukkan batas atas x sama dengan 2, dikurangi batas bawah 0: "
        "30 ditambah 16, hasilnya tepat 46 Joule! "
        "Artinya, jika balok bermassa 4 kilogram didorong dari keadaan diam tanpa gesekan, "
        "kecepatan akhirnya mencapai akar 23, atau sekitar 4,80 meter per sekon!",
    ),
    (
        "10_analisis_galat_naif",
        "Bayangkan kalau seorang perancang asal mengalikan gaya puncak 54 Newton "
        "dengan jarak 2 meter! Hasilnya 108 Joule—meleset 134,8 persen lebih tinggi! "
        "Bahkan pakai rata-rata garis lurus sekalipun masih meleset 17,4 persen "
        "karena kurva gayanya melengkung. "
        "Hanya integral tentu yang memberi angka presisi 46 Joule, "
        "sehingga kita tidak salah memilih spesifikasi motor maupun aktuator!",
    ),
    (
        "11_penutup_dan_kredit",
        "Dari potongan Riemann hingga Teorema Dasar Kalkulus, "
        "integral tentu terbukti menjadi kunci menghitung usaha mekanik secara presisi "
        "dalam satuan Joule. "
        "Saya Arya Aditya Adiaksa, terima kasih banyak sudah menyimak presentasi ini, "
        "dan sampai jumpa!",
    ),
]
NASKAH_BY_ID = dict(DAFTAR_KLIP_VOICEOVER)


# =============================================================================
# PALET WARNA ROSÉ PINE (MAIN DARK + DAWN ACCENT UNTUK LOGO)
# =============================================================================
RP_BASE = "#191724"        # Base: latar utama Rosé Pine
RP_SURFACE = "#1f1d2e"     # Surface: latar kartu & panel utama
RP_OVERLAY = "#26233a"     # Overlay: permukaan komponen sekunder
RP_MUTED = "#6e6a86"       # Muted: garis pemisah & kisi halus
RP_SUBTLE = "#908caa"      # Subtle: sumbu koordinat & label sekunder
RP_TEXT = "#e0def4"        # Text: teks & persamaan utama
RP_DAWN_BASE = "#faf4ed"   # Dawn Base: latar pill logo agar detail logo tajam

RP_LOVE = "#eb6f92"        # Love: gaya berubah F(x) & galat naif
RP_GOLD = "#f6c177"        # Gold: titik gerak, badge, & sorotan hasil
RP_ROSE = "#ebbcba"        # Rose: komponen pegas & aksen mekanik
RP_PINE = "#31748f"        # Pine: arsiran luas usaha W(x)
RP_FOAM = "#9ccfd8"        # Foam: perpindahan x, usaha W (Joule)
RP_IRIS = "#c4a7e7"        # Iris: teorema usaha-energi & analisis diferensial

# =============================================================================
# LAPISAN Z-INDEX EKSPLISIT (MENCEGAH TEKS TERTUTUP BOX)
# =============================================================================
Z_BG = 0
Z_CARD = 2
Z_AREA = 3
Z_SHAPE = 4
Z_TEXT = 10

# =============================================================================
# PATH BERKAS LOGO INSTITUSI (URUTAN HIERARKI PROTOKOL: KIRI -> KANAN)
# =============================================================================
LOGO_PATHS = [
    ("img/logo_dikti.png", "KEMDIKTISAINTEK"),
    ("img/logo_vokasi.png", "VOKASI"),
    ("img/logo_pens.png", "PENS"),
    ("img/logo_blu.png", "BLU"),
    ("img/logo_inovasi.png", "INOVASI"),
]


# =============================================================================
# LAYANAN VOICEOVER REKAMAN SENDIRI (FILE LOKAL & MIKROFON INTERAKTIF)
# =============================================================================
def siapkan_folder_dan_cue_sheet(folder_vo=FOLDER_VOICEOVER):
    """
    Membuat folder `voiceover/` dan menuliskan `NASKAH_CUE_SHEET.txt`
    agar Anda punya panduan nama berkas & naskah lengkap saat merekam.
    """
    os.makedirs(folder_vo, exist_ok=True)
    path_cue = os.path.join(folder_vo, "NASKAH_CUE_SHEET.txt")
    baris = [
        "========================================================================",
        "PANDUAN REKAMAN VOICEOVER SENDIRI - PROYEK AKHIR MATEMATIKA 1",
        "========================================================================",
        "Cara pakai:",
        "1. Rekam suara Anda untuk tiap segmen di bawah (via HP, Audacity, atau OBS).",
        "2. Simpan ke folder `voiceover/` dengan nama persis seperti daftar berikut",
        "   (ekstensi bebas: .wav, .mp3, .m4a, .ogg, atau .flac).",
        "3. Jalankan render via uv:",
        "      uv run manim -pqh vid_v4.py ProyekAkhirMatematika1",
        "4. Animasi akan otomatis menyesuaikan durasi setiap rekaman suara Anda!",
        "========================================================================\n",
    ]
    for clip_id, naskah in DAFTAR_KLIP_VOICEOVER:
        baris.append(f"[{clip_id}.wav] (atau .mp3 / .m4a)")
        baris.append(f"Naskah: \"{naskah}\"\n")

    with open(path_cue, "w", encoding="utf-8") as f:
        f.write("\n".join(baris))


def cari_berkas_rekaman(clip_id, folder_vo=FOLDER_VOICEOVER):
    """Mencari berkas audio milik user berdasarkan `clip_id` di `folder_vo`."""
    if not clip_id:
        return None
    for ext in EKSTENSI_AUDIO_DIDUKUNG:
        kandidat = os.path.join(folder_vo, f"{clip_id}{ext}")
        if os.path.isfile(kandidat):
            return kandidat
    return None


def _hash_berkas(path_file):
    """Menghitung hash SHA-256 singkat agar cache otomatis segar saat file direkam ulang."""
    h = hashlib.sha256()
    with open(path_file, "rb") as f:
        for blok in iter(lambda: f.read(65536), b""):
            h.update(blok)
    return h.hexdigest()[:16]


if HAS_MANIM_VOICEOVER:

    class SuaraSendiriFileService(SpeechService):
        """
        Layanan Manim Voiceover yang memuat berkas rekaman suara user sendiri
        dari folder `voiceover/`. Otomatis menyinkronkan durasi animasi dengan
        panjang audio asli dan memperbarui cache saat berkas direkam ulang.
        """

        def __init__(self, folder_vo=FOLDER_VOICEOVER, **kwargs):
            self.folder_vo = folder_vo
            super().__init__(**kwargs)

        def generate_from_text(
            self, text: str, cache_dir: str = None, path: str = None, **kwargs
        ) -> dict:
            if cache_dir is None:
                cache_dir = self.cache_dir

            clip_id = kwargs.get("clip_id")
            src_path = cari_berkas_rekaman(clip_id, self.folder_vo)
            if src_path is None:
                raise FileNotFoundError(
                    f"Berkas rekaman '{clip_id}' belum ditemukan di '{self.folder_vo}/'"
                )

            input_text = remove_bookmarks(text)
            ext_asli = os.path.splitext(src_path)[1].lower()
            digest_audio = _hash_berkas(src_path)

            input_data = {
                "input_text": input_text,
                "service": "suara_sendiri_file",
                "clip_id": clip_id,
                "sha256": digest_audio,
            }

            cached_result = self.get_cached_result(input_data, cache_dir)
            if cached_result is not None:
                return cached_result

            if path is None:
                audio_path = self.get_audio_basename(input_data) + ext_asli
            else:
                audio_path = path

            output_path = os.path.join(cache_dir, audio_path)
            shutil.copy2(src_path, output_path)

            return {
                "input_text": text,
                "input_data": input_data,
                "original_audio": audio_path,
            }


class DummyTracker:
    """Fallback tracker apabila klip audio belum direkam."""

    def __init__(self, scene, durasi_target):
        self.scene = scene
        self.waktu_mulai = scene.renderer.time
        self.durasi_target = durasi_target

    def get_remaining_duration(self):
        terpakai = self.scene.renderer.time - self.waktu_mulai
        return max(0.0, self.durasi_target - terpakai)


# =============================================================================
# PEMBANTU PANEL LOGO & KOTAK SOROTAN ANTI-GELAP
# =============================================================================
def _cari_path_logo(path_utama):
    """Mencari berkas di path utama (mis. img/...) atau direktori kerja saat ini."""
    if os.path.exists(path_utama):
        return path_utama
    nama_file = os.path.basename(path_utama)
    if os.path.exists(nama_file):
        return nama_file
    return None


def buat_panel_logo(
    tinggi_logo=0.44,
    jarak_antar=0.20,
    pad_x=0.18,
    pad_y=0.10,
    max_rasio_lebar=2.3,
    max_total_width=None,
):
    """
    Memuat 5 logo institusi (logo_dikti, logo_vokasi, logo_pens, logo_blu,
    logo_inovasi) ke dalam wadah pill Rosé Pine Dawn dengan penyeimbangan
    rasio aspek optik dan penjagaan z-index.
    """
    daftar_item = Group()
    for path_img, label_cadangan in LOGO_PATHS:
        path_valid = _cari_path_logo(path_img)
        if path_valid is not None:
            img = ImageMobject(path_valid)
            img.scale_to_fit_height(tinggi_logo)
            # Cegah logo wordmark horizontal tampil terlalu dominan
            if img.width > tinggi_logo * max_rasio_lebar:
                img.scale_to_fit_width(tinggi_logo * max_rasio_lebar)
            daftar_item.add(img)
        else:
            cadangan = Text(
                label_cadangan,
                font_size=max(10, int(tinggi_logo * 26)),
                color=RP_BASE,
                weight=BOLD,
            )
            daftar_item.add(cadangan)

    daftar_item.arrange(RIGHT, buff=jarak_antar)
    wadah = RoundedRectangle(
        width=daftar_item.width + 2 * pad_x,
        height=daftar_item.height + 2 * pad_y,
        corner_radius=0.09,
        color=RP_GOLD,
        fill_color=RP_DAWN_BASE,
        fill_opacity=0.98,
        stroke_width=1.8,
    ).move_to(daftar_item.get_center())

    wadah.set_z_index(Z_SHAPE)
    daftar_item.set_z_index(Z_TEXT)

    panel = Group(wadah, daftar_item)
    if max_total_width is not None and panel.width > max_total_width:
        panel.scale_to_fit_width(max_total_width)
    return panel


def buat_kotak_berisi_teks(
    konten,
    warna_tepi=RP_GOLD,
    warna_isi=RP_SURFACE,
    opasitas_isi=0.94,
    buff=0.14,
    corner_radius=0.09,
    stroke_width=2.0,
    z_kotak=Z_CARD,
):
    """
    Membungkus teks/rumus dengan persegi panjang berpadding pas serta
    memastikan konten selalu berada di lapisan depan (Z_TEXT).
    """
    kotak = SurroundingRectangle(
        konten,
        color=warna_tepi,
        fill_color=warna_isi,
        fill_opacity=opasitas_isi,
        buff=buff,
        corner_radius=corner_radius,
        stroke_width=stroke_width,
    )
    kotak.set_z_index(z_kotak)
    konten.set_z_index(Z_TEXT)
    return kotak


# =============================================================================
# GENERATOR SOUND FX PROSEDURAL (SEIMBANG DENGAN VOICEOVER)
# =============================================================================
def siapkan_sound_fx(folder_cache=".sfx_cache_rosepine"):
    """
    Mensintesis efek suara WAV 16-bit mono 44.1 kHz secara prosedural
    sebagai aksen halus di bawah narasi voiceover Anda.
    """
    os.makedirs(folder_cache, exist_ok=True)
    sr = 44100

    def simpan_wav(nama_file, sinyal):
        path = os.path.join(folder_cache, nama_file)
        if os.path.exists(path):
            return path
        puncak = np.max(np.abs(sinyal))
        if puncak > 0:
            sinyal = sinyal / puncak * 0.85
        data_int16 = np.int16(sinyal * 32767)
        with wave.open(path, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(struct.pack(f"<{len(data_int16)}h", *data_int16))
        return path

    # 1. Pop lembut untuk kemunculan elemen & label
    t_pop = np.linspace(0, 0.09, int(sr * 0.09), endpoint=False)
    freq_pop = 520 + 380 * np.exp(-t_pop * 45)
    env_pop = np.exp(-t_pop * 48) * (1 - np.exp(-t_pop * 600))
    sfx_pop = np.sin(2 * np.pi * np.cumsum(freq_pop) / sr) * env_pop

    # 2. Whoosh halus untuk transisi kamera & pergeseran blok
    t_whoosh = np.linspace(0, 0.38, int(sr * 0.38), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, len(t_whoosh))
    kernel = np.ones(35) / 35.0
    noise_halus = np.convolve(noise, kernel, mode="same")
    nada_sapu = 0.35 * np.sin(
        2 * np.pi * (180 + 240 * np.sin(np.pi * t_whoosh / 0.38)) * t_whoosh
    )
    env_whoosh = np.sin(np.pi * t_whoosh / 0.38) ** 1.6
    sfx_whoosh = (noise_halus * 1.4 + nada_sapu) * env_whoosh

    # 3. Crack / retak saat rumus usaha gaya konstan W = F * s runtuh
    t_crack = np.linspace(0, 0.28, int(sr * 0.28), endpoint=False)
    impuls = rng.normal(0, 1, len(t_crack)) * np.exp(-t_crack * 26)
    dentum = np.sin(2 * np.pi * (145 * np.exp(-t_crack * 12) + 55) * t_crack) * np.exp(
        -t_crack * 14
    )
    sfx_crack = 0.65 * impuls + 0.75 * dentum

    # 4. Chime harmonis (akor mayor-9) untuk penurunan rumus & hasil akhir
    t_chime = np.linspace(0, 0.75, int(sr * 0.75), endpoint=False)
    nada_akor = [523.25, 659.25, 783.99, 987.77, 1174.66]
    sfx_chime = np.zeros_like(t_chime)
    for idx, f in enumerate(nada_akor):
        tunda = idx * 0.045
        mask = np.maximum(0.0, t_chime - tunda)
        env = np.exp(-mask * 4.8) * (1 - np.exp(-mask * 250))
        sfx_chime += (0.7 ** idx) * np.sin(2 * np.pi * f * mask) * env

    # 5. Tick marimba singkat untuk penghalusan Riemann & langkah aljabar
    t_tick = np.linspace(0, 0.075, int(sr * 0.075), endpoint=False)
    env_tick = np.exp(-t_tick * 55) * (1 - np.exp(-t_tick * 800))
    sfx_tick = (
        np.sin(2 * np.pi * 680 * t_tick) + 0.4 * np.sin(2 * np.pi * 1360 * t_tick)
    ) * env_tick

    # 6. Alert dua nada untuk sorotan galat naif +134.8%
    t_alert = np.linspace(0, 0.34, int(sr * 0.34), endpoint=False)
    nada_1 = np.where(t_alert < 0.16, np.sin(2 * np.pi * 440 * t_alert), 0.0)
    nada_2 = np.where(t_alert >= 0.16, np.sin(2 * np.pi * 349.23 * (t_alert - 0.16)), 0.0)
    env_1 = np.where(t_alert < 0.16, np.exp(-t_alert * 16), 0.0)
    env_2 = np.where(t_alert >= 0.16, np.exp(-(t_alert - 0.16) * 14), 0.0)
    sfx_alert = nada_1 * env_1 + nada_2 * env_2

    return {
        "pop": simpan_wav("pop.wav", sfx_pop),
        "whoosh": simpan_wav("whoosh.wav", sfx_whoosh),
        "crack": simpan_wav("crack.wav", sfx_crack),
        "chime": simpan_wav("chime.wav", sfx_chime),
        "tick": simpan_wav("tick.wav", sfx_tick),
        "alert": simpan_wav("alert.wav", sfx_alert),
    }


class ProyekAkhirMatematika1(VoiceoverScene, MovingCameraScene):
    """
    Video Presentasi Proyek Akhir Mata Kuliah Matematika 1
    Tema   : Rosé Pine + Voiceover Rekaman Sendiri + Sound FX + 5 Logo Institusi
    Judul  : Aplikasi Integral Tentu: Perhitungan Usaha dari Gaya yang Berubah
             (W = Integral F(x) dx dalam Satuan Joule)
    Nama   : Arya Aditya Adiaksa
    NRP    : 2126600032
    Kelas  : 1 D4 Eb
    Prodi  : STr Teknik Elektronika
    """

    def _inisialisasi_voiceover(self):
        """Menyiapkan folder voiceover, cue sheet, dan layanan audio user."""
        siapkan_folder_dan_cue_sheet(FOLDER_VOICEOVER)
        self.vo_aktif = False
        self.mode_vo_aktif = "none"

        if not HAS_MANIM_VOICEOVER:
            print(
                "[Info VO] Paket `manim-voiceover` belum terpasang di environment uv.\n"
                "          Jalankan: uv add manim-voiceover"
            )
            return

        if MODE_VOICEOVER == "mic":
            if HAS_RECORDER:
                self.set_speech_service(RecorderService())
                self.vo_aktif = True
                self.mode_vo_aktif = "mic"
                print("[Info VO] Mode mikrofon interaktif aktif (RecorderService).")
            else:
                print(
                    "[Info VO] `RecorderService` butuh dependensi tambahan.\n"
                    "          Jalankan: uv add \"manim-voiceover[recorder]\"\n"
                    "          Atau ubah MODE_VOICEOVER = \"file\" untuk memakai rekaman dari folder voiceover/."
                )
            return

        # Default: Mode "file" -> memuat berkas audio rekaman user dari `voiceover/`
        self.set_speech_service(SuaraSendiriFileService(folder_vo=FOLDER_VOICEOVER))
        self.vo_aktif = True
        self.mode_vo_aktif = "file"

        jumlah_ada = sum(
            1
            for clip_id, _ in DAFTAR_KLIP_VOICEOVER
            if cari_berkas_rekaman(clip_id, FOLDER_VOICEOVER) is not None
        )
        print(
            f"[Info VO] Mode rekaman sendiri aktif ({jumlah_ada}/{len(DAFTAR_KLIP_VOICEOVER)} "
            f"klip ditemukan di '{FOLDER_VOICEOVER}/')."
        )
        if jumlah_ada < len(DAFTAR_KLIP_VOICEOVER):
            print(
                f"[Info VO] Panduan naskah & nama berkas telah dibuat di "
                f"'{FOLDER_VOICEOVER}/NASKAH_CUE_SHEET.txt'."
            )

    @contextmanager
    def narasi(self, clip_id: str, text: str = ""):
        """
        Memutar rekaman voiceover Anda sesuai `clip_id` (mis. `voiceover/01_konteks_fisika.wav`)
        dan menyelaraskan durasi animasi. Jika klip tertentu belum direkam, otomatis
        memakai estimasi durasi baca agar video tetap bisa di-render untuk pratinjau.
        """
        if not text:
            text = NASKAH_BY_ID.get(clip_id, "")

        if self.vo_aktif:
            if self.mode_vo_aktif == "mic":
                with self.voiceover(text=text) as tracker:
                    yield tracker
                return

            if self.mode_vo_aktif == "file":
                path_audio = cari_berkas_rekaman(clip_id, FOLDER_VOICEOVER)
                if path_audio is not None:
                    with self.voiceover(text=text, clip_id=clip_id) as tracker:
                        yield tracker
                    return
                else:
                    print(
                        f"[Info VO] Belum ada rekaman '{FOLDER_VOICEOVER}/{clip_id}.wav' "
                        f"-> memakai estimasi durasi baca."
                    )

        durasi_target = max(3.0, len(text.split()) / 2.65)
        yield DummyTracker(self, durasi_target)

    def construct(self):
        self.camera.background_color = RP_BASE
        self._inisialisasi_voiceover()
        self.sfx = siapkan_sound_fx()

        # Watermark 5 logo institusi di pojok kanan atas (proporsi ringkas anti-tabrakan)
        self.watermark_logo = buat_panel_logo(
            tinggi_logo=0.22,
            jarak_antar=0.11,
            pad_x=0.10,
            pad_y=0.05,
            max_total_width=2.95,
        ).to_corner(UR, buff=0.22)
        self.watermark_logo.set_z_index(Z_TEXT)

        self.segmen_1()
        self.segmen_2()
        self.segmen_3()
        self.segmen_4()
        self.segmen_5()

    def bersihkan_layar(self, pertahankan_watermark=True):
        """Menghapus semua mobject aktif kecuali kamera dan watermark (jika dipilih)."""
        target_hapus = [
            m for m in self.mobjects
            if m is not self.camera.frame
            and (not pertahankan_watermark or m is not self.watermark_logo)
        ]
        if target_hapus:
            self.play(FadeOut(*target_hapus), run_time=0.55)

    # =========================================================================
    # SEGMEN 1: KONTEKS & MOTIVASI FISIKA-REKAYASA
    # =========================================================================
    def segmen_1(self):
        # --- Bagian 1.1: Gaya Konstan vs. Gaya Berubah Terhadap Posisi ---
        badge_1 = Text(
            "01 • KONTEKS FISIKA & REKAYASA MEKANIKA",
            font_size=15,
            color=RP_BASE,
            weight=BOLD,
        )
        badge_1.to_corner(UL, buff=0.38)
        badge_1_bg = buat_kotak_berisi_teks(
            badge_1,
            warna_tepi=RP_GOLD,
            warna_isi=RP_GOLD,
            opasitas_isi=1.0,
            buff=0.09,
            corner_radius=0.06,
            z_kotak=Z_SHAPE,
        )
        grup_badge_1 = VGroup(badge_1_bg, badge_1)

        judul_1 = Text(
            "Perhitungan Usaha (Joule): Gaya Konstan vs. Gaya Berubah",
            font_size=24,
            color=RP_TEXT,
            weight=BOLD,
        )
        judul_1.max_width = 10.0
        judul_1.next_to(grup_badge_1, DOWN, aligned_edge=LEFT, buff=0.16)
        judul_1.set_z_index(Z_TEXT)

        # Panel Kiri: Gaya Konstan (F = 20 N, s = 5 m -> W = 100 J)
        kartu_kiri = RoundedRectangle(
            width=6.15,
            height=4.55,
            corner_radius=0.14,
            color=RP_MUTED,
            fill_color=RP_SURFACE,
            fill_opacity=0.95,
            stroke_width=2,
        ).move_to(LEFT * 3.35 + DOWN * 0.55)
        kartu_kiri.set_z_index(Z_CARD)

        sub_kiri = Text(
            "A. Gaya Konstan Sepanjang Lintasan",
            font_size=19,
            color=RP_FOAM,
            weight=BOLD,
        )
        sub_kiri.max_width = 5.6
        sub_kiri.move_to(LEFT * 3.35 + UP * 1.35).set_z_index(Z_TEXT)

        lantai_kiri = Line(
            LEFT * 5.75 + DOWN * 0.55,
            LEFT * 0.95 + DOWN * 0.55,
            color=RP_SUBTLE,
            stroke_width=2.8,
        ).set_z_index(Z_SHAPE)

        balok_kiri = RoundedRectangle(
            width=0.95,
            height=0.68,
            corner_radius=0.08,
            color=RP_FOAM,
            fill_color=RP_OVERLAY,
            fill_opacity=0.95,
            stroke_width=2.5,
        ).move_to(LEFT * 4.85 + DOWN * 0.20).set_z_index(Z_SHAPE)
        lbl_m_kiri = MathTex(r"m", font_size=22, color=RP_TEXT).move_to(balok_kiri).set_z_index(Z_TEXT)

        panah_f_kiri = Arrow(
            balok_kiri.get_right(),
            balok_kiri.get_right() + RIGHT * 1.15,
            color=RP_GOLD,
            buff=0.04,
            stroke_width=4.5,
        ).set_z_index(Z_TEXT)
        lbl_f_kiri = MathTex(r"F = 20\ \text{N}", font_size=19, color=RP_GOLD).next_to(
            panah_f_kiri, UP, buff=0.08
        ).set_z_index(Z_TEXT)

        panah_s_kiri = DoubleArrow(
            LEFT * 4.85 + DOWN * 0.85,
            LEFT * 1.75 + DOWN * 0.85,
            color=RP_ROSE,
            buff=0,
            stroke_width=2.5,
            tip_length=0.16,
        ).set_z_index(Z_SHAPE)
        lbl_s_kiri = MathTex(r"\Delta x = 5.0\ \text{m}", font_size=18, color=RP_ROSE).next_to(
            panah_s_kiri, DOWN, buff=0.06
        ).set_z_index(Z_TEXT)

        info_kiri = MathTex(
            r"F = 20\ \text{N (tetap)},\quad \Delta x = 5.0\ \text{m}",
            font_size=19,
            color=RP_TEXT,
        )
        info_kiri.max_width = 5.5
        info_kiri.move_to(LEFT * 3.35 + DOWN * 1.62).set_z_index(Z_TEXT)

        hasil_kiri = MathTex(
            r"W = F \cdot \Delta x = 100.0\ \text{J}",
            font_size=24,
            color=RP_FOAM,
        )
        hasil_kiri.max_width = 5.5
        hasil_kiri.move_to(LEFT * 3.35 + DOWN * 2.25).set_z_index(Z_TEXT)

        # Panel Kanan: Gaya Berubah Terhadap Posisi F(x)
        kartu_kanan = RoundedRectangle(
            width=6.15,
            height=4.55,
            corner_radius=0.14,
            color=RP_MUTED,
            fill_color=RP_SURFACE,
            fill_opacity=0.95,
            stroke_width=2,
        ).move_to(RIGHT * 3.35 + DOWN * 0.55)
        kartu_kanan.set_z_index(Z_CARD)

        sub_kanan = Text(
            "B. Gaya Berubah F(x) (Pegas / Aktuator)",
            font_size=19,
            color=RP_LOVE,
            weight=BOLD,
        )
        sub_kanan.max_width = 5.6
        sub_kanan.move_to(RIGHT * 3.35 + UP * 1.35).set_z_index(Z_TEXT)

        x_demo = ValueTracker(0.0)

        mini_axes = Axes(
            x_range=[0, 2.2, 0.5],
            y_range=[0, 60, 15],
            x_length=4.5,
            y_length=2.05,
            axis_config={"color": RP_SUBTLE, "include_tip": True, "tip_width": 0.14, "tip_height": 0.14},
        ).move_to(RIGHT * 3.35 + UP * 0.0).set_z_index(Z_SHAPE)

        kurva_f_mini = mini_axes.plot(
            lambda x: 15.0 * x + 6.0 * (x ** 2),
            x_range=[0, 2.0],
            color=RP_LOVE,
            stroke_width=3.8,
        ).set_z_index(Z_SHAPE)

        titik_f_mini = always_redraw(
            lambda: Dot(
                mini_axes.c2p(
                    x_demo.get_value(),
                    15.0 * x_demo.get_value() + 6.0 * (x_demo.get_value() ** 2),
                ),
                color=RP_GOLD,
                radius=0.08,
            ).set_z_index(Z_TEXT)
        )

        legenda_mini = VGroup(
            MathTex(r"F(x) = 15x + 6x^2\ \text{N}\uparrow", font_size=19, color=RP_LOVE),
            MathTex(r"dW = F(x)\,dx", font_size=19, color=RP_FOAM),
        ).arrange(RIGHT, buff=0.35)
        legenda_mini.max_width = 5.5
        legenda_mini.move_to(RIGHT * 3.35 + DOWN * 1.55).set_z_index(Z_TEXT)

        hasil_kanan = Text(
            "Besar gaya berubah di setiap titik x!",
            font_size=19,
            color=RP_GOLD,
            weight=BOLD,
        )
        hasil_kanan.max_width = 5.5
        hasil_kanan.move_to(RIGHT * 3.35 + DOWN * 2.25).set_z_index(Z_TEXT)

        with self.narasi(clip_id="01_konteks_fisika") as tracker:
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                FadeIn(self.watermark_logo, shift=DOWN * 0.1),
                FadeIn(grup_badge_1, shift=DOWN * 0.15),
                Write(judul_1),
                FadeIn(kartu_kiri, shift=UP * 0.15),
                FadeIn(kartu_kanan, shift=UP * 0.15),
                run_time=1.2,
            )
            self.play(
                Write(sub_kiri),
                Create(lantai_kiri),
                FadeIn(balok_kiri),
                Write(lbl_m_kiri),
                GrowArrow(panah_f_kiri),
                Write(lbl_f_kiri),
                Create(panah_s_kiri),
                Write(lbl_s_kiri),
                Write(info_kiri),
                Write(hasil_kiri),
                run_time=1.35,
            )
            self.add_sound(self.sfx["whoosh"], gain=-17)
            self.play(
                Write(sub_kanan),
                Create(mini_axes),
                Create(kurva_f_mini),
                FadeIn(legenda_mini),
                run_time=1.25,
            )
            self.add(titik_f_mini)
            sisa_1_1 = max(1.2, tracker.get_remaining_duration() - 1.1)
            self.play(
                x_demo.animate.set_value(2.0),
                VGroup(balok_kiri, lbl_m_kiri, panah_f_kiri, lbl_f_kiri).animate.shift(RIGHT * 2.15),
                run_time=sisa_1_1,
                rate_func=smooth,
            )
            self.play(Write(hasil_kanan), run_time=0.9)

        self.remove(titik_f_mini)
        self.bersihkan_layar(pertahankan_watermark=True)

        # --- Bagian 1.2: Rumus Usaha Gaya Konstan Retak -> Integral Tentu F(x) dx ---
        frame_lebar_hook = self.camera.frame.get_width()
        frame_pusat_hook = self.camera.frame.get_center().copy()

        rumus_lama = MathTex(r"W = F \cdot \Delta x", font_size=62, color=RP_LOVE).set_z_index(Z_TEXT)
        label_gagal = Text(
            "Tidak berlaku jika gaya F(x) berubah terhadap posisi!",
            font_size=25,
            color=RP_ROSE,
            weight=BOLD,
        ).next_to(rumus_lama, DOWN, buff=0.42).set_z_index(Z_TEXT)

        retakan = VGroup(
            Line(UP * 0.58 + LEFT * 0.15, UP * 0.12 + RIGHT * 0.12, color=RP_GOLD, stroke_width=4.5),
            Line(UP * 0.12 + RIGHT * 0.12, DOWN * 0.16 + LEFT * 0.14, color=RP_GOLD, stroke_width=4.5),
            Line(DOWN * 0.16 + LEFT * 0.14, DOWN * 0.58 + RIGHT * 0.18, color=RP_GOLD, stroke_width=4.5),
        ).move_to(rumus_lama.get_center()).set_z_index(Z_TEXT)

        rumus_integral_hook = MathTex(
            r"W = \int_{a}^{b} F(x)\,dx\ \text{(Joule)}",
            font_size=56,
            color=RP_FOAM,
        ).set_z_index(Z_TEXT)

        bingkai_hook = buat_kotak_berisi_teks(
            rumus_integral_hook,
            warna_tepi=RP_GOLD,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.92,
            buff=0.32,
            corner_radius=0.14,
            stroke_width=3.0,
            z_kotak=Z_CARD,
        )

        with self.narasi(clip_id="02_rumus_gaya_berubah") as tracker:
            self.play(Write(rumus_lama), run_time=0.85)
            self.add_sound(self.sfx["crack"], gain=-14)
            self.play(
                Create(retakan),
                Write(label_gagal),
                self.camera.frame.animate.set(width=frame_lebar_hook * 0.90),
                run_time=0.85,
            )
            self.play(Wiggle(VGroup(rumus_lama, retakan), scale_value=1.08), run_time=0.85)
            sisa_1_2 = max(1.0, tracker.get_remaining_duration())
            self.add_sound(self.sfx["chime"], gain=-14)
            self.play(
                FadeOut(retakan),
                FadeOut(label_gagal),
                ReplacementTransform(rumus_lama, rumus_integral_hook),
                self.camera.frame.animate.set(width=frame_lebar_hook).move_to(frame_pusat_hook),
                run_time=min(1.5, sisa_1_2),
            )
            rumus_integral_hook.set_z_index(Z_TEXT)
            self.play(
                Create(bingkai_hook),
                Flash(rumus_integral_hook, color=RP_GOLD, line_length=0.25, num_lines=12),
                run_time=0.85,
            )
            sisa_akhir_1 = tracker.get_remaining_duration()
            if sisa_akhir_1 > 0.1:
                self.wait(sisa_akhir_1)

        self.grup_integral_hook = VGroup(bingkai_hook, rumus_integral_hook)

    # =========================================================================
    # SEGMEN 2: IDENTITAS & 5 LOGO INSTITUSI
    # =========================================================================
    def segmen_2(self):
        panel_logo_besar = buat_panel_logo(
            tinggi_logo=0.44,
            jarak_antar=0.20,
            pad_x=0.18,
            pad_y=0.10,
            max_total_width=5.45,
        )
        teks_kampus = Text(
            "POLITEKNIK ELEKTRONIKA NEGERI SURABAYA",
            font_size=16,
            color=RP_GOLD,
            weight=BOLD,
        )

        lencana_karya = Text(
            "PROYEK AKHIR MATA KULIAH: MATEMATIKA 1",
            font_size=16,
            color=RP_BASE,
            weight=BOLD,
        )
        bg_lencana_karya = buat_kotak_berisi_teks(
            lencana_karya,
            warna_tepi=RP_GOLD,
            warna_isi=RP_GOLD,
            opasitas_isi=1.0,
            buff=0.09,
            corner_radius=0.07,
            z_kotak=Z_SHAPE,
        )
        grup_lencana_karya = VGroup(bg_lencana_karya, lencana_karya)

        judul_karya = Text(
            "Aplikasi Integral Tentu:\nPerhitungan Usaha dari Gaya yang Berubah",
            font_size=20,
            color=RP_TEXT,
            weight=BOLD,
            line_spacing=1.22,
        )

        baris_nama = Text("Nama : Arya Aditya Adiaksa", font_size=20, color=RP_TEXT)
        baris_nrp = Text("NRP : 2126600032", font_size=21, color=RP_FOAM, weight=BOLD)
        baris_kelas = Text("Kelas : 1 D4 Eb", font_size=20, color=RP_TEXT)
        baris_prodi = Text(
            "Program Studi : STr Teknik Elektronika",
            font_size=20,
            color=RP_IRIS,
            weight=BOLD,
        )

        blok_atas_kartu = Group(
            panel_logo_besar,
            teks_kampus,
            grup_lencana_karya,
            judul_karya,
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)

        blok_bawah_kartu = VGroup(
            baris_nama,
            baris_nrp,
            baris_kelas,
            baris_prodi,
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)

        lebar_garis = max(blok_atas_kartu.width, blok_bawah_kartu.width)
        garis_kartu = Line(
            ORIGIN, RIGHT * lebar_garis, color=RP_FOAM, stroke_width=2.2
        ).set_z_index(Z_TEXT)

        isi_kartu = Group(
            blok_atas_kartu,
            garis_kartu,
            blok_bawah_kartu,
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)

        isi_kartu.to_edge(RIGHT, buff=0.52)
        bingkai_kartu = buat_kotak_berisi_teks(
            isi_kartu,
            warna_tepi=RP_GOLD,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.96,
            buff=0.28,
            corner_radius=0.16,
            stroke_width=2.8,
            z_kotak=Z_CARD,
        )
        kartu_identitas = Group(bingkai_kartu, isi_kartu)

        with self.narasi(clip_id="03_perkenalan_identitas") as tracker:
            self.add_sound(self.sfx["whoosh"], gain=-16)
            self.play(
                FadeOut(self.watermark_logo),
                self.grup_integral_hook.animate.scale(0.60).to_edge(LEFT, buff=0.50),
                run_time=1.0,
            )
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                FadeIn(bingkai_kartu, scale=0.96),
                FadeIn(panel_logo_besar, shift=DOWN * 0.12),
                Write(teks_kampus),
                FadeIn(grup_lencana_karya, shift=DOWN * 0.1),
                Write(judul_karya),
                Create(garis_kartu),
                run_time=1.45,
            )
            self.play(
                LaggedStart(
                    FadeIn(baris_nama, shift=RIGHT * 0.25),
                    FadeIn(baris_nrp, shift=RIGHT * 0.25),
                    FadeIn(baris_kelas, shift=RIGHT * 0.25),
                    FadeIn(baris_prodi, shift=RIGHT * 0.25),
                    lag_ratio=0.18,
                ),
                run_time=1.4,
            )
            self.play(Indicate(baris_nrp, color=RP_GOLD), run_time=0.7)
            sisa_2 = tracker.get_remaining_duration()
            if sisa_2 > 0.1:
                self.wait(sisa_2)

        self.play(
            FadeOut(self.grup_integral_hook),
            FadeOut(kartu_identitas),
            FadeIn(self.watermark_logo),
            run_time=0.65,
        )

    # =========================================================================
    # SEGMEN 3: PENJABARAN MATEMATIS LENGKAP (TEOREMA USAHA-ENERGI & RIEMANN)
    # =========================================================================
    def segmen_3(self):
        # ---------------------------------------------------------------------
        # Bagian 3.1A: Teorema Usaha-Energi & Model Gaya Berubah F(x)
        # ---------------------------------------------------------------------
        judul_teori = Text(
            "Tahap 1A: Teorema Usaha–Energi & Model Gaya Berubah F(x)",
            font_size=23,
            color=RP_TEXT,
            weight=BOLD,
        )
        judul_teori.max_width = 10.0
        judul_teori.to_corner(UL, buff=0.35).set_z_index(Z_TEXT)

        panel_teorema = RoundedRectangle(
            width=6.25,
            height=5.65,
            corner_radius=0.12,
            color=RP_IRIS,
            fill_color=RP_SURFACE,
            fill_opacity=0.95,
            stroke_width=2,
        ).move_to(LEFT * 3.35 + DOWN * 0.48).set_z_index(Z_CARD)

        hdr_teorema = Text(
            "1. Penurunan Integral Usaha & Energi Kinetik",
            font_size=18,
            color=RP_GOLD,
            weight=BOLD,
        )
        hdr_teorema.max_width = 5.65
        hdr_teorema.move_to(LEFT * 3.35 + UP * 2.02).set_z_index(Z_TEXT)

        langkah_teorema = VGroup(
            MathTex(r"dW = F(x)\,dx \quad (\text{elemen usaha infinitesimal})", font_size=20, color=RP_TEXT),
            MathTex(r"W = \int_{a}^{b} F(x)\,dx \quad [\text{Satuan: }\text{N}\cdot\text{m} = \text{J}]", font_size=20, color=RP_FOAM),
            MathTex(r"\text{Hukum II Newton: } F = m\frac{dv}{dt} = m\frac{dv}{dx}\frac{dx}{dt} = mv\frac{dv}{dx}", font_size=19, color=RP_IRIS),
            MathTex(r"W = \int_{a}^{b} mv\frac{dv}{dx}\,dx = \int_{v_a}^{v_b} mv\,dv", font_size=20, color=RP_TEXT),
            MathTex(r"W = \left[\frac{1}{2}mv^2\right]_{v_a}^{v_b} = \frac{1}{2}mv_b^2 - \frac{1}{2}mv_a^2 = \Delta E_k", font_size=20, color=RP_GOLD),
            MathTex(r"\text{1 Joule (J)} = 1\ \text{N}\cdot\text{m} = 1\ \text{kg}\cdot\text{m}^2/\text{s}^2", font_size=19, color=RP_ROSE),
        )
        for baris in langkah_teorema:
            baris.max_width = 5.65
            baris.set_z_index(Z_TEXT)
        langkah_teorema.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(LEFT * 3.35 + DOWN * 0.52)

        panel_model = RoundedRectangle(
            width=6.25,
            height=5.65,
            corner_radius=0.12,
            color=RP_FOAM,
            fill_color=RP_SURFACE,
            fill_opacity=0.95,
            stroke_width=2,
        ).move_to(RIGHT * 3.35 + DOWN * 0.48).set_z_index(Z_CARD)

        hdr_model = Text(
            "2. Studi Kasus: Pegas Progresif & Beban Non-Linear",
            font_size=18,
            color=RP_GOLD,
            weight=BOLD,
        )
        hdr_model.max_width = 5.65
        hdr_model.move_to(RIGHT * 3.35 + UP * 2.02).set_z_index(Z_TEXT)

        langkah_model = VGroup(
            MathTex(r"F(x) = F_{\text{pegas}}(x) + F_{\text{nonlin}}(x)", font_size=21, color=RP_TEXT),
            MathTex(r"F_{\text{pegas}}(x) = k_1 x = 15x\ \text{N}\quad (k_1 = 15\ \text{N/m})", font_size=20, color=RP_FOAM),
            MathTex(r"F_{\text{nonlin}}(x) = k_2 x^2 = 6x^2\ \text{N}\quad (k_2 = 6\ \text{N/m}^2)", font_size=20, color=RP_ROSE),
            MathTex(r"F(x) = 15x + 6x^2\ \text{N},\quad x \in [0,\ 2]\ \text{m}", font_size=22, color=RP_LOVE),
            MathTex(r"\text{Batas awal } x = 0\ \text{m} \Rightarrow F(0) = 0\ \text{N}", font_size=20, color=RP_TEXT),
            MathTex(r"\text{Batas akhir } x = 2\ \text{m} \Rightarrow F(2) = 54\ \text{N}", font_size=20, color=RP_GOLD),
        )
        for baris in langkah_model:
            baris.max_width = 5.65
            baris.set_z_index(Z_TEXT)
        langkah_model.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(RIGHT * 3.35 + DOWN * 0.52)

        with self.narasi(clip_id="04_teorema_usaha_energi") as tracker:
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                Write(judul_teori),
                FadeIn(panel_teorema, shift=UP * 0.15),
                Write(hdr_teorema),
                FadeIn(panel_model, shift=UP * 0.15),
                Write(hdr_model),
                run_time=1.1,
            )
            semua_langkah_3a = list(langkah_teorema) + list(langkah_model)
            sisa_3_1a = max(3.0, tracker.get_remaining_duration())
            jeda_1a = sisa_3_1a / len(semua_langkah_3a)
            for idx, baris in enumerate(semua_langkah_3a):
                sfx_kini = self.sfx["chime"] if idx in (4, 9) else self.sfx["tick"]
                self.add_sound(sfx_kini, gain=-16)
                self.play(Write(baris), run_time=min(1.15, jeda_1a * 0.78))
                if jeda_1a * 0.22 > 0.06:
                    self.wait(jeda_1a * 0.22)

        self.bersihkan_layar(pertahankan_watermark=True)

        # ---------------------------------------------------------------------
        # Bagian 3.1B: Analisis Diferensial Laju Gaya & Sifat Linearitas Integral
        # ---------------------------------------------------------------------
        judul_diff = Text(
            "Tahap 1B: Laju Perubahan Gaya & Sifat Linearitas Integral",
            font_size=23,
            color=RP_TEXT,
            weight=BOLD,
        )
        judul_diff.max_width = 10.0
        judul_diff.to_corner(UL, buff=0.35).set_z_index(Z_TEXT)

        panel_kiri_1b = RoundedRectangle(
            width=6.25,
            height=5.65,
            corner_radius=0.12,
            color=RP_LOVE,
            fill_color=RP_SURFACE,
            fill_opacity=0.95,
            stroke_width=2,
        ).move_to(LEFT * 3.35 + DOWN * 0.48).set_z_index(Z_CARD)

        hdr_kiri_1b = Text(
            "3. Turunan Gaya (Kekakuan Efektif Sesaat)",
            font_size=18,
            color=RP_GOLD,
            weight=BOLD,
        )
        hdr_kiri_1b.max_width = 5.65
        hdr_kiri_1b.move_to(LEFT * 3.35 + UP * 2.02).set_z_index(Z_TEXT)

        langkah_kiri_1b = VGroup(
            MathTex(r"F(x) = 15x + 6x^2\ \text{N}", font_size=22, color=RP_TEXT),
            MathTex(r"k_{\text{eff}}(x) = \frac{dF}{dx} = 15 + 12x\ \text{N/m}", font_size=22, color=RP_FOAM),
            MathTex(r"\text{Pada } x = 0\ \text{m}: \quad k_{\text{eff}}(0) = 15\ \text{N/m}", font_size=20, color=RP_TEXT),
            MathTex(r"\text{Pada } x = 2\ \text{m}: \quad k_{\text{eff}}(2) = 39\ \text{N/m}", font_size=20, color=RP_LOVE),
            MathTex(r"F''(x) = \frac{d^2F}{dx^2} = 12 > 0 \quad (\text{kurva cekung ke atas})", font_size=20, color=RP_GOLD),
        )
        for baris in langkah_kiri_1b:
            baris.max_width = 5.65
            baris.set_z_index(Z_TEXT)
        langkah_kiri_1b.arrange(DOWN, aligned_edge=LEFT, buff=0.34).move_to(LEFT * 3.35 + DOWN * 0.52)

        panel_kanan_1b = RoundedRectangle(
            width=6.25,
            height=5.65,
            corner_radius=0.12,
            color=RP_ROSE,
            fill_color=RP_SURFACE,
            fill_opacity=0.95,
            stroke_width=2,
        ).move_to(RIGHT * 3.35 + DOWN * 0.48).set_z_index(Z_CARD)

        hdr_kanan_1b = Text(
            "4. Dekomposisi Integral Usaha & Aturan Pangkat",
            font_size=18,
            color=RP_GOLD,
            weight=BOLD,
        )
        hdr_kanan_1b.max_width = 5.65
        hdr_kanan_1b.move_to(RIGHT * 3.35 + UP * 2.02).set_z_index(Z_TEXT)

        langkah_kanan_1b = VGroup(
            MathTex(r"W = \int_{0}^{2} \left(15x + 6x^2\right) dx", font_size=22, color=RP_TEXT),
            MathTex(r"W = 15\int_{0}^{2} x\,dx + 6\int_{0}^{2} x^2\,dx", font_size=21, color=RP_FOAM),
            MathTex(r"\text{Aturan pangkat: } \int x^n\,dx = \frac{x^{n+1}}{n+1} + C", font_size=20, color=RP_IRIS),
            MathTex(r"W_{\text{pegas}} = 15\left[\frac{x^2}{2}\right]_{0}^{2} = 30.0\ \text{J}", font_size=21, color=RP_ROSE),
            MathTex(r"W_{\text{nonlin}} = 6\left[\frac{x^3}{3}\right]_{0}^{2} = 16.0\ \text{J}", font_size=21, color=RP_GOLD),
        )
        for baris in langkah_kanan_1b:
            baris.max_width = 5.65
            baris.set_z_index(Z_TEXT)
        langkah_kanan_1b.arrange(DOWN, aligned_edge=LEFT, buff=0.33).move_to(RIGHT * 3.35 + DOWN * 0.52)

        with self.narasi(clip_id="05_turunan_dan_linearitas") as tracker:
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                Write(judul_diff),
                FadeIn(panel_kiri_1b, shift=UP * 0.15),
                Write(hdr_kiri_1b),
                FadeIn(panel_kanan_1b, shift=UP * 0.15),
                Write(hdr_kanan_1b),
                run_time=1.1,
            )
            semua_langkah_diff = list(langkah_kiri_1b) + list(langkah_kanan_1b)
            sisa_3_1b = max(3.0, tracker.get_remaining_duration())
            jeda_1b = sisa_3_1b / len(semua_langkah_diff)
            for idx, baris in enumerate(semua_langkah_diff):
                sfx_kini = self.sfx["chime"] if idx in (4, 9) else self.sfx["tick"]
                self.add_sound(sfx_kini, gain=-16)
                self.play(Write(baris), run_time=min(1.15, jeda_1b * 0.78))
                if jeda_1b * 0.22 > 0.06:
                    self.wait(jeda_1b * 0.22)

        self.bersihkan_layar(pertahankan_watermark=True)

        # ---------------------------------------------------------------------
        # Bagian 3.2: Intuisi Geometris Jumlah Riemann -> Integral Tentu
        # ---------------------------------------------------------------------
        frame_lebar_awal = self.camera.frame.get_width()
        frame_pusat_awal = self.camera.frame.get_center().copy()

        judul_riemann = Text(
            "Tahap 1C: Limit Jumlah Riemann menuju Integral Tentu",
            font_size=23,
            color=RP_TEXT,
            weight=BOLD,
        )
        judul_riemann.max_width = 10.0
        judul_riemann.to_corner(UL, buff=0.35).set_z_index(Z_TEXT)

        sumbu_r = Axes(
            x_range=[0, 2.2, 0.5],
            y_range=[0, 62, 15],
            x_length=8.1,
            y_length=4.35,
            axis_config={
                "color": RP_SUBTLE,
                "include_tip": True,
                "tip_width": 0.17,
                "tip_height": 0.17,
            },
        ).shift(DOWN * 0.52 + LEFT * 0.55).set_z_index(Z_SHAPE)

        lbl_x_r = MathTex(r"x\ (\text{m})", font_size=23, color=RP_FOAM).next_to(
            sumbu_r.x_axis.get_end(), RIGHT, buff=0.16
        ).set_z_index(Z_TEXT)
        lbl_f_r = MathTex(r"F(x)\ (\text{N})", font_size=23, color=RP_LOVE).next_to(
            sumbu_r.y_axis.get_end(), UP, buff=0.12
        ).set_z_index(Z_TEXT)

        def fungsi_gaya(x):
            return 15.0 * x + 6.0 * (x ** 2)

        kurva_f_r = sumbu_r.plot(
            fungsi_gaya, x_range=[0, 2.0], color=RP_LOVE, stroke_width=4.2
        ).set_z_index(Z_SHAPE)

        xi_val = 0.8
        dx_contoh = 0.4
        tinggi_xi = fungsi_gaya(xi_val)

        persegi_satu = Polygon(
            sumbu_r.c2p(xi_val, 0),
            sumbu_r.c2p(xi_val + dx_contoh, 0),
            sumbu_r.c2p(xi_val + dx_contoh, tinggi_xi),
            sumbu_r.c2p(xi_val, tinggi_xi),
            color=RP_GOLD,
            fill_color=RP_PINE,
            fill_opacity=0.62,
            stroke_width=3,
        ).set_z_index(Z_AREA)
        titik_sampel_r = Dot(sumbu_r.c2p(xi_val, tinggi_xi), color=RP_GOLD, radius=0.08).set_z_index(Z_TEXT)

        kurung_dx = BraceBetweenPoints(
            sumbu_r.c2p(xi_val, 0) + UP * 0.06,
            sumbu_r.c2p(xi_val + dx_contoh, 0) + UP * 0.06,
            direction=UP,
            color=RP_FOAM,
        ).set_z_index(Z_TEXT)
        lbl_dx = MathTex(r"\Delta x = \frac{2.0}{n}", font_size=19, color=RP_FOAM).next_to(
            kurung_dx, UP, buff=0.05
        ).set_z_index(Z_TEXT)

        callout_dwi = MathTex(
            r"\Delta W_i \approx F(x_i^*)\,\Delta x\ \text{(J)}",
            font_size=20,
            color=RP_GOLD,
        )
        callout_dwi.next_to(persegi_satu, LEFT, buff=0.28).shift(UP * 0.25)
        bg_callout_dwi = buat_kotak_berisi_teks(
            callout_dwi,
            warna_tepi=RP_GOLD,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.95,
            buff=0.12,
            corner_radius=0.08,
            stroke_width=2.0,
            z_kotak=Z_CARD,
        )
        grup_callout_dwi = VGroup(bg_callout_dwi, callout_dwi)

        titik_zoom = sumbu_r.c2p(xi_val + 0.05, tinggi_xi * 0.65)

        with self.narasi(clip_id="06_limit_riemann") as tracker:
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                Write(judul_riemann),
                Create(sumbu_r),
                Write(lbl_x_r),
                Write(lbl_f_r),
                Create(kurva_f_r),
                run_time=1.35,
            )
            self.play(
                FadeIn(persegi_satu),
                FadeIn(titik_sampel_r),
                run_time=0.8,
            )
            self.add_sound(self.sfx["whoosh"], gain=-16)
            self.play(
                FadeOut(self.watermark_logo),
                self.camera.frame.animate.set(width=frame_lebar_awal * 0.50).move_to(titik_zoom),
                run_time=1.25,
            )
            self.play(
                GrowFromCenter(kurung_dx),
                Write(lbl_dx),
                FadeIn(grup_callout_dwi, shift=RIGHT * 0.12),
                run_time=1.1,
            )
            self.wait(1.0)
            self.add_sound(self.sfx["whoosh"], gain=-16)
            self.play(
                FadeOut(kurung_dx),
                FadeOut(lbl_dx),
                FadeOut(grup_callout_dwi),
                self.camera.frame.animate.set(width=frame_lebar_awal).move_to(frame_pusat_awal),
                FadeIn(self.watermark_logo),
                run_time=1.2,
            )

            dx_daftar = [0.4, 0.2, 0.1, 0.04, 0.01]
            riemann_aktif = sumbu_r.get_riemann_rectangles(
                kurva_f_r,
                x_range=[0, 2.0],
                dx=dx_daftar[0],
                input_sample_type="left",
                stroke_width=1.4,
                stroke_color=RP_BASE,
                fill_opacity=0.65,
                color=(RP_PINE, RP_FOAM),
            ).set_z_index(Z_AREA)
            ekspresi_riemann = MathTex(
                r"W = \lim_{n \to \infty} \sum_{i=1}^{n} F(x_i^*)\,\Delta x = \int_{0}^{2} F(x)\,dx",
                font_size=24,
                color=RP_FOAM,
            ).move_to(LEFT * 0.95 + UP * 1.45).set_z_index(Z_TEXT)

            self.play(
                FadeOut(persegi_satu),
                FadeOut(titik_sampel_r),
                FadeIn(riemann_aktif),
                Write(ekspresi_riemann),
                run_time=1.1,
            )
            for dx_baru in dx_daftar[1:]:
                riemann_berikutnya = sumbu_r.get_riemann_rectangles(
                    kurva_f_r,
                    x_range=[0, 2.0],
                    dx=dx_baru,
                    input_sample_type="left",
                    stroke_width=0.6 if dx_baru >= 0.04 else 0.0,
                    stroke_color=RP_BASE,
                    fill_opacity=0.70,
                    color=(RP_PINE, RP_FOAM),
                ).set_z_index(Z_AREA)
                self.add_sound(self.sfx["tick"], gain=-16)
                self.play(
                    ReplacementTransform(riemann_aktif, riemann_berikutnya),
                    run_time=0.75,
                )
                riemann_aktif = riemann_berikutnya

            self.add_sound(self.sfx["chime"], gain=-15)
            sisa_3_2 = tracker.get_remaining_duration()
            if sisa_3_2 > 0.1:
                self.wait(sisa_3_2)

        self.bersihkan_layar(pertahankan_watermark=True)

    # =========================================================================
    # SEGMEN 4: SIMULASI PERPINDAHAN & EVALUASI INTEGRAL TENTU
    # =========================================================================
    def segmen_4(self):
        judul_kasus = Text(
            "Tahap 2: Simulasi Perpindahan Gaya Berubah & Integral Tentu",
            font_size=23,
            color=RP_TEXT,
            weight=BOLD,
        )
        judul_kasus.max_width = 10.0
        judul_kasus.to_corner(UL, buff=0.35).set_z_index(Z_TEXT)

        garis_bagi = Line(
            UP * 2.75 + LEFT * 0.35,
            DOWN * 3.55 + LEFT * 0.35,
            color=RP_MUTED,
            stroke_width=2.0,
        ).set_z_index(Z_SHAPE)

        # --- Panel Kiri: Simulasi Mekanik Balok & Pegas Progresif ---
        x_dinding = -5.55
        y_lintasan = -0.15

        dinding_kiri = Line(
            np.array([x_dinding, y_lintasan - 0.10, 0.0]),
            np.array([x_dinding, y_lintasan + 1.15, 0.0]),
            color=RP_SUBTLE,
            stroke_width=4.5,
        ).set_z_index(Z_SHAPE)

        lintasan_bawah = Line(
            np.array([x_dinding, y_lintasan - 0.10, 0.0]),
            np.array([-1.25, y_lintasan - 0.10, 0.0]),
            color=RP_SUBTLE,
            stroke_width=3.2,
        ).set_z_index(Z_SHAPE)

        # Penanda skala posisi x = 0 m, 1 m, 2 m
        tanda_x0 = Line(
            np.array([-4.45, y_lintasan - 0.10, 0.0]),
            np.array([-4.45, y_lintasan - 0.25, 0.0]),
            color=RP_FOAM,
            stroke_width=2.2,
        ).set_z_index(Z_SHAPE)
        lbl_x0 = MathTex("0\\,\\text{m}", font_size=16, color=RP_FOAM).next_to(
            tanda_x0, DOWN, buff=0.06
        ).set_z_index(Z_TEXT)

        tanda_x1 = Line(
            np.array([-3.55, y_lintasan - 0.10, 0.0]),
            np.array([-3.55, y_lintasan - 0.25, 0.0]),
            color=RP_SUBTLE,
            stroke_width=2.0,
        ).set_z_index(Z_SHAPE)
        lbl_x1 = MathTex("1\\,\\text{m}", font_size=16, color=RP_SUBTLE).next_to(
            tanda_x1, DOWN, buff=0.06
        ).set_z_index(Z_TEXT)

        tanda_x2 = Line(
            np.array([-2.65, y_lintasan - 0.10, 0.0]),
            np.array([-2.65, y_lintasan - 0.25, 0.0]),
            color=RP_GOLD,
            stroke_width=2.2,
        ).set_z_index(Z_SHAPE)
        lbl_x2 = MathTex("2\\,\\text{m}", font_size=16, color=RP_GOLD).next_to(
            tanda_x2, DOWN, buff=0.06
        ).set_z_index(Z_TEXT)

        lbl_sistem = MathTex(
            r"F(x) = 15x + 6x^2\ \text{N}",
            font_size=21,
            color=RP_LOVE,
        ).move_to(np.array([-3.45, 1.55, 0.0])).set_z_index(Z_TEXT)

        x_tracker = ValueTracker(0.0)

        def buat_pegas_dinamis():
            x_val = x_tracker.get_value()
            x_pusat_balok = -4.45 + 0.90 * x_val
            x_ujung_pegas = x_pusat_balok - 0.36
            jumlah_lilitan = 9
            titik_pegas = [np.array([x_dinding, y_lintasan + 0.32, 0.0])]
            panjang_pegas = x_ujung_pegas - x_dinding
            for k in range(1, jumlah_lilitan):
                xk = x_dinding + (k / jumlah_lilitan) * panjang_pegas
                yk = y_lintasan + 0.32 + (0.16 if k % 2 == 1 else -0.16)
                titik_pegas.append(np.array([xk, yk, 0.0]))
            titik_pegas.append(np.array([x_ujung_pegas, y_lintasan + 0.32, 0.0]))
            return VMobject(color=RP_ROSE, stroke_width=2.8).set_points_as_corners(
                titik_pegas
            ).set_z_index(Z_SHAPE)

        def buat_balok_dinamis():
            x_val = x_tracker.get_value()
            x_pusat_balok = -4.45 + 0.90 * x_val
            balok = RoundedRectangle(
                width=0.72,
                height=0.78,
                corner_radius=0.08,
                color=RP_FOAM,
                fill_color=RP_OVERLAY,
                fill_opacity=0.96,
                stroke_width=2.6,
            ).move_to(np.array([x_pusat_balok, y_lintasan + 0.32, 0.0]))
            balok.set_z_index(Z_SHAPE)
            teks_m = MathTex(r"m", font_size=21, color=RP_TEXT).move_to(balok).set_z_index(Z_TEXT)
            return VGroup(balok, teks_m)

        def buat_panah_gaya_dinamis():
            x_val = x_tracker.get_value()
            f_val = 15.0 * x_val + 6.0 * (x_val ** 2)
            x_kanan_balok = (-4.45 + 0.90 * x_val) + 0.36
            panjang = 0.24 + 1.25 * (f_val / 54.0)
            return Arrow(
                start=np.array([x_kanan_balok, y_lintasan + 0.32, 0.0]),
                end=np.array([x_kanan_balok + panjang, y_lintasan + 0.32, 0.0]),
                color=RP_LOVE,
                buff=0,
                stroke_width=4.8,
            ).set_z_index(Z_TEXT)

        pegas_mobj = always_redraw(buat_pegas_dinamis)
        balok_mobj = always_redraw(buat_balok_dinamis)
        panah_gaya_mobj = always_redraw(buat_panah_gaya_dinamis)

        posisi_telemetri = np.array([-3.55, -2.35, 0.0])

        def buat_telemetri():
            x_val = x_tracker.get_value()
            f_val = 15.0 * x_val + 6.0 * (x_val ** 2)
            k_eff = 15.0 + 12.0 * x_val
            w_val = 7.5 * (x_val ** 2) + 2.0 * (x_val ** 3)
            return Text(
                f"Posisi x   = {x_val:.2f} m\n"
                f"Gaya F(x)  = {f_val:.2f} N\n"
                f"k_eff(x)   = {k_eff:.1f} N/m\n"
                f"Usaha W(x) = {w_val:.2f} J",
                font_size=17,
                color=RP_TEXT,
                line_spacing=1.22,
            ).move_to(posisi_telemetri).set_z_index(Z_TEXT)

        telemetri_mobj = always_redraw(buat_telemetri)
        referensi_telemetri = Text(
            "Posisi x   = 2.00 m\n"
            "Gaya F(x)  = 54.00 N\n"
            "k_eff(x)   = 39.0 N/m\n"
            "Usaha W(x) = 46.00 J",
            font_size=17,
            line_spacing=1.22,
        ).move_to(posisi_telemetri)
        kotak_telemetri = buat_kotak_berisi_teks(
            referensi_telemetri,
            warna_tepi=RP_FOAM,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.95,
            buff=0.20,
            corner_radius=0.09,
            stroke_width=2.0,
            z_kotak=Z_CARD,
        )

        # --- Panel Kanan: Grafik Gaya F(x) & Luas Usaha W(x) dalam Joule ---
        sumbu_kasus = Axes(
            x_range=[0, 2.25, 0.5],
            y_range=[0, 62, 15],
            x_length=5.40,
            y_length=4.05,
            axis_config={
                "color": RP_SUBTLE,
                "include_tip": True,
                "tip_width": 0.16,
                "tip_height": 0.16,
                "font_size": 17,
            },
        ).move_to(np.array([3.35, -0.25, 0.0])).set_z_index(Z_SHAPE)

        lbl_x_kasus = MathTex(r"x\ (\text{m})", font_size=21, color=RP_FOAM).next_to(
            sumbu_kasus.x_axis.get_end(), DOWN, buff=0.16
        ).set_z_index(Z_TEXT)
        lbl_y_kasus = MathTex(r"F(x)\ (\text{N})", font_size=21, color=RP_LOVE).next_to(
            sumbu_kasus.y_axis.get_end(), UP, buff=0.12
        ).set_z_index(Z_TEXT)

        tanda_x_0 = MathTex("0", font_size=18, color=RP_SUBTLE).next_to(
            sumbu_kasus.c2p(0, 0), DOWN + LEFT, buff=0.1
        ).set_z_index(Z_TEXT)
        tanda_x_1_g = MathTex("1.0", font_size=18, color=RP_ROSE).next_to(
            sumbu_kasus.c2p(1.0, 0), DOWN, buff=0.16
        ).set_z_index(Z_TEXT)
        tanda_x_2_g = MathTex("2.0", font_size=19, color=RP_FOAM).next_to(
            sumbu_kasus.c2p(2.0, 0), DOWN, buff=0.16
        ).set_z_index(Z_TEXT)
        tanda_f_54 = MathTex("54", font_size=18, color=RP_LOVE).next_to(
            sumbu_kasus.c2p(0, 54), LEFT, buff=0.12
        ).set_z_index(Z_TEXT)

        kurva_kasus = sumbu_kasus.plot(
            lambda x: 15.0 * x + 6.0 * (x ** 2),
            x_range=[0, 2.0],
            color=RP_LOVE,
            stroke_width=4.2,
        ).set_z_index(Z_SHAPE)

        rumus_f_grafik = MathTex(
            r"F(x) = 15x + 6x^2\ \text{N}",
            font_size=21,
            color=RP_LOVE,
        ).move_to(np.array([3.35, 2.05, 0.0])).set_z_index(Z_TEXT)

        titik_akhir_f = Dot(sumbu_kasus.c2p(2.0, 54.0), color=RP_ROSE, radius=0.065).set_z_index(Z_TEXT)
        garis_bantu_akhir = VGroup(
            DashedLine(
                sumbu_kasus.c2p(2.0, 0),
                sumbu_kasus.c2p(2.0, 54.0),
                color=RP_ROSE,
                stroke_width=1.5,
            ),
            DashedLine(
                sumbu_kasus.c2p(0, 54.0),
                sumbu_kasus.c2p(2.0, 54.0),
                color=RP_ROSE,
                stroke_width=1.5,
            ),
        ).set_z_index(Z_SHAPE)
        lbl_titik_akhir = MathTex(
            r"(2.0,\ 54)", font_size=18, color=RP_ROSE
        ).next_to(titik_akhir_f, UR, buff=0.06).set_z_index(Z_TEXT)

        def buat_arsiran_usaha():
            x_val = x_tracker.get_value()
            if x_val <= 0.03:
                return Dot(
                    point=sumbu_kasus.c2p(0, 0),
                    radius=0,
                    fill_opacity=0,
                    stroke_opacity=0,
                ).set_z_index(Z_AREA)
            return sumbu_kasus.get_area(
                kurva_kasus,
                x_range=[0, x_val],
                color=RP_PINE,
                opacity=0.52,
            ).set_z_index(Z_AREA)

        arsiran_usaha_mobj = always_redraw(buat_arsiran_usaha)

        titik_emas_gerak = always_redraw(
            lambda: Dot(
                point=sumbu_kasus.c2p(
                    x_tracker.get_value(),
                    15.0 * x_tracker.get_value() + 6.0 * (x_tracker.get_value() ** 2),
                ),
                color=RP_GOLD,
                radius=0.095,
            ).set_z_index(Z_TEXT)
        )

        def buat_label_usaha_live():
            x_val = x_tracker.get_value()
            w_val = 7.5 * (x_val ** 2) + 2.0 * (x_val ** 3)
            return MathTex(
                rf"W(x) = {w_val:.2f}\ \text{{Joule}}",
                font_size=23,
                color=RP_FOAM,
            ).move_to(np.array([3.45, -3.02, 0.0])).set_z_index(Z_TEXT)

        label_usaha_live = always_redraw(buat_label_usaha_live)

        with self.narasi(clip_id="07_setup_simulasi_pegas") as tracker:
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                Write(judul_kasus),
                Create(garis_bagi),
                Create(dinding_kiri),
                Create(lintasan_bawah),
                Create(tanda_x0),
                Write(lbl_x0),
                Create(tanda_x1),
                Write(lbl_x1),
                Create(tanda_x2),
                Write(lbl_x2),
                Write(lbl_sistem),
                run_time=1.35,
            )
            self.play(FadeIn(kotak_telemetri), run_time=0.35)
            self.add(pegas_mobj, balok_mobj, panah_gaya_mobj, telemetri_mobj)
            self.play(
                Create(sumbu_kasus),
                Write(lbl_x_kasus),
                Write(lbl_y_kasus),
                Write(tanda_x_0),
                Write(tanda_x_1_g),
                Write(tanda_x_2_g),
                Write(tanda_f_54),
                run_time=1.3,
            )
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                Create(kurva_kasus),
                Write(rumus_f_grafik),
                Create(garis_bantu_akhir),
                FadeIn(titik_akhir_f),
                Write(lbl_titik_akhir),
                run_time=1.3,
            )
            sisa_4_1 = tracker.get_remaining_duration()
            if sisa_4_1 > 0.1:
                self.wait(sisa_4_1)

        # --- Bagian 4.2: Pergerakan Real-Time dari x=0 ke x=1.0 m lalu x=2.0 m ---
        with self.narasi(clip_id="08_gerak_simulasi_realtime") as tracker:
            self.add(arsiran_usaha_mobj, titik_emas_gerak, label_usaha_live)
            total_4_2 = max(3.0, tracker.get_remaining_duration())
            dur_tahap_1 = total_4_2 * 0.45
            dur_tahap_2 = total_4_2 * 0.55
            self.add_sound(self.sfx["whoosh"], gain=-17)
            self.play(
                x_tracker.animate.set_value(1.0),
                run_time=dur_tahap_1,
                rate_func=smooth,
            )
            self.add_sound(self.sfx["tick"], gain=-15)
            self.play(
                x_tracker.animate.set_value(2.0),
                run_time=dur_tahap_2,
                rate_func=smooth,
            )
            self.add_sound(self.sfx["pop"], gain=-15)

        # --- Bagian 4.3: Evaluasi Analitik Lengkap Integral Tentu (TDK II) ---
        grup_mekanik_kiri = VGroup(
            dinding_kiri,
            lintasan_bawah,
            tanda_x0,
            lbl_x0,
            tanda_x1,
            lbl_x1,
            tanda_x2,
            lbl_x2,
            lbl_sistem,
            kotak_telemetri,
        )

        arsiran_final_kasus = sumbu_kasus.get_area(
            kurva_kasus,
            x_range=[0, 2.0],
            color=RP_PINE,
            opacity=0.52,
        ).set_z_index(Z_AREA)
        self.remove(
            arsiran_usaha_mobj,
            pegas_mobj,
            balok_mobj,
            panah_gaya_mobj,
            telemetri_mobj,
            label_usaha_live,
            titik_emas_gerak,
        )
        self.add(arsiran_final_kasus)

        baris_int_1 = MathTex(
            r"W = \int_{0}^{2} \left(15x + 6x^2\right) dx",
            font_size=23,
            color=RP_TEXT,
        )
        baris_int_2 = MathTex(
            r"W = \left[\frac{15}{2}x^2 + 2x^3\right]_{0}^{2}",
            font_size=23,
            color=RP_FOAM,
        )
        baris_int_3 = MathTex(
            r"W = \left(7.5(2)^2 + 2(2)^3\right) - \left(7.5(0)^2 + 2(0)^3\right)",
            font_size=19,
            color=RP_TEXT,
        )
        baris_int_4 = MathTex(
            r"W = (30.0 + 16.0) - 0",
            font_size=22,
            color=RP_IRIS,
        )
        baris_int_5 = MathTex(
            r"W = 46.0\ \text{J}\ (\text{Joule})",
            font_size=26,
            color=RP_GOLD,
        )
        verifikasi_fisika = MathTex(
            r"\text{Jika } m = 4\ \text{kg},\ v_0 = 0 \Rightarrow v = \sqrt{\frac{2W}{m}} = \sqrt{23} \approx 4.80\ \text{m/s}",
            font_size=18,
            color=RP_ROSE,
        )

        blok_kalkulasi = VGroup(
            baris_int_1,
            baris_int_2,
            baris_int_3,
            baris_int_4,
            baris_int_5,
            verifikasi_fisika,
        )
        for baris in blok_kalkulasi:
            baris.max_width = 5.90
            baris.set_z_index(Z_TEXT)

        blok_kalkulasi.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(
            np.array([-3.65, -0.35, 0.0])
        )

        bingkai_hasil_kasus = buat_kotak_berisi_teks(
            baris_int_5,
            warna_tepi=RP_GOLD,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.95,
            buff=0.14,
            corner_radius=0.10,
            stroke_width=2.6,
            z_kotak=Z_CARD,
        )

        with self.narasi(clip_id="09_evaluasi_integral_tentu") as tracker:
            self.play(FadeOut(grup_mekanik_kiri), run_time=0.6)
            for baris in [baris_int_1, baris_int_2, baris_int_3, baris_int_4]:
                self.add_sound(self.sfx["tick"], gain=-16)
                self.play(Write(baris), run_time=1.2)
            self.add_sound(self.sfx["chime"], gain=-14)
            self.play(
                Create(bingkai_hasil_kasus),
                Write(baris_int_5),
                Circumscribe(baris_int_5, color=RP_GOLD),
                run_time=1.3,
            )
            self.play(Write(verifikasi_fisika), run_time=1.05)
            sisa_4_3 = tracker.get_remaining_duration()
            if sisa_4_3 > 0.1:
                self.wait(sisa_4_3)

        self.bersihkan_layar(pertahankan_watermark=True)

    # =========================================================================
    # SEGMEN 5: ANALISIS GALAT PENDEKATAN NAIF & PENUTUP
    # =========================================================================
    def segmen_5(self):
        # --- Bagian 5.1: Perbandingan Usaha Eksak vs. Pendekatan Naif ---
        judul_galat = Text(
            "Tahap 3: Analisis Galat Pendekatan Gaya Konstan vs. Integral",
            font_size=23,
            color=RP_TEXT,
            weight=BOLD,
        )
        judul_galat.max_width = 10.0
        judul_galat.to_corner(UL, buff=0.35).set_z_index(Z_TEXT)

        sumbu_galat = Axes(
            x_range=[0, 2.25, 0.5],
            y_range=[0, 62, 15],
            x_length=5.85,
            y_length=4.20,
            axis_config={
                "color": RP_SUBTLE,
                "include_tip": True,
                "tip_width": 0.16,
                "tip_height": 0.16,
            },
        ).move_to(np.array([-2.70, -0.45, 0.0])).set_z_index(Z_SHAPE)

        lbl_x_g = MathTex(r"x\ (\text{m})", font_size=21, color=RP_FOAM).next_to(
            sumbu_galat.x_axis.get_end(), DOWN, buff=0.16
        ).set_z_index(Z_TEXT)
        lbl_y_g = MathTex(r"F(x)\ (\text{N})", font_size=21, color=RP_LOVE).next_to(
            sumbu_galat.y_axis.get_end(), UP, buff=0.12
        ).set_z_index(Z_TEXT)
        lbl_2_g = MathTex("2.0", font_size=19, color=RP_FOAM).next_to(
            sumbu_galat.c2p(2.0, 0), DOWN, buff=0.16
        ).set_z_index(Z_TEXT)
        lbl_54_g = MathTex("54", font_size=18, color=RP_LOVE).next_to(
            sumbu_galat.c2p(0, 54), LEFT, buff=0.12
        ).set_z_index(Z_TEXT)

        kurva_galat = sumbu_galat.plot(
            lambda x: 15.0 * x + 6.0 * (x ** 2),
            x_range=[0, 2.0],
            color=RP_FOAM,
            stroke_width=4.2,
        ).set_z_index(Z_SHAPE)

        area_aktual = sumbu_galat.get_area(
            kurva_galat,
            x_range=[0, 2.0],
            color=RP_PINE,
            opacity=0.62,
        ).set_z_index(Z_AREA)

        persegi_naif_solid = Polygon(
            sumbu_galat.c2p(0, 0),
            sumbu_galat.c2p(2.0, 0),
            sumbu_galat.c2p(2.0, 54.0),
            sumbu_galat.c2p(0, 54.0),
            color=RP_LOVE,
            stroke_width=3.2,
        )
        persegi_naif_putus = DashedVMobject(persegi_naif_solid, num_dashes=44).set_z_index(Z_SHAPE)

        bg_persegi_naif = Polygon(
            sumbu_galat.c2p(0, 0),
            sumbu_galat.c2p(2.0, 0),
            sumbu_galat.c2p(2.0, 54.0),
            sumbu_galat.c2p(0, 54.0),
            color=RP_LOVE,
            fill_color=RP_LOVE,
            fill_opacity=0.16,
            stroke_width=0,
        ).set_z_index(Z_AREA)

        label_aktual_g = MathTex(
            r"W_{\text{eksak}} = 46.0\ \text{J}",
            font_size=19,
            color=RP_TEXT,
        ).move_to(sumbu_galat.c2p(1.42, 11.5)).set_z_index(Z_TEXT)

        label_galat_area = Text(
            "Overestimate Naif\n+62.0 J (+134.8%)",
            font_size=17,
            color=RP_LOVE,
            weight=BOLD,
        ).move_to(sumbu_galat.c2p(0.76, 40.5)).set_z_index(Z_TEXT)

        # Kartu Perbandingan Galat & Dekomposisi Usaha di Kanan
        isi_kartu_galat = VGroup(
            Text("1. Galat Gaya Maksimum Konstan:", font_size=18, color=RP_GOLD, weight=BOLD),
            MathTex(
                r"W_{\text{naif}} = 54 \times 2.0 = 108.0\ \text{J}",
                font_size=18,
                color=RP_LOVE,
            ),
            MathTex(
                r"\Delta W = +62.0\ \text{J}\ (+134.8\%)",
                font_size=18,
                color=RP_ROSE,
            ),
            Line(ORIGIN, RIGHT * 5.05, color=RP_MUTED, stroke_width=1.5),
            Text("2. Galat Pendekatan Linear (Trapesium):", font_size=18, color=RP_GOLD, weight=BOLD),
            MathTex(
                r"W_{\text{linear}} = \frac{0 + 54}{2} \times 2.0 = 54.0\ \text{J}\ (+17.4\%)",
                font_size=18,
                color=RP_IRIS,
            ),
            Line(ORIGIN, RIGHT * 5.05, color=RP_MUTED, stroke_width=1.5),
            Text("3. Usaha Eksak Integral Tentu:", font_size=18, color=RP_GOLD, weight=BOLD),
            MathTex(
                r"W_{\text{eksak}} = \int_0^2 (15x + 6x^2)\,dx = 46.0\ \text{J}",
                font_size=18,
                color=RP_FOAM,
            ),
            Text(
                "Integral tentu mencegah pemborosan\nkapasitas daya motor & aktuator.",
                font_size=16,
                color=RP_TEXT,
                line_spacing=1.2,
            ),
        )
        for baris in isi_kartu_galat:
            baris.max_width = 5.25
            baris.set_z_index(Z_TEXT)

        isi_kartu_galat.arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(
            np.array([3.65, -0.45, 0.0])
        )

        bg_kartu_galat = buat_kotak_berisi_teks(
            isi_kartu_galat,
            warna_tepi=RP_LOVE,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.95,
            buff=0.22,
            corner_radius=0.12,
            stroke_width=2.4,
            z_kotak=Z_CARD,
        )
        kartu_galat = VGroup(bg_kartu_galat, isi_kartu_galat)

        with self.narasi(clip_id="10_analisis_galat_naif") as tracker:
            self.add_sound(self.sfx["pop"], gain=-15)
            self.play(
                Write(judul_galat),
                Create(sumbu_galat),
                Write(lbl_x_g),
                Write(lbl_y_g),
                Write(lbl_2_g),
                Write(lbl_54_g),
                Create(kurva_galat),
                FadeIn(area_aktual),
                Write(label_aktual_g),
                run_time=1.35,
            )
            self.add_sound(self.sfx["alert"], gain=-15)
            self.play(
                FadeIn(bg_persegi_naif),
                Create(persegi_naif_putus),
                Write(label_galat_area),
                run_time=1.25,
            )
            self.play(
                FadeIn(kartu_galat, shift=LEFT * 0.2),
                Wiggle(label_galat_area, scale_value=1.06),
                run_time=1.25,
            )
            sisa_5_1 = tracker.get_remaining_duration()
            if sisa_5_1 > 0.1:
                self.wait(sisa_5_1)

        self.bersihkan_layar(pertahankan_watermark=False)

        # --- Bagian 5.2: Banner 5 Logo Institusi, Persamaan Utama & Kredit ---
        banner_logo_penutup = buat_panel_logo(
            tinggi_logo=0.50,
            jarak_antar=0.26,
            pad_x=0.24,
            pad_y=0.12,
            max_total_width=7.80,
        ).to_edge(UP, buff=0.42)

        rumus_penutup = MathTex(
            r"W = \int_{a}^{b} F(x)\,dx\ \text{(Joule)}",
            font_size=54,
            color=RP_FOAM,
        ).shift(UP * 0.82).set_z_index(Z_TEXT)

        bingkai_penutup = buat_kotak_berisi_teks(
            rumus_penutup,
            warna_tepi=RP_GOLD,
            warna_isi=RP_SURFACE,
            opasitas_isi=0.95,
            buff=0.28,
            corner_radius=0.14,
            stroke_width=3.0,
            z_kotak=Z_CARD,
        )

        kredit_karya = Text(
            "Proyek Akhir Mata Kuliah Matematika 1",
            font_size=24,
            color=RP_GOLD,
            weight=BOLD,
        )
        kredit_judul = Text(
            "Aplikasi Integral Tentu: Perhitungan Usaha dari Gaya yang Berubah",
            font_size=21,
            color=RP_TEXT,
        )
        kredit_penulis = Text(
            "Arya Aditya Adiaksa  |  NRP: 2126600032",
            font_size=22,
            color=RP_FOAM,
            weight=BOLD,
        )
        kredit_prodi = Text(
            "Kelas 1 D4 Eb  •  Program Studi STr Teknik Elektronika  •  PENS",
            font_size=20,
            color=RP_IRIS,
        )

        blok_kredit = VGroup(
            kredit_karya,
            kredit_judul,
            kredit_penulis,
            kredit_prodi,
        ).arrange(DOWN, buff=0.22).shift(DOWN * 1.65).set_z_index(Z_TEXT)

        with self.narasi(clip_id="11_penutup_dan_kredit") as tracker:
            self.add_sound(self.sfx["chime"], gain=-14)
            self.play(
                FadeIn(banner_logo_penutup, shift=DOWN * 0.15),
                Create(bingkai_penutup),
                Write(rumus_penutup),
                Flash(rumus_penutup, color=RP_GOLD, line_length=0.25, num_lines=14),
                run_time=1.35,
            )
            self.play(
                LaggedStart(
                    FadeIn(kredit_karya, shift=UP * 0.2),
                    FadeIn(kredit_judul, shift=UP * 0.2),
                    FadeIn(kredit_penulis, shift=UP * 0.2),
                    FadeIn(kredit_prodi, shift=UP * 0.2),
                    lag_ratio=0.18,
                ),
                run_time=1.5,
            )
            sisa_5_2 = tracker.get_remaining_duration()
            if sisa_5_2 > 0.1:
                self.wait(sisa_5_2)

        self.play(
            FadeOut(banner_logo_penutup),
            FadeOut(rumus_penutup),
            FadeOut(bingkai_penutup),
            FadeOut(blok_kredit),
            run_time=0.8,
        )
