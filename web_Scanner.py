import requests
from pathlib import Path
from colorama import Fore, Style
from tool_Helpers import project_file, wait_for_enter

BASE_DIR = Path(__file__).resolve().parent
REQUEST_TIMEOUT = 5


def normalize_url(url):
    url = url.strip()
    if not url:
        return None
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    return url.rstrip("/")

def scan_headers(url):
    try:
        response = requests.head(url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        return response.headers
    except requests.RequestException:
        return None

def scan_technologies(headers):
    tech = {
        "Server": headers.get("Server", "Unknown"),
        "X-Powered-By": headers.get("X-Powered-By", "Not Detected"),
        "X-AspNet-Version": headers.get("X-AspNet-Version", "Not Detected"),
    }
    return tech

def check_common_files(url):
    common_files = [
        "robots.txt", "sitemap.xml", ".git", ".env", "config.php",
        "web.config", "debug.log", "error_log", ".htaccess"
    ]
    
    found_files = []
    
    for file in common_files:
        test_url = url.rstrip("/") + "/" + file
        try:
            response = requests.get(test_url, timeout=REQUEST_TIMEOUT, allow_redirects=False)
            if response.status_code in (200, 204, 301, 302, 307, 308, 401, 403):
                found_files.append((file, response.status_code))
        except requests.RequestException:
            pass
    
    return found_files

def enumerate_directories(url, wordlist_path=None, limit=None):
    found_dirs = []
    wordlist = Path(wordlist_path) if wordlist_path else project_file("dirs.txt")
    
    try:
        with wordlist.open('r', encoding='utf-8', errors='ignore') as f:
            dirs = f.read().splitlines()
    except FileNotFoundError:
        print(f"{Fore.RED}[!] Wordlist file not found: {wordlist}{Style.RESET_ALL}")
        return found_dirs
    
    print(f"{Fore.CYAN}[*] Enumerating directories...{Style.RESET_ALL}")
    
    candidates = dirs if limit is None else dirs[:limit]
    for dir_name in candidates:
        test_url = url.rstrip("/") + "/" + dir_name
        try:
            response = requests.get(
                test_url, timeout=REQUEST_TIMEOUT, allow_redirects=False
            )
            if response.status_code in [200, 204, 301, 302, 307, 308, 401, 403]:
                found_dirs.append((dir_name, response.status_code))
                print(f"{Fore.GREEN}[+] {dir_name} ({response.status_code}){Style.RESET_ALL}")
        except requests.RequestException:
            pass
    
    return found_dirs

def run_web_scanner():
    print(f"\n{Fore.CYAN}=== WEB SCANNER ==={Style.RESET_ALL}\n")
    
    url = normalize_url(
        input(f"{Fore.YELLOW}[>] Enter target URL (http://example.com): {Style.RESET_ALL}")
    )
    if not url:
        print(f"{Fore.RED}[!] A URL is required.{Style.RESET_ALL}")
        wait_for_enter()
        return
    
    print(f"\n{Fore.CYAN}[*] Scanning {url}...{Style.RESET_ALL}\n")
    
    print(f"{Fore.GREEN}[1] Scanning Headers...{Style.RESET_ALL}")
    headers = scan_headers(url)
    
    if headers:
        tech = scan_technologies(headers)
        print(f"{Fore.YELLOW}[+] Server: {tech['Server']}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Powered By: {tech['X-Powered-By']}{Style.RESET_ALL}\n")
    
    print(f"{Fore.GREEN}[2] Checking Common Files...{Style.RESET_ALL}")
    common_files = check_common_files(url)
    
    if common_files:
        for file, status in common_files:
            print(f"{Fore.YELLOW}[+] {file} ({status}){Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}[!] No common files found{Style.RESET_ALL}")
    
    print(f"\n{Fore.GREEN}[3] Directory Enumeration...{Style.RESET_ALL}")
    dirs = enumerate_directories(url)
    
    if not dirs:
        print(f"{Fore.RED}[!] No directories found{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}[*] Scan Complete!{Style.RESET_ALL}\n")
    wait_for_enter()
