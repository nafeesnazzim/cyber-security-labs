---
title: "Security principles, risk and the assume-breach mindset"
type: notes
section: "Phase 1, Week 1"
source: Self-study
attack: [T1552.005, T1078.004, T1530]
tags: [cia-triad, risk, stride, cvss, defence-in-depth]
---

# Security principles, risk and the assume-breach mindset

## Objective

Build the vocabulary and mental models that every later week relies on: the CIA triad, identity and access, risk maths, threat modelling with STRIDE, vulnerability scoring, defence in depth and the assume-breach view of defence. I tied each idea to a real breach and to its AWS equivalent.

## Why it matters: five breaches

| Breach | Main property lost | Cause | Mitigation |
|---|---|---|---|
| WannaCry | Availability | Unpatched systems, flat networks | Prompt patching, network segmentation |
| Equifax | Confidentiality | Unpatched web application, monitoring that wasn't working | Prompt patching, checks that monitoring tools still work |
| SolarWinds | Integrity | A trusted update that carried a compromised build | Protected build systems, least privilege and egress limits for the updated software, detection of unusual behaviour (see Mistakes and corrections) |
| Capital One | Confidentiality | Misconfigured web application firewall (WAF), over-permissive IAM role | Least privilege, alerting |
| Colonial Pipeline | Availability | Remote access without MFA | MFA |

Every one of them comes down to a basic control that was missing or not working. The [Colonial Pipeline case study](learn-colonial-pipeline-case-study.md) looks at that incident in detail.

## Concepts

### The CIA triad
- **Confidentiality:** only authorised people can see the data.
- **Integrity:** data and systems aren't changed without authorisation.
- **Availability:** authorised people can reach the data and systems when they need them.

Ransomware mainly attacks availability. In **double extortion**, the attacker also steals data and threatens to leak it, so confidentiality is lost too.

The three pull against each other:
- **Confidentiality and availability:** encryption protects data, but losing the key means losing the data.
- **Integrity and availability:** strict change control protects production, but it makes changes slower.
- **Confidentiality and visibility:** encryption stops an attacker from reading traffic, but it can also stop the defender.

Data needs protection in three states: **at rest** (stored), **in transit** (moving across a network) and **in use** (being processed). Encryption covers the first two, and access control matters most for the third.

### Identity and access

| Step | Question it answers | AWS equivalent |
|---|---|---|
| Identification | Who do you say you are? | An IAM user or role name |
| Authentication | Can you prove it? | Sign-in, access keys, STS tokens |
| Authorisation | What may you do? | IAM policies |
| Accounting | What did you do? | CloudTrail |

| Access control model | Who or what decides |
|---|---|
| DAC (discretionary) | The owner of the resource |
| MAC (mandatory) | A central authority |
| RBAC (role-based) | The role a person has been given |
| ABAC (attribute-based) | Attributes of the user, the resource and the context |

- The weakness of DAC is that it relies on the owner, who may have bad intentions or share something unintentionally.
- **Shared accounts** break accounting. The log shows the account, but not which person used it, so anyone can deny an action (repudiation).

### Asset, threat, vulnerability and risk

| Term | Meaning | Flood analogy | AWS example |
|---|---|---|---|
| Asset | Something worth protecting | The house and its contents | Customer data in S3 |
| Threat | Something that could cause harm | The river rising | Attackers scanning for open buckets |
| Vulnerability | A weakness that a threat can use | No flood barrier | A bucket set to public |
| Risk | Likelihood × impact | How likely a flood is × the repair bill | Likelihood of discovery × cost of the leak |

Quantitative risk puts money on this: single loss expectancy (SLE) = asset value × exposure factor, and annual loss expectancy (ALE) = SLE × annual rate of occurrence (ARO). For example, an £80,000 asset that loses half its value once every four years gives an SLE of £40,000, an ARO of 0.25 and an ALE of £10,000 a year.

Two recovery targets go with it: **RTO** is how long you can be down, and **RPO** is how much data you can afford to lose.

### Threat modelling with STRIDE

