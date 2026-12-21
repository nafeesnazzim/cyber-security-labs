---
title: "Colonial Pipeline case study: identity, dwell time and recovery order"
type: notes
section: "Phase 1, Week 1"
source: Self-study
attack: [T1078, T1133, T1567]
tools: []
tags: [case-study, ransomware, identity, incident-response, risk]
---

# Colonial Pipeline case study: identity, dwell time and recovery order

## Objective

Use one real incident to tie the week's security principles together: the CIA triad as a set of trade-offs, asset, threat, vulnerability and risk, the four steps of an access decision, quantitative risk, and why threat hunting starts from "assume breach". This builds on [Security principles, risk and the assume-breach mindset](learn-security-principles-risk-assume-breach.md).

## Why it matters: the incident

Colonial Pipeline moves about 45% of the fuel used on the US East Coast through roughly 8,850 km of pipe. The ransomware group DarkSide got in through a legacy VPN account that was no longer used but had never been disabled. It was protected only by a password that had appeared in a leaked credential dump, with no multi-factor authentication. The attackers logged in, spent more than a week inside, stole about 100 GB and then encrypted the company's IT systems.

The ransomware never touched the pipeline's operational technology (OT). Colonial shut the whole pipeline down itself because it could no longer trust its systems or its billing. It paid 75 bitcoin (about USD 4.4 million), relied mostly on its own backups because the decryptor was slow, and restarted several days later; the FBI later recovered about 63.7 bitcoin. The attack led to emergency TSA security directives for pipelines and Executive Order 14028.

## Concepts

### The CIA triad is a set of trade-offs
- **Confidentiality** was lost when data was stolen; **availability** was lost when files were encrypted.
- Colonial then *chose* to sacrifice the pipeline's availability to protect integrity and physical safety. Ransomware today is usually **double extortion**: steal first, then encrypt.
- **Assume breach** means planning as if the attacker is already inside, because prevention fails. **Dwell time** is the time an attacker spends inside before detection; here it was more than a week.
- Segmentation between IT and OT was the one layer that held, which is why the pumps themselves were never encrypted.

### Asset, threat, vulnerability, risk

| Term | Meaning | At Colonial |
|---|---|---|
| Asset | What is worth protecting | IT systems, data, fuel operations |
| Threat | Who or what could cause harm | A DarkSide affiliate |
| Vulnerability | The weakness that was used | Dormant VPN account, reused password, no MFA |
| Risk | Likelihood × impact | High likelihood, national impact |

Risk can be mitigated, transferred, avoided or accepted. A joiner–mover–leaver process and regular access reviews are what stop forgotten accounts.

### An access decision has four steps
Identification (claiming an identity), authentication (proving it with something you know, have or are), authorisation (what that identity may do) and accounting (logging what it did). In AWS these map to the IAM user or role, sign-in or keys, IAM policies and CloudTrail.

Attackers using valid stolen credentials (T1078) through internet-facing remote access (T1133) look like normal users to firewalls and network IDS/IPS, especially over an encrypted VPN. A firewall logs addresses and ports; authentication logs record **who** logged in. Correlating the two needs synchronised clocks (NTP) and logs that are collected, retained and tamper-resistant.

MFA strength varies: SMS can be SIM-swapped, push prompts can be fatigue-spammed, and FIDO2 or passkeys are phishing-resistant.

### Access control models

| Model | Who decides access |
|---|---|
| DAC | The resource owner |
| MAC | A central authority using labels |
| RBAC | Roles that people are assigned |
| ABAC | Rules over user, resource and context attributes |

Least privilege, need-to-know, separation of duties and privileged access management shrink the blast radius of any one compromise.

### Frameworks and risk numbers
- The **Cyber Kill Chain** gives the shape of an attack but fits credential-based intrusions awkwardly; **MITRE ATT&CK** catalogues the specific techniques.
- **Quantitative risk:** SLE = asset value × exposure factor; ALE = SLE × ARO (annualised rate of occurrence). A control is worth buying when its yearly cost is below the yearly ALE reduction. Qualitative risk uses likelihood and impact matrices; FAIR is a structured quantitative method.
- **RTO** is how long you can be down, **RPO** is how much data you can lose, **MTD** is when downtime threatens the business; all come from a business impact analysis.
- **NIST CSF 2.0** has six functions: Govern (new in 2.0), Identify, Protect, Detect, Respond, Recover. In the UK, the NIS Regulations 2018 and the NCSC Cyber Assessment Framework cover essential services such as energy.
- **STRIDE** maps threats to properties: spoofing (authentication), tampering (integrity), repudiation (accounting), information disclosure (confidentiality), denial of service (availability), elevation of privilege (authorisation).
- Flaws are identified by CVE and scored by CVSS, but should be prioritised by real exploitation using CISA KEV and EPSS. Accountability for a breach stays with the organisation even when a supplier was the weak point.

