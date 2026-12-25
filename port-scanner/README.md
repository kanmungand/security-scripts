# Port Scanner

A simple TCP port scanner written in Python. It checks which ports on a host are open, closed or filtered.

> Learning project, built as part of my penetration testing studies.

## Requirements
- Python 3
- Standard library only (`socket`, `sys`, `time`), nothing to install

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
Port 4444/tcp is open
Port 5555/tcp is filtered
Scan finished: 1 open ports, 0.272s
8998 ports are closed!
```

## How it works
For each port in the range, the scanner opens a new TCP socket and tries to connect (a TCP connect scan):
- the connection succeeds → **open**
- the connection is refused (`ConnectionRefusedError`) → **closed**: the host answered that nothing is listening
- no answer before the timeout (`TimeoutError`) → **filtered**: the packets are probably dropped by a firewall
- any other network error (`OSError`, for example "No route to host") is printed with its message, and the scan goes on

Open and filtered ports are printed. Closed ports are only counted and shown in the summary. Every socket is closed after the attempt.

## Limitations
- Ports are scanned one by one. On real networks filtered ports stay silent, so each one waits for the full timeout, and a large range can take a long time.
- A firewall that rejects connections instead of dropping them looks exactly like a closed port. A connect scan cannot tell the difference.
- The timeout is fixed at 0.2 s: fast on localhost, but a slow host may not answer in time, and an open port would be reported as filtered.
- TCP only, no UDP.

## Roadmap
- [x] Report closed and filtered ports separately
- [ ] Configurable timeout for real networks
- [ ] Multithreading to scan many ports in parallel

## Legal
Only scan hosts you own or have written permission to test. Scanning systems without authorization may be illegal.

## License
MIT
