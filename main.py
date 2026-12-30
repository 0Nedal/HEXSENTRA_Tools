import argparse
import sys
from colorama import init, Fore, Style
from result_Exporter import save_result

init(autoreset=True)

def display_banner():
    banner = f"""
    {Fore.CYAN}
    ╔═══════════════════════════════════════════════════════════════╗
    ║                          HEXSENTRA                            ║
    ║                 Cyber Security & Penetration                  ║
    ╚═══════════════════════════════════════════════════════════════╝
    {Style.RESET_ALL}
    """
    print(banner)


def print_menu_item(number, title):
    print(f"{Fore.YELLOW}{number}.{Style.RESET_ALL} {title}")


def build_parser():
    parser = argparse.ArgumentParser(
        description="A small toolkit for authorized CTF and lab work."
    )
    subparsers = parser.add_subparsers(dest="command")

    port = subparsers.add_parser("port", help="Scan a TCP port range")
    port.add_argument("host")
    port.add_argument("--start", type=int, default=1)
    port.add_argument("--end", type=int, default=1024)
    port.add_argument("--threads", type=int, default=50)
    port.add_argument("--json", dest="output")

    file_hash = subparsers.add_parser("file-hash", help="Hash one file")
    file_hash.add_argument("path")
    file_hash.add_argument("--algorithm", default="sha256")
    file_hash.add_argument("--json", dest="output")

    password = subparsers.add_parser("password", help="Generate a password")
    password.add_argument("--length", type=int, default=16)
    password.add_argument("--json", dest="output")

    web = subparsers.add_parser("web", help="Inspect an authorized website")
    web.add_argument("url")
    web.add_argument("--json", dest="output")

    hash_cracker = subparsers.add_parser("hash", help="Try local wordlist and optional mask")
    hash_cracker.add_argument("value")
    hash_cracker.add_argument("--wordlist")
    hash_cracker.add_argument("--mask", help="Bounded offline mask, e.g. ?l?l?d?d")
    hash_cracker.add_argument(
        "--max-candidates",
        type=int,
        default=500_000,
        help="Maximum mask candidates (default: 500000)",
    )
    hash_cracker.add_argument("--max-length", type=int, default=8)
    hash_cracker.add_argument("--timeout", type=float, default=30.0)
    hash_cracker.add_argument("--json", dest="output")
    return parser


def run_cli(args):
    if args.command == "port":
        from port_Scanner import threaded_scan
        result = threaded_scan(args.host, args.start, args.end, args.threads)
        data = {"host": args.host, "start": args.start, "end": args.end, "open_ports": result}
    elif args.command == "file-hash":
        from file_Hash import calculate_file_hash
        value, error = calculate_file_hash(args.path, args.algorithm)
        data = {"path": args.path, "algorithm": args.algorithm, "hash": value, "error": error}
    elif args.command == "password":
        from password_Generator import generate_password
        value = generate_password(args.length)
        data = {"length": args.length, "password": value}
    elif args.command == "web":
        from web_Scanner import scan_headers, check_common_files, normalize_url
        url = normalize_url(args.url)
        headers = scan_headers(url)
        data = {
            "url": url,
            "headers": dict(headers) if headers else None,
            "common_files": check_common_files(url) if headers else [],
        }
    elif args.command == "hash":
        from hash_Cracker import crack_with_mask, crack_with_wordlist, identify_hash
        hash_type = identify_hash(args.value)
        password = crack_with_wordlist(args.value, args.wordlist, hash_type)
        method = "wordlist"
        if password is None and args.mask:
            password = crack_with_mask(
                args.value,
                args.mask,
                hash_type,
                max_candidates=args.max_candidates,
                max_length=args.max_length,
                timeout=args.timeout,
            )
            method = "mask"
        data = {
            "hash_type": hash_type,
            "method": method,
            "found": password is not None,
            "password": password,
        }
    else:
        return False

    print(data)
    if args.output:
        print(f"Saved JSON: {save_result(args.command, data, args.output)}")
    return True


def main_menu():
    while True:
        display_banner()
        print(f"{Fore.GREEN}[*] Available Tools:{Style.RESET_ALL}\n")
        print_menu_item(1, "Port Scanner")
        print_menu_item(2, "Web Scanner")
        print_menu_item(3, "Hash Cracker")
        print_menu_item(4, "File Hash Generator")
        print_menu_item(5, "Password Generator")
        print_menu_item(6, "Reverse Engineering")
        print_menu_item(7, "System Info")
        print_menu_item(8, "Network Scanner")
        print_menu_item(9, "AI Assistant")
        print_menu_item(0, "Exit")
        print()
        
        choice = input(f"{Fore.CYAN}[>] Select Tool: {Style.RESET_ALL}").strip()
        
        if choice == '1':
            from port_Scanner import run_port_scanner
            run_port_scanner()
        elif choice == '2':
            from web_Scanner import run_web_scanner
            run_web_scanner()
        elif choice == '3':
            from hash_Cracker import run_hash_cracker
            run_hash_cracker()
        elif choice == '4':
            from file_Hash import run_file_hash
            run_file_hash()
        elif choice == '5':
            from password_Generator import run_password_generator
            run_password_generator()
        elif choice == '6':
            from reverse_Engineering import run_reverse_engineering
            run_reverse_engineering()
        elif choice == '7':
            from system_Info import run_system_info
            run_system_info()
        elif choice == '8':
            from network_Scanner import run_network_scanner
            run_network_scanner()
        elif choice == '9':
            from ai_Assistant import run_ai_assistant
            run_ai_assistant()
        elif choice == '0':
            print(f"{Fore.RED}[!] Exiting...{Style.RESET_ALL}")
            sys.exit(0)
        else:
            print(f"{Fore.RED}[!] Invalid choice{Style.RESET_ALL}\n")

if __name__ == "__main__":
    try:
        arguments = build_parser().parse_args()
        if not run_cli(arguments):
            main_menu()
    except KeyboardInterrupt:
        print(f"\n{Fore.RED}[!] Interrupted by user{Style.RESET_ALL}")
        sys.exit(0)