| Letter | Threat | Property attacked | Example |
|---|---|---|---|
| S | Spoofing | Authentication | Using a stolen password to pretend to be someone |
| T | Tampering | Integrity | Changing the amount of a bank transfer in transit |
| R | Repudiation | Accountability | "I never deleted that file", with no log to prove otherwise |
| I | Information disclosure | Confidentiality | A public bucket |
| D | Denial of service | Availability | Flooding a login page |
| E | Elevation of privilege | Authorisation | A normal user becoming an administrator |

### Vulnerability vocabulary

| Term | What it is | Who runs it |
|---|---|---|
| CVE | A unique ID for one known flaw, such as CVE-2017-5638 | The CVE Program, operated by MITRE |
| CWE | A category of weakness, such as SQL injection or missing authentication | MITRE |
| CVSS | A severity score from 0 to 10 for the flaw in general | FIRST |
| EPSS | The probability that the flaw will be exploited in the next 30 days | FIRST |
| KEV | A catalogue of flaws known to have been exploited | CISA (US) |
| NVD | A database that adds scores and details to CVEs | NIST (US) |

CVSS is only one input. If EPSS is very high or the flaw is in KEV, that matters more than a small difference in CVSS. An **N-day** flaw already has a fix; a **zero-day** doesn't.

### Defence in depth

| Layer | What it protects | AWS example |
|---|---|---|
| People and processes | Human decisions | Security training, response plan |
| Perimeter and network | Traffic | Security groups, NACLs, VPC design |
| Identity | Who can act | IAM, MFA, SSO |
| Host and compute | Machines | Patching, hardened images |
| Application | Code and logic | Input validation, WAF |
| Data | The data itself | Encryption at rest, bucket policies |
| Monitoring and response | Visibility | CloudTrail, GuardDuty alerts |

- Every layer has holes. An attacker only gets through if the holes in all of them line up, which is much less likely than one control failing.
- Controls work at different times. **Preventive** controls stop an attack (MFA), **detective** controls notice it (alerts on logs) and **corrective** controls repair the damage (restoring a backup). Preventive controls fail, so detective controls matter.
- **Blast radius** is how much damage one compromise can do.
- **Secure by default** means that a product ships with its safeguards already switched on, rather than leaving the user to find and configure them.
- If a supplier is breached, customers and regulators still hold you responsible.

### Assume breach
- Prevention fails, so plan as if the attacker is already inside. An attacker has to stay hidden at every step, while a defender needs only one good catch.
- This changes how you read logs. The question becomes what an attacker could be doing with the access these logs show, not only whether an alert fired.
- **Dwell time** is how long an attacker is inside before being found.
- A **detection engineer** writes automated rules for known bad patterns. A **threat hunter** runs human-led searches, each based on a hypothesis, for what the rules missed. The loop is detect, hunt, respond and back to detect.
- A hunter needs a **baseline** of normal activity before an anomaly means anything.
- NIST CSF 2.0 groups all of this into six functions: Govern, Identify, Protect, Detect, Respond and Recover.

The Cyber Kill Chain gives the shape of an attack. For Equifax:

| Stage | What happened |
|---|---|
| Reconnaissance | Found a vulnerable web application on the internet |
| Weaponisation | Used a public exploit for the Struts flaw |
| Delivery | Sent a crafted web request |
| Exploitation | The flaw let them run commands on the server |
| Installation | Placed web shells to keep access |
| Command and control | Controlled the shells over the web |
| Actions on objectives | Moved through the network and took data |

### What a good log records
1. When it happened, with the time zone
2. Who did it (user or role)
3. What they did
4. Where it came from (source IP, host, region)
5. Which resource was affected
6. Whether it worked

Logs lose their value if clocks are wrong or not synchronised, or if an attacker can change them, so use synchronised time and immutable storage.

## What I did

I worked through seven short written exercises, A to G.

### Lab A: personal risk register
I scored three of my own assets for likelihood and impact out of 10.

