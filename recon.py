import argparse
import socket
import sys
import math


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


def main():
    args = parse_args()
    try:
        (family, sockaddr) = resolve_target(args.target)
        ip = sockaddr[0]
    except socket.gaierror:
        print("Connection fail! Invalid IP address.", file=sys.stderr)
        return 1
    if ip == args.target:
        print(f"Scanning {args.target}...")
    else:
        print(f"Scanning {args.target} ({ip})...")
    return 0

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

if __name__ == "__main__":
    sys.exit(main())
