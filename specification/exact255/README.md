# Experimental 255-bit scalar receipts for Paper I v3.9

The Python reference implements `vxs-bp-exact255-1`, an experimental variant of [`vxs-bp-exact-1`](../exact/README.md). It is a research prototype with variable-time arithmetic. Use disposable examples only. It is not part of the app, and `verifier/check.py` does not dispatch to it.

The idea comes from poncho's answer on Cryptography Stack Exchange: if both shares are 255-bit words, their XOR is below 2^255 < n. Then the congruence a holder checks through a Pedersen opening is equality of words, and the residue gap of Paper I cannot occur.

## Reproduce

Run from the repository root with Python 3.10 or newer, using only the standard library.

~~~sh
python3 -B tests/exact255_profile.py
python3 -B tests/bench_exact255.py 5
python3 -B -m verifier.prove_exact255 > /tmp/record.json
~~~

The benchmark rewrites [benchmark.json](benchmark.json). The demo prints only the public record and checks both receipts in memory. [public.json](public.json) is a fixture for the context `disposable route 1`.

## Relation

The public inputs and transcript are those of the exact profile, with a different circuit digest and tag prefix. The proof concerns two words K and X in [1, 2^255) with K XOR X nonzero. Their XOR times G must equal Q, and a terminal Schnorr equation proves knowledge of log_G Q. K XOR X is automatically below 2^255 < n, so the exact profile's canonical-range block (258 products per word) is replaced by one nonzero gate per word.

A holder accepts a receipt only if the word is in [1, 2^255) and opens the commitment for its role. A word that is congruent to the extracted witness and below n is equal to it, so the holder holds exactly the proved word.

| Quantity | Exact | 255-bit |
|---|---:|---:|
| Boolean gates for K and X | 512 | 510 |
| AND gates for XOR | 256 | 255 |
| Range or nonzero products | 774 | 3 |
| Active products | 1,542 | 768 |
| Padded dimension N | 2,048 | 1,024 |
| Ordered linear rows m | 3,093 | 1,539 |
| Folding rounds | 11 | 10 |
| Binary proof payload | 1,215 bytes | 1,149 bytes |
| Extraction tree, 28N³(m+1) | ≈ 2^49.4 | ≈ 2^45.4 |
| Knowledge error | 2(h+1)·5,214/(n−1) | 2(h+1)·2,630/(n−1) |

The [canonical manifest](circuit.json) has SHA-256 `b89bd727342de6c0c98d4df62353464356a7c2d69e80c1a19d41442aa59a2354`.

## Keys and recovery

- **New keys.** Sample P uniformly from [1, (n−1)/2] and split it into two 255-bit words. Recovery is K XOR X, unchanged.
- **Existing keys.** Replace P by P′ = min(P, n−P) < 2^255 and prove for P′G, which is Q or −Q. Holders pass `allow_negated=True`, which accepts a record for −Q against the reference key Q. Recovery computes K XOR X and negates it modulo n if its multiple of G is −Q. This needs Q or an address at recovery time, and recovery is no longer pure XOR.
- **Existing 256-bit XOR shares** cannot be checked by this profile. They need the exact profile.

Restricting new keys to [1, (n−1)/2] does not weaken them. Every point Q has exactly one of ±Q with a logarithm in that range, and the map P ↦ min(P, n−P) sends a uniform key to a uniform half-range key. So an algorithm that finds half-range logarithms finds every logarithm after at most two runs. Pollard's rho with the negation map, the standard attack, already treats P and −P as one point.

## Review status

The [prover](../../verifier/prove_exact255.py) and [verifier](../../verifier/exact255.py) reuse the exact profile's arithmetic and transcript code, with the circuit changed as described. No independent implementation exists. Timings in [benchmark.json](benchmark.json) are single-process Python on one machine and are only comparable with each other.
