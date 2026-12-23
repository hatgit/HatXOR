# Public proof interchange · review profile

See the [exact profile](exact/README.md) for the Python implementation accompanying Paper I v3.3, and the experimental [255-bit profile](exact255/README.md) of Paper I v3.9. This page covers the original Paper I v3 scalar profiles. Use the [v7 entropy specification](v7/README.md) for mnemonic records. Consult Appendix A and verifier/check.py for the scalar records. The profile preserves the existing identifiers. It does not specify production custody, private share transport or a wallet format.

## What the holder and reviewer check

The public inputs are a secp256k1 point Q, commitments CK and CX, and a context. The relation takes two 256-bit words, forms their bitwise XOR, and reduces that integer modulo the group order. Their Pedersen commitments are computed in the scalar field. Receipt checks need each holder's private word and corresponding blinding scalar. Those values are absent from the public proof.

Obtain the intended public point and context independently before claiming a match. A proof file carries its own public point. Verifying the file by itself cannot authenticate a requested wallet, address, route owner or storage location. Commitments bind residues. Paper I v3 gives a separate actual-pair rehearsal policy. The public proof and private residue checks alone cannot certify the exact stored bytes.

**Exact-word window.** A stored word k below 2^256 − n has a second 256-bit witness, k + n, with the same residue. A dishonest dealer can prove with k + n and hand the holder k, so the public proof and the residue check both pass while the pair fails to recover the key. A holder who also requires 2^256 − n ≤ k < n removes that second witness, because k − n is negative and k + n is at least 2^256. Under the binding and extraction assumptions of Paper I, two such checks against one authenticated record fix both witness words. An honest dealer draws shares from [1, n), and a share falls below the window with probability about 2^−127.7, so redrawing costs nothing in practice. Use `python3 -B -m verifier.legacy_holder` for this check on synthetic records, and see `tests/legacy_window.py` for a forged record that it rejects.

## File profile

The research tools accept a UTF-8 JSON object, at most 2,000,000 bytes, with unique field names. The limit is local resource policy. No whitespace, key order or formatting convention is required for the JSON itself. Use the fixtures for canonical examples.

| Field | Representation |
|---|---|
| system | sigma-v2 or bulletproofs-v1 |
| curve | secp256k1 |
| ctx | UTF-8 label up to 255 bytes, typically route 1. Transcript length is one byte. |
| Q, CK, CX | 33-byte compressed SEC1 points as 66 hex digits |
| Scalars | Unsigned 32-byte big-endian field elements as 64 hex digits, below the group order |
| address, statement, about, bytes, H, generators, challenge | Optional descriptive metadata, never trusted as proof inputs. Parameters are fixed by the profile. |

### sigma-v2

Fields e, zf and zq are scalars. The bits array has 256 entries from least to most significant. Each entry contains points Ck, Cx, Cp and an or array of four records in the order k, x, p, s. Each record has scalar fields e0, z0, z1. The verifier reconstructs first messages. See the sigma transcript in Appendix A. Payload size is 32 + 256 × (3 × 33 + 12 × 32) + 64 = 123,744 bytes.

### bulletproofs-v1

Aq, AI, AO and S are points. T has five points in order 1, 3, 4, 5, 6. L and R have ten points each, paired by round. Scalars are taux, mu, that, a, b, zq. After the version and context, the transcript consumes CK, CX, Q, Aq, AI, AO, S. Challenge labels are y, z, x, w, ipa for each round and q at the end. Appendix A gives the absorption stages and tags. Payload size is 29 × 33 + 6 × 32 = 1,149 bytes.

### Separate demonstration bundle

The file named xor_share_bundle_… contains salted hash commitments, public share points and individual knowledge demonstrations. It exposes different information. It is neither of the public proof formats. The Verify workspace intentionally refuses it.

## Checking results

The Python command returns success only after the selected verifier completes. Its status includes the checked public point and context. Unexpected Python exceptions are test failures. Frozen invalid records must take the explicit rejection path. The browser uses the same verification routines as the interactive demonstration and is not the independent implementation. See tests/ for observed output and benchmarks/ for transport sizes.
