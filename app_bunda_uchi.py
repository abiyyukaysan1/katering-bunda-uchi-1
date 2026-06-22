import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

# ===================================================================
# KONFIGURASI HALAMAN UTAMA
# ===================================================================
st.set_page_config(
    page_title="Prototipe AI CATERING BUNDA UCHI",
    page_icon="👩‍🍳",
    layout="wide"
)

# SETUP API KEY (Membaca dari Secrets Streamlit Cloud atau Input Manual)
st.sidebar.title("🔑 API Configuration")
default_api = st.secrets.get("GEMINI_API_KEY", "")
api_key_input = st.sidebar.text_input(
    "Masukkan Gemini API Key:", 
    type="password", 
    value=default_api
)

# ===================================================================
# SISTEM DATABASE LOKAL (JSON FILE PERSISTENCE)
# ===================================================================
DB_FILE = "bunda_uchi_db.json"

MENU_DEFAULT = {
    'Paket Catering Rumahan': {'stok': 15, 'harga': 55000, 'status': 'Available'},
    'Nasbox Nasi Kuning': {'stok': 20, 'harga': 27500, 'status': 'Available'},
    'Nasbox Nasi Campur (Daging)': {'stok': 10, 'harga': 27500, 'status': 'Available'},
    'Nasbox Campur (Ayam)': {'stok': 12, 'harga': 25000, 'status': 'Available'},
    'Lontong Cap Gomek Box': {'stok': 8, 'harga': 27500, 'status': 'Available'},
    'Nasi Liwet Komplit Box': {'stok': 10, 'harga': 37500, 'status': 'Available'},
    'Nasbox Urap Komplit': {'stok': 15, 'harga': 27500, 'status': 'Available'},
    'Tumpeng Nasku': {'stok': 5, 'harga': 37500, 'status': 'Available'}
}

def load_database():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    else:
        data_awal = {"menu_stok": MENU_DEFAULT, "ledger_keuangan": []}
        save_database(data_awal["menu_stok"], data_awal["ledger_keuangan"])
        return data_awal

def save_database(menu_stok, ledger_keuangan):
    with open(DB_FILE, 'w') as f:
        json.dump({"menu_stok": menu_stok, "ledger_keuangan": ledger_keuangan}, f, indent=4)

db_sekarang = load_database()

if 'menu_stok' not in st.session_state:
    st.session_state.menu_stok = db_sekarang["menu_stok"]
if 'ledger_keuangan' not in st.session_state:
    st.session_state.ledger_keuangan = db_sekarang["ledger_keuangan"]
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Halo! Selamat datang di layanan otomatis **CATERING BUNDA UCHI**. 👩‍🍳✨\n\nSilakan tanyakan menu hari ini atau sebutkan nama Anda untuk langsung memesan dengan bahasa santai!"}
    ]

# ===================================================================
# SIDEBAR NAVIGATION
# ===================================================================
st.sidebar.markdown("---")
pilihan_halaman = st.sidebar.radio(
    "Pilih Antarmuka / Role:",
    ["Dashboard Internal (Bunda Uchi)", "AI Social Media Content Ideator", "Simulasi WhatsApp Chatbot (Pelanggan)"]
)

if st.sidebar.button("🔄 Reset Data ke Default"):
    save_database(MENU_DEFAULT, [])
    st.session_state.menu_stok = MENU_DEFAULT
    st.session_state.ledger_keuangan = []
    st.session_state.chat_history = [st.session_state.chat_history[0]]
    st.success("Database berhasil di-reset!")
    st.rerun()

