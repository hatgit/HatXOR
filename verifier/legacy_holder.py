"""Exact-word holder check for the legacy sigma-v2 and bulletproofs-v1 records.

Research code for synthetic inputs only. Run privately, never on a shared machine.

The legacy proofs bind each 256-bit witness word only modulo the group order n.
For a stored word below 2**256 - n, the integer word + n is a second 256-bit
witness with the same residue, so an ordinary opening check cannot tell which
bits the proof used. Requiring the stored word to lie in [2**256 - n, n) leaves
exactly one 256-bit integer with that residue, because word - n < 0 and
word + n >= 2**256. Under the binding and extraction assumptions of Paper I,
two such checks against one authenticated record fix both witness words.

An honest dealer draws shares uniformly from [1, n). A share falls below the
window with probability about 2**-127.7, so the dealer can simply redraw.

Usage, from the repository root:
    python3 -B -m verifier.legacy_holder PUBLIC.json PRIVATE.json --key Q --context ROUTE

PRIVATE.json is {"role": "K" or "X", "word": 64 hex digits, "opening": 64 hex digits}.
Keep it with its holder. Never pass a word or opening on the command line.
"""
import argparse
import json
import re
import sys

from .check import G, H, n, InvalidProof, dec, jeq, jadd, mul, read_proof, require, unique_fields, verify

WINDOW_LOW = (1 << 256) - n
LEGACY = ('sigma-v2', 'bulletproofs-v1')


def word_value(text, name):
    require(isinstance(text, str) and re.fullmatch(r'[0-9a-f]{64}', text), 'invalid ' + name + ' encoding')
    return int(text, 16)


def in_window(word):
    """True when the stored word is the only 256-bit integer with its residue."""
    return WINDOW_LOW <= word < n


def check_holder(record, role, word_hex, opening_hex, key, context):
    """Accept only if the record verifies for the trusted key and context and the
    stored word is in the exact window and opens the holder's commitment."""
    require(key and context is not None, 'independent key and context required')
    require(isinstance(record, dict) and record.get('system') in LEGACY, 'expected a legacy scalar record')
    require(role in ('K', 'X'), 'role must be K or X')
    verify(record, key, context)
    word = word_value(word_hex, 'word')
    opening = word_value(opening_hex, 'opening')
    require(opening < n, 'opening outside field')
    require(in_window(word), 'stored word is below 2^256 - n or not below n: '
            'this check cannot identify the exact witness word. Rehearse recovery instead.')
    commitment = dec(record['C' + role])
    require(jeq(commitment, jadd(mul(word, G), mul(opening, H))), 'word and opening do not open C_' + role)


def main():
    ap = argparse.ArgumentParser(description='Private exact-word holder check for legacy scalar records.')
    ap.add_argument('public')
    ap.add_argument('private')
    ap.add_argument('--key', required=True, help='independently known compressed public key')
    ap.add_argument('--context', required=True, help='independently known route label')
    args = ap.parse_args()
    try:
        record = read_proof(args.public)
        with open(args.private, 'rb') as fh:
            raw = fh.read(4097)
        require(len(raw) <= 4096, 'private file too large')
        secret = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_fields)
        require(isinstance(secret, dict) and set(secret) == {'role', 'word', 'opening'}, 'private file fields')
        check_holder(record, secret['role'], secret['word'], secret['opening'], args.key, args.context)
    except (OSError, KeyError, ValueError, RecursionError) as exc:
        sys.exit('REJECT ' + str(exc))
    print('ACCEPT exact holder check for share', secret['role'])
    print('The other holder and recovery were not checked.')


if __name__ == '__main__':
    main()
