#!/usr/bin/env python3
import socket
import time
import argparse
import concurrent.futures

def scan_port(host, port):

	mysock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	mysock.settimeout(0.2)

	try:
		mysock.connect((host, port))
		return port, 'open'
			
	except ConnectionRefusedError:
		return port, 'closed'
			
	except TimeoutError:
		return port, 'filtered'
			
	except OSError as e:
		return port, f'error: {e}'
		
	finally:
		mysock.close()


parser = argparse.ArgumentParser(description="Multithreaded TCP port scanner")
parser.add_argument("host", help="target IP address or hostname")
parser.add_argument("start_port", help="first port of the range", type=int)
parser.add_argument("end_port", help="last port of the range", type=int)
args = parser.parse_args()
host = args.host	
start = args.start_port
end = args.end_port
	

if end < start or start <= 0 or end > 65535:
	parser.error('Ports must be between 1 and 65535, start must not be greater than end')
	
openedports = 0
closedports = 0
starttime = time.perf_counter()


	
with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:

	results = executor.map(scan_port, [host] * (end-start+1), range(start,end+1))
	for p, status in results:
		if status == 'open':
			openedports += 1
			print(f'Port {p}/tcp is open')
		elif status == 'closed':
			closedports += 1
		elif status == 'filtered':
			print(f'Port {p}/tcp is filtered')
		else:
			print(f'Port {p}/tcp has {status}')
	
		
endtime = time.perf_counter()
print(f'Scan finished: {openedports} open ports, {endtime - starttime:.3f}s\n{closedports} ports are closed!')
