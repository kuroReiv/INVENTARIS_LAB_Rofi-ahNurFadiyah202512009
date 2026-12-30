"""Lapisan database SQLite untuk Iventaris Lab (tanpa server, tanpa instalasi tambahan)."""
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
import os, shutil, sqlite3
from exceptions import DuplicateAssetError, InvalidAssetError
from models import asset_from_row

ROOT = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get('APPDATA', Path.home())) / 'IventarisLab'
DB_FILE = DATA_DIR / 'iventaris.db'
SEED_FILE = ROOT / 'assets' / 'data_awal.db'   # data bawaan yang ikut terinstal
DB_NAME = 'iventaris.db (SQLite)'

NOW = "TEXT DEFAULT (datetime('now','localtime'))"
SCHEMA = f"""
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE, password TEXT NOT NULL, display_name TEXT NOT NULL, created_at {NOW});
CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL UNIQUE COLLATE NOCASE, kind TEXT NOT NULL REFERENCES categories(name),
  name TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity >= 0), unit TEXT NOT NULL,
  purchase_date TEXT NOT NULL, price REAL NOT NULL CHECK(price >= 0), `condition` TEXT NOT NULL,
  location TEXT NOT NULL, notes TEXT, useful_life INTEGER DEFAULT 4, stock_in INTEGER DEFAULT 0,
  stock_out INTEGER DEFAULT 0, created_at {NOW}, updated_at {NOW});
CREATE TABLE IF NOT EXISTS stock_history (id INTEGER PRIMARY KEY AUTOINCREMENT,
  asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
  movement_type TEXT NOT NULL CHECK(movement_type IN ('Masuk','Keluar')),
  quantity INTEGER NOT NULL CHECK(quantity > 0), note TEXT DEFAULT '', created_at {NOW});
CREATE TABLE IF NOT EXISTS activity (id INTEGER PRIMARY KEY AUTOINCREMENT,
  action TEXT NOT NULL, description TEXT NOT NULL, created_at {NOW});
INSERT OR IGNORE INTO categories(name) VALUES ('Elektronik'),('Peralatan Laboratorium'),('Bahan Habis Pakai');
INSERT OR IGNORE INTO users(username,password,display_name) VALUES ('admin','admin123','Administrator');
"""


