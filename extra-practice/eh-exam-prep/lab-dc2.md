---
title: "DC-2: CeWL Wordlist to Root via WordPress Brute Force and Sudo Git Escape"
type: lab
section: "Extra practice: EH practical exam prep"
source: VulnHub
attack: [T1595.001, T1595.002, T1110.001, T1078, T1059.004, T1548.003]
tools: [Nmap, CeWL, WPScan, SSH, vi, sudo, git]
tags: [vulnhub, boot2root, wordpress, restricted-shell, sudo, privilege-escalation]
---

# DC-2: CeWL Wordlist to Root via WordPress Brute Force and Sudo Git Escape

## Objective

Continuing from [DC-1](lab-dc1.md), compromise DC-2 (VulnHub) from host discovery through to root, as further practice for my Ethical Hacking module's practical exam.

## Environment

- Attacker: Kali Linux, 192.168.56.102 on the VirtualBox host-only network. The first screenshot also shows a second adapter on VirtualBox's NAT network (10.0.2.15).
- Target: DC-2 (VulnHub), 192.168.56.114, found with `nmap -sn` and mapped to the name `dc-2` in `/etc/hosts`. The site's own links point at that name, so browsing by IP address alone breaks navigation.

## What I did

1. Confirmed my attacker IP with `ip a`: `eth1` on `192.168.56.102`.
2. Swept the host-only network for live hosts: `nmap -sn 192.168.56.0/24`, which turned up `192.168.56.114` as the target.
3. Added `192.168.56.114 dc-2` to `/etc/hosts`.
4. Scanned all ports and service versions: `nmap -sV -p- -T5 dc-2`. Two services: Apache 2.4.10 on port 80, and OpenSSH 6.7p1 on the non-standard port 7744.
5. Port 80 served a WordPress site ("DC-2: Just another WordPress site") with a public "Flag" page in the menu.
6. The Flag page held **Flag 1**: a hint that the usual wordlists wouldn't work, that I might need to "be cewl", and to log in as one user to find the next flag.
7. Followed the hint and ran CeWL against the site to build a wordlist from its own page content: `cewl http://dc-2 | tee our_wordlist`.
8. Enumerated WordPress users with WPScan: `wpscan --url http://dc-2 -e u`. It also identified WordPress 4.7.10 and an enabled XML-RPC endpoint.
9. WPScan found three users: `admin`, `jerry` (through the WP JSON API) and `tom` (through author-ID enumeration).
10. Saved the two non-default usernames to a file, `creds`.
11. Ran a password attack with those usernames and the CeWL wordlist: `wpscan --url http://dc-2 -U creds -P our_wordlist`.
12. It worked through XML-RPC and found valid passwords for both `jerry` and `tom`.
13. Logged in to `/wp-admin` as `jerry` with the discovered password.
14. Found **Flag 2** on an internal WordPress page: a hint that if WordPress can't be exploited there is another entry point, which matches the SSH service from the first scan.
15. Logged in over SSH as `tom` on port 7744, using the password WPScan had found for that account.
16. Landed in a restricted shell (`rbash`). `ls -la` showed `flag3.txt` in the home directory, but `cat` failed with "command not found" because `PATH` was limited to a small directory of allowed commands.
17. Checked which commands were allowed: `ls -la /home/tom/usr/bin` listed links for `less`, `ls`, `scp` and `vi`.
18. `vi` is a documented restricted-shell escape (GTFOBins): opened it, ran `:set shell=/bin/sh`, then `:shell` to start an unrestricted shell.
19. From that shell, set a normal `PATH` so that ordinary commands such as `cat` would work again.
20. Read `flag3.txt`, which gave **Flag 3**: a riddle that points at the `su` command and at Jerry.
21. Switched to `jerry` with `su jerry`, using the same password WPScan had found.
22. Checked jerry's sudo rights: `sudo -l` showed `(root) NOPASSWD: /usr/bin/git`, so jerry can run `git` as root without a password.
23. `sudo git` is a documented GTFOBins privilege-escalation path. Ran `sudo git -p help config`, which opens a pager, and typed `!/bin/sh` in the pager to start a shell. Confirmed root with `whoami`.
24. Confirmed full privileges as root: `sudo -l` showed `(ALL : ALL) ALL`.
25. Read the final flag, `/root/final-flag.txt`, which returned the VM's congratulations message.

