#!/bin/sh
# Writes words.html (open it in a browser) and four stills.
cd "$(dirname "$0")" && python3 words.py --words "ANALISIS|FAKTOR-FAKTOR|YANG MEMENGARUHI|VOLUME PENJUALAN|MINUMAN DINGIN|PADA PEDAGANG KAKI LIMA" \
  --times 0.4,1.1,1.75,2.45,3.3,3.95 --knock 6.0:2 --still 0.6 --still 1.6 --still 4.9 --still 6.2 "$@"
