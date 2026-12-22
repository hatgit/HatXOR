"""Reference derivation of v7.7 share openings (profile research-2).

Each opening is a function of the whole share and the public context, so a
holder's words alone reproduce their commitments. See
specification/v7_7/README.md. Disposable demo data only.
"""
import hashlib
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'verifier'))
from check import G, H, n, enc, jadd, mul, require

TAG = b'HatXOR/share-opening/1\x00'
WIDTHS = (128, 256)
ROLES = ('A', 'B')


def message(width, enrollment, route, role, index, share):
    require(width in WIDTHS, 'Unknown width')
    require(isinstance(enrollment, str) and len(enrollment) == 64 and enrollment == enrollment.lower()
            and all(c in '0123456789abcdef' for c in enrollment), 'Expected a 64-digit enrollment ID')
    require(type(route) is int and 1 <= route <= 8, 'Unknown route')
    require(role in ROLES, 'Unknown role')
    require(type(index) is int and 0 <= index < width // 128, 'Unknown limb')
    require(type(share) is int and 0 <= share < 1 << width, 'Share out of range')
    return (TAG + width.to_bytes(2, 'big') + bytes.fromhex(enrollment) + bytes([route])
            + role.encode() + bytes([index]) + share.to_bytes(width // 8, 'big'))


def openings(width, enrollment, route, role, share):
    """One scalar per 128-bit limb, low limb first. Every limb hashes the whole share."""
    out = []
    for i in range(width // 128):
        r = int.from_bytes(hashlib.sha512(message(width, enrollment, route, role, i, share)).digest(), 'big') % n
        require(r != 0, 'Zero opening')
        out.append(r)
    return out


def limbs(share, width):
    return [(share >> (128 * i)) & ((1 << 128) - 1) for i in range(width // 128)]


def commitments(width, enrollment, route, role, share):
    r = openings(width, enrollment, route, role, share)
    return [enc(jadd(mul(v, G), mul(k, H))).hex() for v, k in zip(limbs(share, width), r)]


def check_holder(C, width, enrollment, route, role, share):
    """True when the share reproduces its slice of C (A first, then B)."""
    D = width // 128
    start = 0 if role == 'A' else D
    return C[start:start + D] == commitments(width, enrollment, route, role, share)
