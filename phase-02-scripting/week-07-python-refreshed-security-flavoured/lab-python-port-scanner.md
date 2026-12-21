---
title: "Python TCP Port Scanner"
type: lab
section: "Phase 2, Week 7"
source: Home lab
attack: []
tools: [Python, socket]
tags: [python, port-scanning, networking, tooling]
---

# Python TCP Port Scanner

Source code: [`port-scanner/port_scanner.py`](port-scanner/port_scanner.py)

## Objective

Write a small TCP connect scanner with Python's standard library, to see what a port scan does at the socket level.

## Environment

- Python 3.10 or later, with no extra packages
- Tested against hosts in my isolated [home lab](../../phase-01-foundations/week-04-linux-command-line-part-1/lab-homelab-build.md). Only run it against machines you own or are authorised to test.

## What I did

For each port in the chosen range, the scanner attempts a full TCP connection with `connect_ex`. A return value of 0 means the handshake completed, so the port is reported as open, together with its usual service name. A thread pool scans many ports at once, because a port that never answers takes the full timeout.

### Usage
```bash
# Scan the first 1024 ports of a lab VM
python3 port-scanner/port_scanner.py 192.168.56.101

# Scan specific ports
python3 port-scanner/port_scanner.py 192.168.56.101 -p 22,80,443

# Full range with a longer timeout and fewer parallel connections
python3 port-scanner/port_scanner.py 192.168.56.101 -p 1-65535 -t 1 -w 50
```

| Option | Meaning | Default |
|---|---|---|
| `-p` | Ports: a list (`22,80,443`), a range (`1-1024`) or both | `1-1024` |
| `-t` | Timeout per port, in seconds | `0.5` |
| `-w` | Parallel connections | `100` |

### Output format
```
Scanning <target> (<number of ports> ports)...
  <port>/tcp open  <service>
Done: <count> open port(s) found.
```

## Limits

- **Closed and filtered look the same.** The scanner only reports open ports. It doesn't separate a port that refused the connection from one that never answered, which Nmap does.
- **The service name is a guess.** It comes from the standard port list on the scanning machine, not from what the port replies. SSH on port 80 would be shown as `http`.
- **TCP over IPv4 only.** It doesn't scan UDP or IPv6.
- **A short timeout can miss ports.** On a slow network, 0.5 seconds may not be enough.
- **Input isn't checked.** A malformed port list or an unknown host name ends in a Python error.

## Detection

This is a noisy way to scan. Every open port completes a full handshake, so the service itself can log the connection, and every closed port answers with a reset. One source reaching many ports in a short time is the pattern to alert on. My [packet-capture triage lab](../../extra-practice/eh-exam-prep/lab-pcap-triage-workflow.md) has a draft Sigma rule for it.

## Tools used

Python (`socket`, `argparse`, `concurrent.futures`).