| ID | Asset | Threat | Likelihood | Impact | Score | Control type | Treatment |
|---|---|---|---|---|---|---|---|
| R-01 | Laptop | Malfunction | 7 | 8 | 56 | Preventive | Regular maintenance |
| R-02 | Phone | Robbery | 2 | 8 | 16 | Preventive | Awareness of my surroundings |
| R-03 | LinkedIn account | Account takeover | 3 | 9 | 27 | Preventive | MFA |

### Lab B: classify the incident
I sorted eight short incidents by the property that was lost and noted the main cause. I kept my answers but not the incident descriptions.

| # | Property | Cause I gave |
|---|---|---|
| 1 | Confidentiality | No cyber security training |
| 2 | Integrity | No signing or verification |
| 3 | Availability | No DDoS protection |
| 4 | Confidentiality | No disk encryption |
| 5 | Integrity | Malicious intent |
| 6 | Availability | Backups not tested |
| 7 | Availability and confidentiality | The initial access method |

I recorded the eighth as a vulnerability instead of assigning a property.

### Lab C: breach autopsy of Capital One
- **Property lost:** confidentiality.
- **Asset, threat and vulnerabilities:** customer information; an external attacker; a misconfigured WAF and an over-permissive IAM role.
- **Was it a risk?** Yes. The system faced the internet, was misconfigured and had valuable data behind it.
- **IAM failure:** the role had more permissions than it needed.
- **Controls that failed:** the WAF and the IAM policy. **Control that was missing:** alerting. I also listed MFA, which was wrong (see Mistakes and corrections).
- **Evidence:** logs.
- **What would have helped most afterwards:** a detective control, because the company's own staff didn't know about the breach.
- **Kill chain:** reconnaissance (scanning a vulnerable web application); delivery and exploitation (a crafted request through the misconfigured WAF); installation (not needed, because the attacker had credentials); command and control (using the stolen credentials); actions on objectives (listing and copying S3 data).

### Lab D: CVE triage with real data

| Priority | CVE | Affects | CVSS | Severity | EPSS | In KEV |
|---|---|---|---|---|---|---|
| 1 | CVE-2021-44228 (Log4Shell) | Apache Log4j 2.0-beta9 to 2.15.0, except the security releases 2.3.1, 2.12.2 and 2.12.3 | 10.0 | Critical | 94% | Yes |
| 2 | CVE-2017-5638 | Jakarta Multipart parser in Apache Struts 2: 2.3.x before 2.3.32 and 2.5.x before 2.5.10.1 | 9.8 | Critical | 99% | Yes |
| 3 | CVE-2017-0144 (EternalBlue) | SMBv1 on Windows Vista SP2, 7 SP1, 8.1, RT 8.1 and 10 (up to 1607), and on Windows Server 2008 SP2, 2008 R2 SP1, 2012, 2012 R2 and 2016 | 8.8 | High | 99% | Yes |

CVSS scores are from NVD. The EPSS values are the ones I saw at the time, rounded to whole percentages; EPSS is recalculated every day. The 94% for Log4Shell matches the older EPSS model. The model FIRST uses now gives all three flaws a score above 99%.

### Lab E: do the maths
1. SLE = £120,000 × 0.4 = £48,000. ARO = 0.5. ALE = £24,000.
2. Before the control: £5,000 × 6 = £30,000 a year. After: £900 × 6 = £5,400. The reduction is £24,600, and after the control's cost of £1,500 the net benefit is **£23,100 a year**.
3. Two controls against a baseline ALE of £10,000:

   | Control | New ALE | Reduction | Yearly cost | Net benefit |
   |---|---|---|---|---|
   | A | £2,500 | £7,500 | £3,000 | +£4,500 |
   | B | £4,000 | £6,000 | £12,000 | -£6,000 |

   Buy A. B costs more than the risk it removes.
4. ARO = 12 ÷ 8 = 1.5. ALE = £4,000 × 1.5 = £6,000.
5. Inherent risk: 5 × 4 = 20 (High). Residual risk: 2 × 4 = 8 (Medium).

