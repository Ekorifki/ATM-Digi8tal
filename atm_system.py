import streamlit as st
import csv
import os
from datetime import datetime

# --- KELAS (Backend Tetap) ---
class Akun:
    def __init__(self, nomor_rekening, nama, pin, saldo):
        self.nomor_rekening, self.nama, self.pin, self.saldo = nomor_rekening, nama, pin, float(saldo)

    def to_dict(self):
        return {"nomor_rekening": self.nomor_rekening, "nama": self.nama, "pin": self.pin, "saldo": self.saldo}

# --- INISIALISASI DATA ---
def init_data():
    if not os.path.exists("akun.csv"):
        with open("akun.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["nomor_rekening", "nama", "pin", "saldo"])
            writer.writeheader()
            writer.writerows([
                {"nomor_rekening": "1001", "nama": "Budi Santoso", "pin": "1234", "saldo": 5000000},
                {"nomor_rekening": "1002", "nama": "Siti Rahayu", "pin": "5678", "saldo": 3200000}
            ])
    
    akun_list = []
    with open("akun.csv", "r") as f:
        for row in csv.DictReader(f):
            akun_list.append(Akun(row["nomor_rekening"], row["nama"], row["pin"], row["saldo"]))
    return akun_list

# --- UI STREAMLIT ---
def main():
    st.set_page_config(page_title="ATM Digital", page_icon="🏦")
    st.title("🏦 Sistem ATM Sederhana")

    if 'akun_list' not in st.session_state:
        st.session_state.akun_list = init_data()
    if 'user' not in st.session_state:
        st.session_state.user = None

    # LOGIKA LOGIN
    if st.session_state.user is None:
        st.subheader("Silakan Login")
        no_rek = st.text_input("Nomor Rekening")
        pin = st.text_input("PIN", type="password")
        if st.button("Login"):
            found = next((a for a in st.session_state.akun_list if a.nomor_rekening == no_rek and a.pin == pin), None)
            if found:
                st.session_state.user = found
                st.rerun()
            else:
                st.error("Akun tidak ditemukan atau PIN salah!")
    
    # LOGIKA MENU
    else:
        user = st.session_state.user
        st.sidebar.write(f"Halo, **{user.nama}**")
        menu = st.sidebar.radio("Menu Utama", ["Cek Saldo", "Tarik Tunai", "Setor Tunai", "Logout"])

        if menu == "Cek Saldo":
            st.write(f"### Saldo Anda: Rp {user.saldo:,.0f}")
        
        elif menu == "Tarik Tunai":
            nominal = st.number_input("Nominal", min_value=10000, step=10000)
            if st.button("Tarik"):
                if nominal > user.saldo:
                    st.error("Saldo tidak cukup!")
                else:
                    user.saldo -= nominal
                    st.success(f"Berhasil tarik Rp {nominal:,.0f}")
        
        elif menu == "Setor Tunai":
            nominal = st.number_input("Nominal", min_value=10000, step=10000)
            if st.button("Setor"):
                user.saldo += nominal
                st.success(f"Berhasil setor Rp {nominal:,.0f}")

        elif menu == "Logout":
            st.session_state.user = None
            st.rerun()

main()