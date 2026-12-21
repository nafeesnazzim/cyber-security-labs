# Cyber Security Labs: My Self Study Journey

Hands-on practice and learning notes I build and maintain alongside my BSc (Hons) Cyber Security at the University of Staffordshire (APIIT, Colombo).

I'm working through a self-designed **38-week roadmap** aimed squarely at **cloud security and threat hunting**: foundations and Linux, scripting (including AWS audit scripts in boto3), AWS core and secure configuration, a light look at the attacker's view, then detection and threat hunting on AWS — CloudTrail, GuardDuty, Athena and MITRE ATT&CK. As I finish each part, I document it here:

- 📘 **Learning notes:** the concepts I studied, explained in my own words
- 🧪 **Labs:** what I did, what I found and how, with screenshots; on attack-relevant and detection labs, also a MITRE ATT&CK mapping and a defender's detection view

## Progress

<!-- PROGRESS:START -->
![Roadmap progress](https://img.shields.io/badge/roadmap-0%2F38%20weeks%20%280%25%29-2ea44f) ![In progress](https://img.shields.io/badge/in%20progress-4%20weeks-dbab09)

**8 entries** across the roadmap. ✅ complete (notes + hands-on) · 🟡 started · ⬜ not started

| Phase | Weeks | Progress | Entries |
|---|---|---|---|
| [1. Foundations & the Defender's Baseline](phase-01-foundations/) | 1–6 | 🟡⬜⬜🟡⬜⬜ 0/6 | 6 |
| [2. Scripting for Cloud Security](phase-02-scripting/) | 7–11 | 🟡⬜⬜⬜⬜ 0/5 | 1 |
| [3. AWS Core & Secure Configuration](phase-03-aws-core/) | 12–17 | ⬜⬜⬜⬜⬜⬜ 0/6 | 0 |
| [4. The Attacker's View (light)](phase-04-attackers-view/) | 18–20 | ⬜⬜🟡 0/3 | 1 |
| [5. Windows, AD & Logs](phase-05-windows-ad-logs/) | 21–23 | ⬜⬜⬜ 0/3 | 0 |
| [6. Detection & Threat Hunting](phase-06-detection-hunting/) | 24–32 | ⬜⬜⬜⬜⬜⬜⬜⬜⬜ 0/9 | 0 |
| [7. Breadth & Career](phase-07-breadth-career/) | 33–38 | ⬜⬜⬜⬜⬜⬜ 0/6 | 0 |

### Latest entries

| Entry | Type | Week | ATT&CK |
|---|---|---|---|
| [Dictionary Attack Prep: Login Responses and Wordlists](phase-04-attackers-view/week-20-checkpoint-password-attacks-and-first-box/lab-dictionary-attack-prep.md) | Lab | Week 20 | [T1110.001](https://attack.mitre.org/techniques/T1110/001/) |
| [Python TCP Port Scanner](phase-02-scripting/week-07-python-refreshed-security-flavoured/lab-python-port-scanner.md) | Lab | Week 7 | — |
| [Homelab Build: Isolated VirtualBox Lab](phase-01-foundations/week-04-linux-command-line-part-1/lab-homelab-build.md) | Lab | Week 4 | — |
| [Security principles, risk and the assume-breach mindset](phase-01-foundations/week-01-security-foundations-and-crypto/learn-security-principles-risk-assume-breach.md) | Notes | Week 1 | [T1552.005](https://attack.mitre.org/techniques/T1552/005/), [T1078.004](https://attack.mitre.org/techniques/T1078/004/), [T1530](https://attack.mitre.org/techniques/T1530/) |
| [Symmetric encryption, randomness and AWS KMS](phase-01-foundations/week-01-security-foundations-and-crypto/learn-crypto-symmetric-kms.md) | Notes | Week 1 | [T1485](https://attack.mitre.org/techniques/T1485/), [T1486](https://attack.mitre.org/techniques/T1486/), [T1078.004](https://attack.mitre.org/techniques/T1078/004/), [T1685.002](https://attack.mitre.org/techniques/T1685/002/) |
| [Passwords: storage, cracking and breach checks](phase-01-foundations/week-01-security-foundations-and-crypto/learn-crypto-passwords.md) | Notes | Week 1 | [T1110](https://attack.mitre.org/techniques/T1110/), [T1110.001](https://attack.mitre.org/techniques/T1110/001/), [T1110.003](https://attack.mitre.org/techniques/T1110/003/), [T1110.004](https://attack.mitre.org/techniques/T1110/004/), [T1003.001](https://attack.mitre.org/techniques/T1003/001/), [T1003.003](https://attack.mitre.org/techniques/T1003/003/), [T1003.008](https://attack.mitre.org/techniques/T1003/008/), [T1550.002](https://attack.mitre.org/techniques/T1550/002/) |
| [Crypto foundations: decoding payloads, hashing and HMAC in CyberChef](phase-01-foundations/week-01-security-foundations-and-crypto/learn-crypto-foundations-hashing.md) | Notes | Week 1 | [T1027](https://attack.mitre.org/techniques/T1027/), [T1059.001](https://attack.mitre.org/techniques/T1059/001/), [T1140](https://attack.mitre.org/techniques/T1140/), [T1105](https://attack.mitre.org/techniques/T1105/), [T1685.002](https://attack.mitre.org/techniques/T1685/002/) |
| [Colonial Pipeline case study: identity, dwell time and recovery order](phase-01-foundations/week-01-security-foundations-and-crypto/learn-colonial-pipeline-case-study.md) | Notes | Week 1 | [T1078](https://attack.mitre.org/techniques/T1078/), [T1133](https://attack.mitre.org/techniques/T1133/), [T1567](https://attack.mitre.org/techniques/T1567/) |

Full history: [CHANGELOG.md](CHANGELOG.md)
<!-- PROGRESS:END -->

## How this repo is organised
```
phase-06-detection-hunting/
  README.md                          ← phase overview, cert alignment, week-by-week status
  week-26-cloudtrail-deep-dive/
    learn-<topic>.md                 ← learning notes
    lab-<topic>.md                   ← hands-on lab
```
A week is marked ✅ once it has both learning notes and a hands-on lab. Checkpoint weeks (🔄) consolidate each phase.

## Extra practice (outside the roadmap)
Boot2root VMs and other practice done for its own sake, not tied to a roadmap phase/week:
- [EH Practical Exam Prep](extra-practice/eh-exam-prep/): VulnHub's DC series and packet-capture analysis labs, for my Ethical Hacking module's practical exam

## Tools practised in the lab
Wireshark (packet analysis) · Nmap (scanning and enumeration) · Metasploit · Linux (Debian, Kali) · Python and Bash

Also set up in the home lab, with write-ups still to come: OpenVAS and a Windows VM.

## Ethics
Everything here is done only against machines I own inside an isolated host-only network, or on platforms built for practice. Do not scan or test systems you do not have permission to test.
