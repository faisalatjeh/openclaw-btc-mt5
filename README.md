# OpenClaw BTC MT5

**v0.2.0 · BTCUSD Exness · Riset, simulasi dan EA demo opsional**

Skill OpenClaw membandingkan tiga horizon breakout BTCUSD dan satu pemilih adaptif. Python membaca harga dan menyimulasikan transaksi secara lokal. File MQL5 terpisah menjalankan aturan referensi pada Strategy Tester atau akun demo yang memenuhi syarat. Instalasi tidak mengaktifkan trading, mengirim order, atau meminta kata sandi.

## Pasang skill

Gunakan OpenClaw CLI dengan dukungan `skills install` dan Python 3.9+. Periksa `openclaw skills install --help`. Cara cepat dari direktori berisi hasil ekstrak ZIP, jalankan `python ./openclaw-btc-mt5/install.py` untuk menguji, memasang dan mengecek status skill. Skrip tidak memasang modul MT5 atau mengaktifkan EA. Alternatif manual

```powershell
openclaw skills install ./openclaw-btc-mt5
openclaw skills info openclaw-btc-mt5
```

Jika sudah berada di dalam folder yang berisi SKILL.md, gunakan `openclaw skills install .`. Untuk GitHub, gunakan akun yang memiliki akses baca ke repositori privat ini.

```powershell
openclaw skills install git:faisalatjeh/openclaw-btc-mt5@main
```

Jika repo privat tidak dapat diambil langsung oleh CLI, gunakan Git yang sudah terautentikasi di komputer OpenClaw. Clone dahulu lalu gunakan perintah instalasi lokal di atas. Jangan taruh token di URL. Instal di host agent, di luar direktori tujuan skills. Baca peringatan keamanan CLI. Pada CLI lama, salin direktori berisi SKILL.md ke folder skills workspace agent dengan nama openclaw-btc-mt5 dan mulai sesi baru.

Buka sesi OpenClaw baru dan ketik **“Gunakan openclaw-btc-mt5 untuk uji offline. Laporkan sumber, empat profil dan hasil holdout.”** Agen perlu izin untuk menjalankan Python. Pada Windows pastikan `python --version` bekerja. Alternatif dari folder sumber

```powershell
python -m unittest -v
python btc.py --sample --research
```

Di macOS/Linux gunakan `python3`. Uji sampel harus mencetak SYNTHETIC, LOCAL_SIMULATION_ONLY dan empat profil dalam comparison.holdout. Angka sintetis tidak mengukur profitabilitas. OpenClaw menginterpretasikan laporan. Logika sinyal dapat direproduksi tanpa memanggil LLM. Peran tambahan bersifat opsional jika host mendukung sub-agen. Tidak ada pelatihan model, deployment otomatis atau perubahan kebijakan agen.

## Validasi bergulir (walk-forward)

Di OpenClaw, minta **“Jalankan walk-forward BTCUSD 3 periode dengan data sintetis. Bandingkan biaya normal dan dua kali lipat.”** Alternatif dari terminal

```powershell
python btc.py --sample --walk-forward 3
python btc.py --csv data.csv --walk-forward 5 --slip 1 --fee 0
python btc.py --mt5 BTCUSD --bars 30000 --walk-forward 5 --slip 1 --fee 0
```

Sesuaikan biaya dan simbol. Pilih 2–10 periode uji dengan sedikitnya 289 + 300 × (jumlah periode + 2) candle. Setelah pemanasan, program memakai dua blok terdahulu untuk memilih satu profil berdasarkan kriteria training di bawah. Blok berikutnya hanya untuk menguji. Geser satu blok lalu ulangi. Bagian uji tidak tumpang tindih. Tiap blok uji dimulai tanpa posisi dan menutup posisi tersisa di akhir blok.