class AssetDatabase:
    def __init__(self, path=DB_FILE):
        self.path = Path(path)
        self.initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path, timeout=8)
        conn.row_factory = lambda cur, row: {c[0]: v for c, v in zip(cur.description, row)}
        conn.execute('PRAGMA foreign_keys = ON')
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists() and SEED_FILE.exists():
            shutil.copyfile(SEED_FILE, self.path)
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def _log(self, conn, action, description):
        cur = conn.cursor()
        cur.execute("INSERT INTO activity(action,description) VALUES(?,?)",
                    (action, description))
        cur.close()

    @staticmethod
    def _asset_values(asset):
        return (asset.code, asset.kind, asset.name, asset.quantity, asset.unit,
                asset.purchase_date, asset.price, asset.condition, asset.location,
                asset.notes, asset.useful_life, asset.stock_in, asset.stock_out)

    def add_asset(self, asset):
        try:
            with self.connect() as conn:
                cur = conn.cursor()
                cur.execute("""INSERT INTO assets
                    (code,kind,name,quantity,unit,purchase_date,price,`condition`,
                     location,notes,useful_life,stock_in,stock_out)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    self._asset_values(asset))
                new_id = cur.lastrowid
                cur.close()
                self._log(conn, "Tambah", f"{asset.code} - {asset.name}")
                if asset.kind == "Bahan Habis Pakai":
                    if asset.quantity > 0:
                        self._stock_log(conn, new_id, "Masuk", asset.quantity, "Stok awal")
                    if asset.stock_in > 0:
                        self._stock_log(conn, new_id, "Masuk", asset.stock_in, "Stok masuk awal")
                    if asset.stock_out > 0:
                        self._stock_log(conn, new_id, "Keluar", asset.stock_out, "Stok keluar awal")
        except sqlite3.IntegrityError as exc:
            if 'assets.code' in str(exc):
                raise DuplicateAssetError(f"Kode aset {asset.code} sudah terdaftar.")
            raise InvalidAssetError(f"Data tidak dapat disimpan: {exc}")

    def _stock_log(self, conn, asset_id, movement, quantity, note):
        cur = conn.cursor()
        cur.execute("""INSERT INTO stock_history(asset_id,movement_type,quantity,note)
                       VALUES(?,?,?,?)""", (asset_id, movement, quantity, note))
        cur.close()

    def update_asset(self, asset):
        try:
            with self.connect() as conn:
                cur = conn.cursor()
                cur.execute("""UPDATE assets SET code=?,kind=?,name=?,quantity=?,
                    unit=?,purchase_date=?,price=?,`condition`=?,location=?,
                    notes=?,useful_life=?,stock_in=?,stock_out=?,
                    updated_at=datetime('now','localtime') WHERE id=?""",
                    self._asset_values(asset) + (asset.asset_id,))
                if cur.rowcount == 0:
                    cur.execute("SELECT id FROM assets WHERE id=?", (asset.asset_id,))
                    if not cur.fetchone():
                        raise InvalidAssetError("Data aset yang akan diubah tidak ditemukan.")
                cur.close()
                self._log(conn, "Edit", f"{asset.code} - {asset.name}")
        except sqlite3.IntegrityError as exc:
            if 'assets.code' in str(exc):
                raise DuplicateAssetError(f"Kode aset {asset.code} sudah dipakai aset lain.")
            raise InvalidAssetError(str(exc))

    def delete_asset(self, asset_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT code,name FROM assets WHERE id=?", (asset_id,))
            row = cur.fetchone()
            cur.close()
            if row:
                cur = conn.cursor()
                cur.execute("DELETE FROM assets WHERE id=?", (asset_id,))
                cur.close()
                self._log(conn, "Hapus", f"{row['code']} - {row['name']}")

    def _fetchone(self, sql, params=()):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(sql, params)
            row = cur.fetchone()
            cur.close()
            return row

    def _fetchall(self, sql, params=()):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(sql, params)
            rows = cur.fetchall()
            cur.close()
            return rows

    def login(self, username, password):
        return self._fetchone(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username.strip(), password)
        )

    def get_asset(self, asset_id):
        row = self._fetchone("SELECT * FROM assets WHERE id=?", (asset_id,))
        if row and hasattr(row.get("purchase_date"), "strftime"):
            row["purchase_date"] = row["purchase_date"].strftime("%Y-%m-%d")
        return asset_from_row(row) if row else None

    def list_assets(self, search="", kind="Semua Jenis", condition="Semua Kondisi"):
        sql = """SELECT * FROM assets
                 WHERE (code LIKE ? OR name LIKE ?)"""
        args = [f"%{search}%", f"%{search}%"]
        if kind != "Semua Jenis":
            sql += " AND kind=?"
            args.append(kind)
        if condition != "Semua Kondisi":
            sql += " AND `condition`=?"
            args.append(condition)
        sql += " ORDER BY id DESC"
        rows = self._fetchall(sql, tuple(args))
        for row in rows:
            if hasattr(row.get("purchase_date"), "strftime"):
                row["purchase_date"] = row["purchase_date"].strftime("%Y-%m-%d")
        return [asset_from_row(row) for row in rows]

    def stats(self):
        total = self._fetchone("SELECT COUNT(*) AS n FROM assets")["n"]
        active = self._fetchone("SELECT COUNT(*) AS n FROM assets WHERE `condition`='Baik'")["n"]
        damaged = self._fetchone(
            "SELECT COUNT(*) AS n FROM assets WHERE `condition` IN ('Rusak','Perlu Perawatan')"
        )["n"]
        consumables = self._fetchone(
            "SELECT COALESCE(SUM(quantity+stock_in-stock_out),0) AS n "
            "FROM assets WHERE kind='Bahan Habis Pakai'"
        )["n"]
        value = self._fetchone(
            "SELECT COALESCE(SUM(quantity*price),0) AS n FROM assets"
        )["n"]
        categories = self._fetchall(
            "SELECT kind,COUNT(*) AS n FROM assets GROUP BY kind"
        )
        conditions = self._fetchall(
            "SELECT `condition` AS `condition`,COUNT(*) AS n FROM assets GROUP BY `condition`"
        )
        recent = self._fetchall("SELECT * FROM activity ORDER BY id DESC LIMIT 6")
        for item in recent:
            item["created_at"] = datetime.fromisoformat(item["created_at"])
        return {"total": total, "active": active, "damaged": damaged,
                "consumables": consumables, "value": float(value),
                "categories": categories, "conditions": conditions, "recent": recent}

    def all_rows(self):
        rows = self._fetchall("SELECT * FROM assets ORDER BY id")
        for row in rows:
            if hasattr(row.get("purchase_date"), "strftime"):
                row["purchase_date"] = row["purchase_date"].strftime("%Y-%m-%d")
            row["price"] = float(row["price"])
        return rows

    def backup_to_sql(self, path):
        """Ekspor seluruh database (tabel dan data) ke file SQL."""
        conn = sqlite3.connect(self.path)
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("\n".join(conn.iterdump()) + "\n")
        finally:
            conn.close()

    def restore_from_sql(self, path):
        raise NotImplementedError("Pemulihan SQL otomatis dinonaktifkan demi keamanan data.")
