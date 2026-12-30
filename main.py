"""Entry point aplikasi desktop Iventaris Lab."""
from tkinter import messagebox
from gui import IventarisApp

if __name__ == "__main__":
    try:
        app = IventarisApp()
        app.mainloop()
    except Exception as exc:
        try:
            messagebox.showerror(
                "Iventaris Lab - Gagal Memulai",
                "Aplikasi tidak dapat dijalankan. Pastikan MySQL Laragon aktif "
                "dan konfigurasi config.py sudah benar.\\n\\nDetail: " + str(exc)
            )
        except Exception:
            print("Gagal memulai Iventaris Lab:", exc)
