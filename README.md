# recon-cli

A small TCP port scanner written in Python, built as a hands-on study project
on computer networks and offensive-security fundamentals. It resolves a host
(IPv4, IPv6, or domain name) and reports each tested port as `open`, `closed`,
or `filtered` using plain TCP connect scans — standard library only, no
dependencies.

> **Use responsibly:** only scan systems you own or have explicit permission
> to test.

## Features

- IPv4 and IPv6 targets, including domain names (resolved once, up front)
- Flexible port selection: single ports, comma-separated lists, ranges, or
  combinations (`22,80,8000-8010`); duplicates are removed and ports are
  scanned in ascending order
- 14 common ports scanned by default when none are specified
- Configurable per-port timeout
- Output filtering by port state (`open`, `closed`, `filtered`)
- Clean error handling with meaningful exit codes — no tracebacks for bad
  input, DNS failures, or `Ctrl+C`

## Requirements

- Python 3.10+ (standard library only: `socket`, `argparse`, `errno`, `math`,
  `sys`)

## Usage

```text
python recon.py <target> [-p <ports>] [-t <timeout>] [-a | -s <status>]
```

| Argument | Description |
| --- | --- |
| `target` | IPv4 address, IPv6 address, or domain name (e.g. `127.0.0.1`, `::1`, `scanme.nmap.org`) |
| `-p`, `--ports` | Ports to scan, 1–65535: list and/or ranges (e.g. `22,80,443`, `1-1000`, `22,80,8000-8010`). Default: `21,22,25,53,80,110,143,443,445,3306,3389,5432,8080,8443` |
| `-t`, `--timeout` | Maximum wait per port, in seconds (positive number, default `1.0`) |
| `-a`, `--all` | Show the status of every tested port. Without it (and without `-s`), only open ports are shown |
| `-s`, `--status` | Show only the given states, comma-separated and case-insensitive (e.g. `-s open,filtered`). Mutually exclusive with `-a` |

## Examples

Default scan — only open ports are listed:

```text
$ python recon.py 127.0.0.1
Scanning 127.0.0.1...
[OPEN] 22/tcp
[OPEN] 80/tcp
Done: 2 open ports found.
```

All states, with a custom port list:

```text
$ python recon.py scanme.nmap.org -p 21,22,25,80 -a
Scanning scanme.nmap.org (45.33.32.156)...
[CLOSED] 21/tcp
[OPEN] 22/tcp
[FILTERED] 25/tcp
[OPEN] 80/tcp
Done: 2 open ports found (4 tested).
```

Only open and filtered ports, with a shorter timeout:

```text
$ python recon.py 192.168.0.1 -p 1-1000 -t 0.5 -s open,filtered
```

## How it works

1. The target is resolved once with `socket.getaddrinfo`, keeping the address
   family (`AF_INET`/`AF_INET6`) and socket address for the whole scan.
2. Each port is tested sequentially with a TCP connect (`socket.connect_ex`)
   bounded by the configured timeout.
3. The result is mapped to a state:
   - connection established → `open`
   - connection refused (`ECONNREFUSED`) → `closed`
   - timeout or any other error (e.g. host/network unreachable) → `filtered`

The full behavior specification lives in [SPEC.md](SPEC.md).

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Scan completed (even if no open ports were found) |
| `1` | Runtime error, e.g. the target could not be resolved |
| `2` | Invalid arguments (bad port, timeout, or status filter) |
| `130` | Interrupted with `Ctrl+C` |

## Roadmap

Planned for future versions, not yet implemented:

- Concurrent scanning with threads
- Banner grabbing / basic HTTP recon
- JSON output and saving results to a file
- UDP scanning

## Status

v0.1 — learning project in active development since December 2026, written
while studying networks and cybersecurity.
# recon-cli