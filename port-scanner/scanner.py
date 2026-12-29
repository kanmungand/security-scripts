#!/usr/bin/env python3
import socket
import sys
import time
import concurrent.futures



usage = f'Usage: {sys.argv[0]} <host> <start_port> <end_port>'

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

if (len(sys.argv)-1) != 3:
	print(usage)
	sys.exit(1)

host = sys.argv[1]

try:	
	start = int(sys.argv[2])
	end = int(sys.argv[3])
	
	
except ValueError:
	print(usage)
	sys.exit(1)

if end < start or start <= 0 or end > 65535:
	print(usage)
	sys.exit(1)
	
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
