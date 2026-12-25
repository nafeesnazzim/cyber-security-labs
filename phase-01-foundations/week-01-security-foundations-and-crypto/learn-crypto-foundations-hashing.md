---
title: "Crypto foundations: decoding payloads, hashing and HMAC in CyberChef"
type: notes
section: "Phase 1, Week 1"
source: Self-study
attack: [T1027, T1059.001, T1140, T1105, T1685.002]
tools: [CyberChef, PowerShell]
tags: [cryptography, encoding, hashing, hmac, obfuscation]
---

# Crypto foundations: decoding payloads, hashing and HMAC in CyberChef

## Objective

Tell encoding, encryption and hashing apart on sight; peel back layers of attacker obfuscation; explain what a hash guarantees and why MD5 and SHA-1 are retired; use hashes the way a SOC does; and show why a plain hash cannot stop an attacker but an HMAC can.

Everything below was done in CyberChef in a browser, plus Windows PowerShell 5.1 on my own laptop for two cross-checks. No VMs or cloud accounts were involved.

## Why it matters: the Flame malware

Flame was espionage malware that spread inside networks by posing as Windows Update, carrying a Microsoft signature that Windows trusted. Its authors built two certificates with the same MD5 fingerprint, so Microsoft's signature on a harmless certificate also validated a code-signing one. No encryption was broken: a broken hash was enough to fake trust.

## Concepts

| | Encoding | Encryption | Hashing |
|---|---|---|---|
| Key? | No | Yes | No |
| Reversible? | By anyone | With the key | No |
| Output size | Grows | Same or slightly larger | Fixed |
| Security value | None | Confidentiality | Integrity (limited) |