### Hunting versus detection
Detection engineers write rules for known-bad patterns. Threat hunters run human-led, hypothesis-driven searches for what the rules miss (hypothesis, data, search, finding, improvement). Hunts need a baseline of normal. **Stacking** (least frequency of occurrence) surfaces rare activity across many hosts. The **Pyramid of Pain** ranks indicators from hashes and IPs (easy for an attacker to change) up to TTPs (hard to change), so durable detections target behaviour rather than artefacts alone. A hunt that finds nothing still proves visibility and exposes gaps.

## What I did

There was no hands-on lab here. I mapped the incident onto the week's frameworks and reasoned through four decisions about it (recovery order, where to look first, which layers should have stopped it, and how to put a number on the risk), then triaged three log lines in a stacking exercise.

## What I found

- **Shut down or keep running?** I chose to shut the pipeline down, which matches what Colonial did.
- **Recovery order.** I had to correct my first answer (see below).
- **Stacking triage.** From a set of suspicious lines I correctly picked `rclone`, `vssadmin` and `PsExec` as the three to escalate, and correctly suspected that PsExec can look like ordinary admin work. It is told apart by the account, source and target hosts, time, change tickets and what happened next on the same hosts.

## Mistakes and corrections

**Recovery order.** I put availability first ("get the data back"), then integrity, then confidentiality. That is wrong. The correct order is: contain the incident; verify integrity and remove the attacker; recover data in an isolated environment and check it against known-good backups or hashes; and only then restore availability for the business. Confidentiality that has already been lost cannot be recovered. I also asked how integrity can be checked before the data is back. The answer is that recovering data into isolation *for inspection* is part of the integrity step; availability in the real sense, everyone relying on the system again, comes last. I tightened my wording from "prevented" to contain, eradicate and recover.

**Where to look first.** I said the firewall. That is only partly right. A firewall logs the allowed connection to the VPN (addresses and ports) but not the identity behind it. The VPN authentication logs are the right first source because they record the username, source address, MFA status and result. I also had to correct my understanding of firewall logs: they do show IP addresses; what they lack is the user identity.

**Which layer should have stopped it.** I named IDS and IPS. That is half right: they are a layer, but on the way in they would probably have seen only a valid login over an encrypted VPN with nothing for a signature to match. The layer that failed worst was identity (account lifecycle and MFA), followed by detection during the week of dwell time.

**Putting a number on risk for a board.** I suggested a standardised valuation convention. The precise answer is quantitative risk analysis: asset value, exposure factor and annualised rate of occurrence give SLE and ALE, which are compared against the yearly cost of the control.

**Triage order and what rclone is.** I put `rclone` first. The better order is `vssadmin` first, because shadow-copy deletion (`vssadmin delete shadows /all /quiet`) is the last step before encryption and can still be prevented; then `rclone`, because the data has probably already left and the exfiltration must be scoped; then `PsExec`, to map lateral movement. I also described `rclone` as data manipulation. It is a file copy and sync tool, so here it indicates exfiltration to cloud storage (a confidentiality loss, T1567), not tampering.

## Detection

Stolen-credential access shows up in authentication logs, not traffic logs.
- **Dormant account suddenly active:** alert on logins from accounts with no recent history, logins without MFA, unusual source addresses or anonymisers, and logins outside normal hours. In AWS the equivalent is a CloudTrail `ConsoleLogin` event with `MFAUsed` set to `No` from an inactive identity.
- **Dormant-account hunt:** compare recent successful logins against the previous months and list accounts with no earlier activity.
- **Windows events:** 4624 RDP logons by unusual accounts, 4672 privileged logons, 4688 process creation for PsExec, rclone and vssadmin, and 7045 service installs such as `PSEXESVC`. `vssadmin delete shadows /all /quiet` is a top-priority alert.
- **Stacking:** count process executions across hosts and look at the rare ones.

## Tools used

None. This was a case-study and reasoning exercise with no hands-on lab.