# ===================================================================
# INTERFACES 1: DASHBOARD UTAMA + MODUL BUSINESS INSIGHTS
# ===================================================================
if pilihan_halaman == "Dashboard Internal (Bunda Uchi)":
    st.title("👩‍🍳 Dashboard CATERING BUNDA UCHI")
    st.write("Halaman pengelolaan stok, keuangan, dan analisis strategi bisnis berbasis AI.")
    st.markdown("---")
    
    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("📦 Monitoring Ketersediaan Produk (Real-time)")
        df_stok = pd.DataFrame.from_dict(st.session_state.menu_stok, orient='index').reset_index()
        df_stok.columns = ['Nama Menu', 'Stok Tersisa', 'Harga', 'Status']
        st.dataframe(df_stok, use_container_width=True)
        
    with col2:
        st.subheader("✏️ Pembaruan Stok Harian")
        with st.form("form_update_stok"):
            menu_terpilih = st.selectbox("Pilih Menu:", list(st.session_state.menu_stok.keys()))
            jumlah_stok_baru = st.number_input("Jumlah Porsi:", min_value=0, value=10)
            if st.form_submit_button("Update Stok"):
                st.session_state.menu_stok[menu_terpilih]['stok'] = jumlah_stok_baru
                st.session_state.menu_stok[menu_terpilih]['status'] = 'Available' if jumlah_stok_baru > 3 else ('Hampir Habis' if jumlah_stok_baru > 0 else 'Habis')
                save_database(st.session_state.menu_stok, st.session_state.ledger_keuangan)
                st.success(f"Stok {menu_terpilih} berhasil diperbarui!")
                st.rerun()

    st.markdown("---")
    
    # INOVASI AI ANALYTICS MODULE
    st.subheader("🧠 AI Business Insights & Operational Analytics")
    
    if st.session_state.ledger_keuangan:
        df_ledger = pd.DataFrame(st.session_state.ledger_keuangan)
        insight_col1, insight_col2 = st.columns(2)
        
        with insight_col1:
            st.markdown("##### 🔮 Predictive Stock Restocking Recommendation")
            menu_terlaris = df_ledger.groupby('Menu')['Jumlah'].sum().idxmax()
            total_terjual = df_ledger.groupby('Menu')['Jumlah'].sum().max()
            st.info(f"💡 **AI Recommendation:** Menu **'{menu_terlaris}'** merupakan produk terlaris (*Fast-Moving* dengan total {total_terjual} porsi terjual). Disarankan meningkatkan produksi sebesar **25%** untuk esok hari.")
            
        with insight_col2:
            st.markdown("##### 🏷️ Inventory Bundling & Efficiency Strategy")
            df_slow = pd.DataFrame.from_dict(st.session_state.menu_stok, orient='index').reset_index()
            menu_terbanyak = df_slow.loc[df_slow['stok'].idxmax()]['index']
            sisa_stok_banyak = df_slow.loc[df_slow['stok'].idxmax()]['stok']
            
            if sisa_stok_banyak > 5:
                st.warning(f"⚠️ **AI Operational Alert:** Stok menu **'{menu_terbanyak}'** masih banyak ({sisa_stok_banyak} porsi). Sistem WhatsApp AI otomatis menawarkan taktik **Menu Bundling Promo** untuk memangkas *food waste*.")
            else:
                st.success("✅ Efisiensi Stok Sempurna! Belum ada menu tertahan hari ini.")
    else:
        st.info("💡 **AI Insight:** Data transaksi awal belum terkumpul. Analisis strategi bisnis akan muncul otomatis setelah pesanan pertama masuk lewat WhatsApp AI Chatbot.")

    st.markdown("---")
    st.subheader("💵 Laporan Keuangan Digital (Digital Ledger)")
    if st.session_state.ledger_keuangan:
        df_ledger = pd.DataFrame(st.session_state.ledger_keuangan)
        total_omset_masuk = df_ledger['Total Harga'].sum()
        st.metric("Total Seluruh Pesanan (Omset)", f"Rp {total_omset_masuk:,}")
        st.dataframe(df_ledger, use_container_width=True)
    else:
        st.info("Belum ada transaksi masuk.")

