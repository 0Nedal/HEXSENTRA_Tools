import socket
import threading
import time
from colorama import Fore, Style
from queue import Queue
from tool_Helpers import ask_integer, wait_for_enter

def scan_port(host, port, results):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.settimeout(0.7)
        result = sock.connect_ex((host, port))
        
        if result == 0:
            try:
                service = socket.getservbyport(port)
            except OSError:
                service = "Unknown"
            results.append((port, "Open", service))
            print(f"{Fore.GREEN}[+] Port {port} - Open ({service}){Style.RESET_ALL}")
    except socket.gaierror:
        return
    except OSError:
        return
    finally:
        sock.close()

def threaded_scan(host, start_port, end_port, threads=50):
    print(f"{Fore.CYAN}[*] Scanning {host} from port {start_port} to {end_port}...{Style.RESET_ALL}\n")
    
    results = []
    queue = Queue()
    
    def worker():
        while True:
            port = queue.get()
            if port is None:
                break
            scan_port(host, port, results)
            queue.task_done()
    
    thread_list = []
    for _ in range(max(1, min(threads, 200))):
        t = threading.Thread(target=worker, daemon=True)
        t.start()
        thread_list.append(t)
    
    for port in range(start_port, end_port + 1):
        queue.put(port)
    
    for _ in range(len(thread_list)):
        queue.put(None)
    
    for t in thread_list:
        t.join()
    
    return sorted(results, key=lambda x: x[0])

def run_port_scanner():
    print(f"\n{Fore.CYAN}=== PORT SCANNER ==={Style.RESET_ALL}\n")
    
    host = input(f"{Fore.YELLOW}[>] Enter target host/IP: {Style.RESET_ALL}").strip()
    start = ask_integer(
        f"{Fore.YELLOW}[>] Start port (default 1): {Style.RESET_ALL}",
        1, 1, 65535,
    )
    end = ask_integer(
        f"{Fore.YELLOW}[>] End port (default 65535): {Style.RESET_ALL}",
        65535, 1, 65535,
    )
    threads = ask_integer(
        f"{Fore.YELLOW}[>] Number of threads (default 50): {Style.RESET_ALL}",
        50, 1, 200,
    )

    if start > end:
        start, end = end, start
    
    started_at = time.perf_counter()
    results = threaded_scan(host, start, end, threads)
    
    print(f"\n{Fore.GREEN}[*] Scan Complete!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[*] Open ports found: {len(results)}{Style.RESET_ALL}\n")
    print(f"{Fore.CYAN}[*] Time: {time.perf_counter() - started_at:.2f} seconds{Style.RESET_ALL}")
    
    wait_for_enter()
