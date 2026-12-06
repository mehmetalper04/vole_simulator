# Vole Makinesi Simülatörü

BIL101 dönem projesi: Brookshear, *Computer Science: An Overview*
Ek C bölümündeki basit makine dili için bir Python simülatörü.

## Kullanım

    python vole.py program.txt [--trace] [--start XY]

## Modüller

- memory.py — bellek, yükleyici, dosya okuma
- cpu.py — yazmaçlar, komut döngüsü, komutlar
- float8.py — 8 bitlik kayan nokta
- vole.py — komut satırı, çıktı
- tests/ — test programları
