---
title: "Passwords: storage, cracking and breach checks"
type: notes
section: "Phase 1, Week 1"
source: Self-study
attack: [T1110, T1110.001, T1110.003, T1110.004, T1003.001, T1003.003, T1003.008, T1550.002]
tools: [CyberChef, CrackStation, Have I Been Pwned range API]
tags: [cryptography, passwords, salting, bcrypt, argon2]
---

# Passwords: storage, cracking and breach checks

## Objective

Explain why passwords need special storage, use salt, slow hashing and pepper correctly, describe how passwords are cracked offline and attacked online, apply current NIST and NCSC guidance, check a password against breach data without revealing it, and recognise password attacks in Windows and AWS logs.

All three labs ran in a browser: CyberChef, the CrackStation web hash cracker and the Have I Been Pwned (HIBP) range API. No VMs, no cloud accounts and no real user data were involved; every password and hash below is a throwaway test value.

## Why it matters: the LinkedIn breach

About 6.5 million LinkedIn password hashes were posted on a forum. They were unsalted SHA-1, so identical passwords shared a hash and a large share were cracked within days using lists of common passwords. Later, about 117 million email and password pairs from the same break-in surfaced for sale, and password reuse spread the damage to other companies.

## Concepts

Passwords must be **checkable but not readable**, and storage has to assume the database will be stolen.

| Storage | What goes wrong |
|---|---|
| Plain text | Every password is readable at once (RockYou) |
| Encrypted | One key decrypts everything (Adobe) |
| Fast hash, no salt | Identical passwords share hashes; look-up tables reverse common ones (LinkedIn) |
| Salted slow hash | Each guess is expensive and each user must be attacked separately |

- **Salt:** a unique random value per user, stored next to the hash and not secret. It defeats look-up tables and stops identical passwords sharing a hash.
- **Pepper:** one secret for all passwords, kept outside the database, so someone who steals only the database cannot guess offline.
- **Slow, memory-hard hashing:** Argon2id first (OWASP minimum 19 MiB, 2 iterations, parallelism 1), then scrypt, bcrypt (cost 10 or more), and PBKDF2 (600,000 iterations) where rules require it. Never MD5, SHA-1 or SHA-256 alone.
- Good formats carry the algorithm, settings and salt, for example `$argon2id$v=19$m=19456,t=2,p=1$…` and `$2b$10$…`.
- **Windows NT hash:** MD4 of the password, unsalted and fast. It can be used directly in pass-the-hash.
- **Online versus offline:** online guessing is slow and logged; offline cracking is fast and leaves nothing on the defender's side.
- **Brute force** is one account with many passwords, **spraying** is many accounts with a few common passwords, **stuffing** is many accounts each with its own leaked password.
- Crackers win with dictionaries and rules. **Length beats complexity**, and slow hashing turns hours into centuries.
- **NIST SP 800-63B-4:** 15 or more characters as a single factor (8 with MFA), no composition rules, no forced expiry, blocklist checks, no hints or security questions, allow paste. **NCSC:** use a password manager, three random words, 2-step verification.
- **k-anonymity check:** hash the password with SHA-1 locally, send only the first 5 characters, match the rest locally.
- **Passkeys:** a key pair per site; the server holds only the public key, so there is nothing to crack and they resist phishing.

## What I did

### Lab A: unsalted hashes fall
1. Computed four hashes in CyberChef: SHA-256 of `iloveyou` (`e4ad93ca…`), MD5 of `sunshine1` (`d5c06073…`), the NT hash of `password` (`8846F7EA…`), and SHA-256 of a salted version, `k9Qz2vX7iloveyou` (`77582d7b…`).

   ![SHA-256 of iloveyou](images/crypto-passwords/1.png)
   ![MD5 of sunshine1](images/crypto-passwords/2.png)
   ![NT hash of password](images/crypto-passwords/3.png)
   ![SHA-256 of the salted string k9Qz2vX7iloveyou](images/crypto-passwords/4.png)

2. Pasted all four into CrackStation. Of 4 hashes, **3 cracked** (sha256 gave `iloveyou`, md5 gave `sunshine1`, NTLM gave `password`) and **1 was not found**: the salted one.

   ![CrackStation cracks three of four hashes and does not find the salted one](images/crypto-passwords/5.png)

3. The 32-character mystery hash from [the hashing lab](learn-crypto-foundations-hashing.md) turned out to be the NT hash of `password`.

### Lab B: salt and slow hashing
1. Ran bcrypt (Rounds 10) on `iloveyou` twice. The two outputs differ (`$2b$10$rXl9…` and `$2b$10$cKch…`): bcrypt generates a fresh random salt each time.

   ![bcrypt of iloveyou, first run](images/crypto-passwords/6.png)
   ![bcrypt of iloveyou, second run](images/crypto-passwords/7.png)

