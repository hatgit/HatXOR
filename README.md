# HatXOR

HatXOR is an open-source research lab for XOR secret sharing, verifiable Bitcoin key backups and BIP-39 entropy splitting. It shows how two holders can each keep half of a secret, check their own half privately and let a reviewer check a public proof, without the halves ever being brought together.

The app is a single self-contained HTML file. It runs offline, makes no network requests and needs no installation.

**Try it online:** [hatxor.stevenhatzakis.com](https://hatxor.stevenhatzakis.com) serves the same two files as this release, byte for byte. You can also download them there and check their SHA-256.

**Watch the demo:** [`media/hatxor-demo.mp4`](media/hatxor-demo.mp4) is a 2 minute 19 second walkthrough with voiceover, covering the split wizard, the XOR maps and the standalone verifier.

> **Research demo only.** Use disposable examples. Never enter real wallet words or keys, and never send funds to an address the app shows. The software has not had an independent security audit. See [SECURITY.md](SECURITY.md).

## Use it

1. Download [`hatxor_v7_8.html`](hatxor_v7_8.html) and check its SHA-256 against [`SHA256SUMS-7.8.0.txt`](SHA256SUMS-7.8.0.txt):
   - macOS: `shasum -a 256 hatxor_v7_8.html`
   - Linux: `sha256sum hatxor_v7_8.html`
   - Windows (PowerShell): `Get-FileHash .\hatxor_v7_8.html -Algorithm SHA256`
2. Open the file in a current browser. Start on **Home**.

[`hatxor_verify_v7_7.html`](hatxor_verify_v7_7.html) is a smaller standalone verifier. It checks public proofs, and a holder checks a 7.7 card with the words alone. Proofs from 7.6 still verify, and their holder check also needs the old private check file.

## What it does

- **Explore:** interactive maps of XOR geometry, from four-bit examples to full 256-bit keys.
- **Experiment:** split a 12- or 24-word mnemonic into two cards, rehearse recovery and see how two valid-looking cards can still recover the wrong wallet.
- **Verify:** check a public proof that two committed shares XOR to the committed original, and let each holder check their own card against it privately.

### What verification does and does not show

For **Bitcoin key splits**, the public proof is checked against a known public key Q, so a reviewer learns that the committed shares recombine to the key behind Q.

For **mnemonic splits**, the public proof shows only that two committed entropy values XOR to a committed original E. It does not show which wallet E controls. Any two random cards XOR to *something*, so the proof detects inconsistency relative to an enrollment you have already authenticated, not a forged enrollment. Anchor the enrollment once with a recovery rehearsal against an independently saved address, keep its enrollment ID somewhere the dealer cannot change, and compare later records against it.

## Check the test vectors

The verifiers use only the Python standard library.

```sh
python3 -B tests/vectors.py          # Sigma and Bulletproofs fixtures, attacks and negative cases
python3 -B tests/exact_vectors.py    # Exact profile: generator digest, public fixture, 12 rejected variants
python3 -B tests/exact_profile.py    # Fresh Exact proofs and private receipt checks
python3 -B tests/exact_range.py      # Canonical word constraints and boundary cases
python3 -B tests/exact255_profile.py # Experimental 255-bit profile (Paper I v3.9, Section 6)
node app/v7_8/exact255-test.cjs      # Browser port of that profile against the Python reference (Node.js)
python3 -B tests/legacy_window.py    # Exact-word window check for the original formats
python3 -B verifier/check.py test_vectors/bp.json --context 'route 1'
python3 -B examples/review_backup.py # Reviewer example with an inventory file
```

Formats are described in [specification/](specification/README.md).

## Rebuild it from source

Each release is built by patching the previous one, starting from the frozen `xor_key_share_map_v6_1.html`. Every build step checks the SHA-256 of the file it patches.

```sh
python3 -B tests/public.py
```

This rebuilds v7 through 7.8.0 in a temporary folder, checks that both apps match `SHA256SUMS-7.8.0.txt` byte for byte, and runs the test vectors. It needs Python 3 only, and also runs the browser-port test when Node.js is installed.

`hosting/` contains the static site used for the online copy, with a strict Content-Security-Policy that blocks all network access.

## Paper

Paper I, *Checks Pass, Recovery Fails: Recovery Soundness for Committed XOR Key Shares* (v3.9.1), comes in two parts:

- the **main paper** ([PDF](paper/vxs_paper_v3_9_1.pdf), [TeX](paper/vxs_paper_v3_9_1.tex), [Overleaf ZIP](paper/vxs_overleaf_v3_9_1.zip)), with the definition of recovery soundness, the two attacks, the construction and its proofs;
- the **extended version** ([PDF](paper/vxs_paper_v3_9_1_extended.pdf), [TeX](paper/vxs_paper_v3_9_1_extended.tex), [Overleaf ZIP](paper/vxs_overleaf_v3_9_1_extended.zip)), which adds the sigma protocol, the mnemonic-entropy profile, several splits of one key, the witness-sharing view and the geometry of recovery pairs.

Each `.tex` file is self-contained; upload its ZIP to Overleaf and compile with pdfLaTeX. Versions up to 3.7.3 were titled *Verifiable XOR Key Splitting*. HatXOR 7.8.0 links to v3.9. Earlier drafts v3.7, v3.6.2 and v3.5.2, which the 7.7.0, 7.6.0 and 7.5.1 apps link to, stay in the same folder. The papers have not been peer reviewed.

## Licence

Code is released under the [Apache License 2.0](LICENSE). The paper is released under [CC BY 4.0](paper/LICENSE.md). Bundled third-party components are listed in [NOTICE](NOTICE).

## Citation

See [CITATION.cff](CITATION.cff). Author: Steven Hatzakis · https://www.stevenhatzakis.com
