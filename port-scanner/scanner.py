#!/usr/bin/env python3
import socket
import time
import argparse
import concurrent.futures

def scan_port(host, port, timeout):

	mysock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	mysock.settimeout(timeout)

	try:
		
		mysock.connect((host, port))
		try:
			serv = mysock.recv(1024)
			banner = serv.decode(errors='ignore').strip()
			if banner:
				return port, 'open', banner
			else:
				return port, 'open', 'no banner'
			
		except TimeoutError:
			return port, 'open', 'no banner'	
		
			
	except ConnectionRefusedError:
		return port, 'closed', 'no banner'
			
	except TimeoutError:
		return port, 'filtered', 'no banner'
			
	except OSError as e:
		return port, f'error: {e}', 'no banner'
		
	finally:
		mysock.close()


parser = argparse.ArgumentParser(description="Multithreaded TCP port scanner")
parser.add_argument("host", help="target IP address or hostname")
parser.add_argument("start_port", help="first port of the range", type=int)
parser.add_argument("end_port", help="last port of the range", type=int)
parser.add_argument("--threads", type=int, default=100, help="number of parallel threads (default: 100)")
parser.add_argument("--timeout", type=float, default=0.2, help="connection timeout in seconds (default: 0.2)")
args = parser.parse_args()

host = args.host	
start = args.start_port
end = args.end_port
count = end-start+1
	

if end < start or start <= 0 or end > 65535:
	parser.error('Ports must be between 1 and 65535, start must not be greater than end')

if args.threads <= 0 or args.threads > 1000:
	parser.error('Threads must be between 1 and 1000')

if args.timeout <= 0 or args.timeout > 10:
	parser.error('Timeout must be greater than 0 and at most 10 seconds')
	
openedports = 0
closedports = 0
starttime = time.perf_counter()


	
with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as executor:

	results = executor.map(scan_port, [host] * count, range(start,end+1), [args.timeout] * count)
	for p, status, banner in results:
		if status == 'open':
			openedports += 1
			print(f'Port {p}/tcp is open {banner}')
		elif status == 'closed':
			closedports += 1
		elif status == 'filtered':
			print(f'Port {p}/tcp is filtered')
		else:
			print(f'Port {p}/tcp has {status}')
	
		
endtime = time.perf_counter()
print(f'Scan finished: {openedports} open ports, {endtime - starttime:.3f}s\n{closedports} ports are closed!')
