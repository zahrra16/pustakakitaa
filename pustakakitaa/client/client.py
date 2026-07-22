
"""
PustakaKita - Client Aplikasi Modern dengan Streamlit
Menggunakan request REST API ke server lokal untuk melakukan CRUD data.
"""

import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Konfigurasi Halaman Utama Streamlit
st.set_page_config(
    page_title="PustakaKita - Sistem Manajemen Perpustakaan",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Base URL Server REST API
# Default: server lokal (untuk development di laptop sendiri)
# Untuk deploy online (Streamlit Cloud), isi URL server Render di Streamlit secrets
# dengan key "API_URL", contoh: API_URL = "https://pustakakita-server.onrender.com/api"
import os
try:
    API_URL = st.secrets.get("API_URL", os.environ.get("API_URL", "http://127.0.0.1:5000/api"))
except Exception:
    API_URL = os.environ.get("API_URL", "http://127.0.0.1:5000/api")

# Helper untuk melakukan request API dengan penanganan error & retry singkat
def api_get(endpoint):
    import time
    for attempt in range(4):
        try:
            response = requests.get(f"{API_URL}/{endpoint}", timeout=3)
            if response.status_code == 200:
                return response.json()
        except Exception:
            if attempt < 3:
                time.sleep(0.5)
    return None

def api_post(endpoint, data):
    try:
        response = requests.post(f"{API_URL}/{endpoint}", json=data, timeout=5)
        return response
    except Exception as e:
        st.error(f"Koneksi server terputus: {e}")
    return None

def api_put(endpoint, data):
    try:
        response = requests.put(f"{API_URL}/{endpoint}", json=data, timeout=5)
        return response
    except Exception as e:
        st.error(f"Koneksi server terputus: {e}")
    return None

def api_delete(endpoint):
    try:
        response = requests.delete(f"{API_URL}/{endpoint}", timeout=5)
        return response
    except Exception as e:
        st.error(f"Koneksi server terputus: {e}")
    return None

# ==================== SIDEBAR NAVIGATION ====================

with st.sidebar:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 25px;">
            <div style="background-color: #6366f1; padding: 10px; border-radius: 10px; color: white; display: flex; align-items: center;">
                <span style="font-size: 24px;">📚</span>
            </div>
            <div>
                <h1 style="margin: 0; font-size: 20px; font-weight: 800; color: #1e293b; background: linear-gradient(to right, #6366f1, #06b6d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">PustakaKita</h1>
                <p style="margin: 0; font-size: 12px; color: #64748b;">Admin Perpustakaan Python</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Cek Koneksi Server
    status = api_get("status")
    if status:
        st.markdown(
            """
            <div style="background-color: #ecfdf5; border: 1px solid #a7f3d0; color: #065f46; padding: 8px 12px; border-radius: 8px; font-size: 12px; font-weight: 600; margin-bottom: 20px;">
                🟢 Sistem Online (Terhubung)
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div style="background-color: #fef2f2; border: 1px solid #fca5a5; color: #991b1b; padding: 8px 12px; border-radius: 8px; font-size: 12px; font-weight: 600; margin-bottom: 20px;">
                🔴 Sistem Offline (Menghubungkan...)
            </div>
            """,
            unsafe_allow_html=True
        )
        st.info("Mohon tunggu sebentar, server Flask sedang melakukan inisialisasi...")
        st.stop()

    st.markdown("---")
    
    # Menu Navigasi tanpa sidebar slider (sesuai instruksi user)
    menu = st.radio(
        "Pilih Menu Navigasi:",
        ["📊 Dashboard", "📖 Katalog Buku", "👥 Daftar Anggota", "🔄 Sirkulasi Pinjam"],
        index=0
    )

    st.markdown("---")
    if st.button("🚪 Keluar dari Aplikasi", use_container_width=True):
        st.markdown(
            """
            <div style="background-color: #fef2f2; border: 1px solid #fca5a5; color: #991b1b; padding: 10px 12px; border-radius: 8px; font-size: 13px; font-weight: 600; margin-top: 10px;">
                Aplikasi telah dihentikan. Silakan tutup tab browser ini.
            </div>
            """,
            unsafe_allow_html=True
        )
        st.stop()


# ==================== CONTROLLER / VIEWS ====================

# Ambil data terbaru dari server REST API
books_data = api_get("books") or []
members_data = api_get("members") or []
loans_data = api_get("loans") or []

if menu == "📊 Dashboard":
    col_title, col_clock = st.columns([3, 1])
    with col_title:
        st.markdown("<h2 style='font-weight: 800; color: #1e293b; margin-bottom: 5px;'>Dashboard Analitik Utama</h2>", unsafe_allow_html=True)
    with col_clock:
        hari_map = {"Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis", "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"}
        now = datetime.now()
        nama_hari = hari_map[now.strftime("%A")]
        st.markdown(
            f"""
            <div style="text-align: right; margin-top: 8px;">
                <div style="font-size: 20px; font-weight: 800; color: #1e293b;">{now.strftime('%H:%M')}</div>
                <div style="font-size: 12px; color: #64748b;">{nama_hari}, {now.strftime('%d-%m-%Y')}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

    # Perhitungan Metrik
    total_buku = sum(int(b["totalCopies"]) for b in books_data)
    total_anggota = len(members_data)
    total_dipinjam = sum(1 for l in loans_data if l["status"] in ["Dipinjam", "Terlambat"])
    total_terlambat = sum(1 for l in loans_data if l["status"] == "Terlambat")

    # Baris Metrik Card
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Total Koleksi Buku", value=total_buku, help="Jumlah total seluruh eksemplar buku")
    with col2:
        st.metric(label="Anggota Aktif", value=total_anggota, help="Siswa & Staf terdaftar")
    with col3:
        st.metric(label="Buku Sedang Dipinjam", value=total_dipinjam, help="Buku sedang berada di luar perpustakaan")
    with col4:
        st.metric(label="Terlambat Kembali", value=total_terlambat, help="Memerlukan tindak lanjut denda")

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Filter Detail Report Berdasarkan Pilihan Tab/Metrik
    report_selection = st.selectbox(
        "Tampilkan Laporan Detail Berdasarkan Metrik:",
        ["Katalog Buku Lengkap", "Daftar Anggota Aktif", "Transaksi Sirkulasi Aktif", "Daftar Terlambat & Denda"]
    )

    st.markdown("<br>", unsafe_allow_html=True)

    if report_selection == "Katalog Buku Lengkap":
        st.subheader("Laporan Detail: KATALOG BUKU")
        if books_data:
            df_books = pd.DataFrame(books_data)
            df_books.columns = ["ID Buku", "Judul Buku", "Pengarang", "Kategori", "Total Stok", "Sisa Stok", "Lokasi Rak"]
            st.dataframe(df_books, use_container_width=True, hide_index=True)
        else:
            st.info("Katalog buku kosong.")

    elif report_selection == "Daftar Anggota Aktif":
        st.subheader("Laporan Detail: ANGGOTA AKTIF")
        if members_data:
            df_members = pd.DataFrame(members_data)
            df_members.columns = ["ID Anggota", "Nama Lengkap", "Telepon/WA", "Email", "Tanggal Gabung"]
            st.dataframe(df_members, use_container_width=True, hide_index=True)
        else:
            st.info("Tidak ada anggota terdaftar.")

    elif report_selection == "Transaksi Sirkulasi Aktif":
        st.subheader("Laporan Detail: SIRKULASI PINJAM AKTIF")
        active_loans = [l for l in loans_data if l["status"] != "Kembali"]
        if active_loans:
            df_loans = pd.DataFrame(active_loans)
            df_loans = df_loans[["id", "bookTitle", "memberName", "borrowDate", "dueDate", "status", "fineAmount"]]
            df_loans.columns = ["ID Transaksi", "Judul Buku", "Nama Peminjam", "Tanggal Pinjam", "Tenggat Waktu", "Status", "Denda (Rp)"]
            st.dataframe(df_loans, use_container_width=True, hide_index=True)
        else:
            st.info("Tidak ada transaksi sirkulasi aktif saat ini.")

    elif report_selection == "Daftar Terlambat & Denda":
        st.subheader("Laporan Detail: KETERLAMBATAN & DENDA")
        overdue_loans = [l for l in loans_data if l["status"] == "Terlambat"]
        if overdue_loans:
            df_overdue = pd.DataFrame(overdue_loans)
            df_overdue = df_overdue[["id", "bookTitle", "memberName", "dueDate", "fineAmount"]]
            df_overdue.columns = ["ID Transaksi", "Judul Buku", "Peminjam", "Jatuh Tempo", "Akumulasi Denda (Rp)"]
            st.dataframe(df_overdue, use_container_width=True, hide_index=True)
        else:
            st.success("Luar biasa! Tidak ada transaksi yang terlambat saat ini.")


elif menu == "📖 Katalog Buku":
    st.markdown("<h2 style='font-weight: 800; color: #1e293b; margin-bottom: 5px;'>Kelola Katalog Buku</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px; margin-bottom: 25px;'>Layanan CRUD untuk mengelola koleksi dan stok fisik buku perpustakaan</p>", unsafe_allow_html=True)

    tab_list, tab_add, tab_edit_delete = st.tabs(["📋 Daftar Katalog", "➕ Tambah Buku Baru", "⚙️ Ubah & Hapus Buku"])

    with tab_list:
        search_query = st.text_input("🔍 Cari buku berdasarkan judul, pengarang atau ID:", placeholder="Tulis kata kunci disini...")
        filtered_books = books_data
        if search_query:
            filtered_books = [
                b for b in books_data 
                if search_query.lower() in b["title"].lower() or 
                search_query.lower() in b["author"].lower() or 
                search_query.lower() in b["id"].lower()
            ]

        if filtered_books:
            df_books = pd.DataFrame(filtered_books)
            df_books.columns = ["ID Buku", "Judul Buku", "Pengarang", "Kategori", "Total Stok", "Sisa Tersedia", "Lokasi Rak"]
            st.dataframe(df_books, use_container_width=True, hide_index=True)
        else:
            st.warning("Tidak ada buku yang cocok dengan pencarian.")

    with tab_add:
        st.markdown("#### Tambah Buku Baru ke Database Server")
        with st.form("add_book_form"):
            new_title = st.text_input("Judul Buku *", placeholder="Contoh: Pemrograman Python Modern")
            new_author = st.text_input("Penulis / Pengarang *", placeholder="Contoh: Guido van Rossum")
            new_category = st.selectbox("Kategori Buku *", ["Teknologi", "Sains", "Fiksi", "Sastra", "Sejarah", "Biografi"])
            new_copies = st.number_input("Jumlah Stok Buku *", min_value=1, value=5, step=1)
            new_shelf = st.text_input("Letak Lokasi Rak *", placeholder="Contoh: Rak T-12")
            
            submit_add = st.form_submit_button("Simpan Buku Baru ➕")
            
            if submit_add:
                if not new_title or not new_author or not new_shelf:
                    st.error("Semua kolom bertanda bintang (*) wajib diisi!")
                else:
                    payload = {
                        "title": new_title,
                        "author": new_author,
                        "category": new_category,
                        "totalCopies": int(new_copies),
                        "shelfLocation": new_shelf
                    }
                    res = api_post("books", payload)
                    if res and res.status_code == 201:
                        st.success(f"Buku '{new_title}' berhasil ditambahkan ke katalog server REST API!")
                        st.rerun()
                    else:
                        st.error("Gagal menambahkan buku ke server.")

    with tab_edit_delete:
        st.markdown("#### Ubah atau Hapus Buku")
        if books_data:
            book_options = {f"{b['id']} - {b['title']}": b for b in books_data}
            selected_book_label = st.selectbox("Pilih Buku yang akan Dikelola:", list(book_options.keys()))
            selected_book = book_options[selected_book_label]

            col_edit, col_delete = st.columns([2, 1])

            with col_edit:
                st.markdown("##### Ubah Data Buku")
                edit_title = st.text_input("Judul Buku", value=selected_book["title"])
                edit_author = st.text_input("Penulis / Pengarang", value=selected_book["author"])
                edit_category = st.selectbox("Kategori Buku", ["Teknologi", "Sains", "Fiksi", "Sastra", "Sejarah", "Biografi"], index=["Teknologi", "Sains", "Fiksi", "Sastra", "Sejarah", "Biografi"].index(selected_book["category"]))
                edit_copies = st.number_input("Jumlah Stok Buku", min_value=1, value=int(selected_book["totalCopies"]), step=1)
                edit_shelf = st.text_input("Letak Lokasi Rak", value=selected_book["shelfLocation"])

                if st.button("Simpan Perubahan 💾"):
                    payload = {
                        "title": edit_title,
                        "author": edit_author,
                        "category": edit_category,
                        "totalCopies": int(edit_copies),
                        "shelfLocation": edit_shelf
                    }
                    res = api_put(f"books/{selected_book['id']}", payload)
                    if res and res.status_code == 200:
                        st.success(f"Perubahan buku '{edit_title}' berhasil disimpan di server!")
                        st.rerun()
                    else:
                        st.error("Gagal menyimpan perubahan ke server.")

            with col_delete:
                st.markdown("##### Hapus Buku")
                st.warning(f"Tindakan ini akan menghapus buku '{selected_book['title']}' secara permanen.")
                
                if st.button("Hapus Buku dari Katalog 🗑️", type="primary"):
                    res = api_delete(f"books/{selected_book['id']}")
                    if res and res.status_code == 200:
                        st.success(f"Buku '{selected_book['title']}' berhasil dihapus!")
                        st.rerun()
                    else:
                        error_msg = res.json().get("error", "Gagal menghapus buku dari server.") if res else "Gagal menghubungi server."
                        st.error(error_msg)
        else:
            st.info("Katalog buku kosong.")


elif menu == "👥 Daftar Anggota":
    st.markdown("<h2 style='font-weight: 800; color: #1e293b; margin-bottom: 5px;'>Kelola Database Anggota</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px; margin-bottom: 25px;'>Layanan CRUD untuk mengelola database pendaftaran siswa dan staf perpustakaan</p>", unsafe_allow_html=True)

    tab_m_list, tab_m_add, tab_m_edit_delete = st.tabs(["📋 Database Anggota", "➕ Daftarkan Anggota Baru", "⚙️ Ubah & Hapus Keanggotaan"])

    with tab_m_list:
        m_search = st.text_input("🔍 Cari anggota berdasarkan nama, nomor telepon atau email:", placeholder="Tulis kata kunci anggota...")
        filtered_members = members_data
        if m_search:
            filtered_members = [
                m for m in members_data
                if m_search.lower() in m["name"].lower() or
                m_search.lower() in m["phone"] or
                m_search.lower() in m["id"].lower()
            ]

        if filtered_members:
            df_members = pd.DataFrame(filtered_members)
            df_members.columns = ["ID Anggota", "Nama Lengkap", "Nomor Telepon", "Email Aktif", "Tanggal Bergabung"]
            st.dataframe(df_members, use_container_width=True, hide_index=True)
        else:
            st.warning("Tidak ada anggota yang cocok dengan pencarian.")

    with tab_m_add:
        st.markdown("#### Daftarkan Anggota Perpustakaan Baru")
        with st.form("add_member_form"):
            new_m_name = st.text_input("Nama Lengkap Anggota *", placeholder="Contoh: Indah Lestari")
            new_m_phone = st.text_input("Nomor Telepon WA *", value="08")
            new_m_email = st.text_input("Alamat Email Aktif *", placeholder="Contoh: indah@student.id")

            submit_m_add = st.form_submit_button("Daftarkan Anggota Baru ➕")

            if submit_m_add:
                if not new_m_name or not new_m_phone or not new_m_email:
                    st.error("Semua kolom pendaftaran bertanda bintang (*) wajib diisi!")
                else:
                    payload = {
                        "name": new_m_name,
                        "phone": new_m_phone,
                        "email": new_m_email
                    }
                    res = api_post("members", payload)
                    if res and res.status_code == 201:
                        st.success(f"Anggota '{new_m_name}' resmi terdaftar di database server!")
                        st.rerun()
                    else:
                        st.error("Gagal mendaftarkan anggota ke server.")

    with tab_m_edit_delete:
        st.markdown("#### Ubah atau Hapus Anggota")
        if members_data:
            member_options = {f"{m['id']} - {m['name']}": m for m in members_data}
            selected_m_label = st.selectbox("Pilih Anggota yang akan Dikelola:", list(member_options.keys()))
            selected_member = member_options[selected_m_label]

            col_m_edit, col_m_delete = st.columns([2, 1])

            with col_m_edit:
                st.markdown("##### Ubah Data Anggota")
                edit_m_name = st.text_input("Nama Lengkap", value=selected_member["name"])
                edit_m_phone = st.text_input("Nomor Telepon", value=selected_member["phone"])
                edit_m_email = st.text_input("Alamat Email", value=selected_member["email"])

                if st.button("Simpan Perubahan Anggota 💾"):
                    payload = {
                        "name": edit_m_name,
                        "phone": edit_m_phone,
                        "email": edit_m_email
                    }
                    res = api_put(f"members/{selected_member['id']}", payload)
                    if res and res.status_code == 200:
                        st.success(f"Data anggota '{edit_m_name}' berhasil diperbarui!")
                        st.rerun()
                    else:
                        st.error("Gagal memperbarui data anggota.")

            with col_m_delete:
                st.markdown("##### Hapus Keanggotaan")
                st.warning(f"Tindakan ini akan menghapus anggota '{selected_member['name']}' secara permanen.")

                if st.button("Hapus Anggota 🗑️", type="primary"):
                    res = api_delete(f"members/{selected_member['id']}")
                    if res and res.status_code == 200:
                        st.success(f"Anggota '{selected_member['name']}' berhasil dihapus!")
                        st.rerun()
                    else:
                        error_msg = res.json().get("error", "Gagal menghapus anggota.") if res else "Gagal menghubungi server."
                        st.error(error_msg)
        else:
            st.info("Database anggota kosong.")


elif menu == "🔄 Sirkulasi Pinjam":
    st.markdown("<h2 style='font-weight: 800; color: #1e293b; margin-bottom: 5px;'>Sirkulasi Transaksi Peminjaman</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px; margin-bottom: 25px;'>Kelola pencatatan peminjaman baru serta proses pengembalian buku tepat waktu</p>", unsafe_allow_html=True)

    col_loan_form, col_loan_list = st.columns([1, 2])

    with col_loan_form:
        st.markdown(
            """
            <div style="background-color: #fef3c7; border-left: 5px solid #f59e0b; padding: 12px; border-radius: 8px; font-size: 12px; color: #78350f; margin-bottom: 15px;">
                <strong>Ketentuan Denda Sirkulasi:</strong><br>
                Denda keterlambatan pengembalian buku perpustakaan adalah sebesar <b>Rp 2.000 / hari</b>.
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("##### Catat Peminjaman Buku Baru")
        
        available_books = [b for b in books_data if int(b["availableCopies"]) > 0]
        
        if not available_books:
            st.warning("Maaf, seluruh koleksi buku saat ini sedang habis dipinjam.")
        elif not members_data:
            st.warning("Silakan daftarkan anggota perpustakaan terlebih dahulu.")
        else:
            with st.form("loan_form"):
                loan_book_opt = {f"{b['id']} - {b['title']} (Sisa: {b['availableCopies']})": b for b in available_books}
                selected_l_book = st.selectbox("Pilih Buku Tersedia *", list(loan_book_opt.keys()))
                
                loan_member_opt = {f"{m['id']} - {m['name']}": m for m in members_data}
                selected_l_member = st.selectbox("Pilih Anggota Peminjam *", list(loan_member_opt.keys()))
                
                loan_duration = st.selectbox("Durasi Peminjaman *", ["7 Hari (Standar)", "14 Hari (Lama)", "3 Hari (Singkat)"])
                
                submit_loan = st.form_submit_button("Proses Transaksi Sirkulasi 🔄")
                
                if submit_loan:
                    book_id = loan_book_opt[selected_l_book]["id"]
                    member_id = loan_member_opt[selected_l_member]["id"]
                    days = 7
                    if "14" in loan_duration: days = 14
                    elif "3" in loan_duration: days = 3

                    payload = {
                        "bookId": book_id,
                        "memberId": member_id,
                        "durationDays": days
                    }
                    res = api_post("loans", payload)
                    if res and res.status_code == 201:
                        st.success("Peminjaman buku berhasil dicatat di database server!")
                        st.rerun()
                    else:
                        error_msg = res.json().get("error", "Gagal memproses peminjaman.") if res else "Server tidak merespon."
                        st.error(error_msg)

    with col_loan_list:
        st.markdown("##### Daftar Riwayat Transaksi Sirkulasi")
        
        search_loan = st.text_input("🔍 Cari transaksi berdasarkan peminjam atau buku:", placeholder="Tulis nama peminjam/buku...")
        filtered_loans = loans_data
        if search_loan:
            filtered_loans = [
                l for l in loans_data
                if search_loan.lower() in l["bookTitle"].lower() or
                search_loan.lower() in l["memberName"].lower() or
                search_loan.lower() in l["id"].lower()
            ]

        if filtered_loans:
            for l in filtered_loans:
                status_color = "#3b82f6" # Dipinjam
                if l["status"] == "Kembali": status_color = "#10b981" # Kembali
                elif l["status"] == "Terlambat": status_color = "#ef4444" # Terlambat

                st.markdown(
                    f"""
                    <div style="background-color: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 15px; margin-bottom: 12px; box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                            <span style="font-family: monospace; font-weight: bold; font-size: 12px; color: #64748b;">ID TRANS: {l['id']}</span>
                            <span style="background-color: {status_color}1a; color: {status_color}; border: 1px solid {status_color}33; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: bold;">
                                {l['status'].upper()}
                            </span>
                        </div>
                        <div style="font-weight: 800; font-size: 15px; color: #1e293b; margin-bottom: 4px;">{l['bookTitle']}</div>
                        <div style="font-size: 13px; color: #475569; margin-bottom: 8px;">Peminjam: <b>{l['memberName']}</b> (ID: {l['memberId']})</div>
                        <div style="display: flex; justify-content: space-between; font-size: 12px; color: #64748b;">
                            <div>Pinjam: {l['borrowDate']}</div>
                            <div>Batas Kembali: <b style="color: {'#ef4444' if l['status'] == 'Terlambat' else '#1e293b'}">{l['dueDate']}</b></div>
                        </div>
                        <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
                            <div style="font-size: 13px; color: #ef4444; font-weight: bold;">
                                {f"Denda: Rp {l['fineAmount']:,}" if int(l['fineAmount']) > 0 else ""}
                            </div>
                            {"<div style='font-size: 12px; color: #10b981; font-style: italic;'>Kembali tepat waktu</div>" if l['status'] == 'Kembali' and int(l['fineAmount']) == 0 else ""}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Tombol Tandai Kembali di sebelah kanan jika status belum kembali
                if l["status"] != "Kembali":
                    if st.button(f"📥 Selesaikan Pengembalian {l['id']}", key=f"ret_{l['id']}"):
                        res = api_post(f"loans/{l['id']}/return", {})
                        if res and res.status_code == 200:
                            ret_data = res.json()
                            fine_paid = int(ret_data.get("fineAmount", 0))
                            if fine_paid > 0:
                                st.success(f"Buku berhasil dikembalikan dengan denda Rp {fine_paid:,} telah diselesaikan!")
                            else:
                                st.success("Buku berhasil dikembalikan tepat waktu!")
                            st.rerun()
                        else:
                            st.error("Gagal memproses pengembalian buku.")
        else:
            st.info("Tidak ada riwayat sirkulasi transaksi yang sesuai.")