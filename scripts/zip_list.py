"""vlc-rt: list the files of a zip from its last bytes only (a range download of the tail): reads the end of central
directory record and the central directory. Works when the whole central directory is inside the tail.

usage: python -I zip_list.py <tail file> <total zip size> <out list.tsv>
writes: name <tab> uncompressed size <tab> compressed size
"""
import struct
import sys

tail_path, total, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
data = open(tail_path, 'rb').read()
base = total - len(data)                       # file offset of data[0]
eocd = data.rfind(b'PK\x05\x06')
if eocd < 0:
    sys.exit('no end of central directory record in the tail')
(_, disk, cd_disk, n_disk, n_total, cd_size, cd_off, clen) = struct.unpack('<IHHHHIIH', data[eocd:eocd + 22])
if cd_off == 0xFFFFFFFF or n_total == 0xFFFF:
    sys.exit('zip64 archive: not handled')
if cd_off < base:
    sys.exit('central directory starts %d bytes before the tail: fetch more' % (base - cd_off))
p = cd_off - base
rows = []
for _ in range(n_total):
    sig, = struct.unpack('<I', data[p:p + 4])
    if sig != 0x02014b50:
        sys.exit('bad central directory entry at %d' % (base + p))
    (csize, usize, nlen, xlen, mlen) = struct.unpack('<IIHHH', data[p + 20:p + 34])
    name = data[p + 46:p + 46 + nlen].decode('utf-8', 'replace')
    rows.append((name, usize, csize))
    p += 46 + nlen + xlen + mlen
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write('%s\t%d\t%d\n' % r)
print('%d entries, central directory %d bytes -> %s' % (len(rows), cd_size, out))
