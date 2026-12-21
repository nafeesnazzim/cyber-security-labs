# Cyber Security Labs: My Self Study Journey

Hands-on practice and learning notes I build and maintain alongside my BSc (Hons) Cyber Security at the University of Staffordshire (APIIT, Colombo).

I'm working through a self-designed **38-week roadmap** aimed at **cloud security and threat hunting**: foundations and Linux, scripting (including AWS audit scripts in boto3), AWS core and secure configuration, a light look at the attacker's view, then detection and threat hunting on AWS with CloudTrail, GuardDuty, Athena and MITRE ATT&CK. As I finish each part, I document it here:

- 📘 **Learning notes:** the concepts I studied, explained in my own words
- 🧪 **Labs:** what I did, what I found and how, with screenshots; on attack-relevant and detection labs, also a MITRE ATT&CK mapping and a defender's detection view

## Progress

<!-- PROGRESS:START -->
![Entries](https://img.shields.io/badge/entries-8-2ea44f) ![Weeks with entries](https://img.shields.io/badge/weeks%20with%20entries-4%20of%2038-dbab09)

**8 entries so far:** 5 sets of notes (3 with hands-on labs in them) and 3 separate hands-on labs.

- **Week 1** (Security foundations & crypto, consolidated): 5 sets of notes, 3 with hands-on labs
- **Week 4** (Linux command line, part 1): 1 lab
- **Week 7** (Python, refreshed and security-flavoured): 1 lab
- **Week 20** (Password attacks + first full box write-up): 1 lab

A week counts as complete once it has both notes and a separate lab. No week is complete yet.

| Phase | Weeks | Progress | Entries |
|---|---|---|---|
| [1. Foundations & the Defender's Baseline](phase-01-foundations/) | 1–6 | 🟡⬜⬜🟡⬜⬜ | 6 |
| [2. Scripting for Cloud Security](phase-02-scripting/) | 7–11 | 🟡⬜⬜⬜⬜ | 1 |
| [3. AWS Core & Secure Configuration](phase-03-aws-core/) | 12–17 | ⬜⬜⬜⬜⬜⬜ | 0 |
| [4. The Attacker's View (light)](phase-04-attackers-view/) | 18–20 | ⬜⬜🟡 | 1 |
| [5. Windows, AD & Logs](phase-05-windows-ad-logs/) | 21–23 | ⬜⬜⬜ | 0 |
| [6. Detection & Threat Hunting](phase-06-detection-hunting/) | 24–32 | ⬜⬜⬜⬜⬜⬜⬜⬜⬜ | 0 |
| [7. Breadth & Career](phase-07-breadth-career/) | 33–38 | ⬜⬜⬜⬜⬜⬜ | 0 |

✅ complete · 🟡 started · ⬜ not started

### Entries, furthest along the roadmap first

| Entry | Type | Week | ATT&CK |
|---|---|---|---|
| [Dictionary Attack Prep: Login Responses and Wordlists](phase-04-attackers-view/week-20-checkpoint-password-attacks-and-first-box/lab-dictionary-attack-prep.md) | Lab | Week 20 | [T1110.001](https://attack.mitre.org/techniques/T1110/001/) |
| [Python TCP Port Scanner](phase-02-scripting/week-07-python-refreshed-security-flavoured/lab-python-port-scanner.md) | Lab | Week 7 | None |
| [Homelab Build: Isolated VirtualBox Lab](phase-01-foundations/week-04-linux-command-line-part-1/lab-homelab-build.md) | Lab | Week 4 | None |
| [Security principles, risk and the assume-breach mindset](phase-01-foundations/week-01-security-foundations-and-crypto/learn-security-principles-risk-assume-breach.md) | Notes | Week 1 | [T1552.005](https://attack.mitre.org/techniques/T1552/005/), [T1078.004](https://attack.mitre.org/techniques/T1078/004/), [T1530](https://attack.mitre.org/techniques/T1530/) |
| [Symmetric encryption, randomness and AWS KMS](phase-01-foundations/week-01-security-foundations-and-crypto/learn-crypto-symmetric-kms.md) | Notes | Week 1 | [T1485](https://attack.mitre.org/techniques/T1485/), [T1486](https://attack.mitre.org/techniques/T1486/), [T1078.004](https://attack.mitre.org/techniques/T1078/004/), +1 more |
| [Passwords: storage, cracking and breach checks](phase-01-foundations/week-01-security-foundations-and-crypto/learn-crypto-passwords.md) | Notes | Week 1 | [T1110](https://attack.mitre.org/techniques/T1110/), [T1110.001](https://attack.mitre.org/techniques/T1110/001/), [T1110.003](https://attack.mitre.org/techniques/T1110/003/), +5 more |
| [Crypto foundations: decoding payloads, hashing and HMAC in CyberChef](phase-01-foundations/week-01-security-foundations-and-crypto/learn-crypto-foundations-hashing.md) | Notes | Week 1 | [T1027](https://attack.mitre.org/techniques/T1027/), [T1059.001](https://attack.mitre.org/techniques/T1059/001/), [T1140](https://attack.mitre.org/techniques/T1140/), +2 more |
| [Colonial Pipeline case study: identity, dwell time and recovery order](phase-01-foundations/week-01-security-foundations-and-crypto/learn-colonial-pipeline-case-study.md) | Notes | Week 1 | [T1078](https://attack.mitre.org/techniques/T1078/), [T1133](https://attack.mitre.org/techniques/T1133/), [T1567](https://attack.mitre.org/techniques/T1567/) |

Every entry, including extra practice: [CHANGELOG.md](CHANGELOG.md)
<!-- PROGRESS:END -->

## How this repo is organised
```
phase-01-foundations/
  README.md                                      ← phase overview and week-by-week status
  week-01-security-foundations-and-crypto/
    learn-<topic>.md                             ← learning notes
    images/                                      ← screenshots for the notes
  week-04-linux-command-line-part-1/
    lab-<topic>.md                               ← hands-on lab
extra-practice/                                  ← labs outside the roadmap
```
Checkpoint weeks (🔄) consolidate each phase.

## Extra practice (outside the roadmap)
Practice that isn't tied to a roadmap week:
- [EH Practical Exam Prep](extra-practice/eh-exam-prep/): nine boot-to-root machines from VulnHub's DC series and three packet-capture labs, done to prepare for the practical exam in my Ethical Hacking module

## Tools used in these write-ups
Wireshark · Nmap · Metasploit · sqlmap · WPScan · Hydra · John the Ripper · CyberChef · Python · Kali Linux

The virtual machine labs were done in [my VirtualBox home lab](phase-01-foundations/week-04-linux-command-line-part-1/lab-homelab-build.md). It's currently uninstalled and will be rebuilt later.

## Ethics
Everything here was done on my own virtual machines, on platforms built for practice, or on saved packet captures. Don't scan or test systems without permission.

## Licence
- **Code and detection rules:** [MIT](LICENSE)
- **Write-ups and my own screenshots:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You can reuse them if you credit me.

Software, websites and trademarks shown in the screenshots belong to their owners.
