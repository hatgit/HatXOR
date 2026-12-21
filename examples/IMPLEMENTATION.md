# Implementing a review of an XOR backup

## A question a public record can answer

A reviewer has an approved compressed public key Q, a route label and a public proof. Does this proof meet the specified XOR relation for that target? The prototype answers that narrow question under the draft's assumptions. It does not test the presence of either custodian, exercise signing authority or validate the contents of a safe.

These four pilots illustrate potential uses. No deployment or endorsement by a wallet provider, custodian or exchange is claimed. Use synthetic material throughout.

## Know what belongs where

| Material | Who needs it | Handling |
|---|---|---|
| Original private scalar P, hex or WIF | Original signer or dealer during setup | Secret. A WIF is a written form of a private key. Do not send it to a reviewer. |
| Seed words, passphrase and extended private key | Outside this check | Secret. Never enter them into this demo. |
| K and its random opening rK | First holder | Private. Keep apart from X. |
| X and its random opening rX | Second holder | Private. Keep apart from K. |
| Original compressed public key Q and route | Reviewer and holders | Public verification inputs. Obtain the intended values through a trusted process. |
| Public proof and commitments | Reviewer | Public record. It can link a public key, address and route. Keep identifying information out of labels. |
| Demo bundle | Educational investigator | Exposes extra share public points. The public proof checker does not take this file. |
| xpub, addresses, screenshots and map coordinates | Outside this check | Avoid circulating these. An xpub can expose many addresses. Map positions can describe secrets. |

## Individual rehearsal

**Problem.** A copy of one part of a single-key archive was transcribed. Its holder wants to check it without collecting the other part.

**Try it.** Open Split, create a demo pair and build its proof. Introduce the simulated copying error. Only the private X result should report a mismatch. Restore X and confirm both checks pass again.

**Decision.** A mismatch warrants a separate review of the local copy. Do not mark a backup available based solely on the public record. The hosted roles in this exercise are simulated together. The app never distributes holder packages.

## Wallet integration pilot

**Problem.** A wallet that already requires binary XOR for one private scalar wants to let an operator check the intended target while each holder privately confirms a receipt.

**Boundary.** The device would display the approved compressed Q and a human-readable route. A separate verifier would receive public proof JSON. Each custodian would check their word and opening within their own trusted environment. A device interface should report the three outcomes independently and must never ask the reviewer for a secret.

**Test.** Use the same proof against two synthetic targets. A matching public record can be marked consistent only for its own target. Record local confirmation separately. If the format is flexible, compare additive splitting before committing to the extra proof complexity.

**Limits.** [BIP 32](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki) extended keys include a chain code. [BIP 39](https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki) specifies a different seed-derivation problem. [COLDCARD Seed XOR](https://coldcard.com/docs/seedxor/) applies to seed words. This prototype cannot certify recovery of an entire wallet or validate a mnemonic backup.

## Exchange or custody audit pilot

**Problem.** A scheduled rehearsal requests evidence for one recovery route of a test signing key. An otherwise valid record arrives from a different route.

**Boundary.** The expected target, route, policy version and inventory identifier belong in an authenticated approval system. Treat the public proof as a separate input. The demo inventory has no authentication and represents example data only. A record digest can identify which bytes were reviewed. It is not an identity check. Record the review date and policy version outside the proof. No freshness guarantee follows from a matching label.

**Test.** In Use cases → Exchanges, load the route mismatch. Check with route 2 expected and compare the outcome for route 1. In Split, create two routes and use Prove all routes. Inspect both with the selector in Verify. Removing a displayed route cannot invalidate previously distributed material.

**Decision.** Keep a mismatched submission out of the approved queue. A matching submission supports a narrow consistency result. Independently track holder confirmations and rehearsal outcomes. It is unsuitable as evidence of funds, reserves, liabilities or control. Encrypted escrow, as described in [Unbound’s wallet library](https://github.com/unboundsecurity/blockchain-crypto-mpc/blob/master/docs/Unbound_Cryptocurrency_Wallet_Library_White_Paper.md), addresses a related problem with a different recovery credential.

## Developer integration pilot

From the package root run the standard-library example.

~~~sh
python3 -B examples/review_backup.py
~~~

The example reads examples/test_inventory.json separately from the untrusted fixture. In a real design the origin of that inventory must be authenticated. Both inputs here ship together for reproducibility.

| Fixture and expectation | Expected public_review |
|---|---|
| bp.json, matching inventory | accepted |
| Same file, route 2 expected | unexpected_route |
| Same file, different public key expected | unexpected_key |
| bp_neg_zq.json, matching inventory | rejected |

The checker returns an early mismatch when the record identifies a different target. It makes no judgement on that record’s cryptographic validity in that branch. Every output marks holder checks unobserved and recovery untested. The example logs no secret values and never contacts a network. See [sample output](../tests/review-example.jsonl) and [the record profile](../specification/README.md).

## Before considering deployment

The browser arithmetic is educational. The storage format, canonical representation of words versus field residues, proof composition, privacy model, entropy source, delivery and deletion procedures need independent review. Use a separate signing protocol if the complete key must never be reconstructed. For wallet terminology consult [Bitcoin’s developer guide](https://developer.bitcoin.org/devguide/wallets.html) and [wallet security guidance](https://bitcoin.org/en/secure-your-wallet).
