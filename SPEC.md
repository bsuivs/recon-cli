# SPEC — recon-cli (v0.1)

## 1. Objective
A Python (3.10+) command-line tool that accepts a host (IPv4, IPv6, or domain name) and a list/range of TCP ports, reporting the status of each tested port.

## 2. CLI Usage
Expected invocation:
```text
python recon.py <target> [-p <ports>] [-t <timeout>] [-a | -s <status>]
```

- `<target>`: IPv4 address, IPv6 address, or domain name (e.g., `127.0.0.1`, `::1`, or `scanme.nmap.org`).
- `-p / --ports`: TCP ports in the `1–65535` range. Accepts:
  - a single port (e.g., `80`);
  - a comma-separated list (e.g., `22,80,443`);
  - an inclusive range (e.g., `1-1000`);
  - combinations (e.g., `22,80,8000-8010`).
  - Duplicates are removed and ports are scanned in ascending order.
  - When omitted, uses the default list of 14 common ports: `21, 22, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080, 8443`.
- `-t / --timeout`: maximum wait time per port in seconds; positive decimal number (`> 0`, default: `1.0`).
- `-a / --all`: displays the status of all tested ports (`[OPEN]`, `[CLOSED]`, or `[FILTERED]`). When omitted (and without `-s`), displays only `[OPEN]` ports.
- `-s / --status`: filters displayed states using a comma-separated list from `open`, `closed`, and `filtered` (case-insensitive, e.g., `-s open,filtered`). Mutually exclusive with `-a / --all`.

## 3. Behavior
- Uses only the Python standard library (`socket`, `argparse`, `errno`, `sys`).
- Resolves `<target>` once before starting the scan using `socket.getaddrinfo(target, None, type=socket.SOCK_STREAM)`, supporting IPv4 (`AF_INET`) and IPv6 (`AF_INET6`).
- Uses the first resolved address (`family` and `sockaddr`, preserving `flowinfo` and `scopeid` for IPv6) to test each port sequentially via TCP Connect (`socket.connect_ex`) with the configured timeout.
- Port state mapping:
  - Connection established (`0`) -> `[OPEN]`
  - Connection refused (`ECONNREFUSED`) -> `[CLOSED]`
  - Timed out (`TimeoutError` / `EAGAIN` / `ETIMEDOUT`) or host/network unreachable (`EHOSTUNREACH` / `ENETUNREACH`) -> `[FILTERED]`
- Output display:
  - Default (no `-a` and no `-s`): displays only `[OPEN]` ports.
  - With `-a / --all`: displays all tested ports (`[OPEN]`, `[CLOSED]`, and `[FILTERED]`).
  - With `-s / --status`: displays only ports whose state matches the specified filters.

## 4. Output Examples

### Default mode (IP target)
```text
Scanning 127.0.0.1...
[OPEN] 22/tcp
[OPEN] 80/tcp
Done: 2 open ports found.
```

### `-a / --all` mode (domain target)
```text
Scanning scanme.nmap.org (45.33.32.156)...
[CLOSED] 21/tcp
[OPEN] 22/tcp
[FILTERED] 25/tcp
[OPEN] 80/tcp
Done: 2 open ports found (4 tested).
```

### `-s / --status open,filtered` mode (domain target)
```text
Scanning scanme.nmap.org (45.33.32.156)...
[OPEN] 22/tcp
[FILTERED] 25/tcp
[OPEN] 80/tcp
Done: 2 open ports found (4 tested).
```

> Note: adjust singular/plural wording for `0 open ports found` and `1 open port found`.

## 5. Errors and Exit Codes
Error messages must be written to `stderr`, while scan results go to `stdout`.

### Handled errors
- **DNS failure / nonexistent domain**: prints a user-friendly message to `stderr` and exits without a traceback.
- **Invalid port or `-p` specification**: port outside `1–65535`, non-numeric text, malformed syntax (e.g., `80,,443`, `80-`), or reversed range (e.g., `100-50`).
- **Invalid `-t` timeout**: value less than or equal to zero (`<= 0`) or non-numeric.
- **Invalid `-s / --status` filter or conflict with `-a`**: value outside `open`, `closed`, `filtered`, empty list (e.g., `-s ""` or `-s open,`), or simultaneous use of `-a` and `-s`.
- **`Ctrl+C` interruption (`KeyboardInterrupt`)**: exits cleanly without a traceback, reporting that the scan was interrupted and how many open ports were found so far.

### Exit codes
- `0`: scan completed successfully (even when `0` open ports are found).
- `1`: runtime error (e.g., DNS resolution failure).
- `2`: usage error or invalid arguments (`argparse` / validation of `-p`, `-t`, `-s`, or `-a` + `-s` conflict).
- `130`: execution interrupted by the user via `Ctrl+C`.

## 6. Out of Scope for v0.1 (Future Versions)
- Threads / concurrency
- Banner grabbing and HTTP recon
- JSON output / saving to file
- UDP scan

## 7. Acceptance Criteria (v0.1)
- [ ] Scanning `127.0.0.1` without `-p` tests exactly the 14 default ports (`21, 22, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080, 8443`) and lists only `[OPEN]` ports.
- [ ] Scanning an IPv6 target (e.g., `::1`) runs over `AF_INET6` without errors.
- [ ] Running with `-a / --all` correctly displays `[OPEN]`, `[CLOSED]`, and `[FILTERED]` according to the TCP Connect result.
- [ ] Running with `-s / --status` (e.g., `-s open,filtered` or `-s CLOSED`) displays only the selected states.
- [ ] Running with a combined `-p` (e.g., `-p 80,22,80,8000-8002`) removes duplicates and tests in ascending order (`22, 80, 8000, 8001, 8002`).
- [ ] Passing a valid domain displays `<domain> (<IP>)` in the header and resolves DNS only once.
- [ ] Passing a nonexistent domain exits with code `1` and prints a clear message to `stderr`.
- [ ] Passing an invalid `-p` (`0`, `70000`, `abc`, `100-50`), invalid `-t` (`0`, `-1`, `abc`), invalid `-s` (`foo`, `open,`), or combining `-a` with `-s` exits with code `2` and prints to `stderr`.
- [ ] Pressing `Ctrl+C` during the scan exits cleanly with code `130`.
