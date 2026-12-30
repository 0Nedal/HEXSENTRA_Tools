import subprocess
import hashlib
import itertools
import string
import tempfile
import time
from pathlib import Path
from colorama import Fore, Style

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MAX_CANDIDATES = 500_000
DEFAULT_MAX_LENGTH = 8
DEFAULT_MASK_TIMEOUT = 30.0

MASK_CHARSETS = {
    "?l": string.ascii_lowercase,
    "?u": string.ascii_uppercase,
    "?d": string.digits,
    "?s": string.punctuation,
    "?a": string.ascii_letters + string.digits + string.punctuation,
}

JOHN_FORMATS = {
    "MD5": "raw-md5",
    "SHA-1": "raw-sha1",
    "SHA-256": "raw-sha256",
    "SHA-512": "raw-sha512",
}

def identify_hash(hash_value):
    if not hash_value or any(char not in string.hexdigits for char in hash_value):
        return "Unknown"
    hash_len = len(hash_value)
    
    hash_types = {
        32: "MD5",
        40: "SHA-1",
        56: "SHA-224",
        64: "SHA-256",
        96: "SHA-384",
        128: "SHA-512",
    }
    
    return hash_types.get(hash_len, "Unknown")


def _hash_candidate(candidate, hash_type):
    algorithms = {
        "md5": hashlib.md5,
        "sha1": hashlib.sha1,
        "sha-1": hashlib.sha1,
        "sha224": hashlib.sha224,
        "sha-224": hashlib.sha224,
        "sha256": hashlib.sha256,
        "sha-256": hashlib.sha256,
        "sha384": hashlib.sha384,
        "sha-384": hashlib.sha384,
        "sha512": hashlib.sha512,
        "sha-512": hashlib.sha512,
    }
    algorithm = algorithms.get(hash_type.lower().replace(" ", ""))
    if algorithm is None:
        return None
    return algorithm(candidate.encode()).hexdigest()


def parse_mask(mask):
    """Parse a mask into literal strings and character-set tokens."""
    if not isinstance(mask, str) or not mask:
        raise ValueError("Mask must not be empty")

    tokens = []
    index = 0
    while index < len(mask):
        if mask[index] != "?":
            tokens.append(mask[index])
            index += 1
            continue
        if index + 1 >= len(mask):
            raise ValueError("Mask cannot end with an unescaped '?'")
        token = mask[index:index + 2]
        if token == "??":
            tokens.append("?")
        elif token in MASK_CHARSETS:
            tokens.append(token)
        else:
            raise ValueError(f"Unsupported mask token: {token}")
        index += 2
    return tokens


def generate_mask_candidates(mask, max_candidates=DEFAULT_MAX_CANDIDATES,
                             max_length=DEFAULT_MAX_LENGTH):
    """Yield bounded candidates for a parsed mask."""
    tokens = parse_mask(mask)
    if len(tokens) > max_length:
        raise ValueError(f"Mask length exceeds maximum of {max_length}")

    candidate_count = 1
    choices = []
    for token in tokens:
        choice = MASK_CHARSETS[token] if token in MASK_CHARSETS else token
        choices.append(choice)
        candidate_count *= len(choice)
        if candidate_count > max_candidates:
            raise ValueError(
                f"Mask expands to more than the maximum of {max_candidates} candidates"
            )

    for values in itertools.product(*choices):
        yield "".join(values)


def crack_with_mask(hash_value, mask, hash_type="md5",
                    max_candidates=DEFAULT_MAX_CANDIDATES,
                    max_length=DEFAULT_MAX_LENGTH,
                    timeout=DEFAULT_MASK_TIMEOUT):
    """Crack a local hash with a bounded offline mask attack."""
    started = time.monotonic()
    try:
        candidates = generate_mask_candidates(mask, max_candidates, max_length)
    except ValueError as error:
        print(f"{Fore.YELLOW}[!] Mask limit/format: {error}{Style.RESET_ALL}")
        return None

    target = hash_value.lower()
    checked = 0
    try:
        for candidate in candidates:
            if time.monotonic() - started >= timeout:
                print(f"{Fore.YELLOW}[!] Mask attack timeout reached after {checked} candidates{Style.RESET_ALL}")
                return None
            checked += 1
            if _hash_candidate(candidate, hash_type) == target:
                return candidate
    except ValueError as error:
        print(f"{Fore.YELLOW}[!] Mask limit/format: {error}{Style.RESET_ALL}")

    return None


def crack_with_wordlist(hash_value, wordlist_path=None, hash_type="md5"):
    print(f"{Fore.CYAN}[*] Attempting wordlist attack...{Style.RESET_ALL}")
    
    wordlist = Path(wordlist_path) if wordlist_path else BASE_DIR / "wordlist.txt"
    if not wordlist.exists():
        print(f"{Fore.RED}[!] Wordlist not found: {wordlist}{Style.RESET_ALL}")
        return None
    
    try:
        with wordlist.open('r', encoding='utf-8', errors='ignore') as f:
            words = f.read().splitlines()
    except Exception as e:
        print(f"{Fore.RED}[!] Error reading wordlist: {e}{Style.RESET_ALL}")
        return None
    
    hash_type_lower = hash_type.lower().replace(" ", "")
    hash_value = hash_value.lower()
    
    for word in words:
        if _hash_candidate(word, hash_type_lower) == hash_value:
            return word
    
    return None

