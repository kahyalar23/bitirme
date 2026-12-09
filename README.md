# Bitirme projesi — A1 dispozisyon ön çalışması

`teslim/` altında düzenlenebilir bir boş A1 DWG şablonu, sekiz A1 DWG **ön inceleme şeması** ve yardımcı önizleme PDF'i bulunur. Dosyalar tamamlanmış bir statik/imalat projesi değildir. Özellikle kaynak paftalardaki **+100.300 taban plakası üstü/altı çelişkisi** ve aktarılmayan eleman/bağlantılar için [teslim/OKU_ONCE.md](teslim/OKU_ONCE.md) okunmalıdır.

## Tekrar üretme ve teknik kontroller

Python 3.10+ ile:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python scripts/pafta_uret.py
python scripts/dwg_dogrula.py
```

İsteğe bağlı önizleme için ayrıca LibreDWG `dwg2dxf` gerekir:

```bash
python scripts/onizleme_uret.py /path/to/dwg2dxf
```

Testler biçimsel ve seçili geometrik kontrollerdir; yapısal doğrulamanın yerini tutmaz. Kullanıcının kaynak PDF'leri depoya eklenmemiştir.
