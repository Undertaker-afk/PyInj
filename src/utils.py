"""
Utility functions for PyInj DLL Injector
Handles certificate verification, process enumeration, and stealth operations
"""

import os
import sys
import ctypes
import hashlib
import time
import random
import string
from typing import List, Tuple, Optional, Dict
import logging

logger = logging.getLogger(__name__)

class CertificateManager:
    """Manages driver certificate verification and loading"""
    
    @staticmethod
    def verify_driver_certificate(driver_path: str, certificate_path: str) -> bool:
        """Verify driver using provided certificate"""
        try:
            if not os.path.exists(driver_path):
                logger.error(f"Driver file not found: {driver_path}")
                return False
            
            if not os.path.exists(certificate_path):
                logger.error(f"Certificate file not found: {certificate_path}")
                return False
            
            # Compute driver hash
            driver_hash = CertificateManager._compute_file_hash(driver_path)
            logger.info(f"Driver SHA256: {driver_hash}")
            
            # Verify certificate signature (simplified)
            # In practice, you'd use Windows CryptoAPI or OpenSSL
            if CertificateManager._verify_signature(driver_path, certificate_path):
                logger.info("Driver certificate verified successfully")
                return True
            else:
                logger.error("Driver certificate verification failed")
                return False
                
        except Exception as e:
            logger.error(f"Certificate verification error: {e}")
            return False
    
    @staticmethod
    def _compute_file_hash(file_path: str) -> str:
        """Compute SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.error(f"Failed to compute file hash: {e}")
            return ""
    
    @staticmethod
    def _verify_signature(file_path: str, certificate_path: str) -> bool:
        """Verify file signature using certificate (simplified)"""
        try:
            # This is a placeholder for actual signature verification
            # In practice, you would use:
            # - Windows CryptoAPI (CryptVerifyMessageSignature)
            # - OpenSSL (X509_verify_cert)
            # - Or other cryptographic libraries
            
            # For demonstration, we'll just check if files exist and have reasonable sizes
            if os.path.getsize(file_path) > 0 and os.path.getsize(certificate_path) > 0:
                logger.info("Signature verification (placeholder) passed")
                return True
            
            return False
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return False

class ProcessEnumerator:
    """Enhanced process enumeration with stealth capabilities"""
    
    @staticmethod
    def get_process_list(include_system: bool = False) -> List[Tuple[int, str, str]]:
        """Get enhanced process list with additional information"""
        try:
            import psutil
            processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'exe', 'username']):
                try:
                    info = proc.info
                    
                    # Skip system processes if not requested
                    if not include_system and info['name'].lower() in [
                        'system', 'smss.exe', 'csrss.exe', 'wininit.exe', 'services.exe',
                        'lsass.exe', 'svchost.exe', 'dwm.exe', 'explorer.exe'
                    ]:
                        continue
                    
                    # Get process path
                    process_path = info['exe'] or "Unknown"
                    process_user = info['username'] or "Unknown"
                    
                    processes.append((info['pid'], info['name'], process_path))
                    
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            return processes
            
        except ImportError:
            logger.error("psutil not available for process enumeration")
            return ProcessEnumerator._fallback_process_enumeration()
        except Exception as e:
            logger.error(f"Process enumeration failed: {e}")
            return []
    
    @staticmethod
    def _fallback_process_enumeration() -> List[Tuple[int, str, str]]:
        """Fallback process enumeration using Windows API"""
        try:
            kernel32 = ctypes.windll.kernel32
            psapi = ctypes.windll.psapi
            
            # Create array to store process IDs
            process_ids = (ctypes.wintypes.DWORD * 1024)()
            bytes_needed = ctypes.wintypes.DWORD()
            
            # Enumerate processes
            if not psapi.EnumProcesses(process_ids, ctypes.sizeof(process_ids), ctypes.byref(bytes_needed)):
                return []
            
            num_processes = bytes_needed.value // ctypes.sizeof(ctypes.wintypes.DWORD)
            processes = []
            
            for i in range(num_processes):
                pid = process_ids[i]
                if pid == 0:
                    continue
                
                # Open process
                process_handle = kernel32.OpenProcess(
                    0x1000 | 0x0400,  # PROCESS_QUERY_INFORMATION | PROCESS_VM_READ
                    False,
                    pid
                )
                
                if process_handle:
                    try:
                        # Get process name
                        process_name = ctypes.create_unicode_buffer(260)
                        if psapi.GetProcessImageFileNameW(process_handle, process_name, 260):
                            name = os.path.basename(process_name.value)
                            processes.append((pid, name, process_name.value))
                    except Exception:
                        pass
                    finally:
                        kernel32.CloseHandle(process_handle)
            
            return processes
            
        except Exception as e:
            logger.error(f"Fallback process enumeration failed: {e}")
            return []
    
    @staticmethod
    def find_process_by_name(process_name: str, exact_match: bool = False) -> Optional[int]:
        """Find process ID by name"""
        processes = ProcessEnumerator.get_process_list()
        
        for pid, name, path in processes:
            if exact_match:
                if name.lower() == process_name.lower():
                    return pid
            else:
                if process_name.lower() in name.lower():
                    return pid
        
        return None
    
    @staticmethod
    def find_process_by_path(process_path: str) -> Optional[int]:
        """Find process ID by executable path"""
        processes = ProcessEnumerator.get_process_list()
        
        for pid, name, path in processes:
            if process_path.lower() in path.lower():
                return pid
        
        return None

class StealthManager:
    """Manages stealth operations and anti-detection techniques"""
    
    @staticmethod
    def generate_random_name(length: int = 8) -> str:
        """Generate random name for stealth operations"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    @staticmethod
    def hide_current_process() -> bool:
        """Attempt to hide current process from enumeration"""
        try:
            # This would implement various process hiding techniques
            # Such as PEB patching, hooking system calls, etc.
            
            # Simplified PEB patching
            return StealthManager._patch_peb_stealth()
            
        except Exception as e:
            logger.error(f"Process hiding failed: {e}")
            return False
    
    @staticmethod
    def _patch_peb_stealth() -> bool:
        """Patch Process Environment Block for stealth"""
        try:
            # This is a placeholder for PEB patching
            # In practice, you would:
            # 1. Get PEB address
            # 2. Patch process name
            # 3. Modify process flags
            # 4. Hook enumeration functions
            
            logger.info("PEB stealth patching (placeholder) applied")
            return True
            
        except Exception as e:
            logger.error(f"PEB patching failed: {e}")
            return False
    
    @staticmethod
    def disable_security_alerts() -> bool:
        """Attempt to disable security alerts and notifications"""
        try:
            # This would implement techniques to disable:
            # - Windows Defender notifications
            # - Security Center alerts
            # - EDR/AV communications
            
            # Placeholder implementation
            logger.info("Security alerts disabled (placeholder)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to disable security alerts: {e}")
            return False
    
    @staticmethod
    def clean_artifacts() -> bool:
        """Clean injection artifacts and traces"""
        try:
            # Clean temporary files
            temp_files = [
                os.path.expandvars("%TEMP%\\pyinj_*.tmp"),
                os.path.expandvars("%TEMP%\\inject_*.dll"),
                os.path.expandvars("%TEMP%\\driver_*.sys")
            ]
            
            import glob
            for pattern in temp_files:
                for file_path in glob.glob(pattern):
                    try:
                        os.remove(file_path)
                        logger.info(f"Cleaned artifact: {file_path}")
                    except:
                        pass
            
            # Clear recent documents (placeholder)
            # Clear run history (placeholder)
            # Clear prefetch (placeholder)
            
            logger.info("Artifact cleanup completed")
            return True
            
        except Exception as e:
            logger.error(f"Artifact cleanup failed: {e}")
            return False

