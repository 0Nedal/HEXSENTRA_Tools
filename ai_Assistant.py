from colorama import Fore, Style

from tool_Helpers import wait_for_enter


class CTFAssistant:
    """Local helper for learning about CTF topics and opening toolkit tools."""

    def __init__(self):
        self.knowledge_base = {
            "buffer overflow": {
                "description": "Writing more data than a memory buffer can hold.",
                "prevention": "Use bounds checking, safe APIs, ASLR, and stack canaries.",
                "next step": "Use reverse_Engineering.py to inspect the binary first.",
            },
            "sql injection": {
                "description": "Changing a database query through unsafe user input.",
                "prevention": "Use parameterized queries, input validation, and least privilege.",
                "next step": "Use web_Scanner.py for reconnaissance in an authorized lab.",
            },
            "cross site scripting": {
                "description": "Injecting script content into a page viewed by another user.",
                "prevention": "Use output encoding, input validation, and a suitable CSP.",
                "next step": "Use web_Scanner.py to inspect headers and public paths.",
            },
            "cryptography": {
                "description": "Protecting information with mathematical techniques.",
                "common algorithms": "AES, RSA, SHA-256, and HMAC. MD5 is not suitable for security.",
                "next step": "Use hash_Cracker.py only with hashes from your own lab or CTF.",
            },
            "forensics": {
                "description": "Collecting and interpreting digital evidence.",
                "useful tools": "strings, hexdump, binwalk, steghide, and exiftool.",
                "next step": "Use file_Hash.py to record file integrity before analysis.",
            },
            "binary exploitation": {
                "description": "Studying binary behavior and memory corruption in controlled challenges.",
                "useful tools": "gdb, objdump, readelf, strace, ltrace, Ghidra, and IDA.",
                "next step": "Use reverse_Engineering.py to collect basic information first.",
            },
        }

        self.tools = {
            "port scanner": (
                "port_Scanner.py",
                "Find reachable TCP ports on an authorized host.",
            ),
            "web scanner": (
                "web_Scanner.py",
                "Inspect headers, common files, and paths on an authorized website.",
            ),
            "hash cracker": (
                "hash_Cracker.py",
                "Test a hash against the local wordlist and optional local tools.",
            ),
            "file hash": (
                "file_Hash.py",
                "Create or verify hashes for files.",
            ),
            "password generator": (
                "password_Generator.py",
                "Generate strong passwords and check password strength.",
            ),
            "reverse engineering": (
                "reverse_Engineering.py",
                "Inspect binaries with local analysis tools.",
            ),
            "system info": (
                "system_Info.py",
                "Show local CPU, memory, disk, process, and network information.",
            ),
            "network scanner": (
                "network_Scanner.py",
                "Check hosts and common ports in an authorized network.",
            ),
        }

        self.tool_keywords = {
            "port": "port scanner",
            "scan port": "port scanner",
            "web": "web scanner",
            "website": "web scanner",
            "directory": "web scanner",
            "hash": "hash cracker",
            "password hash": "hash cracker",
            "file": "file hash",
            "checksum": "file hash",
            "password": "password generator",
            "passphrase": "password generator",
            "binary": "reverse engineering",
            "elf": "reverse engineering",
            "executable": "reverse engineering",
            "system": "system info",
            "computer": "system info",
            "network": "network scanner",
            "subnet": "network scanner",
        }

        self.tool_runners = {
            "port scanner": ("port_Scanner", "run_port_scanner"),
            "web scanner": ("web_Scanner", "run_web_scanner"),
            "hash cracker": ("hash_Cracker", "run_hash_cracker"),
            "file hash": ("file_Hash", "run_file_hash"),
            "password generator": ("password_Generator", "run_password_generator"),
            "reverse engineering": ("reverse_Engineering", "run_reverse_engineering"),
            "system info": ("system_Info", "run_system_info"),
            "network scanner": ("network_Scanner", "run_network_scanner"),
        }

    def search_knowledge(self, query):
        words = {
            word for word in query.lower().replace("_", " ").replace("-", " ").split()
            if word
        }
        results = []

        for topic, info in self.knowledge_base.items():
            searchable = " ".join(
                [topic, *[str(value) for value in info.values()]]
            ).lower()
            if words and any(word in searchable for word in words):
                results.append((topic, info))

        return results

    def suggest_tool(self, request):
        request = request.lower().replace("_", " ").replace("-", " ")
        for keyword, tool_name in self.tool_keywords.items():
            if keyword in request:
                return tool_name, self.tools[tool_name]
        return None

    def get_ctf_tips(self):
        return [
            "Define the target scope and get permission before scanning.",
            "Start with information gathering before deeper testing.",
            "Check hidden files and configuration files in your lab.",
            "Use strings and hexdump to inspect unknown files.",
            "Record file hashes before changing evidence during analysis.",
            "Keep notes of commands and results so you can repeat the work.",
            "An open port does not automatically mean that a vulnerability exists.",
            "Read error messages carefully; they may reveal useful information.",
        ]

    def get_tool_info(self, tool_name):
        name = tool_name.lower().strip()
        for known_name, (file_name, description) in self.tools.items():
            if name in known_name or known_name in name:
                return {
                    "name": known_name,
                    "file": file_name,
                    "description": description,
                }
        return None

    def launch_tool(self, tool_name):
        module_name, function_name = self.tool_runners[tool_name]
        module = __import__(module_name, fromlist=[function_name])
        getattr(module, function_name)()


