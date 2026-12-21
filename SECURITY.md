# Security

## Research-only use

HatXOR is a research and teaching tool. Use disposable synthetic data only.

- Do not enter existing wallet words, keys or passphrases.
- Do not send funds to any address the app generates.
- Do not rely on it to secure a real backup.

JavaScript BigInt arithmetic is not constant-time. Masking on screen affects visibility only. The app simulates every role in one browser tab and cannot guarantee that secrets are erased from memory, system snapshots, assistive technology or the clipboard. No independent security audit has been completed.

## What a successful check means

A public proof can be checked without secret data. An accepted record does not establish an address label, backup availability, entropy quality, ownership or that the dealer erased anything. For mnemonic splits, the public proof does not identify the wallet; see the README.

`verifier/check.py` reads Classic lab key records and `app/v7/verify.py` reads public mnemonic records. Both are experimental. Keep private check files with the matching holder and out of public reports.

## Reporting a vulnerability

Please report security problems privately using GitHub's **Report a vulnerability** button on the repository's Security tab. Include the HatXOR version, your browser and operating system, the steps to reproduce with synthetic inputs, and what you expected to happen.

Please do not open a public issue for an unfixed vulnerability.
