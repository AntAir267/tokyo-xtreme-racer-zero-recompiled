#!/usr/bin/env python3
"""Minimal VU lower-op disassembler for reading TXR0's VU1 loops (integer, branch, load/store,
XGKICK/XTOP ops; float lower ops are shown by opcode). Upper ops show only their flag bits.
    vudis.py MICRO.BIN START END     (byte addresses, hex)"""
import struct, sys
BR = {0x20: 'B', 0x21: 'BAL', 0x24: 'JR', 0x25: 'JALR', 0x28: 'IBEQ', 0x29: 'IBNE', 0x2c: 'IBLTZ',
      0x2d: 'IBGTZ', 0x2e: 'IBLEZ', 0x2f: 'IBGEZ'}
def s11(x): return x - 0x800 if x & 0x400 else x
def s15(x): return x - 0x8000 if x & 0x4000 else x
def lower(lo, pc):
    op = lo >> 25; it = (lo >> 16) & 31; is_ = (lo >> 11) & 31; imm11 = s11(lo & 0x7ff)
    dest = ''.join(c for b, c in zip((24, 23, 22, 21), 'xyzw') if lo >> b & 1)
    if op in BR:
        tgt = (pc + 8 + imm11 * 8) & 0x3fff
        if op in (0x24, 0x25): return '%s vi%d' % (BR[op], is_)
        if op in (0x28, 0x29): return '%s vi%d, vi%d, %04x' % (BR[op], it, is_, tgt)
        if op == 0x21: return 'BAL vi%d, %04x' % (it, tgt)
        if op == 0x20: return 'B %04x' % tgt
        return '%s vi%d, %04x' % (BR[op], is_, tgt)
    if op == 0x00: return 'LQ.%s vf%d, %d(vi%d)' % (dest, it, imm11, is_)
    if op == 0x01: return 'SQ.%s vf%d, %d(vi%d)' % (dest, is_, imm11, it)
    if op == 0x04: return 'ILW.%s vi%d, %d(vi%d)' % (dest, it, imm11, is_)
    if op == 0x05: return 'ISW.%s vi%d, %d(vi%d)' % (dest, it, imm11, is_)
    if op == 0x08: return 'IADDIU vi%d, vi%d, %d' % (it, is_, ((lo >> 10) & 0x7800) | (lo & 0x7ff))
    if op == 0x09: return 'ISUBIU vi%d, vi%d, %d' % (it, is_, ((lo >> 10) & 0x7800) | (lo & 0x7ff))
    if op == 0x11: return 'FCSET %06x' % (lo & 0xffffff)
    if op == 0x10: return 'FCEQ %06x' % (lo & 0xffffff)
    if op == 0x12: return 'FCAND %06x' % (lo & 0xffffff)
    if op == 0x13: return 'FCOR %06x' % (lo & 0xffffff)
    if op == 0x14: return 'FSEQ vi%d, %03x' % (it, ((lo >> 10) & 0x800) | (lo & 0x7ff))
    if op == 0x15: return 'FSSET %03x' % (((lo >> 10) & 0x800) | (lo & 0x7ff))
    if op == 0x16: return 'FSAND vi%d, %03x' % (it, ((lo >> 10) & 0x800) | (lo & 0x7ff))
    if op == 0x17: return 'FSOR vi%d, %03x' % (it, ((lo >> 10) & 0x800) | (lo & 0x7ff))
    if op == 0x18: return 'FMEQ vi%d, vi%d' % (it, is_)
    if op == 0x1a: return 'FMAND vi%d, vi%d' % (it, is_)
    if op == 0x1b: return 'FMOR vi%d, vi%d' % (it, is_)
    if op == 0x1c: return 'FCGET vi%d' % it
    if op == 0x40:
        f = lo & 0x3f; id_ = (lo >> 6) & 31
        if f == 0x30: return 'IADD vi%d, vi%d, vi%d' % (id_, is_, it)
        if f == 0x31: return 'ISUB vi%d, vi%d, vi%d' % (id_, is_, it)
        if f == 0x32: return 'IADDI vi%d, vi%d, %d' % (it, is_, (id_ - 32 if id_ & 16 else id_))
        if f == 0x34: return 'IAND vi%d, vi%d, vi%d' % (id_, is_, it)
        if f == 0x35: return 'IOR vi%d, vi%d, vi%d' % (id_, is_, it)
        if f >= 0x3c:
            f2 = ((lo & 0x7c0) >> 4) | (lo & 3)
            names = {0x30: 'MOVE', 0x31: 'MR32', 0x34: 'LQI', 0x35: 'SQI', 0x36: 'LQD', 0x37: 'SQD', 0x38: 'DIV',
                     0x39: 'SQRT', 0x3a: 'RSQRT', 0x3b: 'WAITQ', 0x3c: 'MTIR', 0x3d: 'MFIR', 0x3e: 'ILWR', 0x3f: 'ISWR',
                     0x40: 'RNEXT', 0x41: 'RGET', 0x42: 'RINIT', 0x43: 'RXOR', 0x64: 'MFP', 0x68: 'XTOP', 0x69: 'XITOP',
                     0x6c: 'XGKICK', 0x7b: 'WAITP', 0x2b: 'NOP?'}
            n = names.get(f2, 'L%02x' % f2)
            if n in ('XTOP', 'XITOP'): return '%s vi%d' % (n, it)
            if n == 'XGKICK': return 'XGKICK vi%d' % is_
            if n in ('ILWR', 'ISWR'): return '%s.%s vi%d, (vi%d)' % (n, dest, it, is_)
            if n in ('LQI', 'LQD'): return '%s.%s vf%d, (vi%d)' % (n, dest, it, is_)
            if n in ('SQI', 'SQD'): return '%s.%s vf%d, (vi%d)' % (n, dest, is_, it)
            if n == 'MTIR': return 'MTIR vi%d, vf%d' % (it, is_)
            if n == 'MFIR': return 'MFIR vf%d, vi%d' % (it, is_)
            return n
        return 'L40/%02x' % f
    return 'op%02x %08x' % (op, lo)
def main():
    b = open(sys.argv[1], 'rb').read()
    s, e = int(sys.argv[2], 16), int(sys.argv[3], 16)
    for pc in range(s, e, 8):
        lo, hi = struct.unpack_from('<II', b, pc)
        flags = ''.join(c for bit, c in ((30, 'E'), (31, 'I'), (29, 'M'), (28, 'D'), (27, 'T')) if hi >> bit & 1)
        lw = ('LOI %08x' % lo) if hi >> 31 & 1 else lower(lo, pc)
        print('%04x  %-2s %08x  %s' % (pc, flags, hi, lw))
main()
