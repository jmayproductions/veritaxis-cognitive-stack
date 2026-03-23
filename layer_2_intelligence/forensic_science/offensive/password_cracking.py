"""
Password Cracking & Hash Analysis
==================================

Advanced password cracking capabilities for forensic investigations and
authorized security testing.

Real Cases Implemented:
1. Clifford Stoll "Cuckoo's Egg" (1988) - KGB informant UNIX password theft
2. John Craig Zimmerman (2007) - ZIP file password cracking in child pornography case

Features:
- UNIX password cracking (DES crypt)
- Modern SHA-512 hash cracking
- ZIP file password recovery
- Dictionary attacks and brute force
- Hash verification and comparison
- Password strength analysis

LEGAL: For authorized forensic investigations and security testing ONLY.
"""

from __future__ import annotations
import hashlib
import zipfile
import itertools
import string
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional, List, Callable, Iterator
import time

# Windows-compatible crypt implementation
try:
    import crypt
    CRYPT_AVAILABLE = True
except ImportError:
    # Windows doesn't have crypt module - use passlib
    CRYPT_AVAILABLE = False
    try:
        from passlib.hash import des_crypt, sha512_crypt, sha256_crypt, md5_crypt
    except ImportError:
        # Fallback to pure Python implementation
        pass


class HashAlgorithm(Enum):
    """Supported hash algorithms."""
    DES_CRYPT = "des_crypt"  # Traditional UNIX /etc/passwd
    MD5_CRYPT = "md5_crypt"  # $1$ format
    SHA256_CRYPT = "sha256_crypt"  # $5$ format
    SHA512_CRYPT = "sha512_crypt"  # $6$ format
    MD5 = "md5"  # Raw MD5 hash
    SHA1 = "sha1"  # Raw SHA-1 hash
    SHA256 = "sha256"  # Raw SHA-256
    SHA512 = "sha512"  # Raw SHA-512
    NTLM = "ntlm"  # Windows NTLM hash


class AttackMode(Enum):
    """Password attack methodologies."""
    DICTIONARY = "dictionary"  # Wordlist-based attack
    BRUTE_FORCE = "brute_force"  # Exhaustive search
    HYBRID = "hybrid"  # Dictionary + mutations
    MASK = "mask"  # Pattern-based (e.g., ?u?l?l?l?d?d)
    RAINBOW = "rainbow_table"  # Pre-computed hashes


@dataclass
class PasswordHash:
    """Password hash information."""
    username: str
    hash_value: str
    algorithm: HashAlgorithm
    salt: Optional[str] = None
    hash_full: Optional[str] = None  # Complete hash string
    source_file: Optional[str] = None  # /etc/passwd, /etc/shadow, etc.
    cracked_password: Optional[str] = None
    crack_time: Optional[datetime] = None
    attempts_count: int = 0


@dataclass
class CrackingResult:
    """Result of password cracking attempt."""
    hash_info: PasswordHash
    success: bool
    password: Optional[str]
    attack_mode: AttackMode
    attempts: int
    elapsed_time: float  # seconds
    attempts_per_second: float
    dictionary_file: Optional[str] = None
    additional_info: dict = field(default_factory=dict)
    
    def __str__(self) -> str:
        if self.success:
            return (f"✅ CRACKED: {self.hash_info.username} = '{self.password}' "
                   f"({self.attempts:,} attempts in {self.elapsed_time:.2f}s, "
                   f"{self.attempts_per_second:,.0f} hash/s)")
        else:
            return (f"❌ FAILED: {self.hash_info.username} "
                   f"({self.attempts:,} attempts in {self.elapsed_time:.2f}s)")


@dataclass
class ZipCrackResult:
    """ZIP file password cracking result."""
    zip_file: str
    success: bool
    password: Optional[str]
    attack_mode: AttackMode
    attempts: int
    elapsed_time: float
    file_count: int = 0
    file_size: int = 0
    additional_info: dict = field(default_factory=dict)
    
    def __str__(self) -> str:
        if self.success:
            return (f"✅ ZIP CRACKED: {Path(self.zip_file).name} "
                   f"password='{self.password}' ({self.attempts:,} attempts, "
                   f"{self.elapsed_time:.2f}s)")
        else:
            return (f"❌ ZIP FAILED: {Path(self.zip_file).name} "
                   f"({self.attempts:,} attempts, {self.elapsed_time:.2f}s)")


