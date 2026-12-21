---
title: "Symmetric encryption, randomness and AWS KMS"
type: notes
section: "Phase 1, Week 1"
source: Self-study
attack: [T1485, T1486, T1078.004, T1685.002]
tools: [CyberChef]
tags: [cryptography, aes, aws-kms, s3, cloudtrail]
---

# Symmetric encryption, randomness and AWS KMS

## Objective

Explain symmetric encryption and the AES modes; show why ECB leaks patterns and why authenticated encryption (AES-GCM) is the default; demonstrate blind ciphertext editing and nonce reuse; tell a safe random source from an unsafe one; describe the key lifecycle, `AKIA` versus `ASIA` keys, envelope encryption and S3 encryption; and hunt key destruction, bulk decryption and SSE-C ransomware in CloudTrail.

The cryptography labs ran in CyberChef in a browser. The CloudTrail work was a log-reading exercise on six sample events. I had no AWS account for this, so nothing here ran against a real AWS environment.

## Why it matters: the Adobe breach

About 153 million user records were stolen from Adobe. The passwords were *encrypted*, not hashed, all with one key, using 3DES in ECB mode. Identical passwords gave identical ciphertexts, and password hints sat next to them in plain text, so people could solve millions of passwords by lining up ciphertexts with hints without ever finding the key. The cipher was not broken; it was used wrongly.

## Concepts

- **Symmetric encryption:** one shared key locks and unlocks. **AES** (128 or 256-bit keys, 16-byte blocks) is the standard; DES and 3DES are retired.

| Mode | How it works | Verdict |
|---|---|---|
| **ECB** | Each block encrypted on its own | Never: identical blocks give identical ciphertext |
| **CBC** | Each block mixed with the previous one; random IV | Legacy; needs a separate integrity check |
| **CTR** | Encrypts a counter and XORs it with the data | Fast, but editable and fatal if a nonce repeats |
| **GCM** | CTR plus an authentication tag (AEAD) | The default: confidentiality and integrity together |

- **Encryption is not integrity.** Without a tag, ciphertext can be edited blind: in CTR, flipping a ciphertext bit flips the same plaintext bit.
- **AEAD** (authenticated encryption with associated data): GCM refuses to decrypt if a single bit changed. Associated data is checked but not encrypted (headers, for example).
- **Never reuse a nonce with the same key.** Two ciphertexts under one nonce XOR to the two plaintexts XOR-ed together (a **two-time pad**); one known message reveals the other.
- **CSPRNG versus an ordinary PRNG:** keys, nonces, tokens and salts need a cryptographically secure source (`secrets`, `os.urandom`, `crypto.getRandomValues`). Ordinary generators such as Python's `random` can be predicted. Real failures include the Debian OpenSSL bug and the PS3 signing failure.
- **Key lifecycle:** generate, store, use, rotate, retire, destroy. Keys leak through code, Git history, logs and laptops (Uber had AWS keys in a private GitHub repository).
- **`AKIA`** is a long-term IAM user key (a leak risk); **`ASIA`** is a temporary STS credential.
- **KEK and DEK:** a key-encryption key protects data-encryption keys. Data exists in three states: at rest, in transit and in use. **Crypto-shredding** means destroying the key so the data is gone for good.
- **S3 encryption options:** SSE-S3 (now the default), SSE-KMS (your key, audited), DSSE-KMS (two layers) and **SSE-C** (customer-provided key; AWS keeps no copy), which is now disabled by default on new buckets.
- **Envelope encryption:** the KMS key encrypts a data key and the data key encrypts the data; the KMS key never leaves KMS. Access needs the key policy plus IAM. The **encryption context** is logged with every call and records what was decrypted.
- **KMS operations to know:** rotation (90 to 2,560 days, default 365); `ScheduleKeyDeletion` has a 7 to 30-day waiting period and `CancelKeyDeletion` reverses it.
- **SSE-C ransomware (Codefinger):** stolen keys are used to re-encrypt S3 objects with an attacker-supplied SSE-C key; AWS holds no copy, so only the attacker can decrypt.

## What I did

### Lab A: ECB versus GCM
Key `000102030405060708090a0b0c0d0e0f`, message `ATTACK AT DAWN!!` repeated four times (64 bytes).

1. **ECB:** the block `8a21cef935d8587bea999da471a91c41` repeats **four times**, followed by a padding block `954f64f2e4e86e9eee82d20216684899`. The repetition is visible without the key.

   ![AES-ECB output with the same ciphertext block four times](images/crypto-symmetric-kms/1.png)

2. **GCM** (IV `cafebabefacedbaddecaf888`): `c82d93f7c6bca140…a7a0c4` with no visible pattern, the same length as the message (no padding), plus the tag `4f0c9bd46f390200ce8f27fc6ecd2021`.

   ![AES-GCM output with a tag and no repeating pattern](images/crypto-symmetric-kms/2.png)

3. I changed the first byte of the ciphertext from `c8` to `d8` and decrypted with the original tag. CyberChef refused: **"Unable to decrypt input with these parameters."**

   ![Tampered GCM ciphertext fails to decrypt](images/crypto-symmetric-kms/3.png)

4. The untouched ciphertext decrypted back to the original message.

   ![Untouched GCM ciphertext decrypts to the original message](images/crypto-symmetric-kms/4.png)