- **Two-question test:** reversible without a secret means encoding; fixed length means a hash; neither means ciphertext.
- Cryptography can give confidentiality, integrity, authenticity and non-repudiation, never availability. Security rests on the key, not on a secret algorithm (Kerckhoffs's principle).
- **Obfuscation tells:** Base64 of UTF-16LE text (`JAB` decodes to `$`, `SQBFAFgA` to `IEX`), `H4sI` is gzip, `TVqQ` is a Windows executable. Compression and one-byte XOR are reversible without any secret.
- **Hash lengths in hex:** 32 characters is MD5 (or an NT hash), 40 is SHA-1, 64 is SHA-256.
- **Hash properties:** deterministic, fixed length, one-way, avalanche (about half the output bits flip when one input bit changes), collision resistant. A hash fingerprints *bytes*, not meaning: a hidden newline changes it, renaming a file does not.
- **Birthday bound:** finding some collision costs about 2^(n/2) tries, so modern hashes are 256 bits or more. MD5 and SHA-1 are broken for security use, although they are still common as file identifiers in threat intelligence.
- **Integrity ladder:** a hash protects against accidents, an HMAC against attackers without the shared key, a digital signature adds non-repudiation. AWS SigV4 is HMAC-SHA256 underneath.

## What I did

### Lab A: decode like a hunter
1. Decoded a Base64 blob as UTF-16LE (the encoding PowerShell's `-EncodedCommand` uses). Result: `Get-Process | Select-Object -First 3`.

   ![From Base64 with the output read as UTF-16LE: Get-Process | Select-Object -First 3](images/crypto-foundations-hashing/1.png)

2. Decoded a second blob that started `H4sI…` with From Base64 then Gunzip. Result: `Write-Output 'stage two would run here'`.

   ![From Base64 then Gunzip: Write-Output 'stage two would run here'](images/crypto-foundations-hashing/2.png)

3. Took a hex string, ran From Hex, then XOR Brute Force with a one-byte key and the known-plaintext crib `http`. Result: `Key = 5a: http://evil.example/payload`.

   ![XOR Brute Force with crib http finds key 5a and http://evil.example/payload](images/crypto-foundations-hashing/3.png)

   My first attempt returned nothing. The hex I had pasted had lost its first character (`2 2e…` instead of `32 2e…`, 79 characters instead of 80), so the first byte decoded wrongly and the crib never matched. Restoring the missing `3` fixed it.

4. Cross-check: decoded the same Base64 in Windows PowerShell 5.1 with `[Text.Encoding]::Unicode.GetString([Convert]::FromBase64String($blob))` and got the same text.

   ![PowerShell decodes the same blob to Get-Process | Select-Object -First 3](images/crypto-foundations-hashing/4.png)

5. Fuzzy hashing: ran SSDEEP on a paragraph of text and on an edited copy, then used Compare SSDEEP hashes. Both hashes start `12:woED…` and the comparison returned `81.25`. I also tried the SHA2 operation at its default size of 512 bits. Its input was two 128-character digests (the length of SHA-512), not the paragraphs, so the output is a hash of hashes.

   ![Compare SSDEEP hashes returns 81.25 for the two similar hashes](images/crypto-foundations-hashing/5.png)

   ![The SHA2 operation at its default size of 512 bits](images/crypto-foundations-hashing/6.png)

### Lab B: avalanche and file hashing
1. Hashed `nafees` and `nafeez` (one character different) with MD5, SHA-1 and SHA-256. Every digest was completely different.

   | Algorithm | `nafees` | `nafeez` |
   |---|---|---|
   | MD5 | `d03fda58…` | `c9b283aa…` |
   | SHA-1 | `fe402519…` | `7b92e72c…` |
   | SHA-256 | `6d83eeea…` | `44b62669…` |

   ![MD5 of nafees](images/crypto-foundations-hashing/7.png)
   ![MD5 of nafeez](images/crypto-foundations-hashing/8.png)
   ![SHA-1 of nafees](images/crypto-foundations-hashing/9.png)
   ![SHA-1 of nafeez](images/crypto-foundations-hashing/10.png)
   ![SHA-256 of nafees](images/crypto-foundations-hashing/11.png)
   ![SHA-256 of nafeez](images/crypto-foundations-hashing/12.png)

2. Counted how many bits differ: From Hex, XOR with the other hash as a HEX key, To Binary, then Count occurrences of `1`. **115 of 256 bits** differ for SHA-256 and **77 of 128** for MD5, close to the half expected from the avalanche property. (I used a space delimiter in To Binary instead of none; spaces are not counted, so the result is the same.)

   ![Bit count for SHA-256: 115](images/crypto-foundations-hashing/13.png)
   ![Bit count for MD5: 77](images/crypto-foundations-hashing/14.png)

3. Ran Analyse hash on `8846f7ea…`. It reported 32 hex characters, 128 bits, and listed MD5, MD4, MD2, HAVAL-128, RIPEMD-128, Snefru and Tiger-128 as candidates: length alone cannot identify the algorithm. (This is the NT hash of `password`; see [Passwords](learn-crypto-passwords.md).)

   ![Analyse hash lists seven algorithms that produce 128-bit digests](images/crypto-foundations-hashing/15.png)

4. Hashed `hello`, `hello` followed by Enter, and `Hello` with SHA-256. Three unrelated digests: a trailing newline or a changed case changes everything.

   ![SHA-256 of hello](images/crypto-foundations-hashing/16.png)
   ![SHA-256 of hello plus a newline](images/crypto-foundations-hashing/17.png)
   ![SHA-256 of Hello](images/crypto-foundations-hashing/18.png)

5. Hashed a real image file by opening it as CyberChef input, then hashed the same file with `Get-FileHash` in PowerShell. Both gave the identical SHA-256 (`39d0b42b…25cc1e09`): a hash depends only on the bytes, not on the tool.

   ![CyberChef SHA-256 of the image file next to a text file holding the expected digest](images/crypto-foundations-hashing/19.png)
   ![Get-FileHash in PowerShell returns the same SHA-256](images/crypto-foundations-hashing/20.png)

### Lab C: hash versus HMAC
1. SHA-256 of `amount=100&to=alice` is `5dcb6d1a…`; SHA-256 of the forged message `amount=9000&to=mallory` is `3d7996dd…`. Anyone can compute either, so an attacker who changes the message can simply recompute its hash.

   ![SHA-256 of amount=100&to=alice](images/crypto-foundations-hashing/21.png)
   ![SHA-256 of the forged amount=9000&to=mallory](images/crypto-foundations-hashing/22.png)

2. HMAC-SHA256 with the shared key `shared-secret-key` over the genuine message gave the tag `59e59421…`.

   ![HMAC-SHA256 with shared-secret-key over the genuine message](images/crypto-foundations-hashing/23.png)

3. An attacker who does not know the key and guesses `password123` produces `2022dd54…` for the forged message. The receiver recomputes the HMAC with the real key over the forged message and gets `311d8725…`, which does not match, so the forgery is rejected.

   ![HMAC-SHA256 with the guessed key password123 over the forged message](images/crypto-foundations-hashing/24.png)
   ![HMAC-SHA256 with the real key over the forged message gives a different tag](images/crypto-foundations-hashing/25.png)

## What I found

- A `-enc JABjAGwA…` PowerShell argument is Base64 of UTF-16LE text. It is encoding, not encryption.
- A hash on a compromised download server proves nothing: the attacker swaps the file and its hash together.
- HMAC cannot give non-repudiation, because both sides hold the same key and either could have produced the tag.
- A hash IOC at the bottom of the Pyramid of Pain is easy to evade: one changed byte gives a new hash. No IOC hit means that exact file is absent; variants may still be present, which is why fuzzy hashes (ssdeep, TLSH, imphash) help.
- CloudTrail `UpdateTrail` turning off log file validation is the most worrying event of those I considered, because it weakens the evidence defenders rely on.
- When a decode fails, check the input first: one missing character broke the whole result.

## Mistakes and corrections

- **Hash length.** I identified a 64-character hex string as MD5. That is wrong: 64 hex characters is 256 bits, so SHA-256. MD5 is 32 characters and SHA-1 is 40. Length narrows the candidates but does not prove the algorithm (the 32-character example above could be MD5 or an NT hash, among others).
- **Corrupted input.** My first XOR brute-force run failed because my pasted hex was one character short. The tool was not wrong; the input was.

## Detection

- **Encoded PowerShell (T1027, T1059.001):** Security 4688 with command-line logging, Sysmon 1, and PowerShell 4104, which shows the decoded script. Look for `-enc`, `-ec`, `-e`, `EncodedCommand` and `FromBase64String`, especially with Office or `wmiprvse.exe` as the parent.
- **certutil abuse (T1140, T1105):** `certutil -decode` or `-urlcache -f`.
- **Hash IOCs:** sweep the `Hashes` field of Sysmon 1. A miss proves little; widen with imphash, fuzzy hashes and behaviour.
- **Cloud log tampering (T1685.002):** CloudTrail `StopLogging`, `DeleteTrail`, or `UpdateTrail` disabling log file validation.

## Tools used

CyberChef (browser), Windows PowerShell 5.1 (`Get-FileHash`, .NET `Convert` and `Encoding`).