# ===================================================================
# INTERFACES 2: AI SOCIAL MEDIA CONTENT IDEATOR (FITUR INOVASI BARU)
# ===================================================================
elif pilihan_halaman == "AI Social Media Content Ideator":
    st.title("📱 AI Social Media Content Ideator")
    st.write("Ubah menu katering harian menjadi ide konten kreatif otomatis untuk Instagram, TikTok, dan Facebook.")
    st.markdown("---")

    api_key_aktif = api_key_input if api_key_input else st.secrets.get("GEMINI_API_KEY", "")

    if not api_key_aktif:
        st.warning("⚠️ Kunci AI tidak ditemukan. Silakan masukkan Gemini API Key Anda di sidebar terlebih dahulu untuk menggunakan generator konten.")
    else:
        st.subheader("🤖 Pilih Menu Utama untuk Dijadikan Konten Hari Ini")
        menu_konten = st.selectbox("Pilih Menu Bisnis:", list(st.session_state.menu_stok.keys()))
        
        # Ambil ulasan positif dari database jika ada untuk dijadikan bahan testimoni sosmed
        ulasan_konteks = "Mba Uchi, kateringnya kemarin enak banget, bersih, dan rasanya pas di lidah keluarga!"
        if st.session_state.ledger_keuangan:
            pelanggan_aktif = list(set([t['Pelanggan'] for t in st.session_state.ledger_keuangan]))
            if pelanggan_aktif:
                ulasan_konteks = f"Pesanan dari Kak {pelanggan_aktif[0]} kemarin habis bis tanpa sisa dan sangat puas!"

        if st.button("✨ Generate Ide Konten Pemasaran"):
            with st.spinner("AI sedang merancang strategi konten kreatif media sosial Anda..."):
                try:
                    from google import genai
                    from google.genai import types
                    client = genai.Client(api_key=api_key_aktif)

                    prompt_marketing = f"""
                    Anda adalah seorang Ahli Strategi Konten Digital Senior dan Copywriter Khusus UMKM Kuliner.
                    Bantu katering rumahan 'CATERING BUNDA UCHI' untuk membuat ide konten promosi harian.
                    
                    Menu Utama Hari Ini: {menu_konten}
                    Keunggulan Utama Bisnis: 100% Sehat, Higienis, dan Dimasak Murni TANPA MSG (Bebas Micin). Pengalaman masak 13 tahun.
                    Konteks Ulasan Pelanggan: {ulasan_konteks}
                    
                    Berikan output rencana konten terstruktur dalam bentuk teks markdown yang rapi untuk 3 platform:
                    1. TIKTOK & REELS (Berikan ide video pendek 15 detik, konsep hook visual, skrip per detik, dan ide teks di layar).
                    2. INSTAGRAM FEED (Berikan instruksi gaya foto produk estetik, visual teks testimoni, dan takarir/caption penjualan beserta hashtag relevan).
                    3. FACEBOOK STATUS (Berikan caption soft-selling yang menyentuh sisi emosional ibu rumah tangga/pekerja kantor, menggunakan gaya bahasa bercerita/storytelling yang hangat kekeluargaan).
                    
                    Gunakan emoji yang menarik dan struktur yang scannable (mudah dibaca).
                    """

                    response = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt_marketing
                    )

                    st.success("🎉 Inspirasi Konten Berhasil Dibuat!")
                    st.markdown(response.text)

                except Exception as e:
                    st.error(f"🤖 Gagal memicu AI Marketing Assistant. Error: {str(e)}")