2. Used Bcrypt compare against the second hash: `iloveyou` gave `Match`; `iloveyoU` gave `No match`. Both different hashes of the same password still verify.

   ![Bcrypt compare: Match](images/crypto-passwords/8.png)
   ![Bcrypt compare: No match for iloveyoU](images/crypto-passwords/9.png)

3. Raised bcrypt to Rounds 14. It was visibly slower, with CyberChef's progress indicator showing partway through the bake.

   ![bcrypt at 14 rounds still running at 65%](images/crypto-passwords/10.png)

4. Ran Argon2id (salt `somesalt`, 2 iterations, 19456 KiB, parallelism 1, 32-byte hash). Output: `$argon2id$v=19$m=19456,t=2,p=1$c29tZXNhbHQ$+bltX+24xC7zU5gbt+9o2m8oE8BU/myGZK4GDPYWMA4`. Decoding the salt field `c29tZXNhbHQ` with From Base64 gave back `somesalt`. Changing the salt to `othersalt` gave an unrelated hash.

   ![Argon2id with salt somesalt](images/crypto-passwords/11.png)
   ![From Base64 of c29tZXNhbHQ gives somesalt](images/crypto-passwords/12.png)
   ![Argon2id with salt othersalt gives an unrelated hash](images/crypto-passwords/13.png)

### Lab C: k-anonymity by hand
1. SHA-1 of `Summer2026!` is `f1df71a9…`. I opened `https://api.pwnedpasswords.com/range/f1df7`, searched the page for the remaining 35 characters and found them with a count of **150**.

   ![SHA-1 of Summer2026!](images/crypto-passwords/14.png)
   ![HIBP range page for f1df7](images/crypto-passwords/15.png)
   ![The remaining 35 characters found in the f1df7 range, count 150](images/crypto-passwords/16.png)

2. SHA-1 of `iloveyou` is `ee8d8728…`; `/range/ee8d8` returned a count of **7,007,939**.

   ![SHA-1 of iloveyou](images/crypto-passwords/17.png)
   ![The remaining characters found in the ee8d8 range, count 7007939](images/crypto-passwords/18.png)

## What I found

- Encrypting passwords is worse than slow hashing, because whoever gets the key decrypts every password.
- A salt makes each user's hash unique so look-up tables fail, and it is stored next to the hash because it is not secret.
- bcrypt gives a different output on every run (random salt) and every output still verifies.
- A single IP failing once each across 340 accounts with a wrong-password status is password spraying.
- Offline cracking leaves no logs because it runs on the attacker's machines.
- NIST SP 800-63B-4 requires checking new passwords against a breached-password blocklist, not forced expiry, composition rules or security questions.
- An NT hash may not need cracking: Windows can accept the hash itself for NTLM logins (pass-the-hash). `31d6cfe0d16ae931b73c59d7e0c089c0` is the NT hash of an empty password.
- A k-anonymity check sends only the first 5 characters of the SHA-1 hash.
- A long random passphrase beats short "complex" passwords against offline cracking.
- The same weak password, once salted, was missing from a look-up table of billions of hashes. `Summer2026!` already appeared in breach data 150 times despite looking "complex".
- The bcrypt prefix in current CyberChef is `$2b$` (the current bcrypt version), not `$2a$`.

## Mistakes and corrections

- **Salt and spraying.** I listed "look-ups, spray" as what a salt defeats when comparing salt and pepper. Salt defeats precomputed look-up tables and stops identical passwords sharing a hash. It does nothing against password spraying, which is an online attack on the login form or API and never touches the stored hash. Spraying is countered with MFA, throttling and lockout tuning, and blocklists.

## Detection

- **Spraying and brute force (T1110.003, T1110.001):** Security 4625 (Sub Status `0xC000006A` wrong password, `0xC0000064` no such user, `0xC0000234` locked out), 4771 and 4740. Spraying is one source, many accounts, a few failures each; brute force is one account with many failures.
- **AWS console (T1110):** CloudTrail `ConsoleLogin` with `responseElements.ConsoleLogin = "Failure"`, grouped by source IP and distinct users.
- **The real finding:** a success from the same source after a run of failures.
- **Credential stuffing (T1110.004):** many user names from one source, a very high failure rate and occasional successes; reset the accounts that succeeded.
- **Stolen hashes:** LSASS access (Sysmon 10, T1003.001), NTDS.dit copies (T1003.003), unusual `/etc/shadow` reads (T1003.008), and NTLM network logons from unusual sources (4624, T1550.002).

## Tools used

CyberChef (SHA-2, MD5, SHA-1, NT Hash, Bcrypt, Bcrypt compare, Argon2, From Base64), CrackStation web hash cracker, HIBP Pwned Passwords range API in a browser.
