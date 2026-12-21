# Exact scalar receipts for Paper I v3.4

The Python reference implements `vxs-bp-exact-1`. It is a research prototype with variable-time arithmetic. Use disposable examples only. HatXOR 7.2.1 also implements the profile in the browser, in [app/v7_2_1/exact.js](../../app/v7_2_1/exact.js), as the Classic lab's **Exact words** proof system. Never submit private holder files to a public verifier.

## Reproduce the example

Run from the repository root with Python 3.10 or newer. The reference uses the standard library.

~~~sh
python3 -B verifier/check.py specification/exact/public.json --context 'disposable route 1' --key 0213e0a58a2c79ef8ef3569473f986606d7fa107c5d5705879a748e8fcca7da8ec
python3 -B tests/exact_profile.py
python3 -B tests/paper_v3_4.py
node app/v7_2_1/exact-test.cjs
~~~

The published key and context are test expectations. A reviewer in a real ceremony would need independently authenticated references. To generate a fresh synthetic example and rehearse both local checks in memory, run `python3 -B -m verifier.prove_exact`. Only public JSON goes to standard output. The program never writes a private file. It draws from `secrets.randbelow` and does not accept external key material.

## Relation and limits

The public inputs are a compressed secp256k1 public key Q, two Pedersen commitments and a context. The proof concerns two 256-bit words K and X with K, X and K XOR X all in [1, n). Their unreduced XOR times G must equal Q. A separate terminal Schnorr equation binds knowledge of the scalar to the complete prefix. The profile does not derive a wallet address or prove delivery, secure erasure, randomness or continued availability.

A private receipt consists of the canonical record hash, role K or X, fixed-width word and opening. The reference checks the authenticated record, expected Q, context, role and scalar ranges before accepting the opening. The role and record hash stop a receipt from silently being applied to another issuance. Both copies still need operational recovery testing.

| Quantity | Exact profile |
|---|---:|
| Boolean gates for K and X | 512 |
| AND gates for XOR | 256 |
| Extra products per range check | 258 |
| Active products | 1,542 |
| Padded dimension | 2,048 |
| Ordered linear rows | 3,093 |
| Folding rounds | 11 |
| Binary proof payload | 1,215 bytes |

The payload excludes the public inputs, circuit digest and JSON framing. The [canonical manifest](circuit.json) is a reproducibility artifact. The verifier rebuilds it from its local profile. Integer coefficients require arbitrary precision. The bytes are compact ASCII JSON with sorted object keys and no trailing newline. SHA-256 gives `51d9eaf76221ad2ec505398658b26a02e5669f7135a38b0fc79368eb9a751d6f`.

The paper specifies the exact transcript in Appendix A. Every round hashes the manifest digest, context, public points, prior messages and prior challenge scalars under a distinct tag. The final challenge includes both final inner-product scalars. A different circuit must use a separate reviewed profile. The older `bulletproofs-v1` record cannot be upgraded by relabeling it.

## Review status

The exact [prover](../../verifier/prove_exact.py) and [verifier](../../verifier/exact.py) share arithmetic and circuit code. The browser port was written from the Python reference. It rebuilds the same manifest bytes, and each implementation accepts the other's proofs and receipts. Functional agreement is not independent validation. Section 8 of Paper I v3.4 presents a new ideal-model security argument for expert review. It requires computational independence of the full generator list, a fixed circuit and classical programmable random oracles. Its replay tree is too large for a useful concrete security estimate. The older compressed transcript retains a conditional claim. No deployment or custody recommendation follows from this draft.
