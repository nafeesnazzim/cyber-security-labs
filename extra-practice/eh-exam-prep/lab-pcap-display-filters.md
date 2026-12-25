---
title: "Wireshark Display Filters That Matter: Hosts, HTTP, DNS, TCP Flags and Frame Ranges"
type: lab
section: "Extra practice: EH practical exam prep"
source: Packet capture analysis
attack: [T1105, T1071.001, T1071.002, T1187]
tools: [Wireshark]
tags: [wireshark, pcap, display-filters, http, smb, dns]
---

# Wireshark Display Filters That Matter: Hosts, HTTP, DNS, TCP Flags and Frame Ranges

## Objective

Build a short, reusable cheat-sheet of display filters and prove each one against a real capture. This was preparation for the practical exam in my Ethical Hacking module, so the goal was speed: type the filter, read the answer.

## Environment

- Analysis only: I opened a saved capture in Wireshark and sent nothing to a live system.
- Capture: a public training capture (Unit 42 Wireshark quiz, dated 2023-03-07) with 9,936 packets from an Active Directory lab network
- Main hosts: workstation 172.16.1.137 (`DESKTOP-3GJL3PV`) and domain controller 172.16.1.16 (`PCAPWORKSHOP-DC`)

## What I did

I grouped the filters by what they answer, wrote them down, then ran them against the capture and took a screenshot of each result. The one exception is `icmp`, which I listed but have no result for.

| Group | Filter |
|---|---|
| Host | `ip.addr == 172.16.1.137`, `ip.addr == 172.16.1.16`, `ip.addr == 62.173.149.243`, `ip.addr == 62.173.140.103 \|\| ip.addr == 62.173.138.138`, `ip.addr == 46.8.19.32 && tcp.port == 445`, `ip.addr == 193.233.175.18` |
| HTTP | `http.request`, `http.request.method == "POST"`, `http.request.uri contains "/drew/"`, `http.request.uri contains ".rar"`, `http.host contains "unapromo"`, `http.response.code == 200` |
| DNS | `dns.qry.name contains "pcapworkshop"`, `... contains "wpad"`, `... contains "microsoft"` |
| TCP flags | `tcp.flags.syn == 1 && tcp.flags.ack == 0`, `tcp.flags.syn == 1 && tcp.flags.ack == 1`, `tcp.flags.reset == 1`, `tcp.analysis.retransmission` |
| Other | `arp`, `arp.opcode == 1`, `icmp`, `frame.len > 1000`, `tcp.port == 88 \|\| tcp.port == 389` |
| Frame ranges | `frame.number >= 2341 && frame.number <= 2475`, `frame.number >= 2492 && frame.number <= 6817`, `frame.number >= 3594 && frame.number <= 6844` |

The hostnames and addresses in the host group came from reading the capture first; the frame ranges bracket the interesting bursts I found with the other filters.

## What I found

All times are 2023-03-07, capture clock.

