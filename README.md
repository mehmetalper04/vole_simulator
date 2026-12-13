# Vole Makinesi Simülatörü

BIL101 Bilgisayar Mühendisliğine Giriş dönem projesi: Brookshear,
*Computer Science: An Overview* (12. baskı, Ek C) bölümündeki makine
dili için bir simülatör. 1-5 arası komut kodlarına ek olarak D
(dolaylı yükle), E (dolaylı kaydet) ve F (çıktı) komutları uygulanır.

## Kullanım

    python vole.py program.txt [--trace] [--start XY]

Program 00 adresinden başlar; `--start XY` ile başka bir adresten
başlatılabilir. `--trace` her adımı adım numaralı, PC, IR, ters
çevirilmiş komut ve etkinin olduğu bir tablo basar.

## Program dosyası

Her satır `ADRES: DEĞER ; açıklama` biçimindedir. 4 onaltılık
basamaklı değer iki hücreyi (bir komutu), 2 basamaklı değer bir
hücreyi doldurur.

## Komutlar

1 LOAD, 2 LOAD (sabit), 3 STORE, 4 MOVE, 5 ADD, 6 FADD, 7 OR,
8 AND, 9 XOR, A ROT, B JUMP, C HALT, D LOAD [R], E STORE [R],
F OUT (hex / signed / char / float)

## Modüller

- `memory.py` — bellek, yükleyici, dosya okuma ve hata mesajları
- `cpu.py` — yazmaçlar, getir-çöz-yürüt döngüsü, komutlar, ters çevirici
- `float8.py` — 8 bitlik kayan nokta kodlaması ve aritmetiği
- `vole.py` — komut satırı, son durum çıktısı
- `tests/` — elle hesaplanmış beklenen sonuçlarla test programları

## Testler

    python tests/run_tests.py

Her test programının adı ile aynı adda bir `.expected` dosyası
bulunur; runner ikisinin birebir eşitliğini karşılaştırır.