def print_topic(topic, info):
    print(f"{Fore.CYAN}=== {topic.upper()} ==={Style.RESET_ALL}")
    for key, value in info.items():
        print(f"{Fore.YELLOW}{key.title()}: {value}{Style.RESET_ALL}")
    print()


def show_tool_suggestion(assistant, request):
    suggestion = assistant.suggest_tool(request)
    if suggestion is None:
        print(
            f"{Fore.YELLOW}[!] No matching tool was found. "
            f"Try words like: website, hash, password, binary, or network."
            f"{Style.RESET_ALL}\n"
        )
        return None

    tool_name, (file_name, description) = suggestion
    print(f"\n{Fore.GREEN}[+] Suggested tool: {tool_name}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}    File: {file_name}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}    Purpose: {description}{Style.RESET_ALL}\n")
    return tool_name


def run_ai_assistant():
    print(f"\n{Fore.CYAN}=== LOCAL CTF ASSISTANT ==={Style.RESET_ALL}")
    print(
        f"{Fore.YELLOW}Describe your task in plain English and the assistant "
        f"will suggest the best local tool.{Style.RESET_ALL}\n"
    )
    assistant = CTFAssistant()

    while True:
        print(f"{Fore.YELLOW}1.{Style.RESET_ALL} Quick start: describe a task")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Search CTF topics")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Show CTF tips")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} Show tool information")
        print(f"{Fore.YELLOW}5.{Style.RESET_ALL} List available tools")
        print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Back to main menu\n")

        choice = input(f"{Fore.CYAN}[>] Choose an option: {Style.RESET_ALL}").strip()

        if choice == "1":
            request = input(
                f"{Fore.YELLOW}[>] What do you want to do? "
                f"(example: scan a website): {Style.RESET_ALL}"
            ).strip()
            tool_name = show_tool_suggestion(assistant, request)
            if tool_name:
                open_tool = input(
                    f"{Fore.YELLOW}[>] Open this tool now? (y/n): "
                    f"{Style.RESET_ALL}"
                ).strip().lower()
                if open_tool == "y":
                    try:
                        assistant.launch_tool(tool_name)
                    except (ImportError, AttributeError, OSError) as error:
                        print(
                            f"{Fore.RED}[!] Could not open the tool: {error}"
                            f"{Style.RESET_ALL}\n"
                        )

        elif choice == "2":
            query = input(
                f"{Fore.YELLOW}[>] Enter a topic "
                f"(example: buffer overflow): {Style.RESET_ALL}"
            ).strip()
            results = assistant.search_knowledge(query)
            if results:
                for topic, info in results:
                    print_topic(topic, info)
            else:
                print(f"{Fore.RED}[!] No matching topic was found.{Style.RESET_ALL}\n")

        elif choice == "3":
            print(f"\n{Fore.GREEN}[+] Practical CTF tips:{Style.RESET_ALL}\n")
            for number, tip in enumerate(assistant.get_ctf_tips(), 1):
                print(f"{Fore.YELLOW}{number}. {tip}{Style.RESET_ALL}")
            print()

        elif choice == "4":
            tool_name = input(
                f"{Fore.YELLOW}[>] Enter a tool name "
                f"(example: web scanner): {Style.RESET_ALL}"
            ).strip()
            info = assistant.get_tool_info(tool_name)
            if info:
                print(f"\n{Fore.GREEN}[+] {info['name']}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}    File: {info['file']}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}    Purpose: {info['description']}{Style.RESET_ALL}\n")
            else:
                print(f"{Fore.RED}[!] Tool not found.{Style.RESET_ALL}\n")

        elif choice == "5":
            print(f"\n{Fore.GREEN}[+] Available tools:{Style.RESET_ALL}\n")
            for tool_name, (file_name, description) in assistant.tools.items():
                print(f"{Fore.YELLOW}- {tool_name}{Style.RESET_ALL}")
                print(f"  File: {file_name}")
                print(f"  Purpose: {description}\n")

        elif choice == "0":
            break
        else:
            print(f"{Fore.RED}[!] Invalid option. Choose a number from the menu.{Style.RESET_ALL}\n")
            continue

        wait_for_enter()
