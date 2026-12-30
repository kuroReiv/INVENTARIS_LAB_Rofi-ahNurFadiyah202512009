"""Aturan kesalahan khusus untuk aplikasi Iventaris Lab."""

class InvalidAssetError(Exception):
    """Data aset tidak memenuhi aturan validasi."""

class DuplicateAssetError(InvalidAssetError):
    """Kode aset sudah digunakan."""

class InvalidQuantityError(InvalidAssetError):
    """Jumlah atau stok tidak valid."""

class InsufficientStockError(InvalidAssetError):
    """Stok keluar melebihi stok yang tersedia."""
