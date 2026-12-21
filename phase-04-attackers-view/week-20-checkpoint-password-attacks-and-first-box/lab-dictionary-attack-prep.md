---
title: "Dictionary Attack Prep: Login Responses and Wordlists"
type: lab
section: "Phase 4, Week 20"
source: LabEx guided lab
attack: [T1110.001]
tools: [head, web browser]
tags: [brute-force, dictionary-attack, authentication, wordlists, user-enumeration]
---

# Dictionary Attack Prep: Login Responses and Wordlists

## Objective

Understand how a web login responds to failed attempts, and how a ready-made password list makes guessing practical. This lab covers the preparation stage only. I haven't run an automated attack against this login page.

## Environment

- LabEx guided lab, built for this exercise. No real system was targeted.
- Target: the lab's own login page
- Wordlist: `/home/labex/project/500-worst-passwords.txt`

## Concepts

| Term | What it means |
|---|---|
| Brute-force attack | Systematically trying many credentials until one works. |
| Dictionary attack | A brute-force attack that uses a list of likely passwords (a *wordlist*) instead of every possible combination. |
| Wordlist | A text file of candidate passwords, usually ordered by how common they are (e.g. `500-worst-passwords.txt`, `rockyou.txt`). |
| User enumeration | Working out which usernames exist from differences in a system's responses (error text, response time, status code). Generic errors defeat the text-based version. |
| Online vs offline attack | *Online:* guessing against a live login (throttling and lockouts apply). *Offline:* cracking stolen password hashes locally at full hardware speed. This lab is online. |

## What I did

1. Submitted several wrong username and password combinations to the login page and noted each response.
2. Opened the lab's wordlist, a list of the most commonly used weak passwords.
3. Read the first 10 entries to see what an attacker would try first:
   ```bash
   head -n 10 500-worst-passwords.txt
   ```

## What I found

- **The error text doesn't reveal usernames.** Every failed attempt returned the same message, `Invalid Username or Password!`. An attacker can't use that text to build a list of valid accounts first.
- **Weak passwords are predictable.** The top of the wordlist is made of short, common passwords. A dictionary attack tries these first, which is far more efficient than trying every combination.
- **Guessing by hand is the same attack, only slower.** Tools such as Hydra run the same loop much faster.

## How I found it

1. The login page returns the same generic message for wrong credentials

   ![Generic error message returned for incorrect credentials](https://github.com/user-attachments/assets/d89c03cc-042d-4fb6-a994-9e5178f7ae51)

2. The first 10 lines of `500-worst-passwords.txt`, read with `head`

   ![First 10 lines of 500-worst-passwords.txt](https://github.com/user-attachments/assets/3e87cb6b-34bf-4723-827e-c2bd7230340a)

## Mistakes and corrections

- **Generic errors aren't "security through obscurity".** That was my first description. The correct term is **preventing user enumeration**, which is a deliberate and recognised control.
- **Complexity isn't strength.** Length and blocking common passwords matter more than complexity rules. A password such as `Password1!` meets most complexity rules and still appears in lists of leaked passwords.

## MITRE ATT&CK mapping

| Tactic | Technique | How it applies here |
|---|---|---|
| Credential Access | [T1110.001 Password Guessing](https://attack.mitre.org/techniques/T1110/001/) | Guessing passwords by hand against a live login page, and preparing the wordlist an automated attack would use |

## Detection

What it looks like in the logs: many failed login requests (`POST` to the login endpoint) from a single source IP in a short window, often cycling through usernames or passwords in wordlist order, and often with a non-browser User-Agent once a tool like Hydra is used.

Log sources: web server access logs, application authentication logs, WAF logs.

Draft Sigma rule. The syntax has been checked with `sigma check`, but I haven't tested it against real logs. The first part matches a single login request, and the second part counts them:
```yaml
title: Web Login POST Request
id: 32ea74a2-ea47-4c66-bb39-4c4f541f9893
name: web_login_post
status: experimental
description: A POST request to a login page. Base rule for the correlation below.
tags:
    - attack.credential-access
    - attack.t1110.001
logsource:
    category: webserver
detection:
    selection:
        cs-method: 'POST'
        cs-uri-stem|contains: 'login'
    condition: selection
falsepositives:
    - Normal logins
level: informational
---
title: Possible Web Login Brute Force
id: c1a3f224-df47-4a84-a27a-e86baebf3cee
status: experimental
description: Many login requests from one IP address in a short time, typical of dictionary attacks with tools such as Hydra.
tags:
    - attack.credential-access
    - attack.t1110.001
correlation:
    type: event_count
    rules:
        - web_login_post
    group-by:
        - c-ip
    timespan: 5m
    condition:
        gte: 20
falsepositives:
    - Many users behind one shared address, such as an office or a VPN
level: medium
```
Tuning notes: the threshold of 20 in 5 minutes is a starting guess. The rule counts every login request, not only failures, because a web access log often can't tell them apart: many login pages return the same status code either way. The application's own login log is the better source for counting failures.

## Fix/remediation

- **Keep generic error messages.** This page already does it right.
- **Throttle and lock out:** limit failed attempts per account and per source IP. The UK's Cyber Essentials scheme expects brute-force protection, such as locking or throttling after no more than 10 unsuccessful attempts.
- **Block common passwords:** check new passwords against a deny-list of known weak ones. The UK NCSC recommends this over forcing complexity rules.
- **Multi-factor authentication:** a guessed password alone is then no longer enough.
- **Monitor and alert** on failed-login bursts (see the detection above).

## Tools used

Web browser (manual login attempts) and `head` in the LabEx lab environment.
