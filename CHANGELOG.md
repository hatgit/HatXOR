# Changelog

## Paper I 3.9.1 · 23 December 2026

- Editorial revision; no claim or protocol changes. The 255-bit section (Section 6; Section 10.2 in the extended version) no longer says there is no browser implementation. It now notes the browser port in HatXOR 7.8.0, which accepts the Python reference's proofs and receipts, and vice versa. Links between the two papers point to 3.9.1. HatXOR 7.8.0 still links to 3.9, which stays in `paper/`.

## HatXOR 7.8.0 · 22 December 2026

- The Classic lab adds a fourth proof system, **Exact words · 255-bit · experimental** (profile `vxs-bp-exact255-1`, Paper I v3.9, Section 6). Both shares are nonzero 255-bit words, so K ⊕ X < 2^255 < n with no range block: 768 active gates padded to 1,024, 1,149-byte proofs. **Exact words** stays the default.
- Nothing changes silently. For shares drawn for a full-width profile, the proof panel offers **Split again with 255-bit shares**. For a key of 2^255 or more it offers **New key below 2^255** or **Use n − P** (same x-coordinate, public key −Q, recovered as n − (K ⊕ X)). With the profile selected, new demo keys are uniform on [1, (n−1)/2], and extra routes, changed copies and the secrecy example stay within 255-bit words. The Studio lists the profile too.
- Holder checks for this profile accept only words in [1, 2^255). Export, import and the map kit accept `vxs-bp-exact255-1` records.
- `verifier/check.py` verifies `vxs-bp-exact255-1` as well as `vxs-bp-exact-1`. `app/v7_8/exact255-test.cjs` checks the browser port against the Python reference in both directions, including negated-key holder checks and the lab's choices.
- The lab's paper panel and links point to Paper I v3.9. Mnemonic proofs and HatXOR Verify 7.7 are unchanged.
- In the proof panel, Verify, the two demos and Export are greyed out until a proof exists, with a line saying to build it first. They previously looked enabled and did nothing when clicked. A repeat Verify now shows how many times the proof has been checked. This applies to every proof system.

## Paper I 3.9 · 22 December 2026

- New section: a 255-bit variant for scalar shares, suggested by poncho on Cryptography Stack Exchange. Both shares are 255-bit words, so their XOR is below n and the residue gap cannot occur. The canonical-range block becomes three nonzero gates: 768 active gates instead of 1,542, a padded circuit of 1,024 instead of 2,048, 1,149-byte proofs instead of 1,215, and roughly half the proving and verification time. Its knowledge error is below (h+1)·2^-243.6.
- New keys are sampled from [1, (n−1)/2] and recovered by plain XOR. A short lemma shows this costs at most one extra attacker run, and the negation map already makes it free against Pollard rho. Existing keys are normalised to min(P, n−P) and recovered with a sign step from Q. Existing 256-bit XOR shares still need the full-width construction.
- A table compares additive shares, 255-bit XOR and the 256-bit exact construction: recovery operation, which existing material each accepts, gates, bytes and measured times.
- Reference code: `verifier/exact255.py` and `verifier/prove_exact255.py` (profile `vxs-bp-exact255-1`, not wired into the app or `check.py`), with tests in `tests/exact255_profile.py`, a benchmark in `tests/bench_exact255.py` and a specification in `specification/exact255/`.
- The Aardal et al. reference now names the full version (ePrint 2024/311), where Appendix H appears. 3.9 replaces 3.8.2 in `paper/`; 3.8.2 stays at the `paper-v3.8.2` tag. The app is unchanged.

## Paper I 3.8.2 · 22 December 2026

- Theorem 9 (recovery soundness) now has a concrete bound, ε ≤ κ + Adv^gen(B), with no poly(λ) factor. The proof cites the published extractor analysis of Aardal et al. (CRYPTO 2024): Lemma H.5 for the success probability, checked round by round against the knowledge error of Corollary 8, and Lemma H.4 for keeping the holders' words as the extractor's auxiliary output for the same statement. It also cites Abe et al. Remark 2, which says the analysis carries over to their failure densities. A sentence gives the strict-time version, with advantage at least (ε−κ)/2.
- Main and extended versions both change; nothing else in the paper, app or protocol does. 3.8.2 replaces 3.8 in `paper/`; 3.8 stays at the `paper-v3.8` tag.

## Paper I 3.8 · 22 December 2026

- Paper I is retitled *Checks Pass, Recovery Fails: Recovery Soundness for Committed XOR Key Shares*. Versions up to 3.7.3 were titled *Verifiable XOR Key Splitting*; both new files say so.
- The main paper (`paper/vxs_paper_v3_8.*`) defines recovery soundness: a verified proof and both holder checks must imply that the stored words recombine to the key. It shows two attacks that pass every check yet fail recovery (an unspendable key, which also affects additive shares, and a residue gap specific to bitwise shares when the share domain is larger than the scalar field), and proves that the exact profile is recovery sound with a concrete knowledge error in the random-oracle model with uniform challenges. Appendices give the full extraction and simulation proofs.
- The extended version (`paper/vxs_paper_v3_8_extended.*`) contains the main paper's results together with all material from 3.7.3.
- 3.8 replaces 3.7.3 in `paper/`. The app and protocol are unchanged.

## Paper I 3.7.3 · 22 December 2026

- Typesetting fixes only. Klooß now renders correctly in Section 3 and the bibliography, and the blinding of S in the exact-profile prover is written θ so that ρ keeps a single meaning. 3.7.3 replaces 3.7.2 in `paper/`.

## Paper I 3.7.2 · 22 December 2026

- Layout and placement fixes; no claim, protocol or app changes. Quantum scope is now its own subsection (8.3) covering every profile, and adds that research-2 hiding against Grover search costs about 2^64 for 12 words, the same search that applies to a wallet's public key. Section 7 now says the exact profile is the only compressed *scalar* construction analysed. The witness-sharing and approach tables are numbered (Tables 1 and 3), captioned and set ragged-right. 3.7.1 is replaced by 3.7.2 in `paper/`.

## Paper I 3.7.1 · 22 December 2026

- Editorial revision; the protocol and the app are unchanged. The oracle query count is now written h (Q is the public key) and the extraction-tree leaf count $L_{tree}$ (K is a share), so the bound reads below (h+1)·2^-242.6. A sentence notes that failure density is normalised by the full challenge space, as in Definition 11 of Abe et al. A 512-bit challenge reduction is described as reducing the sampler term, not removing it. The mnemonic discussion again explains why the additive check for scalar shares does not carry over to entropy shares, without a cost claim. The 7.7.0 app still links to 3.7, which stays in `paper/`.

## 7.7.0 · 22 December 2026

- Holders check a mnemonic card with the words alone. New proofs use profile research-2, which derives each share opening from the whole share, the enrollment ID, route and role. There is no private check file in cards, packages or QR transfer. See [specification/v7_7](specification/v7_7/README.md).
- Proofs from 7.6.0 still verify in the app, in HatXOR Verify 7.7 and in the Python reader `app/v7_7/verify.py`. Their holder check still uses the old private check file.
- The owner package lists the enrollment ID and route and states that it contains no mnemonic.
- Derived openings give up perfect hiding: the public proof allows a test of a guess for a whole share, at the cost of its full entropy. Paper I 3.7 explains the trade-off, including partial leakage of both shares.
- Paper I v3.7 adds a concrete Fiat–Shamir knowledge error for the exact profile, covers the mnemonic profile and relates both to the witness-sharing framework of Abe et al. The Classic lab's proof profiles are unchanged.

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
