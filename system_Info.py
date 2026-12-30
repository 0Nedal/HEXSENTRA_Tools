import platform
import os
import psutil
import socket
from colorama import Fore, Style

def get_system_info():
    info = {
        "System": platform.system(),
        "Release": platform.release(),
        "Version": platform.version(),
        "Architecture": platform.architecture()[0],
        "Machine": platform.machine(),
        "Hostname": socket.gethostname(),
        "Processor": platform.processor() or "Not detected",
    }
    return info

def get_cpu_info():
    frequency = psutil.cpu_freq()
    cpu_info = {
        "Physical cores": psutil.cpu_count(logical=False),
        "Total cores": psutil.cpu_count(logical=True),
        "CPU frequency": f"{frequency.current:.2f} MHz" if frequency else "Not detected",
        "CPU Usage": f"{psutil.cpu_percent(interval=1)}%",
    }
    return cpu_info

def get_memory_info():
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    memory_info = {
        "Total RAM": f"{memory.total / (1024**3):.2f} GB",
        "Available RAM": f"{memory.available / (1024**3):.2f} GB",
        "Used RAM": f"{memory.used / (1024**3):.2f} GB",
        "RAM Usage": f"{memory.percent}%",
        "Swap Total": f"{swap.total / (1024**3):.2f} GB",
        "Swap Used": f"{swap.used / (1024**3):.2f} GB",
    }
    return memory_info

def get_disk_info():
    disk_info = {}
    
    try:
        partitions = psutil.disk_partitions()
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disk_info[partition.device] = {
                    "Mountpoint": partition.mountpoint,
                    "Total": f"{usage.total / (1024**3):.2f} GB",
                    "Used": f"{usage.used / (1024**3):.2f} GB",
                    "Free": f"{usage.free / (1024**3):.2f} GB",
                    "Usage": f"{usage.percent}%",
                }
            except:
                pass
    except:
        pass
    
    return disk_info

def get_network_info():
    network_info = {}
    
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        network_info["Hostname"] = hostname
        network_info["Local IP"] = local_ip
    except:
        pass
    
    try:
        interfaces = psutil.net_if_addrs()
        network_info["Network Interfaces"] = {}
        
        for interface, addrs in interfaces.items():
            network_info["Network Interfaces"][interface] = []
            for addr in addrs:
                network_info["Network Interfaces"][interface].append(
                    f"{addr.family.name}: {addr.address}"
                )
    except:
        pass
    
    return network_info

def get_process_info():
    processes = []
    
    try:
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                pinfo = proc.as_dict(attrs=['pid', 'name', 'cpu_percent', 'memory_percent'])
                processes.append(pinfo)
            except:
                pass
    except:
        pass
    
    processes.sort(key=lambda x: x['memory_percent'], reverse=True)
    return processes[:10]

def get_user_info():
    user_info = {
        "Current User": os.getenv('USER') or os.getenv('USERNAME') or "Unknown",
        "User ID": os.getuid() if hasattr(os, 'getuid') else "N/A",
        "Home Directory": os.path.expanduser("~"),
        "Working Directory": os.getcwd(),
    }
    return user_info

def run_system_info():
    print(f"\n{Fore.CYAN}=== SYSTEM INFORMATION ==={Style.RESET_ALL}\n")
    
    while True:
        print(f"{Fore.YELLOW}1.{Style.RESET_ALL} System Info")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} CPU Info")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Memory Info")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} Disk Info")
        print(f"{Fore.YELLOW}5.{Style.RESET_ALL} Network Info")
        print(f"{Fore.YELLOW}6.{Style.RESET_ALL} Top Processes")
        print(f"{Fore.YELLOW}7.{Style.RESET_ALL} User Info")
        print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Back\n")
        
        choice = input(f"{Fore.CYAN}[>] Select option: {Style.RESET_ALL}").strip()
        
        if choice == "1":
            print()
            info = get_system_info()
            for key, value in info.items():
                print(f"{Fore.GREEN}[+] {key}: {value}{Style.RESET_ALL}")
            print()
        
        elif choice == "2":
            print()
            cpu_info = get_cpu_info()
            for key, value in cpu_info.items():
                print(f"{Fore.GREEN}[+] {key}: {value}{Style.RESET_ALL}")
            print()
        
        elif choice == "3":
            print()
            memory_info = get_memory_info()
            for key, value in memory_info.items():
                print(f"{Fore.GREEN}[+] {key}: {value}{Style.RESET_ALL}")
            print()
        
        elif choice == "4":
            print()
            disk_info = get_disk_info()
            if disk_info:
                for device, details in disk_info.items():
                    print(f"{Fore.CYAN}[*] {device}{Style.RESET_ALL}")
                    for key, value in details.items():
                        print(f"    {Fore.GREEN}{key}: {value}{Style.RESET_ALL}")
                    print()
            else:
                print(f"{Fore.RED}[!] No disk information available{Style.RESET_ALL}\n")
        
        elif choice == "5":
            print()
            network_info = get_network_info()
            for key, value in network_info.items():
                if isinstance(value, dict):
                    print(f"{Fore.CYAN}[*] {key}{Style.RESET_ALL}")
                    for iface, addrs in value.items():
                        print(f"    {Fore.YELLOW}{iface}{Style.RESET_ALL}")
                        for addr in addrs:
                            print(f"        {Fore.GREEN}{addr}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.GREEN}[+] {key}: {value}{Style.RESET_ALL}")
            print()
        
        elif choice == "6":
            print()
            processes = get_process_info()
            print(f"{Fore.CYAN}[*] Top 10 processes by memory usage:{Style.RESET_ALL}\n")
            for proc in processes:
                print(f"{Fore.YELLOW}PID: {proc['pid']} | {proc['name']} | "
                      f"CPU: {proc['cpu_percent']}% | MEM: {proc['memory_percent']:.2f}%{Style.RESET_ALL}")
            print()
        
        elif choice == "7":
            print()
            user_info = get_user_info()
            for key, value in user_info.items():
                print(f"{Fore.GREEN}[+] {key}: {value}{Style.RESET_ALL}")
            print()
        
        elif choice == "0":
            break
        
        input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
