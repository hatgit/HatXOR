# XOR Lab v7 · Mnemonic entropy proof specification

Research profile, revision 1 · 19 December 2026 · Steven Hatzakis project

This document specifies the records written by XOR Lab v7. A public proof concerns three committed entropy strings. A private check connects one holder's card to its commitment. The wallet comparison is a separate local computation. Use disposable data only. No independent audit or production interoperability claim is made.

For the scalar scheme see Paper I and its [separate record format](../README.md). For a proposed wallet association see the design study. Neither extension changes the v7 file format.

## 1. Statement and profiles

Let `d` be the bit width, `D = d / 128`, and `n` the group order of [secp256k1, SEC 2, section 2.4.1](https://www.secg.org/sec2-v2.pdf). All words are unsigned, fixed width, including leading zeros. The inputs are the profile, a route number and ordered commitments `C`. The intended witness consists of d-bit A and B and one opening for each committed component. Define E = A ⊕ B bit by bit. For V in (A, B, E) and j from 0 to D−1, the verifier checks a proof of the equations

~~~text
v[j] = floor(V / 2^(128j)) mod 2^128
C[V,j] = v[j] G + r[V,j] H
C = [C[A,0], …, C[A,D−1], C[B,0], …, C[B,D−1], C[E,0], …, C[E,D−1]]
~~~

Each component is in [0, 2¹²⁸) by construction from 128 bits. The field equality for each component therefore represents the integer equality of that component. No full entropy word is reduced modulo n. Component order is **low first**. Bytes of the BIP39 entropy and serialized scalars are **big-endian**.

| Parameter | 12 English words | 24 English words |
|---|---|---|
| d / D | 128 / 1 | 256 / 2 |
| Public profile | `vxs-entropy-bp-128-research-1` | `vxs-entropy-bp-research-1` |
| Private profile | `vxs-opening-128-research-1` | `vxs-opening-research-1` |
| Transcript tag t | `VXS/entropy-bp/128/research1` | `VXS/entropy-bp/research1` |
| Enrollment prefix | `VXS-entropy-target-128-1/` | `VXS-entropy-target-1/` |
| Commitments / rounds | 3 / 9 | 6 / 10 |
| Active gates / padded N | 384 / 512 | 768 / 1024 |
| Linear constraints | 771 | 1542 |
| Private opening bytes per holder | 32 | 64 |
| Decoded proof payload | 1,018 bytes | 1,084 bytes |
| Compact public JSON | 2,454 bytes | 2,795 bytes |

Payload counts exclude C and framing. They count `8 + 2 log₂(N)` compressed points at 33 bytes and five scalars at 32 bytes. The JSON counts include C, with a one-digit route and no trailing newline. The 24-word public profile also reads the original v6bip39 example.

### Issuance

The honest dealer chooses a fresh full-width mask A independently for each route, then forms B = E ⊕ A. The demo draws exactly d/8 random bytes for A using the browser cryptographic random source. It uses one blinded commitment vector for E across routes in a session and fresh openings for the two shares per route. Random blinding scalars in this prototype are sampled by rejection in [1,n), with a limit of 64 draws. The reader accepts a canonical zero scalar where a scalar is required. Stop on generator failure, invalid serialization or an unencodable point. The app checks its own public proof before presenting it.

With an independent uniform mask, the isolated distribution of either share is uniform for every fixed E. This statement concerns the card alone. The proof cannot certify the quality of the dealer's sampling. E = 0 is valid and then A = B. A route is a label from 1 through 8. Any complete pair suffices. Labels and enrollment ID alone cannot distinguish repeated issuances.

## 2. Wire format

Writers emit compact ASCII JSON in the exact field order below. Use ordinary JSON string quoting without escapes for these fields. No duplicate, unknown or missing keys, internal formatting whitespace, alternate numeric forms, uppercase hex or null values. Emit no BOM. The file, including transport whitespace, must be under 10,000 bytes. Emit either the exact compact record or that record followed by one LF. For interoperability strip surrounding space, TAB, CR and LF before computing the record reference. Other reader-specific whitespace tolerance is outside this profile.

A point is a valid finite SEC1 compressed point on secp256k1, 33 bytes encoded as 66 lowercase hex digits. The first byte is 02 or 03 and the x-coordinate is below the field prime. A scalar is exactly 64 lowercase hex digits for an unsigned 32-byte integer less than n. Reject malformed values before arithmetic.

| Public keys in order | JSON value |
|---|---|
| `profile` | Public profile string |
| `route` | Integer 1 to 8 |
| `C` | Array of 3D points ordered as above |
| `AI`, `AO`, `S` | One point each |
| `T` | Five points, coefficients 1, 3, 4, 5, 6 in that order |
| `taux`, `mu`, `that` | One scalar each |
| `L`, `R` | Two arrays, each of log₂(N) points in round order |
| `a`, `b` | One scalar each |

### Two distinct identifiers

~~~text
enrollment = hex(SHA256(ASCII(prefix || concat(C[2D : 3D] as lowercase point hex))))
ref        = hex(SHA256(ASCII(compact public JSON)))
~~~

Here `||` denotes concatenation. Use textual point hex for the enrollment ID. Use binary points in the transcript. A fresh commitment to the same words can give a different ID. The ID stays fixed across routes that reuse the same E commitments and thereby links them. The record reference changes when the serialized proof changes. A reference computed only from a file under review cannot establish its provenance.

### Private check file

In order, `profile` is the matching private profile, `ref` is the 64-digit record reference, `role` is the string `A` or `B`, and `opening` is an array of D scalars in low-first order. Neither a word list nor the E openings appear in these files. Distribute a check file only to its intended holder.

First verify the public proof and compare its intended ID, route and, if applicable, exact issuance. Check the private profile, role and reference. Decode the holder's words at the specified width. Recompute all D commitments with the supplied openings and compare every point to the matching slice of C, starting at index 0 for A and D for B. A match applies to the supplied card and this record. It supplies no evidence about the other holder or future availability.

## 3. Verification algorithm

The [JavaScript circuit](../../app/v7/proof.js) and the [Python reader](../../app/v7/verify.py) implement this experimental Bulletproofs-style argument. It has its own constraints and transcript. Interoperability requires both.

### Generators and transcript

Use the standard secp256k1 generator G. For `derive(label)` try a single counter byte from 0 through 255. Take the big-endian integer SHA256(ASCII(label) || counter) modulo the field prime as x. Use the first curve point with that x and even y. Fail if none exists. This is the project's historical parameter derivation. It does not implement RFC 9380.

~~~text
H    = derive("XORShareMap/H/secp256k1")
g[i] = derive(t || "/g/" || decimal(i))
h[i] = derive(t || "/h/" || decimal(i))
u    = derive(t || "/u")
~~~

Indices start at zero and end at N−1. Decimal text is unpadded. All labels are ASCII. Let TH(tag,m) = SHA256(SHA256(tag) || SHA256(tag) || m). Context is the literal `bip39-en-` followed by decimal d, `/route/` and decimal route. Array absorption concatenates raw point bytes in order. Scalar absorption uses raw fixed-width bytes. A challenge reads the current state without changing it.

~~~text
state = TH(t, t || "/v1" || one_byte(len(context)) || context)
absorb(data)     means state = TH(t, state || data)
challenge(label) = integer_BE(TH(t || "/challenge", state || label)) mod n

absorb(C || AI || AO || S)
y = challenge("y")        z = challenge("z")
absorb(T)
x = challenge("x")
absorb(taux || mu || that)
w = challenge("w")
for k in round order:
    absorb(L[k] || R[k])
    v[k] = challenge("ipa")
~~~

Reject any zero challenge. There is no public scalar Q or Schnorr response in this profile.

### Circuit and weights

Indices are zero-based. Each gate has left, right and output wires with left times right equal to output. Gates 0 through 2d−1 encode A then B, least significant bit first, using (bit, bit−1, 0). The next d gates multiply the two corresponding bits. The honest prover pads to N = 4d with zero wires. The weighted sum for each output component uses `aᵢ + bᵢ − 2aᵢbᵢ`. Only 128 consecutive bits contribute to any one component.

The following pseudocode defines the verifier coefficients, with all scalar arithmetic modulo n. Bounds on loops are exclusive. `zq` assigns weights to the two Boolean conditions, two wire-copy blocks and the component equations in that order.

~~~text
zq[q] = z^(q+1) for 0 <= q < 6d + 3D
W = zq[6d : 6d+3D]
WL, WR, WO = three zero vectors of length N
for i in 0 ..< 2d:
    WL[i] = zq[i] - zq[4d+i]
    WR[i] = -zq[i]
    WO[i] = zq[2d+i]
for i in 0 ..< d:
    j = floor(i/128)
    f = 2^(i mod 128)
    WL[2d+i] = zq[4d+i]
    WR[2d+i] = zq[5d+i]
    WL[i]   += f * (W[j]   + W[2D+j])
    WL[d+i] += f * (W[D+j] + W[2D+j])
    WO[2d+i] = -2 * f * W[2D+j]
Y[i] = y^(-i) for 0 <= i < N
delta = sum_i Y[i] WR[i] WL[i]
zc = sum(zq[0 : 2d])
~~~

### Two required group checks

MSM(P,k) means the sum of scalar multiples of corresponding points. The notation `++` concatenates vectors. Require the identity point in both checks. First evaluate the commitment polynomial.

~~~text
MSM([G,H] ++ C ++ T,
    [that - x²(delta + zc), taux] ++ [-x² W[j] for j in 0 ..< 3D]
    ++ [-x, -x³, -x⁴, -x⁵, -x⁶]) = identity
~~~

Then evaluate the folded inner product. The expansion of s preserves the order of the old entries and emits two entries per old entry.

~~~text
s = [1]
for v in challenge order v[0], …, v[log₂(N)−1]:
    replace each old entry r by the adjacent pair [r/v, r*v]
kg[i] = a*s[i] - x*Y[i]*WR[i]
kh[i] = b*s[N−1−i]*Y[i] + 1 - Y[i]*(x*WL[i]+WO[i])
MSM(g ++ h ++ [u,H,AI,AO,S] ++ L ++ R,
    kg ++ kh ++ [w*(a*b-that), mu, -x, -x², -x³]
    ++ [-v[k]² for each k] ++ [-v[k]^(-2) for each k]) = identity
~~~

## 4. Recovery and reporting

Decode the two English [BIP39](https://bips.dev/39/) cards independently. The UI normalizes using NFKD, lowercases and splits whitespace. Check each word against the [pinned list](../../app/v6_1/english.txt). Concatenate its 11-bit indices most significant bit first. The final d/32 bits must equal the leading d/32 bits of SHA256 of the d/8 entropy bytes. Reject unequal widths. XOR the two **entropy** strings and compute a new checksum before encoding the original. Recovery requires no proof or opening. Even an unrelated pair can produce a valid mnemonic.

The private rehearsal can then derive a [BIP39 seed](https://bips.dev/39/) and a [BIP32 child](https://bips.dev/32/) with the supplied passphrase and exact path. The app offers address types 44, 49, 84 and 86 and defaults to testnet. Its address comparison is a local string comparison. Network, path, address and passphrase never enter the public proof.

Report proof acceptance, expected enrollment, expected route, each private check, recovery and expected address separately. Omitted expectations remain unconfirmed. The app fills local expectations from session state and displays imported proofs with empty expectations. Those local defaults do not constitute an independent source of trust. The CLI exits unsuccessfully on a supplied mismatch. An approved record digest, if required, must be checked separately.

## 5. Reproduce the public checks

From the project root, use Python 3.8 or later. The verifier uses the standard library and [curve helpers](../../verifier/check.py). The examples are synthetic interoperability fixtures. The identifiers below are test expectations.

~~~sh
python3 -B app/v7/verify.py specification/v7/public-128.json --route 1 --enrollment 1db8eceec5385ec3c3ea7a73f8ae0ff04ad67aa8bbcd33abcd5191bd46382072
python3 -B app/v7/verify.py app/v6bip39/public-example.json --route 1 --enrollment 9d83ee23bfecf7d3b6000ded7951fce0e8f9ee512cbbdd8d27d66425a8d2659e
node app/v7/test.cjs
~~~

| Fixture | SHA-256 of compact JSON, excluding newline |
|---|---|
| [128 bits](public-128.json) | `fbf330012265551ccc2527ed14aa6ffaa52b3c57c6b37c22c4e3d50744ad96d2` |
| [256 bits](../../app/v6bip39/public-example.json) | `c83c74d4147129466365565bd4fbea99d87acc0327b6ec2a052aa2b9dfc76c0a` |

### Assumptions and scope

The intended binding argument assumes independent generators with unknown discrete-log relations. Knowledge and hiding claims also depend on the specific arithmetic argument, Fiat–Shamir transcript and blinding distributions. Treat the code and this specification as a research implementation pending independent analysis. Passing fixtures establish functional agreement only. The app has no hardware isolation, authenticated delivery, secure deletion or constant-time JavaScript guarantee. It makes no post-quantum security claim.
