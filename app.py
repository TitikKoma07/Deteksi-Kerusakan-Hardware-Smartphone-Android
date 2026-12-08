import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO

st.set_page_config(page_title="Deteksi Kerusakan Hardware Smarphone Android", page_icon="📱", layout="wide", initial_sidebar_state="expanded")

# ===================== STYLE =====================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--ink:#eaf2ff;--muted:#9fb0c9;--panel:#14243b;--panel2:#1a304b;--cyan:#54d6d0;--blue:#6b9cff}
.stApp{background:radial-gradient(circle at 10% 0%,#173b56 0,#0b1728 42%,#091321 100%);color:var(--ink);font-family:'DM Sans',sans-serif}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#10243a,#0c192b);border-right:1px solid #263c56}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;color:#f1f7ff!important}
p,li,label{color:#c7d5e8}
.hero{padding:30px 32px;border:1px solid #31516c;border-radius:25px;background:linear-gradient(120deg,rgba(32,83,108,.92),rgba(25,43,72,.94));box-shadow:0 18px 45px #0003;margin-bottom:22px}
.kicker{color:#8fe7df;letter-spacing:2px;font-size:12px;font-weight:800}.hero h1{font-size:35px;line-height:1.12;margin:12px 0}.hero p{color:#c9d9ec;max-width:800px}
.pill{display:inline-block;background:#214a60;border:1px solid #397b89;color:#a8f2e8;padding:6px 12px;border-radius:30px;font-size:12px;margin:3px 5px 0 0}
.panel{background:linear-gradient(145deg,#172b43,#112238);border:1px solid #29435e;padding:19px;border-radius:18px;margin-bottom:12px}
.metric{background:#142941;border:1px solid #2a4964;padding:18px;border-radius:18px;min-height:105px}.metric small{color:#9eb4cb}.metric strong{font-family:'Space Grotesk';font-size:25px;color:#f4f8ff;display:block;margin-top:8px}
.note{background:#163746;border-left:4px solid #54d6d0;padding:13px 16px;border-radius:9px;color:#d7f4f1}
.result{background:linear-gradient(130deg,#174b58,#173b55);border:1px solid #3d8790;padding:22px;border-radius:20px}
div.stButton>button{border-radius:12px;border:1px solid #4c9caa;background:linear-gradient(90deg,#237c89,#376eb0);color:white;font-weight:700;padding:10px 18px}
[data-testid="stMultiSelect"] span{color:#10243a}hr{border-color:#29415a}footer{visibility:hidden}

/* ================= DROPDOWN SIDEBAR ================= */

/* Tampilan kotak dropdown */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #1a304b !important;
    border: 1px solid #397b89 !important;
    border-radius: 12px !important;
    color: #eaf2ff !important;
    min-height: 45px;
    transition: all 0.2s ease;
}

/* Efek ketika dropdown disentuh */
[data-testid="stSidebar"] [data-baseweb="select"] > div:hover {
    border-color: #54d6d0 !important;
    background-color: #21415c !important;
}

/* Warna tulisan menu */
[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #eaf2ff !important;
    font-weight: 600 !important;
}

/* Warna menu ketika dropdown dibuka */
[data-baseweb="popover"] [role="option"] {
    background-color: #142941 !important;
    color: #eaf2ff !important;
}

/* Efek hover pada pilihan menu */
[data-baseweb="popover"] [role="option"]:hover {
    background-color: #214a60 !important;
    color: #54d6d0 !important;
}

/* Pilihan menu yang sedang aktif */
[data-baseweb="popover"] [aria-selected="true"] {
    background-color: #214a60 !important;
    color: #54d6d0 !important;
}
</style>
""", unsafe_allow_html=True)

# ===================== DATASET BERBASIS LITERATUR =====================
SOURCES = {
 "S1": {"short":"Fitriyani, Rohayani & Santoso (2024)","title":"Sistem Pakar Mendiagnosa Kerusakan Smartphone Android Menggunakan Metode Certainty Factor","url":"https://doi.org/10.59407/jrsit.v1i3.484","use":"Daftar gejala dan contoh nilai CF dalam tabel penelitian; kategori IC power, baterai, LCD, kamera, dan gejala terkait."},
 "S2": {"short":"Nengsih & Putra (2020)","title":"Sistem Pakar Menggunakan Forward Chaining dan Certainty Factor untuk Diagnosa Kerusakan Smartphone","url":"https://doi.org/10.47024/js.v8i2.205","use":"Landasan kombinasi Forward Chaining dan Certainty Factor untuk diagnosis smartphone."},
 "S3": {"short":"Agustina dkk. (2022)","title":"Rancang Bangun Sistem Pakar untuk Mendiagnosa Kerusakan Handphone Android dengan Metode Forward Chaining","url":"https://doi.org/10.47065/jimat.v3i3.242","use":"Landasan gejala, pertanyaan konsultasi, dan keluaran solusi perbaikan."},
 "S4": {"short":"Rusdianto, Destriana & Firmansyah (2023)","title":"Rancangan Sistem Pakar Diagnosa Kerusakan pada Smartphone Android Menggunakan Metode Forward Chaining","url":"https://doi.org/10.31000/dinamika.v8i2.10789","use":"Landasan fakta-gejala, aturan IF-THEN, dan alur inferensi Forward Chaining."},
 "S5": {"short":"Open Repair Alliance – MobiFix","title":"Insights: Mobiles and faults; MobiFix data","url":"https://openrepair.org/open-data/insights/mobiles/","use":"Data sekunder perbaikan komunitas untuk kategori kerusakan dan gambaran frekuensi masalah; bukan bobot CF pakar."},
}

# Bobot di bawah merupakan bobot operasional prototipe yang diturunkan/diadaptasi dari pola gejala pada literatur.
# Bobot ini TIDAK boleh disebut sebagai hasil wawancara atau nilai pakar tervalidasi.
SYMPTOMS = {
 "G01":"Smartphone sering mati atau restart sendiri", "G02":"Smartphone tidak dapat dinyalakan", "G03":"Baterai cepat habis", "G04":"Persentase baterai meloncat/tidak stabil", "G05":"Smartphone mati saat charger dilepas", "G06":"Smartphone tidak mengisi daya", "G07":"Pengisian daya lambat/terputus-putus", "G08":"Kabel charger mudah terlepas atau port longgar", "G09":"Smartphone cepat panas pada penggunaan ringan", "G10":"Layar hitam tetapi perangkat masih bergetar/berbunyi", "G11":"Layar retak, bergaris, bercak, atau berkedip", "G12":"Layar tidak merespons sentuhan", "G13":"Sentuhan bergerak sendiri (ghost touch)", "G14":"Suara speaker pecah atau terdistorsi", "G15":"Tidak ada suara dari speaker/earpiece", "G16":"Mikrofon tidak menangkap suara", "G17":"Kamera buram, bergetar, atau gagal dibuka", "G18":"Kamera tidak terdeteksi", "G19":"SIM tidak terbaca atau sinyal hilang", "G20":"Tombol power/volume tidak merespons", "G21":"Smartphone pernah terkena cairan", "G22":"Kartu SD tidak terdeteksi", "G23":"Bluetooth tidak dapat diaktifkan/terhubung", "G24":"Smartphone mengalami lag berat atau gagal masuk menu", "G25":"Getaran tidak berfungsi"
}

FAULTS = [
 {"code":"K01","name":"Baterai / kesehatan baterai","area":"Daya","sym":{"G03":.70,"G04":.70,"G05":.85,"G02":.35,"G09":.35},"solution":"Periksa kesehatan baterai, konektor, dan pola konsumsi daya. Jika baterai menggembung, panas tidak normal, atau berbau, hentikan penggunaan dan jangan menekan/menusuk baterai.","sources":["S1","S5"]},
 {"code":"K02","name":"Port / konektor pengisian daya","area":"Pengisian","sym":{"G06":.65,"G07":.70,"G08":.90},"solution":"Periksa kabel dan adaptor yang sesuai, kebersihan port, pin konektor, serta fleksibel charging. Jangan memasukkan benda logam ke port.","sources":["S3","S5"]},
 {"code":"K03","name":"IC charging / jalur pengisian","area":"Pengisian","sym":{"G06":.65,"G07":.55,"G09":.35,"G02":.35},"solution":"Pemeriksaan jalur input, arus pengisian, dan rangkaian charging perlu dilakukan teknisi menggunakan alat ukur. Jangan mengganti IC hanya berdasarkan gejala.","sources":["S2","S3","S5"]},
 {"code":"K04","name":"IC power / rangkaian daya","area":"Daya","sym":{"G02":.65,"G01":.65,"G09":.60,"G05":.35},"solution":"Teknisi perlu memeriksa konsumsi arus, jalur daya, konektor baterai, dan komponen power. Gejala serupa juga dapat berasal dari baterai atau perangkat lunak.","sources":["S1","S2","S4"]},
 {"code":"K05","name":"LCD / panel layar","area":"Tampilan","sym":{"G10":.80,"G11":.85,"G21":.30},"solution":"Periksa panel layar, konektor, dan fleksibel. Lakukan pencadangan data jika perangkat masih dapat diakses; penggantian panel harus sesuai model.","sources":["S1","S3","S5"]},
 {"code":"K06","name":"Digitizer / touchscreen","area":"Tampilan","sym":{"G12":.85,"G13":.85,"G11":.35},"solution":"Lepas pelindung layar untuk pengujian sederhana, mulai ulang perangkat, lalu periksa modul touchscreen dan fleksibel jika masalah berlanjut.","sources":["S1","S3","S5"]},
 {"code":"K07","name":"Speaker / earpiece","area":"Audio","sym":{"G14":.85,"G15":.85},"solution":"Periksa volume, mode senyap, grill speaker, dan pengaturan audio. Jika tetap bermasalah, teknisi memeriksa modul speaker/earpiece dan konektornya.","sources":["S3","S5"]},
 {"code":"K08","name":"Mikrofon","area":"Audio","sym":{"G16":.90,"G15":.20},"solution":"Uji perekam suara dan panggilan, periksa izin aplikasi serta lubang mikrofon. Hindari menusuk lubang mikrofon dengan benda tajam.","sources":["S3","S5"]},
 {"code":"K09","name":"Modul kamera","area":"Kamera","sym":{"G17":.85,"G18":.85,"G21":.30},"solution":"Uji kamera depan dan belakang secara terpisah, bersihkan lensa bagian luar, periksa izin aplikasi, lalu minta teknisi memeriksa modul dan konektor.","sources":["S1","S3","S5"]},
 {"code":"K10","name":"Antena / konektivitas seluler","area":"Konektivitas","sym":{"G19":.80,"G21":.25},"solution":"Uji kartu SIM pada perangkat lain, aktifkan/nonaktifkan mode pesawat, dan periksa pengaturan jaringan. Jika SIM normal di perangkat lain, periksa tray, antena, dan konektor di tempat servis.","sources":["S1","S4"]},
 {"code":"K11","name":"Tombol fisik / fleksibel samping","area":"Kontrol","sym":{"G20":.90,"G01":.25},"solution":"Periksa apakah casing menekan tombol, bersihkan area luar, dan hindari menekan terlalu keras. Teknisi dapat memeriksa switch serta fleksibel side-key.","sources":["S3","S5"]},
 {"code":"K12","name":"Kerusakan akibat cairan / korosi board","area":"Motherboard","sym":{"G21":.90,"G01":.35,"G02":.30,"G09":.35,"G06":.30},"solution":"Matikan perangkat, jangan mengisi daya, jangan menggunakan pengering panas, dan segera bawa ke teknisi. Korosi dapat berkembang meskipun perangkat sempat menyala.","sources":["S3","S4","S5"]},
]

# Statistik yang dipublikasikan Open Repair Alliance; angka adalah persentase kategori kerusakan yang dilaporkan pada analisis mereka,
# bukan probabilitas diagnosis individual dan bukan distribusi seluruh jenis kerusakan.
MOBIFIX_STATS = pd.DataFrame([
 {"Kategori":"Layar","Persentase":41}, {"Kategori":"Baterai / daya","Persentase":15},
 {"Kategori":"Port pengisian","Persentase":6}, {"Kategori":"Tombol power","Persentase":2},
 {"Kategori":"Tombol lain","Persentase":3}, {"Kategori":"Kamera","Persentase":3},
 {"Kategori":"Speaker / amplifier","Persentase":2}, {"Kategori":"Mikrofon","Persentase":1},
])

SYMPTOM_SOURCE = {
 "G01":["S1","S2","S4"],"G02":["S1","S2"],"G03":["S1","S5"],"G04":["S1"],"G05":["S1","S5"],
 "G06":["S1","S3","S5"],"G07":["S3","S5"],"G08":["S5"],"G09":["S1","S5"],"G10":["S1","S3","S5"],
 "G11":["S1","S3","S5"],"G12":["S1","S3","S5"],"G13":["S1","S3"],"G14":["S3","S5"],"G15":["S3","S5"],
 "G16":["S3","S5"],"G17":["S1","S3","S5"],"G18":["S1","S3","S5"],"G19":["S1","S4"],"G20":["S3","S5"],
 "G21":["S3","S4","S5"],"G22":["S1"],"G23":["S1"],"G24":["S1"],"G25":["S3"]
}

# ===================== INFERENCE =====================
def cf_combine(values):
    """Kombinasi CF positif: CFbaru = CFsebelumnya + CFbukti*(1-CFsebelumnya)."""
    result = 0.0
    for value in values:
        result = result + value * (1 - result)
    return result

def infer(selected, user_conf):
    facts = set(selected)
    fired, candidates = [], []
    for fault in FAULTS:
        matched = [g for g in fault["sym"] if g in facts]
        if not matched:
            continue
        evidence = [fault["sym"][g] * user_conf.get(g, 0.8) for g in matched]
        score = cf_combine(evidence)
        fired.append({"Kode kerusakan":fault["code"],"Kandidat":fault["name"],"Gejala terpenuhi":", ".join(matched),"Jumlah gejala":len(matched)})
        candidates.append({**fault,"cf":score,"matched":matched,"evidence":evidence})
    return sorted(candidates,key=lambda x:x["cf"],reverse=True), fired


# ===================== NAVIGATION ====================

# Daftar menu dan ikon
MENU_ICONS = {
    "Beranda": "🏠",
    "Mulai Diagnosis": "🔍",
    "Basis Pengetahuan": "🧠",
    "Dataset & Sumber": "📚",
    "Metode & Batasan": "⚙️",
    "Riwayat Diagnosis": "🗂️"
}

with st.sidebar:
    st.markdown("## 📱 Android Smartphone Hardware Damage Detection")
    st.caption("SMARTPHONE HARDWARE DIAGNOSTIC ASSISTANT")

    # Dropdown navigasi
    page = st.selectbox(
        "Navigasi",
        options=list(MENU_ICONS.keys()),
        format_func=lambda menu: f"{MENU_ICONS[menu]}  {menu}",
        label_visibility="collapsed",
        key="sidebar_navigation"
    )

    st.markdown("---")

    # Status aplikasi
    st.markdown("**Status aplikasi**")
    st.markdown("🟢 Mesin inferensi aktif")
    st.markdown("🟢 Basis pengetahuan literatur")
    st.caption("Dikembangkan oleh Tim:")
    st.caption("Fitra Padilah - Julia Ananda - Kartika Nazwa Sri Utami - Muhamad Rivaldi Wijaya - Muhammad Ferdiansyah")

# ================== SESSION STATE ===============

if "history" not in st.session_state:
    st.session_state.history = []

# ===================== HOME =====================
if page == "Beranda":
    st.markdown("""<div class="hero"><div class="kicker">SMARTPHONE CARE • EXPERT SYSTEM</div><h1>Kenali gejala.<br>Telusuri kemungkinan kerusakan.</h1><p>DigiCare Expert membantu pengguna melakukan pemeriksaan awal hardware smartphone Android melalui Forward Chaining dan Certainty Factor, dengan basis pengetahuan yang ditelusuri dari jurnal dan data perbaikan terbuka.</p><span class="pill">Forward Chaining</span><span class="pill">Certainty Factor</span><span class="pill">Literature-based</span><span class="pill">Streamlit</span></div>""",unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    for col,num,label in [(a,len(SYMPTOMS),"Gejala"),(b,len(FAULTS),"Kategori kerusakan"),(c,len(SOURCES),"Sumber referensi"),(d,len(st.session_state.history),"Diagnosis tersimpan")]:
        with col: st.markdown(f'<div class="metric"><small>{label}</small><strong>{num}</strong></div>',unsafe_allow_html=True)
    left,right=st.columns([1.2,1])
    with left:
        st.markdown("### Alur penggunaan")
        st.markdown("<div class='panel'><b>01 — Identifikasi perangkat</b><br>Pilih merek/model sebagai konteks pemeriksaan.<br><br><b>02 — Pilih gejala</b><br>Pilih gejala yang benar-benar dialami dan tingkat keyakinan Anda.<br><br><b>03 — Mesin inferensi</b><br>Forward Chaining mengaktifkan aturan; CF menghitung dukungan tiap kandidat.<br><br><b>04 — Tinjau hasil</b><br>Baca kandidat, gejala pendukung, sumber, dan rekomendasi pemeriksaan.</div>",unsafe_allow_html=True)
    with right:
        st.markdown("### Catatan akademik")
        st.markdown("<div class='note'>Bobot pada versi ini adalah bobot operasional prototipe yang diadaptasi dari literatur, bukan hasil wawancara atau validasi teknisi. Nilai persentase merupakan skor dukungan sistem, bukan probabilitas medis/teknis yang terkalibrasi.</div>",unsafe_allow_html=True)
        st.info("MobiFix dipakai sebagai sumber data sekunder untuk konteks kategori kerusakan, bukan sebagai bobot CF.")
    st.markdown("### Gambaran kategori perbaikan MobiFix")
    st.caption("Statistik yang dipublikasikan Open Repair Alliance dari analisis lebih dari 1.900 catatan perbaikan komunitas. Angka ini bukan peluang kerusakan pada satu smartphone.")
    st.bar_chart(MOBIFIX_STATS.set_index("Kategori"))

# ===================== DIAGNOSIS =====================
elif page == "Mulai Diagnosis":
    st.markdown("## 🔎 Diagnosis awal smartphone")
    st.write("Informasi perangkat membantu memberi konteks. Hasil tetap dihitung berdasarkan gejala yang Anda pilih.")
    x,y,z=st.columns([1,1,1])
    with x: brand=st.selectbox("Merek perangkat",["Tidak diketahui","Samsung","Xiaomi / Redmi / POCO","OPPO","vivo","realme","Infinix / TECNO","Google Pixel","Lainnya"])
    with y: model=st.text_input("Model perangkat (opsional)",placeholder="Contoh: Galaxy A54")
    with z: age=st.selectbox("Usia perangkat",["Tidak diketahui","Di bawah 1 tahun","1–2 tahun","3–4 tahun","5 tahun atau lebih"])
    selected=st.multiselect("Pilih gejala yang dialami",options=list(SYMPTOMS),format_func=lambda g:f"{g} — {SYMPTOMS[g]}",placeholder="Cari gejala...")
    confidence={}
    if selected:
        st.markdown("#### Tingkat keyakinan terhadap gejala")
        st.caption("Skala ini adalah keyakinan pengguna bahwa gejala tersebut benar-benar terjadi, bukan tingkat keparahan kerusakan.")
        cols=st.columns(2)
        labels={0.2:"20% — Sedikit yakin",0.4:"40% — Kurang yakin",0.6:"60% — Cukup yakin",0.8:"80% — Yakin",1.0:"100% — Sangat yakin"}
        for i,g in enumerate(selected):
            with cols[i%2]: confidence[g]=st.select_slider(f"{g} · {SYMPTOMS[g]}",options=[.2,.4,.6,.8,1.0],value=.8,format_func=lambda v:labels[v],key=f"conf_{g}")
    if "G21" in selected:
        st.error("PERINGATAN CAIRAN: Matikan perangkat, jangan mengisi daya, jangan gunakan pengering panas, dan bawa ke teknisi. Jangan lanjutkan pengujian yang mengharuskan perangkat dinyalakan.")
    if any(g in selected for g in ["G03","G04","G05"]) and "G09" in selected:
        st.warning("PERINGATAN BATERAI/PANAS: Jika baterai menggembung, sangat panas, berbau, atau mengeluarkan asap, hentikan penggunaan dan jauhkan dari bahan mudah terbakar.")
    if st.button("🔍 Jalankan diagnosis",use_container_width=True):
        if not selected:
            st.warning("Pilih minimal satu gejala terlebih dahulu.")
        else:
            results,rules=infer(selected,confidence)
            report={"waktu":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"merek":brand,"model":model,"usia":age,"gejala":selected,"confidence":confidence,"results":results,"rules":rules}
            st.session_state.last_report=report
            st.session_state.history.append({"Waktu":report["waktu"],"Merek":brand,"Model":model,"Gejala dipilih":len(selected),"Kandidat teratas":results[0]["name"] if results else "Tidak ada aturan cocok","Skor sistem":round(results[0]["cf"]*100,1) if results else 0})
    if "last_report" in st.session_state:
        report=st.session_state.last_report
        results=report["results"]
        st.markdown("---\n## Hasil diagnosis")
        st.caption(f"Perangkat: {report['merek']} {report['model']} • Usia: {report['usia']} • Waktu: {report['waktu']}")
        if results:
            best=results[0]
            st.markdown(f"<div class='result'><div style='color:#a6eee6;font-weight:700;letter-spacing:1px'>KANDIDAT DENGAN SKOR TERTINGGI</div><h2 style='margin:8px 0'>{best['name']}</h2><div style='font-size:34px;font-weight:800;color:#fff'>{best['cf']*100:.1f}%</div><div style='color:#c6e2ed'>Skor dukungan sistem • {best['area']}</div></div>",unsafe_allow_html=True)
            st.caption("Skor ini bukan probabilitas kerusakan dan bukan hasil validasi teknisi.")
            st.markdown("### Kandidat lainnya")
            for item in results[:5]:
                with st.container(border=True):
                    aa,bb=st.columns([3,1]); aa.markdown(f"**{item['code']} — {item['name']}**"); aa.caption("Gejala pendukung: "+", ".join(item["matched"])); bb.metric("Skor",f"{item['cf']*100:.1f}%")
            st.markdown("### Rekomendasi pemeriksaan")
            st.info(best["solution"])
            with st.expander("Rincian penalaran Forward Chaining"):
                st.write("Fakta awal:",", ".join(report["gejala"]))
                st.dataframe(pd.DataFrame(report["rules"]),use_container_width=True,hide_index=True)
                st.caption("Aturan dalam versi ini menggunakan pola OR: satu atau lebih gejala yang terhubung dapat mengaktifkan kandidat. Sistem tidak mengklaim seluruh gejala wajib muncul.")
            with st.expander("Rincian perhitungan Certainty Factor"):
                rows=[]
                for item in results:
                    rows.append({"Kerusakan":item["name"],"Gejala cocok":", ".join(item["matched"]),"Nilai bukti":", ".join(f"{v:.2f}" for v in item["evidence"]),"Skor CF":round(item["cf"],4),"Skor (%)":round(item["cf"]*100,2)})
                st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
            with st.expander("Sumber literatur kandidat teratas"):
                for sid in best["sources"]:
                    st.markdown(f"- **{sid} — {SOURCES[sid]['short']}**: {SOURCES[sid]['use']} [Buka sumber]({SOURCES[sid]['url']})")
            export_rows=[]
            for item in results:
                export_rows.append({"waktu":report["waktu"],"merek":brand,"model":model,"usia_perangkat":age,"kerusakan":item["name"],"skor_sistem":round(item["cf"]*100,2),"gejala_pendukung":"; ".join(item["matched"]),"sumber":"; ".join(item["sources"])})
            st.download_button("⬇️ Unduh hasil diagnosis (CSV)",pd.DataFrame(export_rows).to_csv(index=False).encode("utf-8-sig"),file_name="hasil_diagnosis_digicare.csv",mime="text/csv",use_container_width=True)
        else:
            st.warning("Belum ada aturan yang cocok dengan gejala yang dipilih.")

# ===================== KNOWLEDGE BASE =====================
elif page == "Basis Pengetahuan":
    st.markdown("## 🧠 Basis pengetahuan")
    tab1,tab2,tab3=st.tabs(["Gejala","Kerusakan & aturan","Pencarian"])
    with tab1:
        query=st.text_input("Cari gejala",key="sym_query")
        rows=[]
        for code,desc in SYMPTOMS.items():
            if query.lower() in (code+" "+desc).lower():
                rows.append({"Kode":code,"Gejala":desc,"Referensi terkait":", ".join(SYMPTOM_SOURCE.get(code,[]))})
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    with tab2:
        rows=[]
        for f in FAULTS:
            rows.append({"Kode":f["code"],"Kategori":f["name"],"Area":f["area"],"Pola gejala (OR)":", ".join(f["sym"].keys()),"Bobot prototipe":", ".join(f"{k}:{v:.2f}" for k,v in f["sym"].items()),"Sumber":", ".join(f["sources"])})
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        st.warning("Bobot adalah nilai operasional prototipe hasil adaptasi literatur, bukan bobot pakar yang telah divalidasi. Jangan menyebutnya sebagai hasil wawancara teknisi.")
    with tab3:
        search=st.text_input("Cari nama kerusakan atau kode gejala")
        matches=[]
        for f in FAULTS:
            if search.lower() in (f["name"]+" "+f["code"]+" "+" ".join(f["sym"].keys())).lower():
                matches.append({"Kerusakan":f["name"],"Gejala terkait":", ".join(f["sym"].keys()),"Sumber":", ".join(f["sources"])})
        st.dataframe(pd.DataFrame(matches),use_container_width=True,hide_index=True)

# ===================== DATA & SOURCES =====================
elif page == "Dataset & Sumber":
    st.markdown("## 📚 Dataset dan asal-usul data")
    st.markdown("### Sumber yang digunakan")
    for sid,src in SOURCES.items():
        with st.container(border=True):
            st.markdown(f"**{sid}. {src['short']}**")
            st.write(src["title"])
            st.caption(src["use"])
            st.markdown(f"[Buka publikasi / dataset]({src['url']})")
    st.markdown("### Statistik MobiFix / Open Repair Alliance")
    st.write("Analisis Open Repair Alliance merangkum lebih dari 1.900 catatan perbaikan smartphone dari acara perbaikan komunitas. Persentase yang dipublikasikan meliputi layar 41%, baterai/daya 15%, port pengisian 6%, tombol power 2%, tombol lain 3%, kamera 3%, speaker/amplifier 2%, dan mikrofon 1%.")
    st.caption("Persentase ini adalah ringkasan kategori fault yang dilaporkan sumber. Kategori yang ditampilkan tidak mencakup seluruh 100% catatan; jangan menormalkan atau menafsirkan sebagai peluang diagnosis individu.")
    st.dataframe(MOBIFIX_STATS,use_container_width=True,hide_index=True)
    st.download_button("⬇️ Unduh ringkasan kategori MobiFix (CSV)",MOBIFIX_STATS.to_csv(index=False).encode("utf-8-sig"),file_name="ringkasan_mobifix_open_repair.csv",mime="text/csv")
    st.markdown("### Unduh basis pengetahuan DigiCare")
    symptom_rows=[]
    for code, desc in SYMPTOMS.items():
        symptom_rows.append({"kode_gejala":code,"gejala":desc,"referensi":", ".join(SYMPTOM_SOURCE.get(code, []))})
    rule_rows=[]
    for fault in FAULTS:
        for symptom_code, weight in fault["sym"].items():
            rule_rows.append({"kode_kerusakan":fault["code"],"kerusakan":fault["name"],"kode_gejala":symptom_code,"gejala":SYMPTOMS[symptom_code],"bobot_prototipe":weight,"referensi":", ".join(fault["sources"])})
    col1,col2=st.columns(2)
    with col1:
        st.download_button("⬇️ Unduh dataset gejala (CSV)",pd.DataFrame(symptom_rows).to_csv(index=False).encode("utf-8-sig"),file_name="digicare_gejala.csv",mime="text/csv",use_container_width=True)
    with col2:
        st.download_button("⬇️ Unduh relasi & bobot prototipe (CSV)",pd.DataFrame(rule_rows).to_csv(index=False).encode("utf-8-sig"),file_name="digicare_relasi_gejala_kerusakan.csv",mime="text/csv",use_container_width=True)
    st.caption("File relasi berisi bobot operasional prototipe untuk demonstrasi CF. Bukan bobot pakar tervalidasi.")
    st.markdown("### Cara memperoleh data mentah MobiFix")
    st.markdown("1. Buka [halaman Open Repair Alliance – Mobiles and faults](https://openrepair.org/open-data/insights/mobiles/).\n2. Pilih tautan **Download the MobiFix data** pada halaman tersebut.\n3. Tautan akan mengarah ke repositori [openrepair/data – quests/mobiles](https://github.com/openrepair/data/tree/master/quests/mobiles).\n4. Unduh file yang tersedia di folder tersebut dan periksa README/skema datanya sebelum dianalisis.\n5. Gunakan kolom fault type sebagai ringkasan kategori kerusakan, bukan sebagai bobot CF atau pasangan gejala-diagnosis tanpa proses pembersihan dan pemetaan tambahan.")
    st.markdown("### Bagaimana sumber dipakai dalam aplikasi?")
    st.markdown("- **Jurnal S1–S4:** menjadi landasan daftar gejala, kategori kerusakan, hubungan gejala-kerusakan, serta metode inferensi.\n- **MobiFix S5:** menjadi data pembanding untuk kategori dan gambaran frekuensi kerusakan yang ditemukan pada kegiatan perbaikan nyata.\n- **Pemetaan ke kode G/K:** disusun ulang agar konsisten dengan struktur aplikasi. Setiap pemetaan merupakan sintesis literatur, bukan salinan dataset tunggal.")

# ===================== METHOD =====================
elif page == "Metode & Batasan":
    st.markdown("## ⚙️ Metode perancangan dan cara kerja")
    st.markdown("### A. Metode pengembangan perangkat lunak: Prototyping")
    st.write("Pengembangan aplikasi menggunakan pendekatan Prototyping: kebutuhan aplikasi ditetapkan, rancangan antarmuka dan basis pengetahuan dibuat, prototipe diimplementasikan, kemudian diperiksa dan diperbaiki berdasarkan hasil uji fungsi. Pendekatan ini sesuai untuk aplikasi akademik yang membutuhkan penyempurnaan bertahap.")
    st.markdown("<div class='panel'><b>1. Analisis kebutuhan</b> — menetapkan pengguna, ruang lingkup kerusakan hardware, input gejala, dan keluaran diagnosis.<br><br><b>2. Perancangan</b> — menyusun daftar gejala, kategori kerusakan, aturan, sumber referensi, serta antarmuka konsultasi.<br><br><b>3. Implementasi prototipe</b> — membangun antarmuka menggunakan Streamlit dan pengolahan data menggunakan Python/Pandas.<br><br><b>4. Pengujian dan evaluasi</b> — menguji validasi input, aktivasi aturan, perhitungan CF, ekspor laporan, serta kesesuaian isi dengan sumber.</div>",unsafe_allow_html=True)
    st.markdown("### B. Metode kecerdasan buatan: Forward Chaining")
    st.write("Forward Chaining adalah penalaran berbasis data (data-driven). Sistem memulai dari fakta berupa gejala yang dipilih pengguna, lalu mencocokkannya dengan bagian IF pada aturan. Jika ada gejala yang cocok, aturan terkait diaktifkan dan menghasilkan kandidat kerusakan.")
    st.code("FAKTA AWAL: G06 (tidak mengisi daya), G08 (port longgar)\nATURAN: IF G06 OR G08 THEN K02 (port/konektor pengisian)\nHASIL: kandidat K02 diaktifkan",language="text")
    st.markdown("### C. Metode ketidakpastian: Certainty Factor")
    st.write("Untuk setiap gejala yang cocok, sistem mengalikan bobot hubungan gejala-kerusakan dengan tingkat keyakinan pengguna. Nilai bukti dari beberapa gejala positif untuk hipotesis yang sama kemudian digabungkan secara bertahap.")
    st.latex(r"CF_{evidence}=CF_{rule}\times CF_{user}")
    st.latex(r"CF_{combine}=CF_1+CF_2(1-CF_1)")
    st.write("Nilai akhir diurutkan untuk menampilkan kandidat dengan dukungan skor tertinggi. Pada implementasi ini, CF_rule adalah bobot operasional prototipe yang disintesis dari literatur, bukan nilai pakar hasil wawancara. Oleh karena itu skor tidak boleh disebut probabilitas atau akurasi diagnosis.")
    st.markdown("### D. Cara pengolahan dataset")
    st.markdown("1. Mengidentifikasi gejala dan kategori kerusakan yang dibahas oleh jurnal dan data terbuka.\n2. Menyeragamkan istilah dan kode gejala (G01–G25) serta kategori kerusakan (K01–K12).\n3. Menyusun relasi gejala–kerusakan berdasarkan sintesis beberapa sumber dan mencatat ID sumber pada setiap kategori.\n4. Menetapkan bobot operasional untuk demonstrasi perhitungan CF dan menandainya sebagai nilai prototipe.\n5. Memasukkan data ke basis pengetahuan, menjalankan pencocokan aturan, lalu menghitung skor CF.\n6. Menyimpan ringkasan hasil diagnosis dan menyediakan ekspor CSV.")
    st.markdown("### E. Batasan sistem")
    limits=[
      "Sistem hanya membantu diagnosis awal dan tidak dapat memastikan komponen rusak tanpa pemeriksaan fisik dan alat ukur.",
      "Sumber literatur memiliki ruang lingkup, istilah, dan skema data berbeda; pemetaan lintas sumber merupakan sintesis peneliti.",
      "Dataset MobiFix adalah catatan perbaikan komunitas dan label fault, bukan data pasangan gejala–kerusakan yang tervalidasi untuk CF.",
      "Bobot CF versi ini belum dikalibrasi atau divalidasi oleh teknisi; skor hanya menunjukkan dukungan relatif dalam basis aturan prototipe.",
      "Gejala yang sama dapat disebabkan oleh komponen berbeda, kerusakan gabungan, perangkat lunak, pengaturan, aksesori, atau jaringan operator.",
      "Model dan merek perangkat belum dipakai untuk mengubah bobot diagnosis; informasi perangkat hanya disimpan sebagai konteks laporan.",
      "Belum ada pengukuran akurasi yang sah karena belum tersedia kumpulan kasus uji berlabel diagnosis teknisi sebagai ground truth."
    ]
    for item in limits: st.markdown("- "+item)
    st.warning("Untuk penelitian final, lakukan validasi aturan dan bobot dengan teknisi atau gunakan dataset kasus yang memiliki label diagnosis tepercaya. Laporkan akurasi hanya setelah pengujian terhadap data berlabel tersebut.")

# ===================== HISTORY =====================
elif page == "Riwayat Diagnosis":
    st.markdown("## 🗂️ Riwayat diagnosis sesi ini")
    st.caption("Riwayat disimpan sementara selama sesi aplikasi berjalan. Riwayat tidak disimpan permanen ke database.")
    if st.session_state.history:
        hist=pd.DataFrame(st.session_state.history)
        st.dataframe(hist,use_container_width=True,hide_index=True)
        st.download_button("⬇️ Ekspor riwayat (CSV)",hist.to_csv(index=False).encode("utf-8-sig"),file_name="riwayat_digicare.csv",mime="text/csv")
        if st.button("Hapus riwayat sesi"):
            st.session_state.history=[]
            st.rerun()
    else:
        st.info("Belum ada diagnosis pada sesi ini. Jalankan diagnosis terlebih dahulu.")

st.markdown("---")
st.caption("© 2026 Android Smartphone Hardware Damage Detection. Dirancang dan dikembangkan oleh Tim Mahasiswa Program Studi Teknik Informatika, Universitas Pamulang. Sistem ini merupakan hasil pengembangan berbasis studi literatur, penelitian terdahulu, dan adaptasi pengetahuan dari berbagai referensi pakar di bidang perbaikan smartphone.")
