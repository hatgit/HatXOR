# Changelog

## 7.6.0 · 21 December 2026

- Recover adds a witness view. It hides the words and lists only results the app already tracks: public proof, enrollment ID, route, each holder check, the recovery rehearsal and the address match. It says when the expected address was autofilled from the demo.
- The Classic lab defaults to the Exact profile (`vxs-bp-exact-1`) and lists it first. The original Bulletproofs format is labelled legacy. One line notes that additive sharing is simpler for open raw-key formats, and the lab's additive demo now says what its public check discloses.
- Paper I v3.6.2 replaces v3.5.2 as the current draft, with a compiled PDF. It states that the reason for XOR is the recombination format, scopes the mnemonic circuit and acknowledges a Cryptography Stack Exchange comment. Protocols and security arguments are unchanged.
- Proof formats, downloads and the standalone verifier are unchanged. The build chain includes an unpublished intermediate, 7.5.2.

## 7.5.1 · 20 December 2026

First public release.

- Self-contained offline app (`hatxor_v7_5_1.html`) and standalone verifier (`hatxor_verify_v7_5.html`).
- Bitcoin key splitting with three proof profiles (Sigma, Bulletproofs and the exact-word profile `vxs-bp-exact-1`), private holder checks and recovery rehearsal.
- 12- and 24-word mnemonic splitting with committed entropy proofs, holder packages and QR transfer of public proofs and private check files.
- Paper I research draft v3.5.2 (LaTeX source and Overleaf ZIP), CC BY 4.0.
- Python standard-library verifiers, test vectors and a reproducible build from `xor_key_share_map_v6_1.html`.