# ===================================================================
# INTERFACES 3: SIMULASI CHATBOT WITH 4 AI INNOVATIONS
# ===================================================================
elif pilihan_halaman == "Simulasi WhatsApp Chatbot (Pelanggan)":
    st.title("💬 WhatsApp AI Assistant - CATERING BUNDA UCHI")
    st.markdown("---")
    
    for pesan in st.session_state.chat_history:
        with st.chat_message(pesan["role"]):
            st.markdown(pesan["content"])
            
    if input_user := st.chat_input("Ketik pesan Anda di sini..."):
        st.session_state.chat_history.append({"role": "user", "content": input_user})
        with st.chat_message("user"):
            st.markdown(input_user)
            
        api_key_aktif = api_key_input if api_key_input else st.secrets.get("GEMINI_API_KEY", "")
        
        if not api_key_aktif:
            respon_asisten = "⚠️ **Sistem: Kunci AI tidak ditemukan. Silakan masukkan Gemini API Key Anda di sidebar atau konfigurasi Secrets Streamlit Cloud.**"
        else:
            try:
                from google import genai
                from google.genai import types
                client = genai.Client(api_key=api_key_aktif)
                
                konteks_stok = ""
                for k, v in st.session_state.menu_stok.items():
                    konteks_stok += f"- {k}: Harga Rp{v['harga']}, Sisa Stok {v['stok']} porsi (Status: {v['status']})\n"
                
                riwayat_nama_pelanggan = []
                if st.session_state.ledger_keuangan:
                    riwayat_nama_pelanggan = [t['Pelanggan'] for t in st.session_state.ledger_keuangan]
                
                jam_sekarang = datetime.now().hour
                
                prompt_sistem = f"""
                Anda adalah asisten WhatsApp AI otomatis pintar dan ramah untuk bisnis 'CATERING BUNDA UCHI'.
                Berikut database stok internal hari ini secara real-time:
                {konteks_stok}
                
                Daftar pelanggan hari ini: {list(set(riwayat_nama_pelanggan))}
                Jam Simulasi Sistem Saat Ini: {jam_sekarang}:00 WIB
                
                Terapkan 4 Inovasi Bisnis berikut dalam cara Anda merespon:
                1. EKSTRAKSI NAMA & LOYALITAS: Deteksi nama pelanggan (misal: "saya kaixzy"). Jika sudah ada di daftar pelanggan, sapa mereka sebagai pelanggan setia.
                2. INOVASI MENU BUNDLING: Tawarkan secara aktif paket bundling hemat memasangkan menu yang dipesan dengan menu yang stoknya masih melimpah.
                3. INOVASI REAL-TIME DYNAMIC PRICING: Jika jam menunjukkan sore hari (jam 15 ke atas) dan ada menu sisa banyak, tawarkan diskon cuci gudang 20% secara spontan untuk memangkas food waste.
                
                ATURAN FORMAT KODE KELUARAN PYTHON:
                Jika transaksi disetujui dan stok cukup, Anda WAJIB menyisipkan tag kode operasional tepat di awal baris respon Anda dengan format:
                [ORDER_OK: Nama Menu | Jumlah | Nama Pelanggan]
                Catatan: Bagian 'Jumlah' HANYA BOLEH BERISI ANGKA SAJA. Contoh: [ORDER_OK: Nasbox Nasi Kuning | 3 | kaixzy]
                """
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=input_user,
                    config=types.GenerateContentConfig(system_instruction=prompt_sistem)
                )
                
                respon_asisten = response.text
                
                if "[ORDER_OK:" in respon_asisten:
                    data_mentah = respon_asisten.split("[ORDER_OK:")[1].split("]")[0]
                    nama_menu_order, porsi_mentah, nama_pelanggan = data_mentah.split("|")
                    
                    nama_menu_order = nama_menu_order.strip()
                    nama_pelanggan = nama_pelanggan.strip()
                    porsi = int(porsi_mentah.lower().replace("porsi", "").strip())
                    
                    if nama_menu_order in st.session_state.menu_stok:
                        st.session_state.menu_stok[nama_menu_order]['stok'] -= porsi
                        sisa = st.session_state.menu_stok[nama_menu_order]['stok']
                        st.session_state.menu_stok[nama_menu_order]['status'] = 'Available' if sisa > 3 else ('Hampir Habis' if sisa > 0 else 'Habis')
                        
                        total = st.session_state.menu_stok[nama_menu_order]['harga'] * porsi
                        st.session_state.ledger_keuangan.append({
                            'Tanggal': datetime.now().strftime("%Y-%m-%d %H:%M"),
                            'Pelanggan': nama_pelanggan,
                            'Menu': nama_menu_order,
                            'Jumlah': porsi,
                            'Total Harga': total,
                            'Status Bayar': 'Belum Bayar'
                        })
                        save_database(st.session_state.menu_stok, st.session_state.ledger_keuangan)
                    
                    respon_asisten = respon_asisten.replace(f"[ORDER_OK: {data_mentah}]", "").strip()
                    respon_asisten = respon_asisten.replace(f"[ORDER_OK:{data_mentah}]", "").strip()
                    
            except Exception as e:
                respon_asisten = f"🤖 Maaf, terjadi gangguan pada koneksi AI. Error: {str(e)}"
                
        st.session_state.chat_history.append({"role": "assistant", "content": respon_asisten})
        with st.chat_message("assistant"):
            st.markdown(respon_asisten)
            st.rerun()
