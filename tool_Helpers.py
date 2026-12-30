from pathlib import Path

from colorama import Fore, Style


BASE_DIR = Path(__file__).resolve().parent


def ask_text(prompt, default=None):
    answer = input(prompt).strip()
    return answer if answer else default


def ask_integer(prompt, default, minimum=None, maximum=None):
    while True:
        raw_value = input(prompt).strip()

        if not raw_value:
            return default

        try:
            value = int(raw_value)
        except ValueError:
            print(f"{Fore.RED}[!] Please enter a valid number.{Style.RESET_ALL}")
            continue

        if minimum is not None and value < minimum:
            print(f"{Fore.RED}[!] Value must be at least {minimum}.{Style.RESET_ALL}")
            continue

        if maximum is not None and value > maximum:
            print(f"{Fore.RED}[!] Value must not exceed {maximum}.{Style.RESET_ALL}")
            continue

        return value


def wait_for_enter():
    input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")


def project_file(file_name):
    return BASE_DIR / file_name
