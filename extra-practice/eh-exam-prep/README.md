# EH Practical Exam Prep

Boot-to-root machines and packet captures I worked through to prepare for the practical exam in my university's Ethical Hacking (EH) module. They aren't part of my 38-week roadmap, so they have their own folder and don't count towards its progress table.

Every lab uses the same layout: objective, environment, what I did, what I found, the screenshots, a MITRE ATT&CK mapping, a defender's view of how to detect it, and how to fix it. Where a lab includes Sigma rules, I've checked their syntax with `sigma check` but haven't tested them against real logs.

## Boot-to-root machines

All nine are from the DC series on VulnHub.

| Lab | ATT&CK techniques |
|---|---|
| [DC-1: Drupalgeddon2 to Root via SUID find](lab-dc1.md) | T1595.001, T1595.002, T1190, T1548.001 |
| [DC-2: CeWL Wordlist to Root via WordPress Brute Force and Sudo Git Escape](lab-dc2.md) | T1595.001, T1595.002, T1110.001, T1078, T1059.004, T1548.003 |
| [DC-3: Joomla SQLi to Root via eBPF double-fdput](lab-dc3.md) | T1595.001, T1595.002, T1595.003, T1190, T1110.002, T1078, T1505.003, T1059.004, T1105, T1068 |
| [DC-4: Brute-Forced SSH to Root via a NOPASSWD teehee Binary](lab-dc4.md) | T1595.001, T1110.001, T1190, T1059.004, T1078, T1552.001, T1548.003 |
| [DC-5: LFI to RCE via nginx Log Poisoning, Root through GNU Screen 4.5.0](lab-dc5.md) | T1595.001, T1190, T1059.004, T1105, T1068, T1574.006 |
| [DC-6: WordPress Password Guessing to Root via a Writable Script and Sudo Nmap](lab-dc6.md) | T1595.001, T1595.002, T1110.001, T1078, T1190, T1098, T1059.004, T1552.001, T1548.003 |
| [DC-7: Drupal Drush Shell to Root via a www-data-Writable Cron Script](lab-dc7.md) | T1595.001, T1593.003, T1552.001, T1078, T1098, T1505.003, T1059.004, T1053.003 |
| [DC-8: Drupal SQLi to Cracked Hash to Root via a Local Exim Privilege Escalation](lab-dc8.md) | T1595.001, T1595.003, T1190, T1110.002, T1078, T1505.003, T1059.004, T1105, T1068 |
| [DC-9: UNION SQLi to Port Knocking to Root via a Sudo File-Append Tool](lab-dc9.md) | T1595.001, T1190, T1110.002, T1110.004, T1078, T1552.001, T1205.001, T1548.003 |

## Packet captures

| Lab | ATT&CK techniques |
|---|---|
| [PCAP Triage Workflow: Five Wireshark Views to Orient on an Unknown Capture](lab-pcap-triage-workflow.md) | T1046 |
| [Wireshark Display Filters That Matter: Hosts, HTTP, DNS, TCP Flags and Frame Ranges](lab-pcap-display-filters.md) | T1105, T1071.001, T1071.002, T1187 |
| [DDoS, Botnet and Scan Patterns in a Packet Capture: Filters and What They Showed](lab-pcap-ddos-botnet-scan-patterns.md) | T1071.001, T1571, T1105, T1496.002 |

[← Back to the main portfolio](../../README.md)
