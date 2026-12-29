# Port Scanner

A simple multithreaded TCP port scanner written in Python. It checks which ports on a host are open, closed or filtered.

> Learning project, built as part of my penetration testing studies.

## Requirements
- Python 3
- Standard library only (`socket`, `sys`, `time`, `concurrent.futures`), nothing to install

## Usage
```bash
./scanner.py <host> <start_port> <end_port>
# or
python3 scanner.py <host> <start_port> <end_port>
```
Example: `./scanner.py 127.0.0.1 1 9000`

Invalid input (missing arguments, non-numeric ports, ports outside 1–65535, start greater than end) prints a usage hint instead of crashing.

## Example output
```
Port 22/tcp is open
Port 1000/tcp is filtered
...
Scan finished: 1 open ports, 0.840s
8898 ports are closed!
```

## How it works
Each port is checked by the `scan_port()` function, which opens a new TCP socket and tries to connect (a TCP connect scan):
- the connection succeeds → **open**
- the connection is refused (`ConnectionRefusedError`) → **closed**: the host answered that nothing is listening
- no answer before the timeout (`TimeoutError`) → **filtered**: the packets are probably dropped by a firewall
- any other network error (`OSError`, for example "No route to host") is reported with its message, and the scan goes on

The function only returns `(port, status)` and does not print anything. The ports are checked in parallel by a pool of 100 threads (`ThreadPoolExecutor`). The results come back in port order, and then they are printed and counted. Every socket is closed after the attempt.

## Performance
Threads do not make a single check faster. They let the scanner wait for many ports at the same time.

Test on Kali: ports 1–9000 on localhost, with ports 1000–1100 dropped by `iptables` (101 filtered ports, 0.2 s timeout):

| Version | Time |
|---|---|
| v3, one port at a time | ~20 s (101 × 0.2 s of waiting) |
| v4, 100 threads | 0.84 s |

On localhost without filtered ports, v4 is slightly slower than v3 (0.33 s vs 0.05 s): closed ports answer instantly, so there is nothing to wait for, and creating and managing the threads costs more than it saves.

## Limitations
- A firewall that rejects connections instead of dropping them looks exactly like a closed port. A connect scan cannot tell the difference.
- The timeout is fixed at 0.2 s: fast on localhost, but a slow host may not answer in time, and an open port would be reported as filtered.
- The number of threads is fixed at 100. Too many parallel connections can overload a weak host or trigger rate limiting and IDS, and then lost answers make open ports look filtered.
- TCP only, no UDP.

## Roadmap
- [x] Report closed and filtered ports separately
- [x] Multithreading to scan many ports in parallel
- [ ] Configurable timeout and number of threads
- [ ] Service detection (banner grabbing)
- [ ] SYN scan

## Legal
Only scan hosts you own or have written permission to test. Scanning systems without authorization may be illegal.

## License
MIT