- **The victim workstation is 172.16.1.137** (`DESKTOP-3GJL3PV`). It is in 9,829 of the 9,936 packets (98.9 %). The domain controller is 172.16.1.16 (`PCAPWORKSHOP-DC`, domain `pcapworkshop.net`), 1,651 packets.
- **Direct download of archives over plain HTTP:** from 62.173.149.243 (`free.ds`) the workstation fetched `/stilak32.rar` (07:37:19), `/stilak64.rar` (07:37:20), `/cook32.rar` (07:38:18) and `/cook64.rar` (07:38:20), each answered `200 OK (application/x-rar-compressed)`.
- **Earlier download:** `GET /mise/Cliente.zip` from `unapromo.com` at 07:31:56, answered `200 OK (application/zip)` within half a second.
- **SMB to a public address, 29 seconds later:** at 07:32:25 the workstation opened TCP 445 to **46.8.19.32** (a public IP, not the domain controller). The session did an NTLMSSP exchange, then tree-connected `\\46.8.19.32\IPC$` and `\\46.8.19.32\mise`. Authentication used `PCAPWORKSHOP\DESKTOP-3GJL3PV$` first, then the domain user `PCAPWORKSHOP\sherita.kolb`. Later in the same conversation there are repeated Create/Close requests for `server.exe`, and a Create Request for `server.dbg`.
- **`/drew/` beaconing pattern:** 60 packets match `http.request.uri contains "/drew/"`, counting requests and their responses. Each request is a GET (or POST) to a long random-looking path under `/drew/`, sent to a rotating set of hostnames and addresses. From about 07:40 to 08:02 the requests arrive roughly once a minute, each answered `200 OK`.
- **Three POSTs** (07:37:31, 07:37:38, 07:38:31) went to the same host (`avigroup2.unassigned.planetahost...`); the first POST was retransmitted three times and drew duplicate ACKs.
- **DNS:** 52 packets involve `pcapworkshop`, 20 are `wpad` packets (10 lookups, all answered "No such name" by the DC), and 46 involve `microsoft` (Windows telemetry and update names). The `wpad` failures are normal Windows proxy auto-discovery noise, so they are baseline rather than malicious.
- **TCP flags:** 173 SYN+ACK packets; 108 reset packets (a burst against Google, Akamai and Microsoft hosts at 07:32:05, shortly after the 07:31:56 download, then resets to and from the DC on ports 88, 135, 389 and 445); 34 retransmissions. Connections to **193.233.175.18** never completed: three separate attempts (07:50:27, 07:51:32, 08:03:56), each a SYN, two retransmitted SYNs, then a RST/ACK from the target. That is 12 packets in total. The first two fall exactly in the gap in the one-minute `/drew/` requests (between 07:49:27 and 07:52:56) and the third comes one minute after the last one, so this address looks like another server in the same rotation that was down.
- **Large frames:** 3,531 packets (35.5 %) are longer than 1,000 bytes; the first rows are TLS Application Data from `www.google.com`, so size alone is not suspicious here.
- **Domain traffic:** 614 packets on ports 88 or 389 are normal Kerberos and LDAP between the workstation and the DC (LDAP bind and search for the machine's own computer object).
- **ARP:** 105 ARP packets, 54 of them requests; ordinary "who has 172.16.1.1 / .16 / .137" traffic between the workstation, DC and gateway.

I did not record a verdict on what the traffic is. The sequence above (archive and zip downloads over HTTP, SMB to an external IP, periodic GETs to many different hosts) is what a defender would call suspicious; I have not identified the malware family and do not claim to.

## How I found it

### Host filters

1. `ip.addr == 172.16.1.137`: 9,829 of 9,936 packets

   ![ip.addr == 172.16.1.137: 9,829 of 9,936 packets](images/pcap-filters/hosts/1.png)

2. `ip.addr == 172.16.1.16`, 1,651 packets: DNS to the domain controller

   ![ip.addr == 172.16.1.16, 1,651 packets: DNS to the domain controller](images/pcap-filters/hosts/2.png)

3. `ip.addr == 62.173.149.243`: a TCP handshake, then `GET /stilak32.rar`

   ![ip.addr == 62.173.149.243: a TCP handshake, then GET /stilak32.rar](images/pcap-filters/hosts/3.png)

4. Two other public addresses: requests under `/drew/`, a retransmitted POST and duplicate ACKs

   ![Two other public addresses: requests under /drew/, a retransmitted POST and duplicate ACKs](images/pcap-filters/hosts/4.png)

5. `ip.addr == 46.8.19.32 && tcp.port == 445`: SMB2 Create and Close requests for `server.exe`

   ![ip.addr == 46.8.19.32 && tcp.port == 445: SMB2 Create and Close requests for server.exe](images/pcap-filters/hosts/5.png)

6. `ip.addr == 193.233.175.18`: three SYN attempts with retransmissions and RST/ACK

   ![ip.addr == 193.233.175.18: three SYN attempts with retransmissions and RST/ACK](images/pcap-filters/hosts/6.png)

### HTTP filters

7. `http.request`: 38 requests

   ![http.request: 38 requests](images/pcap-filters/http/1.png)

8. `http.request.method == "POST"`: three POSTs to the same host

   ![http.request.method == "POST": three POSTs to the same host](images/pcap-filters/http/2.png)

9. `http.request.uri contains "/drew/"`: 60 packets

   ![http.request.uri contains "/drew/": 60 packets](images/pcap-filters/http/3.png)

10. `http.request.uri contains ".rar"`: four archive downloads, each answered `200 OK`

    ![http.request.uri contains ".rar": four archive downloads, each answered 200 OK](images/pcap-filters/http/4.png)

11. `http.host contains "unapromo"`: `GET /mise/Cliente.zip`

    ![http.host contains "unapromo": GET /mise/Cliente.zip](images/pcap-filters/http/5.png)

12. `http.response.code == 200`: the first response is a ZIP file from `unapromo.com`

    ![http.response.code == 200: the first response is a ZIP file from unapromo.com](images/pcap-filters/http/6.png)

### DNS filters

13. `dns.qry.name contains "pcapworkshop"`, including SRV lookups for `_ldap._tcp` and `_kerberos._tcp`

    ![dns.qry.name contains "pcapworkshop", including SRV lookups for _ldap._tcp and _kerberos._tcp](images/pcap-filters/dns/1.png)

14. `dns.qry.name contains "wpad"`: every lookup answered "No such name"

    ![dns.qry.name contains "wpad": every lookup answered "No such name"](images/pcap-filters/dns/2.png)

15. `dns.qry.name contains "microsoft"`: 46 packets of Windows telemetry and update lookups

    ![dns.qry.name contains "microsoft": 46 packets of Windows telemetry and update lookups](images/pcap-filters/dns/3.png)

### TCP flag filters

16. `tcp.flags.syn == 1 && tcp.flags.ack == 0`: connection attempts from the workstation

    ![tcp.flags.syn == 1 && tcp.flags.ack == 0: connection attempts from the workstation](images/pcap-filters/tcp/1.png)

17. `tcp.flags.syn == 1 && tcp.flags.ack == 1`: 173 SYN+ACK packets

    ![tcp.flags.syn == 1 && tcp.flags.ack == 1: 173 SYN+ACK packets](images/pcap-filters/tcp/2.png)

18. `tcp.flags.reset == 1`: 108 resets

    ![tcp.flags.reset == 1: 108 resets](images/pcap-filters/tcp/3.png)

19. `tcp.analysis.retransmission`: 34 retransmissions

    ![tcp.analysis.retransmission: 34 retransmissions](images/pcap-filters/tcp/4.png)

### Other filters

20. `arp`: address resolution between the workstation, domain controller and gateway

    ![arp: address resolution between the workstation, domain controller and gateway](images/pcap-filters/other/1.png)

21. `arp.opcode == 1`: requests only

    ![arp.opcode == 1: requests only](images/pcap-filters/other/2.png)

22. `frame.len > 1000`: 3,531 packets, mostly TLS from Google

    ![frame.len > 1000: 3,531 packets, mostly TLS from Google](images/pcap-filters/other/3.png)

23. `tcp.port == 88 || tcp.port == 389`: Kerberos and LDAP with the domain controller

    ![tcp.port == 88 || tcp.port == 389: Kerberos and LDAP with the domain controller](images/pcap-filters/other/4.png)

### Frame-range filters

24. Frames 2341 to 2475: the reset burst at 07:32:05

    ![Frames 2341 to 2475: the reset burst at 07:32:05](images/pcap-filters/frame-len/1.png)

25. Frames 2492 to 6817: the SMB session to 46.8.19.32, with NTLMSSP and tree connects to `IPC$` and `mise`

    ![Frames 2492 to 6817: the SMB session to 46.8.19.32, with NTLMSSP and tree connects to IPC$ and mise](images/pcap-filters/frame-len/2.png)

26. Frames 3594 to 6844: the HTTP download and the `/drew/` burst

    ![Frames 3594 to 6844: the HTTP download and the /drew/ burst](images/pcap-filters/frame-len/3.png)

## MITRE ATT&CK mapping

This is my own mapping, based on the traffic in the screenshots.

| Tactic | Technique | How it applies here |
|---|---|---|
| Command and Control | [T1105 Ingress Tool Transfer](https://attack.mitre.org/techniques/T1105/) | ZIP and RAR archives downloaded over plain HTTP |
| Command and Control | [T1071.001 Web Protocols](https://attack.mitre.org/techniques/T1071/001/) | Requests under `/drew/`, about once a minute, to a changing set of hosts |
| Command and Control | [T1071.002 File Transfer Protocols](https://attack.mitre.org/techniques/T1071/002/) | SMB to a server outside the network |
| Credential Access | [T1187 Forced Authentication](https://attack.mitre.org/techniques/T1187/) | An NTLM exchange that sent the user's credentials to that server |

The SMB share is on a server outside the network, not on another internal machine, so this isn't lateral movement.

## Detection

What a hunter would take from this capture:

- **Outbound SMB (445) to a public address** is almost never legitimate from a workstation. Log sources: firewall egress logs, Zeek `conn.log`, or Sysmon event 3 (network connection) on the source host. In this capture it follows a file download by under 30 seconds.
- **Archives and executables fetched over plain HTTP** (`.rar`, `.zip`, `.exe`) from an IP-addressed or low-reputation host. Proxy or Zeek `http.log`: `uri` ending in `.rar` or `.zip` with a `resp_mime_types` of an archive type, and a host that is a bare domain with no prior history.
- **Periodic requests to many different hosts under one URI prefix** (`/drew/` here) with a roughly constant interval. Hunt for this by grouping proxy logs on the first path segment and counting distinct destinations per source.
- **Refused connections** to one external IP, repeated on the same rhythm as the beacon (193.233.175.18). A failed connection still reveals infrastructure, so add the address to the list of indicators.

Example Sigma rule. The syntax has been checked with `sigma check`, but I haven't tested it against real logs.

```yaml
title: Outbound SMB Connection From Internal Host to Public IP Address
id: 8e2a4c10-7d35-4b6f-a1c9-03f5d6b82e47
status: experimental
description: A host opens TCP 445 to an address outside private address space, which is rarely legitimate for a workstation and can hand NTLM credentials to the remote server.
logsource:
    product: zeek
    service: conn
detection:
    selection:
        proto: tcp
        id.resp_p: 445
    filter_internal:
        id.resp_h|cidr:
            - 10.0.0.0/8
            - 172.16.0.0/12
            - 192.168.0.0/16
            - 169.254.0.0/16
            - 127.0.0.0/8
            - fc00::/7
            - fe80::/10
    condition: selection and not filter_internal
falsepositives:
    - Cloud file shares reached over SMB-over-internet (rare, normally blocked)
level: high
tags:
    - attack.command-and-control
    - attack.t1071.002
    - attack.credential-access
    - attack.t1187
```

## Fix/remediation

- Block outbound SMB (TCP 445) at the network edge. This alone would have stopped the connection to 46.8.19.32 and the NTLM exchange.
- Restrict outgoing NTLM to remote servers through Group Policy.
- Send web traffic through a proxy that inspects downloads, and block archives and executables from unknown hosts.
- Isolate the workstation, reset the password of the user whose account authenticated to the outside server, and rebuild the machine.

## Tools used

Wireshark display filters, Statistics and the packet list and detail panes.

---

[← PCAP triage workflow](lab-pcap-triage-workflow.md) · [All EH practical exam prep labs](README.md) · [DDoS, botnet and scan patterns →](lab-pcap-ddos-botnet-scan-patterns.md)