## What I found

- WordPress 4.7.10 (flagged as insecure by WPScan) answered 450 XML-RPC login attempts in 23 seconds without any lockout, so a wordlist attack against two known usernames succeeded. A generic wordlist might not have worked, but one built from the site's own content did.
- The WordPress passwords also worked for SSH and `su`, so one weak login gave access to the operating system.
- The restricted SSH shell for `tom` still allowed `vi`, which can start any shell, so the restriction was easy to bypass.
- A `sudoers` entry let `jerry` run `/usr/bin/git` as root without a password. Because `git` can open a pager that starts a shell, this was equivalent to unrestricted root access.

## How I found it

1. Attacker IP addresses from `ip a`

   ![Attacker IP addresses from ip a](images/dc2/1.png)

2. `nmap -sn` sweep of the host-only network

   ![nmap -sn sweep of the host-only network](images/dc2/2.png)

3. The `dc-2` entry in `/etc/hosts`

   ![The dc-2 entry in /etc/hosts](images/dc2/3.png)

4. Full port and version scan of `dc-2`

   ![Full port and version scan of dc-2](images/dc2/4.png)

5. DC-2 WordPress home page

   ![DC-2 WordPress home page](images/dc2/5.png)

6. Flag 1, hinting at CeWL

   ![Flag 1, hinting at CeWL](images/dc2/6.png)

7. CeWL building a wordlist from the site

   ![CeWL building a wordlist from the site](images/dc2/7.png)

8. WPScan findings, including XML-RPC and WordPress 4.7.10

   ![WPScan findings, including XML-RPC and WordPress 4.7.10](images/dc2/8.png)

9. WPScan identifying `admin`, `jerry` and `tom`

   ![WPScan identifying admin, jerry and tom](images/dc2/9.png)

10. The `creds` file with the two usernames

    ![The creds file with the two usernames](images/dc2/10.png)

11. Starting the WPScan password attack

    ![Starting the WPScan password attack](images/dc2/11.png)

12. Valid passwords found for `jerry` and `tom`

    ![Valid passwords found for jerry and tom](images/dc2/12.png)

13. WordPress dashboard as `jerry`

    ![WordPress dashboard as jerry](images/dc2/13.png)

14. Flag 2, pointing at another entry point

    ![Flag 2, pointing at another entry point](images/dc2/14.png)

15. SSH login as `tom` on port 7744

    ![SSH login as tom on port 7744](images/dc2/15.png)

16. Restricted shell: `flag3.txt` is visible but `cat` is not found

    ![Restricted shell: flag3.txt is visible but cat is not found](images/dc2/16.png)

17. Commands allowed in the restricted shell

    ![Commands allowed in the restricted shell](images/dc2/17.png)

18. Setting the shell from inside `vi`

    ![Setting the shell from inside vi](images/dc2/18.png)

19. Setting a normal `PATH` in the unrestricted shell

    ![Setting a normal PATH in the unrestricted shell](images/dc2/19.png)

20. Flag 3, hinting at `su`

    ![Flag 3, hinting at su](images/dc2/20.png)

21. Switching to `jerry` with `su`

    ![Switching to jerry with su](images/dc2/21.png)

22. `sudo -l` as `jerry`: NOPASSWD for `/usr/bin/git`

    ![sudo -l as jerry: NOPASSWD for /usr/bin/git](images/dc2/22.png)

23. Root shell from the `git` pager

    ![Root shell from the git pager](images/dc2/23.png)

24. `sudo -l` as root

    ![sudo -l as root](images/dc2/24.png)

