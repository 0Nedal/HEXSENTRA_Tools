import hashlib
from pathlib import Path
from colorama import Fore, Style
from tool_Helpers import ask_integer, wait_for_enter

def calculate_file_hash(file_path, algorithm="sha256"):
    try:
        path = Path(file_path).expanduser()
        if not path.is_file():
            return None, f"File not found: {file_path}"
        
        if algorithm.lower() == "md5":
            hasher = hashlib.md5()
        elif algorithm.lower() == "sha1":
            hasher = hashlib.sha1()
        elif algorithm.lower() == "sha256":
            hasher = hashlib.sha256()
        elif algorithm.lower() == "sha512":
            hasher = hashlib.sha512()
        elif algorithm.lower() == "blake2b":
            hasher = hashlib.blake2b()
        else:
            return None, f"Unsupported algorithm: {algorithm}"
        
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hasher.update(chunk)
        
        return hasher.hexdigest(), None
    except Exception as e:
        return None, str(e)

def verify_hash(file_path, expected_hash):
    algorithms = {32: "md5", 40: "sha1", 64: "sha256", 128: "sha512"}
    expected_hash = expected_hash.strip()
    algorithm = algorithms.get(len(expected_hash))
    if algorithm is None:
        return False, None
    calculated, _ = calculate_file_hash(file_path, algorithm)
    return calculated is not None and calculated.lower() == expected_hash.lower(), algorithm

def batch_hash_files(directory, algorithm="sha256"):
    results = []
    
    try:
        for path in Path(directory).expanduser().iterdir():
            if path.is_file():
                file_hash, error = calculate_file_hash(str(path), algorithm)
                if file_hash:
                    results.append((path.name, file_hash))
    except (OSError, ValueError) as e:
        print(f"{Fore.RED}[!] Error: {e}{Style.RESET_ALL}")
    
    return results

def run_file_hash():
    print(f"\n{Fore.CYAN}=== FILE HASH GENERATOR ==={Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}1.{Style.RESET_ALL} Hash single file")
    print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Verify file hash")
    print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Hash all files in directory\n")
    
    choice = input(f"{Fore.CYAN}[>] Select option: {Style.RESET_ALL}").strip()
    
    if choice == "1":
        file_path = input(f"{Fore.YELLOW}[>] Enter file path: {Style.RESET_ALL}").strip()
        
        print(f"{Fore.YELLOW}\n1.{Style.RESET_ALL} MD5")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} SHA-1")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} SHA-256 (default)")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} SHA-512")
        print(f"{Fore.YELLOW}5.{Style.RESET_ALL} BLAKE2B\n")
        
        algo_choice = input(f"{Fore.CYAN}[>] Select algorithm: {Style.RESET_ALL}").strip() or "3"
        
        algo_map = {"1": "md5", "2": "sha1", "3": "sha256", "4": "sha512", "5": "blake2b"}
        algorithm = algo_map.get(algo_choice, "sha256")
        
        file_hash, error = calculate_file_hash(file_path, algorithm)
        
        if file_hash:
            print(f"\n{Fore.GREEN}[+] File: {file_path}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}[+] Algorithm: {algorithm.upper()}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}[+] Hash: {file_hash}{Style.RESET_ALL}\n")
        else:
            print(f"{Fore.RED}[!] Error: {error}{Style.RESET_ALL}\n")
    
    elif choice == "2":
        file_path = input(f"{Fore.YELLOW}[>] Enter file path: {Style.RESET_ALL}").strip()
        expected_hash = input(f"{Fore.YELLOW}[>] Enter expected hash: {Style.RESET_ALL}").strip()
        
        verified, algorithm = verify_hash(file_path, expected_hash)
        
        if verified:
            print(f"\n{Fore.GREEN}[+] Hash verified! Algorithm: {algorithm.upper()}{Style.RESET_ALL}\n")
        else:
            print(f"\n{Fore.RED}[!] Hash verification failed!{Style.RESET_ALL}\n")
    
    elif choice == "3":
        directory = input(f"{Fore.YELLOW}[>] Enter directory path: {Style.RESET_ALL}").strip()
        
        print(f"{Fore.YELLOW}\n1.{Style.RESET_ALL} MD5")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} SHA-1")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} SHA-256 (default)")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} SHA-512\n")
        
        algo_choice = input(f"{Fore.CYAN}[>] Select algorithm: {Style.RESET_ALL}").strip() or "3"
        
        algo_map = {"1": "md5", "2": "sha1", "3": "sha256", "4": "sha512"}
        algorithm = algo_map.get(algo_choice, "sha256")
        
        results = batch_hash_files(directory, algorithm)
        
        print(f"\n{Fore.GREEN}[+] Hashing complete!{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Files found: {len(results)}\n{Style.RESET_ALL}")
        
        for filename, file_hash in results:
            print(f"{Fore.YELLOW}{filename}: {file_hash}{Style.RESET_ALL}")
        
        print()
    
    wait_for_enter()
