import socket
import subprocess
import ipaddress
import threading
import platform
from colorama import Fore, Style
from queue import Queue

def ping_host(host):
    try:
        if platform.system().lower() == "windows":
            command = ["ping", "-n", "1", "-w", "1000", host]
        else:
            command = ["ping", "-c", "1", "-W", "1", host]

        result = subprocess.run(
            command,
            capture_output=True,
            timeout=2
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False

def resolve_hostname(hostname):
    try:
        ip = socket.gethostbyname(hostname)
        return ip
    except socket.gaierror:
        return None

def get_hostname(ip):
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except (socket.herror, socket.gaierror):
        return None

def scan_subnet(subnet_range):
    print(f"{Fore.CYAN}[*] Scanning subnet {subnet_range}...{Style.RESET_ALL}\n")
    
    active_hosts = []
    active_hosts_lock = threading.Lock()
    queue = Queue()
    
    def worker():
        while True:
            host = queue.get()
            if host is None:
                break
            
            if ping_host(host):
                hostname = get_hostname(host)
                with active_hosts_lock:
                    active_hosts.append((host, hostname))
                print(f"{Fore.GREEN}[+] {host} - Active {('(' + hostname + ')' if hostname else '')}{Style.RESET_ALL}")
            
            queue.task_done()
    
    threads = []
    for _ in range(10):
        t = threading.Thread(target=worker, daemon=True)
        t.start()
        threads.append(t)
    
    try:
        network = ipaddress.ip_network(subnet_range, strict=False)
        for host in network.hosts():
            queue.put(str(host))
    except ValueError:
        print(f"{Fore.RED}[!] Invalid subnet range{Style.RESET_ALL}")
        return []
    
    queue.join()
    
    for _ in range(10):
        queue.put(None)
    
    for t in threads:
        t.join()
    
    return active_hosts

def get_open_ports_quick(host, common_ports=None):
    if common_ports is None:
        common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 
                       3306, 3389, 5432, 5900, 8080, 8443, 9200]
    
    open_ports = []
    
    for port in common_ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1)
                result = sock.connect_ex((host, port))

            if result == 0:
                try:
                    service = socket.getservbyport(port)
                except OSError:
                    service = "Unknown"

                open_ports.append((port, service))
                print(f"{Fore.GREEN}[+] Port {port} - Open ({service}){Style.RESET_ALL}")
        except OSError:
            pass
    
    return open_ports

def get_dns_records(domain):
    records = {}
    
    try:
        ip = socket.gethostbyname(domain)
        records["A"] = ip
        print(f"{Fore.GREEN}[+] A Record: {ip}{Style.RESET_ALL}")
    except socket.gaierror:
        print(f"{Fore.RED}[!] Could not resolve A record{Style.RESET_ALL}")
    
    try:
        mxdata = subprocess.run(
            ["nslookup", "-query=MX", domain],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if "mail exchanger" in mxdata.stdout.lower():
            print(f"{Fore.YELLOW}[*] MX Records found:{Style.RESET_ALL}")
            for line in mxdata.stdout.split('\n'):
                if "mail exchanger" in line.lower():
                    print(f"    {Fore.GREEN}{line.strip()}{Style.RESET_ALL}")
    except (OSError, subprocess.SubprocessError):
        pass
    
    return records

def run_network_scanner():
    print(f"\n{Fore.CYAN}=== NETWORK SCANNER ==={Style.RESET_ALL}\n")
    
    while True:
        print(f"{Fore.YELLOW}1.{Style.RESET_ALL} Subnet scanner")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Hostname resolution")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Reverse hostname lookup")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} Quick port scan (common ports)")
        print(f"{Fore.YELLOW}5.{Style.RESET_ALL} DNS lookup")
        print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Back\n")
        
        choice = input(f"{Fore.CYAN}[>] Select option: {Style.RESET_ALL}").strip()
        
        if choice == "1":
            subnet = input(f"{Fore.YELLOW}[>] Enter subnet (e.g., 192.168.1.0/24): {Style.RESET_ALL}").strip()
            print()
            
            active_hosts = scan_subnet(subnet)
            
            print(f"\n{Fore.GREEN}[*] Scan complete!{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[*] Active hosts found: {len(active_hosts)}{Style.RESET_ALL}\n")
        
        elif choice == "2":
            hostname = input(f"{Fore.YELLOW}[>] Enter hostname: {Style.RESET_ALL}").strip()
            ip = resolve_hostname(hostname)
            
            if ip:
                print(f"\n{Fore.GREEN}[+] {hostname} -> {ip}{Style.RESET_ALL}\n")
            else:
                print(f"\n{Fore.RED}[!] Could not resolve hostname{Style.RESET_ALL}\n")
        
        elif choice == "3":
            ip = input(f"{Fore.YELLOW}[>] Enter IP address: {Style.RESET_ALL}").strip()
            hostname = get_hostname(ip)
            
            if hostname:
                print(f"\n{Fore.GREEN}[+] {ip} -> {hostname}{Style.RESET_ALL}\n")
            else:
                print(f"\n{Fore.YELLOW}[!] No hostname found for {ip}{Style.RESET_ALL}\n")
        
        elif choice == "4":
            host = input(f"{Fore.YELLOW}[>] Enter host/IP: {Style.RESET_ALL}").strip()
            print(f"\n{Fore.CYAN}[*] Scanning common ports...{Style.RESET_ALL}\n")
            
            ports = get_open_ports_quick(host)
            
            print(f"\n{Fore.GREEN}[*] Scan complete!{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[*] Open ports found: {len(ports)}{Style.RESET_ALL}\n")
        
        elif choice == "5":
            domain = input(f"{Fore.YELLOW}[>] Enter domain: {Style.RESET_ALL}").strip()
            print()
            
            get_dns_records(domain)
            print()
        
        elif choice == "0":
            break
        
        input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