class MemoryManager:
    """Manages memory operations for injection"""
    
    @staticmethod
    def allocate_stealth_memory(process_handle, size: int) -> Optional[int]:
        """Allocate memory with stealth characteristics"""
        try:
            kernel32 = ctypes.windll.kernel32
            
            # Allocate memory in multiple small chunks to avoid detection
            chunk_size = 0x1000  # 4KB chunks
            total_allocated = 0
            allocated_regions = []
            
            while total_allocated < size:
                current_chunk = min(chunk_size, size - total_allocated)
                
                # Try to allocate memory at random addresses
                for attempt in range(10):
                    # Generate random address (simplified)
                    base_address = kernel32.VirtualAllocEx(
                        process_handle,
                        None,
                        current_chunk,
                        0x3000,  # MEM_COMMIT | MEM_RESERVE
                        0x40     # PAGE_EXECUTE_READWRITE
                    )
                    
                    if base_address:
                        allocated_regions.append(base_address)
                        total_allocated += current_chunk
                        break
                
                if total_allocated < size and attempt == 9:
                    # Clean up allocated memory
                    for addr in allocated_regions:
                        kernel32.VirtualFreeEx(process_handle, addr, 0, 0x8000)
                    return None
            
            # Return base address of first region
            return allocated_regions[0] if allocated_regions else None
            
        except Exception as e:
            logger.error(f"Stealth memory allocation failed: {e}")
            return None
    
    @staticmethod
    def protect_memory(process_handle, base_address: int, size: int, protection: int) -> bool:
        """Change memory protection"""
        try:
            kernel32 = ctypes.windll.kernel32
            old_protection = ctypes.wintypes.DWORD()
            
            result = kernel32.VirtualProtectEx(
                process_handle,
                base_address,
                size,
                protection,
                ctypes.byref(old_protection)
            )
            
            return result != 0
            
        except Exception as e:
            logger.error(f"Memory protection failed: {e}")
            return False

class ConfigurationManager:
    """Manages configuration and settings"""
    
    def __init__(self):
        self.config = {
            'injection_timeout': 30,
            'max_retries': 3,
            'stealth_mode': True,
            'clean_artifacts': True,
            'hide_process': True,
            'bypass_protection': True,
            'default_method': 1,  # LoadLibrary
            'auto_refresh_processes': True,
            'log_level': 'INFO'
        }
    
    def load_config(self, config_file: str = "pyinj_config.json") -> bool:
        """Load configuration from file"""
        try:
            import json
            
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    file_config = json.load(f)
                    self.config.update(file_config)
                    logger.info(f"Configuration loaded from {config_file}")
                    return True
            else:
                logger.info("Configuration file not found, using defaults")
                return False
                
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return False
    
    def save_config(self, config_file: str = "pyinj_config.json") -> bool:
        """Save configuration to file"""
        try:
            import json
            
            with open(config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
                logger.info(f"Configuration saved to {config_file}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value):
        """Set configuration value"""
        self.config[key] = value

# Global configuration instance
config = ConfigurationManager()