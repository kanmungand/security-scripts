# Port Scanner

A simple multithreaded TCP port scanner written in Python. It checks which ports on a host are open, closed or filtered, and grabs the banner of services that introduce themselves.

> Learning project, built as part of my penetration testing studies.

## Requirements
- Python 3
- Standard library only (`socket`, `time`, `argparse`, `concurrent.futures`), nothing to install

## Usage
```bash
./scanner.py <host> <start_port> <end_port> [--threads N] [--timeout SECONDS]
# or
python3 scanner.py <host> <start_port> <end_port> [--threads N] [--timeout SECONDS]
```

| Option | Default | Allowed values | Description |
|---|---|---|---|
| `--threads` | 100 | 1–1000 | number of ports checked in parallel |
| `--timeout` | 0.2 | more than 0, up to 10 | seconds to wait for a connection and for a banner |

Examples:
```bash
./scanner.py 127.0.0.1 1 9000
./scanner.py 192.168.1.10 1 1000 --threads 50 --timeout 1
./scanner.py --help
```

Invalid input (missing arguments, non-numeric values, ports outside 1–65535, start greater than end, threads or timeout out of range) prints a usage hint with the reason instead of crashing.

## Example output
```
Port 22/tcp is open SSH-2.0-OpenSSH_10.6p1 Debian-1
Port 4444/tcp is open no banner
Port 8000/tcp is open no banner
Scan finished: 3 open ports, 0.825s
8997 ports are closed!
```
Test setup: SSH on 22, `nc -lvnp 4444` and `python3 -m http.server 8000` on localhost.

## How it works
Each port is checked by the `scan_port()` function, which opens a new TCP socket and tries to connect (a TCP connect scan):
- the connection succeeds → **open**
- the connection is refused (`ConnectionRefusedError`) → **closed**: the host answered that nothing is listening
- no answer before the timeout (`TimeoutError`) → **filtered**: the packets are probably dropped by a firewall
- any other network error (`OSError`, for example "No route to host") is reported with its message, and the scan goes on

### Banner grabbing
After a successful connection the scanner sends nothing and just listens (like Nmap's NULL probe). Some services, such as SSH, FTP or SMTP, introduce themselves first: the banner often shows the software and its version. The answer is decoded (unreadable bytes are skipped) and cleaned of line breaks.

If the service stays silent until the timeout, or closes the connection without sending anything, the port is reported as open with `no banner`. The timeout for the banner is caught separately from the connection timeout, so a silent open port is never reported as filtered.

The function only returns `(port, status, banner)` and does not print anything. The ports are checked in parallel by a pool of threads (`ThreadPoolExecutor`). The results come back in port order, and then they are printed and counted. Every socket is closed after the attempt.

Command-line arguments are parsed with `argparse`, which also generates `--help`.

## Performance
Threads do not make a single check faster. They let the scanner wait for many ports at the same time.

Test on Kali: ports 1–9000 on localhost, with ports 1000–1100 dropped by `iptables` (101 filtered ports, 0.2 s timeout):

| Version | Time |
|---|---|
| v3, one port at a time | ~20 s (101 × 0.2 s of waiting) |
| v4, 100 threads | 0.84 s |

On localhost without filtered ports, v4 is slightly slower than v3 (0.33 s vs 0.05 s): closed ports answer instantly, so there is nothing to wait for, and creating and managing the threads costs more than it saves.

Banner grabbing adds one timeout only for open ports that stay silent, and these waits also run in parallel.

## Limitations
- Only services that speak first are identified. Many services, for example HTTP, wait for the client's request and show `no banner`.
- A banner is what the service says about itself. It can be changed or faked, so treat it as a hint, not a fact.
- Banner grabbing is visible: the scanner fully connects and waits, and the target can log it. Some simple services accept only one connection and stop after the scan (for example `nc -l`).
- A firewall that rejects connections instead of dropping them looks exactly like a closed port. A connect scan cannot tell the difference.
- A short timeout is fast, but on a slow network an open port may not answer in time and is reported as filtered, and a slow service may not send its banner in time. Increase `--timeout` for real networks.
- Many threads make the scan fast but noisy: too many parallel connections can overload a weak host or trigger rate limiting and IDS, and then lost answers make open ports look filtered.
- The thread limit (1000) keeps the scanner under the default Linux limit of open files per process (`ulimit -n`, usually 1024): every thread holds a socket.
- TCP only, no UDP.

## Roadmap
- [x] Report closed and filtered ports separately
- [x] Multithreading to scan many ports in parallel
- [x] Configurable timeout and number of threads
- [x] Banner grabbing for services that speak first
- [ ] Probes for silent services (for example an HTTP request)
- [ ] Likely service name by port number (`/etc/services`)
- [ ] SYN scan

## Legal
Only scan hosts you own or have written permission to test. Scanning systems without authorization may be illegal.

## License
MIT