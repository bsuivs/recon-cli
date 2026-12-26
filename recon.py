import argparse
import socket
import sys
import math
import errno

def parse_args():
    parser = argparse.ArgumentParser(
        prog='Recon-CLI',
        description='Reconnaissance Tool for ports',
    )
    parser.add_argument(
        'target',
        help='Target IP address or hostname',
    )
    parser.add_argument(
        '-p', '--ports',
        default="21,22,25,53,80,110,143,443,445,3306,3389,5432,8080,8443",
        type=parse_ports,
        help='Comma-separated list or/and interval of ports to scan',
    )
    parser.add_argument(
        '-t', '--timeout',
        default=1.0,
        type=parse_timeout,
        help='Maximum wait time per port in seconds',
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '-a', '--all',
        action='store_true',
        help='displays status of all tested ports',
    )
    group.add_argument(
        '-s', '--status',
        type=parse_status,
        help='Filters displayed states using a comma-separated list from `open`, `closed`, and `filtered`',
    )
    return parser.parse_args()


def parse_single_port(port_string):
    if port_string.isascii() and port_string.isdigit():
        port_num = int(port_string)
        if port_num > 0 and port_num < 65536:
            return port_num
        else:
            raise argparse.ArgumentTypeError("Not valid range (1 - 65535)")
    else:
        raise argparse.ArgumentTypeError("Not valid character")

def parse_ports(port_string):
    parts = port_string.split(',')
    port_set = set()
    for part in parts:
        if '-' in part:
            sub_parts = part.split('-')
            if len(sub_parts) != 2:
                raise argparse.ArgumentTypeError("Not valid input")
            else:
                start = parse_single_port(sub_parts[0])
                end = parse_single_port(sub_parts[1])
                if start <= end:
                    port_set.update(range(start, end+1))
                else:
                    raise argparse.ArgumentTypeError("Not valid input")
        else:
            part_num = parse_single_port(part)
            port_set.add(part_num)
    return sorted(port_set)
            
def parse_timeout(time_string):
    try:
        time_float = float(time_string)
    except ValueError:
        raise argparse.ArgumentTypeError('Invalid value for timeout')
    if math.isfinite(time_float) and time_float > 0:
        return time_float
    else:
        raise argparse.ArgumentTypeError('Invalid value for timeout')
        

def parse_status(status_string):
    status_list = status_string.split(',')
    status_set = set()
    for status in status_list:
        status = status.lower()
        if status == 'open' or status == 'closed' or status == 'filtered':
            status_set.add(status)
        else:
            raise argparse.ArgumentTypeError('Invalid status, has to be comma-separated list with open, filtered or closed')
    return sorted(status_set)

def resolve_target(target):
    target_info = socket.getaddrinfo(target, port=None, type=socket.SOCK_STREAM)
    return (target_info[0][0], target_info[0][4])

def scan_port(family, sockaddr, port, timeout):
    if family == socket.AF_INET:
        address = (sockaddr[0], port)
    else:
        address = (sockaddr[0], port, sockaddr[2], sockaddr[3])
    with socket.socket(family, type=socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            err = sock.connect_ex(address)
        except TimeoutError:
            return 'filtered'
    if err == 0:
        return 'open'
    elif err == errno.ECONNREFUSED:
        return 'closed'
    else:
        return 'filtered'
    
def main():
    args = parse_args()
    try:
        (family, sockaddr) = resolve_target(args.target)
        ip = sockaddr[0]
    except socket.gaierror:
        print("Connection fail! Could not resolve target.", file=sys.stderr)
        return 1
    if ip == args.target:
        print(f"Scanning {args.target}...")
    else:
        print(f"Scanning {args.target} ({ip})...")
    if args.all:
        status_list = ('closed','filtered','open')
        search_mode = 'all'
    elif args.status is not None:
        status_list = args.status
        search_mode = 'status'
    else:
        status_list = {'open'}
        search_mode = 'default'
    found_ports = 0
    tested_ports = 0
    try:
        for port in args.ports:
            status = scan_port(family, sockaddr, port, args.timeout)
            if status in status_list:
                print(f"[{status.upper()}] {port}/tcp")
            if status == 'open':
                found_ports +=1
            tested_ports +=1
        if found_ports == 1:
            singular_or_plural = ''
        else:
            singular_or_plural = 's' 
        print(f'Done: {found_ports} open port{singular_or_plural} found', end='')
        if search_mode != 'default':
            print(f" ({tested_ports} tested)", end='')
        print(".")
        return 0
    except KeyboardInterrupt:
        print("\nScan interrupted")
        if found_ports == 1:
            singular_or_plural = ''
        else:
            singular_or_plural = 's' 
        print(f"{found_ports} port{singular_or_plural} found", end='') 
        if search_mode != 'default':
            print(f" ({tested_ports} tested)",end='')
        print('.')
        return 130

if __name__ == "__main__":
    sys.exit(main())