### Lab F: STRIDE on a tiny app
I drew a data-flow diagram for an app where users upload and download their CV, with a user, a server and a storage bucket. The flows were: log in and upload a PDF, request a download, return the file. One trust boundary sits between the user and the server, and a second between the server and the bucket.

| Threat | How it could happen | Control type | Control |
|---|---|---|---|
| Spoofing | Guessing or brute-forcing passwords; reusing a stolen password | Preventive | Hashed and salted passwords, varied characters (corrected below) |
| Tampering | Creating, changing or deleting other users' files | Detective | Logs of file changes, plus tested backups |
| Repudiation | A user denies changing a file | Detective | Login and activity logs |
| Information disclosure | An attacker changes the CV ID in the address and gets someone else's CV | Preventive | Random, unpredictable addresses (corrected below) |
| Denial of service | Uploading a huge number of files to fill the bucket | Preventive | DDoS protection (corrected below) |
| Elevation of privilege | A crafted request that tries to reach administrator functions | Detective and preventive | Alerts on unusual requests, RBAC, defence in depth |

### Lab G: least-privilege policy
The app's role needs four actions and nothing else:
- `s3:GetObject` and `s3:PutObject`
- `logs:CreateLogStream` and `logs:PutLogEvents`

It should never have `s3:*`, and `*` should never appear as the resource.

## What I found

- Every breach in the table maps to a property of the triad and to a missing basic control: patching, segmentation, least privilege, MFA or monitoring.
- All three CVEs in Lab D were in KEV with very high EPSS scores, so those two signals didn't separate them. I put CVE-2021-44228 first on its CVSS score of 10.
- Risk maths makes controls comparable. In Lab E, control B removed £6,000 of risk a year but cost £12,000.

## Mistakes and corrections

- **Availability.** I wrote that availability means "only the right people have access at the right time". The "only the right people" part is confidentiality. Availability means that authorised people can reach the system when they need it. A public bucket is a confidentiality failure, even though everyone can reach it.
- **MFA and Capital One.** I listed MFA as a missing control. It wouldn't have stopped this attack. Nobody logged in with a password: the attacker went through the misconfigured WAF to get temporary credentials for the server's IAM role, and used those. The controls that fit are a least-privilege role, protection of the instance metadata service (IMDSv2 blocks this kind of simple request) and an alert when a server's role credentials are used from somewhere else.
- **SolarWinds.** I gave "double-check patches" as the mitigation. The malicious update came from the vendor and carried a valid signature, so checking it would have found nothing wrong. What helps is protecting the build process on the vendor's side and, on the customer's side, limiting what the software may reach and watching how it behaves.
- **Spoofing (Lab F).** Hashing and salting protect passwords after a database is stolen. They don't stop someone from guessing at the login page. That needs MFA, throttling and a check against breached passwords. Current NIST guidance also advises against rules that demand a mix of characters.
- **Information disclosure (Lab F).** Unpredictable addresses only hide the problem. The server must check on every request that the logged-in user owns the CV.
- **Denial of service (Lab F).** DDoS protection deals with floods of traffic, not with one user filling the storage. Limits on file size, number of files and request rate fit this threat.

## Detection

The Capital One attack path is the most useful one here for later cloud work, because each step leaves evidence in AWS:
- **Role credentials taken from the metadata service ([T1552.005](https://attack.mitre.org/techniques/T1552/005/)):** requests to `169.254.169.254` that pass through a web application. The WAF or application logs may show them.
- **Role credentials used elsewhere ([T1078.004](https://attack.mitre.org/techniques/T1078/004/)):** CloudTrail events for an EC2 instance role from an IP address outside your network. GuardDuty has a finding type for this, `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS`.
- **Bulk reading from S3 ([T1530](https://attack.mitre.org/techniques/T1530/)):** `ListBuckets` followed by many `GetObject` calls from a role that normally reads little. `GetObject` only appears if S3 data events are enabled.

I haven't tested any of this in an AWS account.

## Tools used

None. These were written exercises, apart from looking up public CVE data for Lab D.
