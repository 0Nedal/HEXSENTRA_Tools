import secrets
import string
from colorama import Fore, Style
from tool_Helpers import ask_integer, wait_for_enter

def generate_password(length=16, use_uppercase=True, use_lowercase=True, 
                     use_digits=True, use_special=True):
    characters = ""
    
    if use_lowercase:
        characters += string.ascii_lowercase
    if use_uppercase:
        characters += string.ascii_uppercase
    if use_digits:
        characters += string.digits
    if use_special:
        characters += string.punctuation
    
    if not characters:
        return None

    if length < 1:
        return None
    
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password

def generate_multiple_passwords(count=10, length=16, **kwargs):
    passwords = []
    for _ in range(count):
        pwd = generate_password(length, **kwargs)
        if pwd:
            passwords.append(pwd)
    return passwords

def generate_custom_charset(custom_chars, length=16):
    if not custom_chars:
        return None
    
    password = ''.join(secrets.choice(custom_chars) for _ in range(length))
    return password

def generate_memorable_password(length=12):
    adjectives = ["Swift", "Clever", "Dark", "Bright", "Silent", "Loud", "Quick", "Slow"]
    nouns = ["Tiger", "Eagle", "Python", "Dragon", "Phoenix", "Falcon", "Raven", "Shark"]
    
    password = secrets.choice(adjectives) + secrets.choice(nouns)
    
    remaining_length = max(0, length - len(password))
    if remaining_length > 0:
        password += ''.join(secrets.choice(string.digits + string.punctuation)
                           for _ in range(remaining_length))
    
    return password[:length]

def strength_checker(password):
    score = 0
    feedback = []
    
    if len(password) >= 8:
        score += 1
    else:
        feedback.append("Length should be at least 8 characters")
    
    if any(c.isupper() for c in password):
        score += 1
    else:
        feedback.append("Add uppercase letters")
    
    if any(c.islower() for c in password):
        score += 1
    else:
        feedback.append("Add lowercase letters")
    
    if any(c.isdigit() for c in password):
        score += 1
    else:
        feedback.append("Add digits")
    
    if any(c in string.punctuation for c in password):
        score += 1
    else:
        feedback.append("Add special characters")
    
    strength_levels = {0: "Very Weak", 1: "Weak", 2: "Fair", 3: "Good", 4: "Strong", 5: "Very Strong"}
    
    return strength_levels.get(score, "Unknown"), feedback

def run_password_generator():
    print(f"\n{Fore.CYAN}=== PASSWORD GENERATOR ==={Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}1.{Style.RESET_ALL} Generate single password")
    print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Generate multiple passwords")
    print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Generate memorable password")
    print(f"{Fore.YELLOW}4.{Style.RESET_ALL} Check password strength")
    print(f"{Fore.YELLOW}5.{Style.RESET_ALL} Generate with custom charset\n")
    
    choice = input(f"{Fore.CYAN}[>] Select option: {Style.RESET_ALL}").strip()
    
    if choice == "1":
        length = ask_integer(
            f"{Fore.YELLOW}[>] Password length (default 16): {Style.RESET_ALL}",
            16, 1, 512,
        )
        
        print(f"{Fore.YELLOW}Include uppercase? (y/n, default y): {Style.RESET_ALL}", end="")
        use_upper = input().strip().lower() != 'n'
        
        print(f"{Fore.YELLOW}Include lowercase? (y/n, default y): {Style.RESET_ALL}", end="")
        use_lower = input().strip().lower() != 'n'
        
        print(f"{Fore.YELLOW}Include digits? (y/n, default y): {Style.RESET_ALL}", end="")
        use_digits = input().strip().lower() != 'n'
        
        print(f"{Fore.YELLOW}Include special characters? (y/n, default y): {Style.RESET_ALL}", end="")
        use_special = input().strip().lower() != 'n'
        
        password = generate_password(length, use_upper, use_lower, use_digits, use_special)
        
        if password:
            strength, _ = strength_checker(password)
            print(f"\n{Fore.GREEN}[+] Password: {password}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[+] Strength: {strength}{Style.RESET_ALL}\n")
        else:
            print(f"{Fore.RED}[!] Unable to generate password{Style.RESET_ALL}\n")
    
    elif choice == "2":
        count = ask_integer(
            f"{Fore.YELLOW}[>] Number of passwords (default 10): {Style.RESET_ALL}",
            10, 1, 100,
        )
        length = ask_integer(
            f"{Fore.YELLOW}[>] Password length (default 16): {Style.RESET_ALL}",
            16, 1, 512,
        )
        
        passwords = generate_multiple_passwords(count, length)
        
        print(f"\n{Fore.GREEN}[+] Generated passwords:{Style.RESET_ALL}\n")
        for i, pwd in enumerate(passwords, 1):
            print(f"{Fore.YELLOW}{i}. {pwd}{Style.RESET_ALL}")
        
        print()
    
    elif choice == "3":
        length = ask_integer(
            f"{Fore.YELLOW}[>] Password length (default 12): {Style.RESET_ALL}",
            12, 1, 512,
        )
        password = generate_memorable_password(length)
        
        strength, _ = strength_checker(password)
        print(f"\n{Fore.GREEN}[+] Password: {password}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Strength: {strength}{Style.RESET_ALL}\n")
    
    elif choice == "4":
        password = input(f"{Fore.YELLOW}[>] Enter password to check: {Style.RESET_ALL}").strip()
        
        strength, feedback = strength_checker(password)
        
        print(f"\n{Fore.GREEN}[+] Strength: {strength}{Style.RESET_ALL}")
        
        if feedback:
            print(f"{Fore.YELLOW}[*] Suggestions:{Style.RESET_ALL}")
            for tip in feedback:
                print(f"    - {tip}")
        else:
            print(f"{Fore.GREEN}[+] Password is excellent!{Style.RESET_ALL}")
        
        print()
    
    elif choice == "5":
        custom = input(f"{Fore.YELLOW}[>] Enter custom characters: {Style.RESET_ALL}").strip()
        length = ask_integer(
            f"{Fore.YELLOW}[>] Password length (default 16): {Style.RESET_ALL}",
            16, 1, 512,
        )
        
        password = generate_custom_charset(custom, length)
        
        if password:
            print(f"\n{Fore.GREEN}[+] Password: {password}{Style.RESET_ALL}\n")
        else:
            print(f"{Fore.RED}[!] Invalid custom charset{Style.RESET_ALL}\n")
    
    wait_for_enter()