def crack_with_hashcat(hash_value, hash_type="0"):
    print(f"{Fore.CYAN}[*] Attempting hashcat attack...{Style.RESET_ALL}")
    
    try:
        hashcat_path = "hashcat"
        subprocess.run([hashcat_path, "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"{Fore.YELLOW}[!] hashcat not found, using wordlist method{Style.RESET_ALL}")
        return None
    
    hash_file = BASE_DIR / "hash_to_crack.txt"
    wordlist = BASE_DIR / "wordlist.txt"
    
    try:
        with hash_file.open('w', encoding='utf-8') as f:
            f.write(hash_value)
    except OSError:
        return None
    
    try:
        result = subprocess.run(
            [hashcat_path, "-a", "0", "-m", hash_type, str(hash_file), str(wordlist), "--quiet"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0 and ":" in result.stdout:
            password = result.stdout.split(":")[-1].strip()
            return password
    except subprocess.TimeoutExpired:
        print(f"{Fore.YELLOW}[!] hashcat timeout{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.YELLOW}[!] hashcat error: {e}{Style.RESET_ALL}")
    finally:
        if hash_file.exists():
            hash_file.unlink()
    
    return None

def john_available():
    try:
        subprocess.run(
            ["john", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return True


def crack_with_john(hash_value, hash_type="MD5", wordlist_path=None, timeout=60):
    print(f"{Fore.CYAN}[*] Attempting John the Ripper attack...{Style.RESET_ALL}")
    
    if not john_available():
        print(f"{Fore.YELLOW}[!] John not found{Style.RESET_ALL}")
        return None

    john_format = JOHN_FORMATS.get(hash_type.upper())
    if john_format is None:
        print(f"{Fore.YELLOW}[!] John format is not configured for {hash_type}{Style.RESET_ALL}")
        return None

    wordlist = Path(wordlist_path) if wordlist_path else BASE_DIR / "wordlist.txt"
    if not wordlist.is_file():
        print(f"{Fore.YELLOW}[!] Wordlist not found: {wordlist}{Style.RESET_ALL}")
        return None

    hash_file = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".txt", delete=False
        ) as handle:
            handle.write(hash_value + "\n")
            hash_file = Path(handle.name)

        result = subprocess.run(
            [
                "john",
                f"--format={john_format}",
                f"--wordlist={wordlist}",
                str(hash_file),
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        shown = subprocess.run(
            ["john", "--show", f"--format={john_format}", str(hash_file)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        for line in shown.stdout.splitlines():
            if line.startswith(hash_value + ":"):
                return line.split(":", 1)[1].split(":", 1)[0]
    except subprocess.TimeoutExpired:
        print(f"{Fore.YELLOW}[!] John timeout{Style.RESET_ALL}")
    except (OSError, subprocess.SubprocessError) as e:
        print(f"{Fore.YELLOW}[!] John error: {e}{Style.RESET_ALL}")
    finally:
        if hash_file and hash_file.exists():
            hash_file.unlink()
    
    return None

def run_hash_cracker():
    print(f"\n{Fore.CYAN}=== HASH CRACKER ==={Style.RESET_ALL}\n")
    
    hash_value = input(f"{Fore.YELLOW}[>] Enter hash to crack: {Style.RESET_ALL}").strip().lower()
    
    if not hash_value:
        print(f"{Fore.RED}[!] Empty hash{Style.RESET_ALL}\n")
        return
    
    hash_type = identify_hash(hash_value)
    print(f"{Fore.GREEN}[+] Hash type identified: {hash_type}{Style.RESET_ALL}\n")

    if hash_type == "Unknown":
        print(f"{Fore.RED}[!] This hash format is not supported by the built-in cracker.{Style.RESET_ALL}\n")
        input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
        return
    
    print(f"{Fore.CYAN}[*] Attempting to crack...{Style.RESET_ALL}\n")
    
    password = crack_with_wordlist(hash_value, hash_type=hash_type)
    
    if password:
        print(f"\n{Fore.GREEN}[+] PASSWORD FOUND: {password}{Style.RESET_ALL}\n")
    else:
        print(f"{Fore.YELLOW}[!] Wordlist attack failed{Style.RESET_ALL}")

        mask = input(
            f"{Fore.YELLOW}[>] Optional mask (e.g. ?l?l?d?d, blank to skip): "
            f"{Style.RESET_ALL}"
        ).strip()
        if mask:
            password = crack_with_mask(hash_value, mask, hash_type=hash_type)
            if password:
                print(f"\n{Fore.GREEN}[+] PASSWORD FOUND: {password}{Style.RESET_ALL}\n")
                input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
                return

        password = crack_with_hashcat(hash_value)
        if password:
            print(f"\n{Fore.GREEN}[+] PASSWORD FOUND: {password}{Style.RESET_ALL}\n")
        else:
            password = crack_with_john(hash_value, hash_type)
            if password:
                print(f"\n{Fore.GREEN}[+] PASSWORD FOUND: {password}{Style.RESET_ALL}\n")
            else:
                print(f"{Fore.RED}[!] Could not crack hash with available methods{Style.RESET_ALL}\n")
    
    input(f"{Fore.YELLOW}[>] Press Enter to continue...{Style.RESET_ALL}")
