"""Model domain dengan penerapan empat pilar OOP."""
from abc import ABC, abstractmethod
from datetime import date, datetime
from exceptions import InvalidAssetError, InvalidQuantityError, InsufficientStockError

class Asset(ABC):
    def __init__(self, code, kind, name, quantity, unit, purchase_date, price,
                 condition, location, notes='', useful_life=4, stock_in=0, stock_out=0, asset_id=None):
        self.asset_id = asset_id
        self.code = code
        self.kind = kind
        self.name = name
        self.quantity = quantity
        self.unit = unit
        self.purchase_date = purchase_date
        self.price = price
        self.condition = condition
        self.location = location
        self.notes = notes
        self.useful_life = useful_life
        self.stock_in = stock_in
        self.stock_out = stock_out

    @property
    def code(self): return self.__code
    @code.setter
    def code(self, value):
        value = str(value).strip().upper()
        if not value: raise InvalidAssetError('Kode aset wajib diisi.')
        self.__code = value

    @property
    def name(self): return self.__name
    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value: raise InvalidAssetError('Nama aset wajib diisi.')
        self.__name = value

    @property
    def quantity(self): return self.__quantity
    @quantity.setter
    def quantity(self, value):
        try: value = int(value)
        except (ValueError, TypeError): raise InvalidQuantityError('Jumlah harus berupa bilangan bulat.')
        if value < 0: raise InvalidQuantityError('Jumlah tidak boleh negatif.')
        self.__quantity = value

    @property
    def price(self): return self.__price
    @price.setter
    def price(self, value):
        try: value = float(value)
        except (ValueError, TypeError): raise InvalidAssetError('Harga harus berupa angka.')
        if value < 0: raise InvalidAssetError('Harga tidak boleh negatif.')
        self.__price = value

    @abstractmethod
    def calculation_summary(self):
        """Menghasilkan informasi perhitungan khusus kategori."""

    def total_value(self): return self.quantity * self.price

    def __str__(self):
        return f'{self.code} - {self.name} ({self.quantity} {self.unit})'

class ElectronicAsset(Asset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def calculation_summary(self):
        life = max(1, int(self.useful_life or 4))
        try:
            years = max(0, (date.today() - datetime.strptime(self.purchase_date, '%Y-%m-%d').date()).days / 365.25)
        except (ValueError, TypeError): years = 0
        depreciation = min(self.total_value(), self.total_value() * years / life)
        return {'Perhitungan': 'Penyusutan garis lurus', 'Nilai perolehan': self.total_value(),
                'Umur ekonomis': f'{life} tahun', 'Akumulasi penyusutan': depreciation,
                'Nilai buku': max(0, self.total_value() - depreciation)}

class LabEquipmentAsset(Asset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def calculation_summary(self):
        maintenance = 'Perlu pemeriksaan / pemeliharaan' if self.condition in ('Rusak', 'Perlu Perawatan') else 'Kondisi terpantau baik'
        return {'Perhitungan': 'Evaluasi peralatan laboratorium', 'Jumlah peralatan': self.quantity,
                'Nilai total': self.total_value(), 'Rekomendasi': maintenance}

class ConsumableAsset(Asset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def calculation_summary(self):
        available = self.quantity + int(self.stock_in or 0) - int(self.stock_out or 0)
        if available < 0: raise InsufficientStockError('Stok keluar melebihi stok tersedia.')
        return {'Perhitungan': 'Pergerakan stok bahan habis pakai', 'Stok awal': self.quantity,
                'Stok masuk': int(self.stock_in or 0), 'Stok keluar': int(self.stock_out or 0),
                'Sisa stok': available, 'Peringatan': 'Stok menipis' if available <= 5 else 'Stok aman'}

def asset_from_row(row):
    data = dict(row)
    cls = {'Elektronik': ElectronicAsset, 'Peralatan Laboratorium': LabEquipmentAsset,
           'Bahan Habis Pakai': ConsumableAsset}.get(data.get('kind'), Asset)
    if cls is Asset: raise InvalidAssetError('Jenis aset pada database tidak dikenal.')
    return cls(code=data['code'], kind=data['kind'], name=data['name'], quantity=data['quantity'],
               unit=data['unit'], purchase_date=data['purchase_date'], price=data['price'],
               condition=data['condition'], location=data['location'], notes=data.get('notes',''),
               useful_life=data.get('useful_life',4), stock_in=data.get('stock_in',0),
               stock_out=data.get('stock_out',0), asset_id=data.get('id'))