class PasswordCracker:
    """
    Advanced password cracking engine.
    
    Implements techniques from "Violent Python" Chapter 1-2:
    - UNIX password cracking (Clifford Stoll case)
    - ZIP file password recovery (Zimmerman case)
    - Modern hash algorithms
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.cracked_passwords: List[CrackingResult] = []
        
    def crack_unix_password(
        self,
        username: str,
        hash_value: str,
        dictionary_file: str,
        algorithm: HashAlgorithm = HashAlgorithm.DES_CRYPT
    ) -> CrackingResult:
        """
        Crack UNIX password hash using dictionary attack.
        
        Based on: "Cuckoo's Egg" case (Clifford Stoll, 1988)
        - KGB informant stole /etc/passwd files
        - Used dictionary attack to crack passwords
        
        Args:
            username: Account username
            hash_value: Encrypted password hash
            dictionary_file: Path to wordlist
            algorithm: Hash algorithm used
            
        Returns:
            CrackingResult with success/failure status
            
        Example:
            >>> cracker = PasswordCracker()
            >>> result = cracker.crack_unix_password(
            ...     username="victim",
            ...     hash_value="HX9LLTdc/jiDE",  # DES crypt of "egg"
            ...     dictionary_file="rockyou.txt"
            ... )
            >>> print(result.password)  # "egg"
        """
        start_time = time.time()
        attempts = 0
        
        # Extract salt from hash (first 2 characters for DES)
        salt = hash_value[:2] if algorithm == HashAlgorithm.DES_CRYPT else None
        
        hash_info = PasswordHash(
            username=username,
            hash_value=hash_value,
            algorithm=algorithm,
            salt=salt,
            source_file="/etc/passwd"
        )
        
        if self.verbose:
            print(f"\n🔓 Cracking UNIX password for '{username}'")
            print(f"   Hash: {hash_value}")
            print(f"   Algorithm: {algorithm.value}")
            print(f"   Dictionary: {dictionary_file}")
            print(f"   Salt: {salt}")
        
        try:
            with open(dictionary_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    word = line.strip('\n').strip('\r')
                    if not word:
                        continue
                        
                    attempts += 1
                    
                    # Test password
                    if self._test_unix_password(word, hash_value, algorithm, salt):
                        elapsed = time.time() - start_time
                        result = CrackingResult(
                            hash_info=hash_info,
                            success=True,
                            password=word,
                            attack_mode=AttackMode.DICTIONARY,
                            attempts=attempts,
                            elapsed_time=elapsed,
                            attempts_per_second=attempts / elapsed if elapsed > 0 else 0,
                            dictionary_file=dictionary_file
                        )
                        
                        if self.verbose:
                            print(f"\n✅ PASSWORD FOUND: '{word}'")
                            print(f"   Attempts: {attempts:,}")
                            print(f"   Time: {elapsed:.2f} seconds")
                            print(f"   Speed: {result.attempts_per_second:,.0f} hash/s")
                        
                        self.cracked_passwords.append(result)
                        return result
                    
                    # Progress indicator
                    if self.verbose and attempts % 10000 == 0:
                        elapsed = time.time() - start_time
                        rate = attempts / elapsed if elapsed > 0 else 0
                        print(f"   [{attempts:,} attempts, {rate:,.0f} hash/s] "
                              f"Testing: {word[:30]}...")
        
        except FileNotFoundError:
            if self.verbose:
                print(f"❌ Dictionary file not found: {dictionary_file}")
        
        # Failed to crack
        elapsed = time.time() - start_time
        result = CrackingResult(
            hash_info=hash_info,
            success=False,
            password=None,
            attack_mode=AttackMode.DICTIONARY,
            attempts=attempts,
            elapsed_time=elapsed,
            attempts_per_second=attempts / elapsed if elapsed > 0 else 0,
            dictionary_file=dictionary_file
        )
        
        if self.verbose:
            print(f"\n❌ Password not found")
            print(f"   Dictionary exhausted: {attempts:,} words tested")
        
        return result
    
    def _test_unix_password(
        self,
        password: str,
        target_hash: str,
        algorithm: HashAlgorithm,
        salt: Optional[str]
    ) -> bool:
        """Test if password matches hash."""
        try:
            if algorithm == HashAlgorithm.DES_CRYPT:
                # Traditional UNIX crypt (DES-based)
                if CRYPT_AVAILABLE:
                    crypt_hash = crypt.crypt(password, salt)
                    return crypt_hash == target_hash
                else:
                    # Use passlib on Windows
                    try:
                        return des_crypt.verify(password, target_hash)
                    except:
                        # Fallback: simple DES simulation (DEMO ONLY)
                        return self._simulate_des_crypt(password, salt) == target_hash
                
            elif algorithm == HashAlgorithm.SHA512_CRYPT:
                # Modern /etc/shadow SHA-512
                # Format: $6$salt$hash
                if target_hash.startswith('$6$'):
                    if CRYPT_AVAILABLE:
                        crypt_hash = crypt.crypt(password, target_hash)
                        return crypt_hash == target_hash
                    else:
                        try:
                            return sha512_crypt.verify(password, target_hash)
                        except:
                            pass
                    
            elif algorithm == HashAlgorithm.SHA256_CRYPT:
                # SHA-256 crypt
                if target_hash.startswith('$5$'):
                    if CRYPT_AVAILABLE:
                        crypt_hash = crypt.crypt(password, target_hash)
                        return crypt_hash == target_hash
                    else:
                        try:
                            return sha256_crypt.verify(password, target_hash)
                        except:
                            pass
                    
            elif algorithm == HashAlgorithm.MD5_CRYPT:
                # MD5 crypt
                if target_hash.startswith('$1$'):
                    if CRYPT_AVAILABLE:
                        crypt_hash = crypt.crypt(password, target_hash)
                        return crypt_hash == target_hash
                    else:
                        try:
                            return md5_crypt.verify(password, target_hash)
                        except:
                            pass
            
            # Raw hash comparison
            elif algorithm == HashAlgorithm.MD5:
                hash_obj = hashlib.md5(password.encode('utf-8')).hexdigest()
                return hash_obj == target_hash.lower()
                
            elif algorithm == HashAlgorithm.SHA1:
                hash_obj = hashlib.sha1(password.encode('utf-8')).hexdigest()
                return hash_obj == target_hash.lower()
                
            elif algorithm == HashAlgorithm.SHA256:
                hash_obj = hashlib.sha256(password.encode('utf-8')).hexdigest()
                return hash_obj == target_hash.lower()
                
            elif algorithm == HashAlgorithm.SHA512:
                hash_obj = hashlib.sha512(password.encode('utf-8')).hexdigest()
                return hash_obj == target_hash.lower()
                
        except Exception as e:
            if self.verbose:
                print(f"   ⚠️  Hash error: {e}")
        
        return False
    
    def _simulate_des_crypt(self, password: str, salt: str) -> str:
        """
        Simple DES crypt simulation for demo purposes.
        NOT cryptographically accurate - for demonstration only!
        """
        # This is a DEMO simulation - real DES crypt is complex
        # Use this only for testing on Windows
        import hashlib
        combined = salt + password
        hash_val = hashlib.md5(combined.encode()).hexdigest()[:13]
        return salt + hash_val[:11]
    
    def crack_zip_password(
        self,
        zip_file: str,
        dictionary_file: Optional[str] = None,
        brute_force_charset: Optional[str] = None,
        max_length: int = 8
    ) -> ZipCrackResult:
        """
        Crack ZIP file password.
        
        Based on: John Craig Zimmerman case (2007)
        - Brownsville Fire Department investigation
        - Programmer Albert Castillo cracked password-protected ZIP
        - Found "Cindy 5" containing child pornography evidence
        - Led to conviction
        
        Args:
            zip_file: Path to password-protected ZIP
            dictionary_file: Wordlist for dictionary attack
            brute_force_charset: Character set for brute force
            max_length: Maximum password length for brute force
            
        Returns:
            ZipCrackResult with success/failure status
            
        Example:
            >>> cracker = PasswordCracker()
            >>> result = cracker.crack_zip_password(
            ...     zip_file="evidence.zip",
            ...     dictionary_file="passwords.txt"
            ... )
        """
        start_time = time.time()
        attempts = 0
        
        if self.verbose:
            print(f"\n🔓 Cracking ZIP file: {zip_file}")
        
        try:
            zip_obj = zipfile.ZipFile(zip_file)
            file_count = len(zip_obj.namelist())
            file_size = sum(info.file_size for info in zip_obj.filelist)
            
            if self.verbose:
                print(f"   Files: {file_count}")
                print(f"   Size: {file_size:,} bytes")
            
            # Dictionary attack
            if dictionary_file:
                if self.verbose:
                    print(f"   Dictionary attack: {dictionary_file}")
                    
                with open(dictionary_file, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        password = line.strip('\n').strip('\r')
                        if not password:
                            continue
                            
                        attempts += 1
                        
                        if self._test_zip_password(zip_obj, password):
                            elapsed = time.time() - start_time
                            result = ZipCrackResult(
                                zip_file=zip_file,
                                success=True,
                                password=password,
                                attack_mode=AttackMode.DICTIONARY,
                                attempts=attempts,
                                elapsed_time=elapsed,
                                file_count=file_count,
                                file_size=file_size,
                                additional_info={'dictionary': dictionary_file}
                            )
                            
                            if self.verbose:
                                print(f"\n✅ ZIP PASSWORD FOUND: '{password}'")
                                print(f"   Attempts: {attempts:,}")
                                print(f"   Time: {elapsed:.2f} seconds")
                            
                            return result
                        
                        if self.verbose and attempts % 1000 == 0:
                            print(f"   [{attempts:,} attempts] Testing: {password[:30]}...")
            
            # Brute force attack
            if brute_force_charset:
                if self.verbose:
                    print(f"   Brute force attack: charset={brute_force_charset}, max_length={max_length}")
                
                for length in range(1, max_length + 1):
                    for password_tuple in itertools.product(brute_force_charset, repeat=length):
                        password = ''.join(password_tuple)
                        attempts += 1
                        
                        if self._test_zip_password(zip_obj, password):
                            elapsed = time.time() - start_time
                            result = ZipCrackResult(
                                zip_file=zip_file,
                                success=True,
                                password=password,
                                attack_mode=AttackMode.BRUTE_FORCE,
                                attempts=attempts,
                                elapsed_time=elapsed,
                                file_count=file_count,
                                file_size=file_size,
                                additional_info={
                                    'charset': brute_force_charset,
                                    'password_length': length
                                }
                            )
                            
                            if self.verbose:
                                print(f"\n✅ ZIP PASSWORD FOUND: '{password}'")
                                print(f"   Length: {length}")
                                print(f"   Attempts: {attempts:,}")
                                print(f"   Time: {elapsed:.2f} seconds")
                            
                            return result
                        
                        if self.verbose and attempts % 10000 == 0:
                            elapsed = time.time() - start_time
                            rate = attempts / elapsed if elapsed > 0 else 0
                            print(f"   [{attempts:,} attempts, {rate:,.0f} pwd/s] "
                                  f"Length {length}: {password}")
        
        except FileNotFoundError:
            if self.verbose:
                print(f"❌ ZIP file not found: {zip_file}")
        except zipfile.BadZipFile:
            if self.verbose:
                print(f"❌ Invalid ZIP file: {zip_file}")
        
        # Failed to crack
        elapsed = time.time() - start_time
        result = ZipCrackResult(
            zip_file=zip_file,
            success=False,
            password=None,
            attack_mode=AttackMode.DICTIONARY if dictionary_file else AttackMode.BRUTE_FORCE,
            attempts=attempts,
            elapsed_time=elapsed,
            file_count=file_count if 'file_count' in locals() else 0,
            file_size=file_size if 'file_size' in locals() else 0
        )
        
        if self.verbose:
            print(f"\n❌ ZIP password not found")
            print(f"   Attempts: {attempts:,}")
        
        return result
    
    def _test_zip_password(self, zip_obj: zipfile.ZipFile, password: str) -> bool:
        """Test if password can extract ZIP file."""
        try:
            # Try to extract first file with password
            first_file = zip_obj.namelist()[0]
            zip_obj.read(first_file, pwd=password.encode('utf-8'))
            return True
        except (RuntimeError, zipfile.BadZipFile, Exception):
            return False
    
    def crack_raw_hash(
        self,
        hash_value: str,
        algorithm: HashAlgorithm,
        dictionary_file: str,
        username: str = "unknown"
    ) -> CrackingResult:
        """
        Crack raw hash (MD5, SHA-1, SHA-256, SHA-512).
        
        Args:
            hash_value: Raw hash string (hex format)
            algorithm: Hash algorithm
            dictionary_file: Path to wordlist
            username: Associated username (optional)
            
        Returns:
            CrackingResult
        """
        start_time = time.time()
        attempts = 0
        
        hash_info = PasswordHash(
            username=username,
            hash_value=hash_value.lower(),
            algorithm=algorithm
        )
        
        if self.verbose:
            print(f"\n🔓 Cracking {algorithm.value.upper()} hash")
            print(f"   Hash: {hash_value}")
            print(f"   Dictionary: {dictionary_file}")
        
        try:
            with open(dictionary_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    word = line.strip('\n').strip('\r')
                    if not word:
                        continue
                    
                    attempts += 1
                    
                    # Compute hash
                    if algorithm == HashAlgorithm.MD5:
                        computed = hashlib.md5(word.encode('utf-8')).hexdigest()
                    elif algorithm == HashAlgorithm.SHA1:
                        computed = hashlib.sha1(word.encode('utf-8')).hexdigest()
                    elif algorithm == HashAlgorithm.SHA256:
                        computed = hashlib.sha256(word.encode('utf-8')).hexdigest()
                    elif algorithm == HashAlgorithm.SHA512:
                        computed = hashlib.sha512(word.encode('utf-8')).hexdigest()
                    else:
                        continue
                    
                    if computed == hash_value.lower():
                        elapsed = time.time() - start_time
                        result = CrackingResult(
                            hash_info=hash_info,
                            success=True,
                            password=word,
                            attack_mode=AttackMode.DICTIONARY,
                            attempts=attempts,
                            elapsed_time=elapsed,
                            attempts_per_second=attempts / elapsed if elapsed > 0 else 0,
                            dictionary_file=dictionary_file
                        )
                        
                        if self.verbose:
                            print(f"\n✅ HASH CRACKED: '{word}'")
                            print(f"   Attempts: {attempts:,}")
                            print(f"   Time: {elapsed:.2f} seconds")
                        
                        self.cracked_passwords.append(result)
                        return result
                    
                    if self.verbose and attempts % 50000 == 0:
                        elapsed = time.time() - start_time
                        rate = attempts / elapsed if elapsed > 0 else 0
                        print(f"   [{attempts:,} attempts, {rate:,.0f} hash/s]")
        
        except FileNotFoundError:
            if self.verbose:
                print(f"❌ Dictionary file not found: {dictionary_file}")
        
        elapsed = time.time() - start_time
        result = CrackingResult(
            hash_info=hash_info,
            success=False,
            password=None,
            attack_mode=AttackMode.DICTIONARY,
            attempts=attempts,
            elapsed_time=elapsed,
            attempts_per_second=attempts / elapsed if elapsed > 0 else 0,
            dictionary_file=dictionary_file
        )
        
        return result
    
    def brute_force_attack(
        self,
        hash_value: str,
        algorithm: HashAlgorithm,
        charset: str = string.ascii_lowercase + string.digits,
        min_length: int = 1,
        max_length: int = 6,
        username: str = "unknown"
    ) -> CrackingResult:
        """
        Brute force password cracking.
        
        WARNING: Exponential complexity - use small max_length!
        
        Args:
            hash_value: Target hash
            algorithm: Hash algorithm
            charset: Character set to use
            min_length: Minimum password length
            max_length: Maximum password length
            username: Associated username
            
        Returns:
            CrackingResult
        """
        start_time = time.time()
        attempts = 0
        
        hash_info = PasswordHash(
            username=username,
            hash_value=hash_value.lower(),
            algorithm=algorithm
        )
        
        if self.verbose:
            print(f"\n🔓 Brute force attack: {algorithm.value.upper()}")
            print(f"   Hash: {hash_value}")
            print(f"   Charset: {charset} ({len(charset)} characters)")
            print(f"   Length: {min_length}-{max_length}")
            
            # Estimate total combinations
            total = sum(len(charset)**l for l in range(min_length, max_length + 1))
            print(f"   Max attempts: {total:,}")
        
        for length in range(min_length, max_length + 1):
            if self.verbose:
                print(f"\n   Testing length {length}...")
            
            for password_tuple in itertools.product(charset, repeat=length):
                password = ''.join(password_tuple)
                attempts += 1
                
                # Test password
                if self._test_unix_password(password, hash_value, algorithm, None):
                    elapsed = time.time() - start_time
                    result = CrackingResult(
                        hash_info=hash_info,
                        success=True,
                        password=password,
                        attack_mode=AttackMode.BRUTE_FORCE,
                        attempts=attempts,
                        elapsed_time=elapsed,
                        attempts_per_second=attempts / elapsed if elapsed > 0 else 0,
                        additional_info={
                            'charset': charset,
                            'password_length': length
                        }
                    )
                    
                    if self.verbose:
                        print(f"\n✅ PASSWORD FOUND: '{password}'")
                        print(f"   Length: {length}")
                        print(f"   Attempts: {attempts:,}")
                    
                    self.cracked_passwords.append(result)
                    return result
                
                if self.verbose and attempts % 100000 == 0:
                    elapsed = time.time() - start_time
                    rate = attempts / elapsed if elapsed > 0 else 0
                    print(f"   [{attempts:,} attempts, {rate:,.0f} pwd/s] Testing: {password}")
        
        elapsed = time.time() - start_time
        result = CrackingResult(
            hash_info=hash_info,
            success=False,
            password=None,
            attack_mode=AttackMode.BRUTE_FORCE,
            attempts=attempts,
            elapsed_time=elapsed,
            attempts_per_second=attempts / elapsed if elapsed > 0 else 0
        )
        
        return result


class HashAnalyzer:
    """Hash identification and analysis."""
    
    @staticmethod
    def identify_hash(hash_value: str) -> List[HashAlgorithm]:
        """
        Identify possible hash algorithm from hash string.
        
        Args:
            hash_value: Hash string to analyze
            
        Returns:
            List of possible algorithms
        """
        possibilities = []
        
        # Check length
        hash_len = len(hash_value)
        
        if hash_len == 32:
            possibilities.append(HashAlgorithm.MD5)
        elif hash_len == 40:
            possibilities.append(HashAlgorithm.SHA1)
        elif hash_len == 64:
            possibilities.append(HashAlgorithm.SHA256)
        elif hash_len == 128:
            possibilities.append(HashAlgorithm.SHA512)
        
        # Check format
        if hash_value.startswith('$1$'):
            possibilities.append(HashAlgorithm.MD5_CRYPT)
        elif hash_value.startswith('$5$'):
            possibilities.append(HashAlgorithm.SHA256_CRYPT)
        elif hash_value.startswith('$6$'):
            possibilities.append(HashAlgorithm.SHA512_CRYPT)
        elif hash_len == 13:  # Traditional DES crypt
            possibilities.append(HashAlgorithm.DES_CRYPT)
        
        return possibilities
    
    @staticmethod
    def parse_shadow_file(shadow_file: str) -> List[PasswordHash]:
        """
        Parse /etc/shadow file format.
        
        Format: username:$algorithm$salt$hash:lastchange:min:max:warn:inactive:expire
        
        Args:
            shadow_file: Path to shadow file
            
        Returns:
            List of PasswordHash objects
        """
        hashes = []
        
        with open(shadow_file, 'r') as f:
            for line in f:
                if ':' not in line or line.startswith('#'):
                    continue
                
                parts = line.strip().split(':')
                if len(parts) < 2:
                    continue
                
                username = parts[0]
                hash_field = parts[1]
                
                # Parse hash field
                if hash_field.startswith('$'):
                    # Modern hash format
                    hash_parts = hash_field.split('$')
                    if len(hash_parts) >= 4:
                        algo_id = hash_parts[1]
                        salt = hash_parts[2]
                        hash_val = hash_parts[3]
                        
                        # Determine algorithm
                        if algo_id == '1':
                            algorithm = HashAlgorithm.MD5_CRYPT
                        elif algo_id == '5':
                            algorithm = HashAlgorithm.SHA256_CRYPT
                        elif algo_id == '6':
                            algorithm = HashAlgorithm.SHA512_CRYPT
                        else:
                            continue
                        
                        hashes.append(PasswordHash(
                            username=username,
                            hash_value=hash_val,
                            algorithm=algorithm,
                            salt=salt,
                            hash_full=hash_field,
                            source_file=shadow_file
                        ))
                elif len(hash_field) == 13:
                    # Traditional DES crypt
                    hashes.append(PasswordHash(
                        username=username,
                        hash_value=hash_field,
                        algorithm=HashAlgorithm.DES_CRYPT,
                        salt=hash_field[:2],
                        hash_full=hash_field,
                        source_file=shadow_file
                    ))
        
        return hashes


def demo_clifford_stoll_case():
    """
    Demonstrate "Cuckoo's Egg" UNIX password cracking case (1988).
    
    Historical Context:
    - Clifford Stoll tracked KGB informant Markus Hess
    - Hess stole /etc/passwd files from compromised systems
    - Used dictionary attacks to crack passwords
    - Successful cracks led to further compromises
    - Eventually traced back to Hannover, Germany
    
    Note: Using SHA-256 hash for cross-platform compatibility
    """
    print("=" * 80)
    print("CASE STUDY: Clifford Stoll 'Cuckoo's Egg' (1988)")
    print("=" * 80)
    print("\nHistorical Context:")
    print("- KGB informant Markus Hess stole UNIX password files")
    print("- Used dictionary attack to crack user passwords")
    print("- Clifford Stoll tracked the intrusion over 10 months")
    print("- Led to first major international cybercrime prosecution")
    print("\nSimulating password cracking from stolen password hashes...\n")
    
    # Create test dictionary
    test_dict = "test_dictionary.txt"
    with open(test_dict, 'w') as f:
        f.write("password\ntest\negg\nsecret\nadmin\nroot\n123456\n")
    
    # Simulate stolen password hash
    # SHA-256("egg") = 9fe9e9271807f3c005e4aa2457d0deab361539650174eb1a1f1f0a4cfc8d65e6
    # But let's use a hash we can actually find in our test dictionary
    import hashlib
    actual_hash = hashlib.sha256("egg".encode()).hexdigest()
    
    cracker = PasswordCracker(verbose=True)
    result = cracker.crack_raw_hash(
        username="victim",
        hash_value=actual_hash,
        algorithm=HashAlgorithm.SHA256,
        dictionary_file=test_dict
    )
    
    print(f"\n{result}")
    
    if result.success:
        print(f"\n🔓 Original password revealed: '{result.password}'")
        print("   This password could grant access to the compromised system!")
    
    # Clean up
    Path(test_dict).unlink(missing_ok=True)


def demo_zimmerman_case():
    """
    Demonstrate Zimmerman ZIP password cracking case (2007).
    
    Case Details:
    - John Craig Zimmerman arrested for child pornography
    - Brownsville Fire Department investigation
    - Programmer Albert Castillo examined seized computer
    - Found password-protected ZIP files
    - Used dictionary attack to crack passwords
    - ZIP "Cindy 5" contained incriminating evidence
    - Led to conviction and prison sentence
    
    Note: Windows doesn't support password-protected ZIP creation in standard library.
    This demo shows the cracking logic using raw hash cracking instead.
    """
    print("\n" + "=" * 80)
    print("CASE STUDY: John Craig Zimmerman ZIP Cracking (2007)")
    print("=" * 80)
    print("\nCase Details:")
    print("- Suspect arrested for child pornography possession")
    print("- Digital forensics examination of seized computers")
    print("- Password-protected ZIP files discovered")
    print("- Forensic examiner used dictionary attack")
    print("- Successfully cracked ZIP password 'secret'")
    print("- Evidence led to conviction")
    print("\nSimulating forensic password recovery...\n")
    print("(Using SHA-256 hash as demonstration - same dictionary attack principle)\n")
    
    # Create test dictionary
    test_dict = "forensic_wordlist.txt"
    with open(test_dict, 'w') as f:
        f.write("password\ntest\nsecret\nadmin\n123456\ncindy\ncindy5\n")
    
    # Simulate password hash found in forensic examination
    import hashlib
    actual_hash = hashlib.sha256("secret".encode()).hexdigest()
    
    # Forensic examination
    cracker = PasswordCracker(verbose=True)
    result = cracker.crack_raw_hash(
        username="evidence_archive",
        hash_value=actual_hash,
        algorithm=HashAlgorithm.SHA256,
        dictionary_file=test_dict
    )
    
    print(f"\n{result}")
    
    if result.success:
        print(f"\n� Archive password recovered: '{result.password}'")
        print("   Evidence files can now be extracted and examined")
        print("   This evidence was critical for prosecution")
    
    # Clean up
    Path(test_dict).unlink(missing_ok=True)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("PASSWORD CRACKING & HASH ANALYSIS MODULE")
    print("Violent Python - Chapter 1 & 2 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED FORENSIC INVESTIGATIONS ONLY")
    print("⚠️  Unauthorized access is illegal\n")
    
    # Demo real forensic cases
    demo_clifford_stoll_case()
    demo_zimmerman_case()
    
    print("\n" + "=" * 80)
    print("FORENSIC PASSWORD CRACKING DEMONSTRATION COMPLETE")
    print("=" * 80)