25. Contents of `final-flag.txt`

    ![Contents of final-flag.txt](images/dc2/25.png)

## MITRE ATT&CK mapping

| Tactic | Technique | How it applies here |
|---|---|---|
| Reconnaissance | [T1595.001 Active Scanning: Scanning IP Blocks](https://attack.mitre.org/techniques/T1595/001/) | Nmap host sweep and full port and version scan |
| Reconnaissance | [T1595.002 Active Scanning: Vulnerability Scanning](https://attack.mitre.org/techniques/T1595/002/) | WPScan against the WordPress site |
| Credential Access | [T1110.001 Brute Force: Password Guessing](https://attack.mitre.org/techniques/T1110/001/) | Site-specific wordlist tried against WordPress XML-RPC |
| Initial Access | [T1078 Valid Accounts](https://attack.mitre.org/techniques/T1078/) | WordPress passwords reused for SSH and `su` |
| Execution | [T1059.004 Command and Scripting Interpreter: Unix Shell](https://attack.mitre.org/techniques/T1059/004/) | Restricted-shell escape through `vi` |
| Privilege Escalation | [T1548.003 Abuse Elevation Control Mechanism: Sudo and Sudo Caching](https://attack.mitre.org/techniques/T1548/003/) | `sudo git` pager escape to root |

## Detection

- **Web layer:** a burst of POST requests to `xmlrpc.php` from one source in a short window is the classic WordPress XML-RPC password attack. Alert on it whether the wordlist is generic or site-specific.
- **Host layer (restricted-shell escape):** an unrestricted shell started by an interactive editor or pager (`vi`, `vim`, `less`, `man`) inside a restricted account is a strong signal, because those accounts have no legitimate reason to do it.
- **Host layer (sudo escape):** `sudo` running `git`, followed by a pager that starts a shell as root, is unusual in normal `git` use.

Example Sigma rule. The syntax has been checked with `sigma check`, but I haven't tested it against real logs.

```yaml
title: Shell Spawned From a Text Editor or Pager on Linux
id: dc0b08b7-f58f-4427-a0fa-e234330cbb09
status: experimental
description: Detects a shell started by an editor or pager, a common way out of a restricted shell or a sudo rule.
tags:
    - attack.execution
    - attack.t1059.004
    - attack.privilege-escalation
    - attack.t1548.003
logsource:
    category: process_creation
    product: linux
detection:
    selection:
        ParentImage|endswith:
            - '/vi'
            - '/vim'
            - '/vim.basic'
            - '/vim.tiny'
            - '/less'
            - '/man'
        Image|endswith:
            - '/sh'
            - '/bash'
            - '/dash'
    condition: selection
falsepositives:
    - Administrators who shell out of an editor or pager on purpose
level: medium
```

On Debian, `vi` is usually a link to `vim.tiny` or `vim.basic` and `/bin/sh` is a link to `dash`, so the rule lists the real binaries too. For accounts that should only ever have a restricted shell, I would raise the level to high.

## Fix/remediation

- Limit login attempts on WordPress's XML-RPC endpoint, or disable it if it isn't used, and update WordPress to a supported version.
- Don't reuse one password for a web application and the operating system.
- Don't allow an editor or pager such as `vi`, `vim` or `less` in a restricted shell. GTFOBins documents a shell escape for each of them. A restricted shell needs a command set with no way to start another program.
- Remove the `NOPASSWD: /usr/bin/git` sudoers entry, or replace it with a narrow, non-interactive script. Several `git` features can start a shell, so any `sudo git` rule is effectively full root.
- Review sudoers regularly against a known-good baseline and check new entries against GTFOBins before approving them.

## Tools used

Nmap, CeWL, WPScan, SSH, vi (GTFOBins shell escape), sudo and git (GTFOBins privilege escalation).

---

[← DC-1](lab-dc1.md) · [All EH practical exam prep labs](README.md) · [DC-3 →](lab-dc3.md)