- **rolling** menjumlahkan hasil profil pilihan per periode. WAIT menghasilkan nol. Bandingkan dengan masing-masing profil tetap, termasuk adaptive yang memilih horizon per sinyal.
- **stress** mengulang blok uji dengan profil pilihan yang sama. Spread, slippage dan komisi dikali dua. Filter bisa mengubah jumlah transaksi. Biaya nol tetap nol. Khusus walk-forward, spread candle sebelumnya digunakan sebagai perkiraan spread sepanjang bar berikutnya, termasuk pada filter sinyal. Ini pendekatan kasar, bukan rekonstruksi tick.
- **worst_window_dd_r** adalah drawdown transaksi tertutup terbesar di satu blok, bukan drawdown seluruh periode. **REVIEW** menandai gap, spread hilang, kurang dari 30 transaksi rolling, net R tidak positif atau paling banyak separuh periode positif pada salah satu skenario. **RESEARCH_ONLY** berarti tidak ada peringatan tersebut. Ambang ini heuristik. Kedua status tidak mengizinkan trading.
- Jangan gunakan periode uji yang sama untuk menyetel parameter dan mengklaim validasi independen. Fitur ini hanya memengaruhi riset offline, tanpa perubahan pada EA.

## Data MT5 di Windows

Di komputer yang menjalankan terminal MT5 Exness desktop dan Python 64-bit, masuk melalui aplikasi broker dan tampilkan pasangan di Market Watch. Gunakan interpreter Python yang sama dengan skill. Jalankan dari folder sumber

```powershell
python -m pip install MetaTrader5
python btc.py --mt5 BTCUSD --research --bars 10000 --slip 1 --fee 0
python btc.py --mt5 BTCUSD --watch
```

Sesuaikan nama simbol persis, misalnya BTCUSDm jika itu yang tercantum. Modul Python memilih terminal lewat initialize() yang bisa membuka terminal terakhir. Gunakan satu terminal terpilih. Bila OpenClaw berada di host lain, analisis ekspor CSV lokal di host agen. Tidak perlu mengekspos MT5 ke internet.

`--watch` menjalankan simulasi lokal sampai Ctrl+C. Polling setiap satu detik dapat melewatkan sentuhan harga. Simulasi menyimpan posisi dan jurnal di `~/.openclaw-btc-mt5/paper.sqlite`, terpisah per server dan simbol. Satu posisi per aliran. Batas rugi harian simulasi -2R berdasarkan transaksi yang sudah ditutup, reset 00.00 UTC. Data usang, terminal putus atau akun berpindah server menghentikan proses. Periksa koneksi sebelum memulai ulang. QUOTE_GAP menandai kemungkinan jalur harga yang hilang selama jeda. Jangan gabungkan dua akun pada server yang sama untuk satu simulasi. Tidak ada dana yang dipindahkan.

### CSV

Format UTF-8 dengan pemisah koma, candle bid M5 sudah selesai, waktu buka Unix detik UTC berurutan, spread dalam USD per BTC. Minimal 289 candle dan 600 untuk riset. Contoh format satu baris

```csv
time,open,high,low,close,spread
1740787200,60000,60040,59980,60015,5
```

```powershell
python btc.py --csv data.csv --research --slip 1 --fee 0
```

Masukkan biaya nyata. Slippage dalam USD per BTC per eksekusi, komisi per BTC untuk masuk dan keluar digabung. Default 1 dan 0 hanyalah asumsi. Spread MT5 dalam poin dikalikan point. Ekspor CSV mentah MT5 mungkin perlu dikonversi ke skema ini.

## Aturan prototipe

Semua profil memakai candle M5 selesai. Nama profil mewakili jangka waktu pengamatan dan posisi.

| Profil | Kanal sebelumnya | Efisiensi minimum | SL × rentang rata-rata | Target R | Durasi maksimum |
|---|---:|---:|---:|---:|---:|
| Scalp | 12 | 0,48 | 1,3 | 1,4 | 30 menit |
| Intraday | 48 | 0,32 | 2 | 1,8 | 3 jam |
| Swing | 288 | 0,22 | 4 | 2,2 | 48 jam |