### Lab B: blind editing and nonce reuse (AES-CTR, IV `00…01`)
1. Encrypted `PAY amount=100 to=alice` and got `23074ab5f4addb6b270f80d255c40d7e26ebe63ff0f8c3`.

   ![AES-CTR encryption of PAY amount=100 to=alice](images/crypto-symmetric-kms/5.png)

2. Changed the ciphertext `80d255` to `80da55` without the key and decrypted. The output was **`PAY amount=900 to=alice`**, with no error.

   ![Edited CTR ciphertext decrypts to amount=900](images/crypto-symmetric-kms/6.png)

3. Encrypted two different messages with the **same** key and nonce: `Meet at the north gate at 06:00` gave `3e2376e1…5ab180` and `Vault code is 4471, tell no one` gave `252766f9…0fefd5`.

   ![First message encrypted under the shared key and nonce](images/crypto-symmetric-kms/7.png)
   ![Second message encrypted under the same key and nonce](images/crypto-symmetric-kms/8.png)

4. From Hex, then XOR with the second ciphertext (as HEX), then XOR with the known first plaintext (UTF-8), applied to the first ciphertext, recovered **`Vault code is 4471, tell no one`** without the key.

   ![XOR chain recovers the second plaintext without the key](images/crypto-symmetric-kms/9.png)

### Lab C: KMS and S3 log-reading hunt (no AWS account used)
I classified six CloudTrail events from one night as normal, suspicious or critical, and wrote down my reasoning for each. I did not keep the raw event JSON, so the table below describes each event as I judged it:

| # | My verdict | My reasoning |
|---|---|---|
| 1 | Normal | An invoice PDF decrypted by an internal back-end AWS application |
| 2 | Critical | Middle of the night; key deletion scheduled on a production key with the shortest waiting period (7 days) |
| 3 | Critical | Middle of the night; a high number of requests from an unknown network |
| 4 | Suspicious | An IAM request to list keys using an `AKIA` long-term key from a new IP: a possible key leak |
| 5 | Critical | Objects copied several times with customer-provided keys (see the correction below) |
| 6 | Normal | Nightly backup |

All six verdicts were right. The response to event 2 is `CancelKeyDeletion` first, then investigate. Event 3 is data theft, and each `Decrypt` event's encryption context lists exactly which objects were exposed.

## What I found

- ECB is unsafe because identical plaintext blocks give identical ciphertext blocks.
- GCM output has no padding and is the same length as the message, while ECB added a full padding block.
- A tampered GCM ciphertext is refused because the tag check fails; a one-character edit to CTR ciphertext changed an amount nine-fold with no error at all.
- Two ciphertexts under the same key and nonce XOR to plaintext 1 XOR plaintext 2.
- Bulk `CopyObject` carrying the SSE-C header is the strongest sign of SSE-C ransomware. An `ASIA` key ID is a temporary STS credential. A scheduled production key deletion is answered with `CancelKeyDeletion` straight away.
- If no SSE-C `CopyObject` events appear in CloudTrail, the most likely reason is that S3 data events are not enabled.
- Tokens from Python's `random` can be predicted; use a CSPRNG.

## Mistakes and corrections

- **Event 5 misread.** I described it as "copying objects several times from unknown customer keys". That is wrong. The objects are copied onto *themselves* and re-encrypted *with* an attacker-supplied key (SSE-C). AWS keeps no copy of that key, so the owner cannot decrypt. This is SSE-C ransomware, the Codefinger pattern.
- **I missed the chain.** I classified the events one by one without linking them. Events 4, 3, 2 and 5 are all the same identity (`user/dev-temp`) within about 15 minutes: a leaked long-term key, a bulk read (theft), a key deletion (destruction) and SSE-C re-encryption (extortion). One identity in one sequence is the finding; any single event alone is ambiguous, so correlate by identity and time.

## Detection

- **Key destruction and lock-out (T1485, T1486):** CloudTrail `kms.amazonaws.com` events `ScheduleKeyDeletion` (especially with a 7-day window), `DisableKey`, `PutKeyPolicy` and `DeleteImportedKeyMaterial`.

  ```sql
  SELECT eventtime, useridentity.arn, sourceipaddress, eventname, requestparameters
  FROM cloudtrail_logs
  WHERE eventsource = 'kms.amazonaws.com'
    AND eventname IN ('ScheduleKeyDeletion', 'DisableKey', 'PutKeyPolicy', 'DeleteImportedKeyMaterial')
  ORDER BY eventtime DESC;
  ```

- **Bulk decryption (data theft):** count `kms:Decrypt` per identity per hour against its baseline, or from a new network. The encryption context shows what was read (with S3 Bucket Keys it names only the bucket, not each object).
- **SSE-C ransomware (T1486):** S3 `CopyObject` or `PutObject` with the `x-amz-server-side-encryption-customer-algorithm` header, in bulk, from an identity that has never used SSE-C, often followed by lifecycle rules that delete objects. This needs **S3 data events** enabled.
- **Leaked access keys (T1078.004):** an `AKIA` key from a new IP, country or ASN, or calling enumeration APIs such as `ListAccessKeys` and `GetCallerIdentity`.
- **Blinding the trail (T1685.002):** `StopLogging`, `DeleteTrail`, or `PutEventSelectors` that drops KMS events.

The query above is illustrative: I did not run it against a real CloudTrail dataset.

## Tools used

CyberChef (AES Encrypt and Decrypt in ECB, GCM and CTR modes, From Hex, XOR) in a browser. The CloudTrail work was a log-reading exercise.
