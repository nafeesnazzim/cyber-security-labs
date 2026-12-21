---
title: "DC-4: Brute-Forced SSH to Root via a NOPASSWD teehee Binary"
type: lab
section: "Extra practice: EH practical exam prep"
source: VulnHub
attack: [T1595.001, T1110.001, T1190, T1059.004, T1078, T1552.001, T1548.003]
tools: [netdiscover, Nmap, Burp Suite, Hydra, netcat, SSH]
tags: [vulnhub, boot2root, command-injection, password-guessing, sudo, privilege-escalation]
---

# DC-4: Brute-Forced SSH to Root via a NOPASSWD teehee Binary

## Objective

Fully compromise DC-4 (VulnHub) from my own Kali machine on a VirtualBox host-only network. The box has one flag and needs root.

## Environment

- Attacker: Kali Linux on the VirtualBox host-only network
- Target: DC-4 (VulnHub), 192.168.56.116, mapped to `dc-4` in `/etc/hosts`

## What I did

1. Found the target with a netdiscover ARP scan, then ran a service scan (`-A` covers Nmap's 1,000 most common ports):
   ```
   nmap -A 192.168.56.116
   ```
   Two ports were open: 22 (OpenSSH 7.4p1, Debian) and 80 (nginx 1.15.10, page title "System Tools").

2. Added `192.168.56.116 dc-4` to `/etc/hosts`. The site is a plain "Admin Information Systems Login" form with nothing else exposed.

3. Captured a login attempt in Burp Suite and ran it through Intruder, trying a password wordlist against `username=admin`. Every response was a `302`, but the one for `happy` was 718 bytes long while the failures were all 557 bytes. Its body said "You are currently logged in", which confirmed `admin:happy`.

4. Logged in as `admin`. The "System Tools" page has a **Command** link with three fixed choices: **List Files**, **Disk Usage** and **Disk Free**. Each one sends a `radio` parameter to `command.php`, which runs the matching command (such as `ls -l`) and shows the output.

5. The server doesn't validate `radio`. In Burp Repeater, changing its value to `cat+/etc/passwd` returned the whole file, including three ordinary users: `charles`, `jim` and `sam`.

6. Replaced the value with a Python one-liner that opens a socket back to my machine on port 4242 and starts `/bin/sh`. That gave me a shell as `www-data`.

7. Ran a password attack against SSH with the three usernames and a password list called `old-passwords.bak`:
   ```
   hydra -L users -P old-passwords.bak <target> ssh
   ```
   It found a valid password for `jim` within four minutes.

8. Logged in over SSH as `jim`. His home directory held a `backups/` folder, a script called `test.sh` and a `mbox` file with only a test message from root. The useful mail was in `/var/mail/jim`: a holiday message from **Charles** with his own account password in plain text.

9. Ran `su charles` with that password. `sudo -l` showed that `charles` can run one command as root without a password: `/usr/bin/teehee`. It behaves like `tee`: it writes whatever it is given to a file and also prints it. Run through `sudo`, it can write to any file on the system as root.

10. Added a new user with root's user ID by appending a line to `/etc/passwd`:
    ```
    echo "xtx::0:0:root:/root:/bin/bash" | sudo teehee -a /etc/passwd
    su xtx
    ```
    `xtx` needed no password because the password field in that line is empty.

11. Confirmed root with `whoami`, then read `/root/flag.txt`, the box's own congratulations message.

## What I found

Several separate, avoidable weaknesses stacked on top of each other:

- The admin login had a common password and no lockout, so Burp Intruder could simply try a list.
- The "System Tools" page passed the `radio` parameter straight to a shell command. This is OS command injection, with no input validation at all.
- SSH accepted repeated password guesses, and `jim` used a password from an old list.
- A colleague's password had been sent in plain text by email.
- A `sudo` rule let `charles` run `teehee` as root on any file. One appended line in `/etc/passwd` is enough to create a root account.

## How I found it

### Recon and the admin login

1. netdiscover ARP scan of the host-only network

   ![netdiscover ARP scan of the host-only network](images/dc4/01.png)

2. `nmap -A` against 192.168.56.116: only SSH and nginx

   ![nmap -A against 192.168.56.116: only SSH and nginx](images/dc4/02.png)

3. The `dc-4` entry in `/etc/hosts`

   ![The dc-4 entry in /etc/hosts](images/dc4/03.png)

4. The "Admin Information Systems Login" page

   ![The "Admin Information Systems Login" page](images/dc4/04.png)

5. Burp Intruder results: `happy` stands out at 718 bytes

   ![Burp Intruder results: happy stands out at 718 bytes](images/dc4/05.png)

6. The Intruder response for `happy`: "You are currently logged in"

   ![The Intruder response for happy: "You are currently logged in"](images/dc4/06.png)

7. System Tools page after logging in as `admin`

   ![System Tools page after logging in as admin](images/dc4/07.png)

### Command injection and a shell as www-data

8. The three fixed "Run Command" choices, with the `ls -l` output

   ![The three fixed "Run Command" choices, with the ls -l output](images/dc4/08.png)

9. Burp Repeater: `radio` changed to `cat /etc/passwd`

   ![Burp Repeater: radio changed to cat /etc/passwd](images/dc4/09.png)

10. Burp Repeater: Python reverse shell in the `radio` parameter

    ![Burp Repeater: Python reverse shell in the radio parameter](images/dc4/10.png)

11. Shell as `www-data`

    ![Shell as www-data](images/dc4/11.png)

### From one account to the next, then root

12. Hydra finding a valid SSH password for `jim`

    ![Hydra finding a valid SSH password for jim](images/dc4/12.png)

13. SSH session as `jim`

    ![SSH session as jim](images/dc4/13.png)

14. `jim`'s home directory: `backups`, `mbox` and `test.sh`

    ![jim's home directory: backups, mbox and test.sh](images/dc4/14.png)

15. `mbox`: a test message from root

    ![mbox: a test message from root](images/dc4/15.png)

16. `/var/mail/jim`: the message from Charles with his password

    ![/var/mail/jim: the message from Charles with his password](images/dc4/16.png)

17. `su charles`, then `sudo -l`: NOPASSWD for `/usr/bin/teehee`

    ![su charles, then sudo -l: NOPASSWD for /usr/bin/teehee](images/dc4/17.png)

18. Adding a root-level user to `/etc/passwd` with `teehee`

    ![Adding a root-level user to /etc/passwd with teehee](images/dc4/18.png)

19. Root shell and the flag

    ![Root shell and the flag](images/dc4/19.png)

## MITRE ATT&CK mapping

| Tactic | Technique | How it applies here |
|---|---|---|
| Reconnaissance | [T1595.001 Active Scanning: Scanning IP Blocks](https://attack.mitre.org/techniques/T1595/001/) | netdiscover host sweep and Nmap service scan |
| Credential Access | [T1110.001 Brute Force: Password Guessing](https://attack.mitre.org/techniques/T1110/001/) | Wordlists tried against the web login (Burp Intruder) and SSH (Hydra) |
| Initial Access | [T1190 Exploit Public-Facing Application](https://attack.mitre.org/techniques/T1190/) | Command injection through the `radio` parameter |
| Execution | [T1059.004 Command and Scripting Interpreter: Unix Shell](https://attack.mitre.org/techniques/T1059/004/) | Shell as `www-data` through the injected command |
| Initial Access | [T1078 Valid Accounts](https://attack.mitre.org/techniques/T1078/) | Logins as `admin`, `jim` and `charles` with recovered passwords |
| Credential Access | [T1552.001 Unsecured Credentials: Credentials In Files](https://attack.mitre.org/techniques/T1552/001/) | Password in a mail file in `/var/mail` |
| Privilege Escalation | [T1548.003 Abuse Elevation Control Mechanism: Sudo and Sudo Caching](https://attack.mitre.org/techniques/T1548/003/) | NOPASSWD `sudo` rule for `teehee` |

## Detection

- **Password attack on the login form:** many `POST` requests to `login.php` from one source with the same username and different passwords. Here every response was a `302`, so status codes alone don't separate success from failure. Use the application's own login log or the response size.
- **Command injection through `radio`:** `command.php` should only ever see three fixed values. Any other value, especially one with shell metacharacters (`;`, `|`, backticks, `$(`) or `python`, `nc` or `cat`, is a clear signal. It travels in the POST body, so this needs a WAF or application logging.
- **Reverse shell:** `www-data` starting `python`, `nc` or `/bin/sh`.
- **SSH password attack:** repeated failures for several usernames from one source in the `sshd` log, followed by a success.
- **`teehee` escalation:** `sudo` running any command with `/etc/passwd`, `/etc/shadow` or `/etc/sudoers` as an argument.

Two example Sigma rules. The first looks at the `sudo` command and the second at the file write. The syntax of both has been checked with `sigma check`, but I haven't tested them against real logs.

```yaml
title: Sudo Command With an Account File as an Argument
id: f3443f69-bd30-4f10-a4d9-443e06b52492
status: experimental
description: Detects a command started by sudo that names an account or sudoers file, as in abuse of a sudo rule for tee or a similar file-writing tool.
tags:
    - attack.privilege-escalation
    - attack.t1548.003
logsource:
    category: process_creation
    product: linux
detection:
    selection:
        ParentImage|endswith: '/sudo'
        CommandLine|contains:
            - '/etc/passwd'
            - '/etc/shadow'
            - '/etc/sudoers'
    filter_main_read_only:
        Image|endswith:
            - '/cat'
            - '/grep'
            - '/ls'
    condition: selection and not 1 of filter_main_*
falsepositives:
    - Administrators who edit these files with sudo
    - Configuration management or backup jobs
level: medium
```

```yaml
title: Write to the Passwd File by an Unexpected Process
id: dbbf2225-8c20-4884-93d3-423b535c3ad3
status: experimental
description: Detects a process other than the standard account tools writing to /etc/passwd.
tags:
    - attack.privilege-escalation
    - attack.t1548.003
logsource:
    category: file_event
    product: linux
detection:
    selection:
        TargetFilename: '/etc/passwd'
    filter_main_account_tools:
        Image:
            - '/usr/sbin/useradd'
            - '/usr/sbin/usermod'
            - '/usr/sbin/userdel'
            - '/usr/sbin/vipw'
            - '/usr/bin/chfn'
            - '/usr/bin/chsh'
    condition: selection and not 1 of filter_main_*
falsepositives:
    - Configuration management tools such as Ansible or Puppet
    - Package installation scripts that add service accounts
level: high
```

The filter uses full paths so that a renamed copy in another folder doesn't pass. `teehee` appends to a file that already exists, and some sensors only log new files, so the second rule needs telemetry that records changes, such as an auditd watch on `/etc/passwd` or file-integrity monitoring.

## Fix/remediation

- Validate `radio` on the server against the three allowed values, and don't build shell commands from user input.
- Add lockout or throttling and stronger passwords for the admin login, and MFA if possible.
- Use SSH keys instead of passwords, and limit repeated attempts (for example with fail2ban).
- Never send passwords by email. Give a colleague delegated access instead.
- Remove the `teehee` rule from sudoers. Any `sudo` rule for a tool that writes to a path the user chooses is effectively full root.

## Tools used

netdiscover, Nmap, Burp Suite (Intruder and Repeater), a Python reverse shell, netcat, Hydra and SSH.

---

[← DC-3](lab-dc3.md) · [All EH practical exam prep labs](README.md) · [DC-5 →](lab-dc5.md)