Harga penutupan harus melewati high atau low kanal sebelumnya. Efisiensi mengukur perpindahan bersih absolut dibagi total perubahan absolut. Mode adaptif memeriksa swing, intraday lalu scalp. Jika tak ada yang memenuhi syarat hasilnya WAIT. Tolak gap dalam 289 bar, spread nol atau di atas 15% rentang rata-rata 24 bar, serta candle lebih dari tiga kali rentang rata-rata. Jendela entry 60 detik setelah candle selesai dengan pergeseran maksimum setengah rentang rata-rata. Ini hipotesis awal dan perlu validasi.

### Membaca evaluasi

- Setelah pemanasan, 70% pertama untuk memilih kandidat, lalu 30% berikutnya untuk evaluasi terpisah. Setiap bagian mulai tanpa posisi. Kandidat memerlukan minimal 20 transaksi, hasil positif, kemudian diurutkan berdasarkan net R dikurangi drawdown R. Tidak otomatis digunakan oleh EA.
- Entry pada pembukaan bar selanjutnya, sisi BUY masuk ask dan keluar bid, SELL sebaliknya. Jika TP dan SL tersentuh pada bar sama, hitung SL dulu. Posisi yang tersisa ditutup pada akhir bagian. Spread per bar adalah pendekatan. Data yang berlubang dapat melewatkan exit.
- R dihitung terhadap jarak harga entry ke stop. Drawdown hanya dihitung dari transaksi tertutup. Replay tidak menerapkan batas harian watch atau EA. Belum menghitung swap, margin, requote, pengisian parsial dan perubahan spread dalam candle. Gunakan data tick broker untuk pengujian lanjutan.
- Uji pada beberapa periode berbeda dengan biaya yang sesuai. Simpan periode baru yang belum dipakai untuk penyetelan. Tidak ada jaminan hasil.

## EA opsional untuk Strategy Tester atau demo

`BtcAdaptiveDemo.mq5` perlu dikompilasi sendiri di MetaEditor. Buka MT5 → File → Open Data Folder → MQL5 → Experts. Salin berkas, buka di MetaEditor lalu tekan F7. Hentikan jika kompilasi bermasalah. Buka Strategy Tester pada BTCUSD, pilih M5, Every tick based on real ticks, lalu pisahkan periode Forward. Bandingkan trade log dengan simulasi pada tanggal dan spread yang sama.

Di luar tester, EA menolak akun riil. Hanya akun Exness demo hedging dengan AllowDemo=true dan izin Algo Trading yang dapat mengirim order demo. Default AllowDemo=false. Jalankan maksimal satu instance di akun demo khusus, hindari transaksi lain pada simbol yang sama. EA memakai magic number, SL/TP saat pengajuan, exit berdasarkan waktu, batas 6 deal masuk per hari server, dan menghentikan entry saat P/L bersih terealisasi hari itu mencapai rugi 2 × anggaran risiko saat ini. Anggaran default 0,10% ekuitas per transaksi dengan batas parameter 0,25%. Gap dan biaya dapat membuat rugi lebih besar. Jika lot minimum melebihi anggaran, entry dilewatkan. Periksa tab Experts, Journal dan posisi termasuk SL/TP aktual. Penghentian EA tidak menutup posisi otomatis. Batas waktu posisi memerlukan terminal aktif dan komentar posisi yang tetap utuh.

EA menjalankan aturan secara mandiri. OpenClaw tidak mengendalikan order demo. Tidak ada jalur eksekusi akun riil di versi ini. Uji Python tidak mengompilasi atau menjalankan EA.

## Referensi

- [Instalasi skill OpenClaw](https://docs.openclaw.ai/cli/skills)
- [API Python MetaTrader 5](https://www.mql5.com/en/docs/python_metatrader5)
- [Strategy Tester](https://www.metatrader5.com/en/terminal/help/algotrading/testing)
