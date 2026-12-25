#!/usr/bin/env python3
import socket
import sys
import time


usage = f'Usage: {sys.argv[0]} <host> <start_port> <end_port>'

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

for port in range(start, end+1):
	mysock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	mysock.settimeout(0.2)
	try:
		mysock.connect((host, port))
		print(f'Port {port}/tcp is open')
		openedports += 1
		
	except ConnectionRefusedError:
		closedports += 1
		
	except TimeoutError:
		print(f'Port {port}/tcp is filtered')
		
	except OSError as e:
		print(f'Port {port}/tcp error: {e}')
	
	finally:
		mysock.close()
		
endtime = time.perf_counter()
print(f'Scan finished: {openedports} open ports, {endtime - starttime:.3f}s\n{closedports} ports are closed!')
