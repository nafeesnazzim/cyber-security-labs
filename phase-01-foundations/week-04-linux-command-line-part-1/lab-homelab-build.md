---
title: "Homelab Build: Isolated VirtualBox Lab"
type: lab
section: "Phase 1, Week 4"
source: Home lab
tools: [VirtualBox, Kali Linux, Windows, Wireshark, Nmap, Metasploit]
tags: [homelab, virtualbox, network-isolation, lab-safety]
---

# Homelab Build: Isolated VirtualBox Lab

> **Status:** this lab is currently uninstalled and will be rebuilt later. This page describes how it was set up.

## Objective

Build a VirtualBox environment for practising packet analysis, network scanning, exploitation and systems administration without touching my home network.

## Environment

| VM | Role | RAM |
|---|---|---|
| Kali Linux | Attacker: scanning, exploitation, packet capture | 4 GB |
| Windows | Target and Windows administration practice | 2 GB |

The VulnHub machines in my [exam prep labs](../../extra-practice/eh-exam-prep/) ran as extra targets on the same network.

## What I did

### Network design
- I put the VMs on a VirtualBox **host-only adapter** on `192.168.56.0/24`.
- A host-only network connects only the VMs and the host machine, so a VM with no other adapter can't reach my home network or the internet.
- My rule was to attach no NAT or bridged adapter while testing. I didn't always follow it (see Mistakes and corrections).

### Snapshots
I took a clean snapshot of each VM before an exercise and rolled back to it afterwards, so each exercise started from a known state.

### Tools installed
- Wireshark: packet capture and analysis
- Nmap: host discovery and port scanning
- Metasploit: exploitation practice against my own targets

### Safety rules
1. Only test machines I own inside the host-only network.
2. Never point tools at public IP addresses or anyone else's systems.
3. Attach no NAT or bridged adapter while an exercise is running.
4. Roll back to a clean snapshot after each exercise.

## Mistakes and corrections

- **Kali had a NAT adapter during some labs.** The screenshots in [DC-1](../../extra-practice/eh-exam-prep/lab-dc1.md) and [DC-2](../../extra-practice/eh-exam-prep/lab-dc2.md) show a second address on Kali, 10.0.2.15, which is VirtualBox's default NAT range. In [DC-6](../../extra-practice/eh-exam-prep/lab-dc6.md) WPScan updated its database online, and in [DC-7](../../extra-practice/eh-exam-prep/lab-dc7.md) I downloaded a module from drupal.org on Kali, so it was online then too. That broke rule 3, because the attacker machine could reach the internet while I was testing. The safer order is to download what's needed first, remove the NAT adapter, and only then start the exercise.

## Tools used

VirtualBox, Kali Linux, Windows, Wireshark, Nmap and Metasploit.
