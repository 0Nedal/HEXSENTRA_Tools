import subprocess
import os
import struct
from colorama import Fore, Style

def analyze_binary_with_file(binary_path):
    try:
        result = subprocess.run(["file", binary_path], capture_output=True, text=True, timeout=5)
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def extract_strings(binary_path, min_length=4):
    try:
        result = subprocess.run(["strings", "-n", str(min_length), binary_path], 
                              capture_output=True, text=True, timeout=10)
        strings_list = result.stdout.strip().split('\n')
        return [s for s in strings_list if s]
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}{Style.RESET_ALL}")
        return []

def disassemble_with_objdump(binary_path, section=".text"):
    try:
        result = subprocess.run(["objdump", "-d", "-s", binary_path], 
                              capture_output=True, text=True, timeout=15)
        return result.stdout
    except Exception as e:
        return f"Error: {e}"

def analyze_with_readelf(binary_path):
    info = {}
    
    try:
        header = subprocess.run(["readelf", "-h", binary_path], 
                              capture_output=True, text=True, timeout=5)
        info["header"] = header.stdout
    except:
        pass
    
    try:
        sections = subprocess.run(["readelf", "-S", binary_path], 
                                capture_output=True, text=True, timeout=5)
        info["sections"] = sections.stdout
    except:
        pass
    
    try:
        symbols = subprocess.run(["readelf", "-s", binary_path], 
                               capture_output=True, text=True, timeout=5)
        info["symbols"] = symbols.stdout
    except:
        pass
    
    return info

def check_protections(binary_path):
    protections = {}
    
    try:
        checksec = subprocess.run(["checksec", "--file=" + binary_path], 
                                capture_output=True, text=True, timeout=5)
        protections["checksec"] = checksec.stdout.strip()
    except:
        protections["checksec"] = "checksec not available"
    
    try:
        result = subprocess.run(["readelf", "-l", binary_path], 
                              capture_output=True, text=True, timeout=5)
        output = result.stdout
        
        if "GNU_RELRO" in output:
            protections["RELRO"] = "Yes"
        if "GNU_STACK" in output and "RWE" in output:
            protections["Executable Stack"] = "Yes"
        if "ASLR" in output or "INTERP" in output:
            protections["ASLR"] = "Likely"
    except:
        pass
    
    return protections

def analyze_hex_dump(binary_path, limit=512):
    try:
        with open(binary_path, 'rb') as f:
            data = f.read(limit)
        
        hex_output = []
        for i in range(0, len(data), 16):
            chunk = data[i:i+16]
            hex_part = ' '.join(f'{b:02x}' for b in chunk)
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            hex_output.append(f"{i:08x}  {hex_part:<48}  {ascii_part}")
        
        return hex_output
    except Exception as e:
        return [f"Error: {e}"]

def extract_sections(binary_path):
    try:
        result = subprocess.run(["objdump", "-h", binary_path], 
                              capture_output=True, text=True, timeout=5)
        return result.stdout
    except Exception as e:
        return f"Error: {e}"

def run_reverse_engineering():
    print(f"\n{Fore.CYAN}=== REVERSE ENGINEERING ==={Style.RESET_ALL}\n")
    
    binary_path = input(f"{Fore.YELLOW}[>] Enter binary path: {Style.RESET_ALL}").strip()
    
    if not os.path.exists(binary_path):
        print(f"{Fore.RED}[!] File not found{Style.RESET_ALL}\n")
        input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
        return
    
    while True:
        print(f"\n{Fore.CYAN}=== BINARY ANALYSIS ==={Style.RESET_ALL}\n")
        print(f"{Fore.YELLOW}1.{Style.RESET_ALL} File type analysis")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Extract strings")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Disassemble (objdump)")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} ELF analysis (readelf)")
        print(f"{Fore.YELLOW}5.{Style.RESET_ALL} Security protections")
        print(f"{Fore.YELLOW}6.{Style.RESET_ALL} Hex dump")
        print(f"{Fore.YELLOW}7.{Style.RESET_ALL} Binary sections")
        print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Back\n")
        
        choice = input(f"{Fore.CYAN}[>] Select option: {Style.RESET_ALL}").strip()
        
        if choice == "1":
            print(f"\n{Fore.CYAN}[*] Analyzing file type...{Style.RESET_ALL}\n")
            file_type = analyze_binary_with_file(binary_path)
            print(f"{Fore.GREEN}[+] {file_type}{Style.RESET_ALL}\n")
        
        elif choice == "2":
            print(f"\n{Fore.CYAN}[*] Extracting strings...{Style.RESET_ALL}\n")
            min_len = input(f"{Fore.YELLOW}[>] Min string length (default 4): {Style.RESET_ALL}") or "4"
            strings = extract_strings(binary_path, int(min_len))
            
            print(f"{Fore.GREEN}[+] Found {len(strings)} strings:{Style.RESET_ALL}\n")
            
            for i, s in enumerate(strings[:50], 1):
                print(f"{Fore.YELLOW}{s}{Style.RESET_ALL}")
            
            if len(strings) > 50:
                print(f"{Fore.CYAN}[*] ... and {len(strings) - 50} more{Style.RESET_ALL}")
            
            print()
        
        elif choice == "3":
            print(f"\n{Fore.CYAN}[*] Disassembling with objdump...{Style.RESET_ALL}\n")
            disasm = disassemble_with_objdump(binary_path)
            
            lines = disasm.split('\n')[:100]
            for line in lines:
                if line.strip():
                    print(f"{Fore.YELLOW}{line}{Style.RESET_ALL}")
            
            if len(disasm.split('\n')) > 100:
                print(f"\n{Fore.CYAN}[*] Output truncated. Full output too large.{Style.RESET_ALL}\n")
        
        elif choice == "4":
            print(f"\n{Fore.CYAN}[*] Analyzing ELF header...{Style.RESET_ALL}\n")
            info = analyze_with_readelf(binary_path)
            
            for key, value in info.items():
                if value:
                    print(f"{Fore.CYAN}=== {key.upper()} ==={Style.RESET_ALL}")
                    lines = value.split('\n')[:20]
                    for line in lines:
                        if line.strip():
                            print(f"{Fore.YELLOW}{line}{Style.RESET_ALL}")
                    
                    if len(value.split('\n')) > 20:
                        print(f"{Fore.CYAN}... (truncated){Style.RESET_ALL}")
                    print()
        
        elif choice == "5":
            print(f"\n{Fore.CYAN}[*] Checking security protections...{Style.RESET_ALL}\n")
            protections = check_protections(binary_path)
            
            for key, value in protections.items():
                print(f"{Fore.GREEN}[+] {key}: {value}{Style.RESET_ALL}")
            
            print()
        
        elif choice == "6":
            print(f"\n{Fore.CYAN}[*] Hex dump (first 512 bytes)...{Style.RESET_ALL}\n")
            hex_dump = analyze_hex_dump(binary_path)
            
            for line in hex_dump:
                print(f"{Fore.YELLOW}{line}{Style.RESET_ALL}")
            
            print()
        
        elif choice == "7":
            print(f"\n{Fore.CYAN}[*] Analyzing sections...{Style.RESET_ALL}\n")
            sections = extract_sections(binary_path)
            print(f"{Fore.YELLOW}{sections}{Style.RESET_ALL}\n")
        
        elif choice == "0":
            break
        
        input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
