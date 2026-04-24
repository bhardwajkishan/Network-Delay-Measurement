# Network Delay Measurement Tool
### SDN-Based Implementation using POX Controller & Mininet

> **Course:** Computer Networks (UE23CS351A) | PES University  
> **Author:** Kishan Bhardwaj | SRN: PES2UG24AM074  
> **Academic Year:** 2025–26

---

## Overview

A Software-Defined Networking (SDN) tool that measures and analyzes round-trip time (RTT) latency between hosts in a Mininet-emulated network. The POX controller acts as an active measurement agent — injecting ICMP probe packets, capturing replies, and building a live latency matrix across all host pairs. No host-side agents or pre-configuration are required.

---

## Architecture

```
         ┌──────────────────────────────┐
         │        POX Controller        │
         │  - Injects ICMP probes       │
         │  - Timestamps packets        │
         │  - Computes RTT statistics   │
         │  - Maintains latency matrix  │
         └──────────────┬───────────────┘
                        │ OpenFlow 1.0 (TCP 6633)
               ┌────────▼────────┐
               │  OVS Switch s1  │
               └─┬──┬──┬──┬─────┘
                 │  │  │  │
                h1 h2 h3 h4
```

| Component | Role |
|-----------|------|
| **POX Controller** | Centralized SDN controller; injects ICMP probes, timestamps packets, computes RTT statistics, maintains the latency matrix |
| **OpenFlow Switch (OVS)** | Software switch (s1) connecting all hosts via OpenFlow 1.0 |
| **Mininet** | Network emulation framework providing virtual hosts (h1–h4) with configurable delay/bandwidth links |

---

## Network Topology

- **1 Switch:** s1 (OVSKernelSwitch)
- **4 Hosts:** h1 (10.0.0.1), h2 (10.0.0.2), h3 (10.0.0.3), h4 (10.0.0.4)
- **Layout:** Star topology — all hosts connected to s1
- **Links:** TCLink for configurable delay and bandwidth

| Link | Delay | Bandwidth | Loss | Type |
|------|-------|-----------|------|------|
| h1 — s1 | 5 ms | 100 Mbps | 0% | Normal |
| h2 — s1 | 10 ms | 100 Mbps | 0% | Normal |
| h3 — s1 | 80 ms | 10 Mbps | 5% | Congested |
| h4 — s1 | Variable | 100 Mbps | 0% | Dynamic |

---

## Features

- **Active probing** via `ofp_packet_out` — controller-orchestrated ICMP injection
- **Microsecond-precision timestamps** using Python `time.time()`
- **Live latency matrix** — updates after every probe round for all (src, dst) pairs
- **Rolling statistics window** (20 samples per pair): min, avg, max, std deviation
- **Dynamic host discovery** — new hosts (e.g., h4 joining mid-session) are picked up within one probe round without restarting the controller
- **Full mesh connectivity** — 0% packet loss maintained during measurement (pingall: 12/12)

---

## Prerequisites

- Ubuntu 20.04 / 22.04 / 24.04
- Python 3.6–3.9 (recommended); Python 3.12 works with minor POX warnings
- [Mininet](http://mininet.org/download/)
- [Open vSwitch (OVS)](https://www.openvswitch.org/)
- [POX Controller](https://github.com/noxrepo/pox)

### Install Dependencies

```bash
# Install Mininet
sudo apt-get update
sudo apt-get install mininet

# Install Open vSwitch
sudo apt-get install openvswitch-switch

# Clone POX
git clone https://github.com/noxrepo/pox.git ~/pox
```

---

## Setup & Usage

### 1. Clone this repository

```bash
git clone https://github.com/bhardwajkishan/Network-Delay-Measurement.git
cd Network-Delay-Measurement
```

### 2. Copy the controller component into POX

```bash
cp delay_measure.py ~/pox/ext/
```

### 3. Terminal 1 — Start the POX controller

```bash
cd ~/pox
python pox.py log.level --DEBUG delay_measure
```

The controller will:
- Bind the OpenFlow listener on TCP port 6633
- Wait for switch connections
- Install a table-miss flow rule upon connection
- Begin issuing periodic ICMP probes every 6 seconds

### 4. Terminal 2 — Start the Mininet topology

```bash
sudo python topology.py
```

### 5. Verify flow table (inside Mininet CLI)

```bash
mininet> sh sudo ovs-ofctl dump-flows s1
```

Expected output:
```
cookie=0x0, duration=45.123s, table=0, n_packets=25,
n_bytes=2100, priority=0 actions=CONTROLLER:65535
```

### 6. Run connectivity test

```bash
mininet> pingall
```

Expected output:
```
*** Results: 0% dropped (12/12 received)
```

---

## Repository Structure

```
Network-Delay-Measurement/
├── delay_measure.py      # POX controller component (full measurement pipeline)
├── topology.py           # Mininet custom topology with TCLink configurations
├── README.md             # This file
└── screenshots/          # Demo screenshots from measurement sessions
```

---

## Key Metrics (Observed)

| Metric | Value |
|--------|-------|
| Average RTT (all pairs) | ~2.1 ms |
| Packet loss during measurement | 0% |
| Probe interval | Every 5–6 seconds |
| Rolling window size | 20 samples per pair |
| Total probe packets processed | 25 |
| Environment | Ubuntu 24.04 + Mininet + OVS + POX (Python 3.12) |

---

## How It Works

1. **Controller starts** → binds OpenFlow listener on TCP 6633
2. **Switch connects** → controller installs a single table-miss rule (priority 0) forwarding all unmatched packets to the controller
3. **Probe cycle** (every 6 seconds) → iterates over all (src, dst) host pairs and sends crafted ICMP echo requests via `ofp_packet_out`
4. **Reply capture** → ICMP replies arrive as `packet_in` events; RTT = `(reply_time − dispatch_time) × 1000 ms`
5. **Statistics update** → rolling window updated; min/avg/max/stddev logged per pair
6. **Matrix print** → full RTT matrix displayed after each complete probe round

---

## Notes

- POX may show Python version warnings on 3.10+; these do not affect functionality
- The h3 link is intentionally congested (80 ms delay, 5% loss) to demonstrate realistic QoS scenarios
- The latency matrix expands automatically when new hosts join — no controller restart needed

---

## License

This project was developed as a mini project for the Computer Networks course (UE23CS351A) at PES University. Feel free to use or extend it for educational purposes.
