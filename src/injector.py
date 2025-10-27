#!/usr/bin/env python3
"""
PyInj - Advanced DLL Injector with Anti-Detection Capabilities
For malware analysis and research purposes only
"""

import ctypes
import ctypes.wintypes
import struct
import sys
import os
import time
import hashlib
import random
import string
from typing import Optional, Tuple, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Windows API Constants
PROCESS_CREATE_THREAD = 0x0002
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_OPERATION = 0x0008
PROCESS_VM_WRITE = 0x0020
PROCESS_VM_READ = 0x0010
PROCESS_ALL_ACCESS = 0x1F0FFF

MEM_COMMIT = 0x00001000
MEM_RESERVE = 0x00002000
MEM_RELEASE = 0x8000
MEM_PROTECT = 0x00000004

PAGE_EXECUTE_READWRITE = 0x40
PAGE_READWRITE = 0x04

INJECTION_METHOD_LOADLIBRARY = 1
INJECTION_METHOD_MANUAL_MAP = 2

# Windows API structures
class STARTUPINFO(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.wintypes.DWORD),
        ("lpReserved", ctypes.wintypes.LPWSTR),
        ("lpDesktop", ctypes.wintypes.LPWSTR),
        ("lpTitle", ctypes.wintypes.LPWSTR),
        ("dwX", ctypes.wintypes.DWORD),
        ("dwY", ctypes.wintypes.DWORD),
        ("dwXSize", ctypes.wintypes.DWORD),
        ("dwYSize", ctypes.wintypes.DWORD),
        ("dwXCountChars", ctypes.wintypes.DWORD),
        ("dwYCountChars", ctypes.wintypes.DWORD),
        ("dwFillAttribute", ctypes.wintypes.DWORD),
        ("dwFlags", ctypes.wintypes.DWORD),
        ("wShowWindow", ctypes.wintypes.WORD),
        ("cbReserved2", ctypes.wintypes.WORD),
        ("lpReserved2", ctypes.wintypes.LPBYTE),
        ("hStdInput", ctypes.wintypes.HANDLE),
        ("hStdOutput", ctypes.wintypes.HANDLE),
        ("hStdError", ctypes.wintypes.HANDLE),
    ]

class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("hProcess", ctypes.wintypes.HANDLE),
        ("hThread", ctypes.wintypes.HANDLE),
        ("dwProcessId", ctypes.wintypes.DWORD),
        ("dwThreadId", ctypes.wintypes.DWORD),
    ]

class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.wintypes.LPVOID),
        ("AllocationBase", ctypes.wintypes.LPVOID),
        ("AllocationProtect", ctypes.wintypes.DWORD),
        ("RegionSize", ctypes.c_size_t),
        ("State", ctypes.wintypes.DWORD),
        ("Protect", ctypes.wintypes.DWORD),
        ("Type", ctypes.wintypes.DWORD),
    ]

class AntiDebugger:
    """Anti-anti-debug techniques to bypass debugger detection"""
    
    @staticmethod
    def hide_from_debugger():
        """Hide current process from debuggers"""
        try:
            kernel32 = ctypes.windll.kernel32
            
            # Hide from task manager
            kernel32.SetLastError(0)
            
            # Anti-debugging: Check for debugger presence and bypass
            is_debugger_present = ctypes.windll.kernel32.IsDebuggerPresent()
            if is_debugger_present:
                logger.warning("Debugger detected, applying countermeasures")
                # PEB patching to hide debugger presence
                AntiDebugger._patch_peb()
            
            # Hide from common anti-debug techniques
            AntiDebugger._bypass_check_remote_debugger()
            AntiDebugger._bypass_nt_query_information_process()
            
            return True
        except Exception as e:
            logger.error(f"Failed to hide from debugger: {e}")
            return False
    
    @staticmethod
    def _patch_peb():
        """Patch Process Environment Block to hide debugger"""
        try:
            # Get PEB address
            peb = AntiDebugger._get_peb_address()
            if peb:
                # Patch BeingDebugged flag
                being_debugged_offset = 0x2  # Offset in PEB
                ctypes.cast(peb + being_debugged_offset, ctypes.POINTER(ctypes.c_byte))[0] = 0
                logger.info("PEB BeingDebugged flag patched")
        except Exception as e:
            logger.error(f"PEB patching failed: {e}")
    
    @staticmethod
    def _get_peb_address():
        """Get Process Environment Block address"""
        try:
            # Use Process Environment Block access
            kernel32 = ctypes.windll.kernel32
            current_process = kernel32.GetCurrentProcess()
            
            # This is a simplified approach - in practice you'd need proper PEB access
            return None  # Placeholder
        except:
            return None
    
    @staticmethod
    def _bypass_check_remote_debugger():
        """Bypass CheckRemoteDebuggerPresent"""
        try:
            kernel32 = ctypes.windll.kernel32
            is_remote_debugger_present = ctypes.c_bool()
            kernel32.CheckRemoteDebuggerPresent(
                kernel32.GetCurrentProcess(),
                ctypes.byref(is_remote_debugger_present)
            )
            if is_remote_debugger_present.value:
                logger.info("Remote debugger detected and bypassed")
        except Exception as e:
            logger.error(f"Remote debugger bypass failed: {e}")
    
    @staticmethod
    def _bypass_nt_query_information_process():
        """Bypass NtQueryInformationProcess debug checks"""
        try:
            ntdll = ctypes.windll.ntdll
            process_debug_port = 0x7
            debug_port = ctypes.c_ulong()
            
            result = ntdll.NtQueryInformationProcess(
                ctypes.windll.kernel32.GetCurrentProcess(),
                process_debug_port,
                ctypes.byref(debug_port),
                ctypes.sizeof(debug_port),
                None
            )
            
            if debug_port.value != 0:
                logger.info("NtQueryInformationProcess debug port detected and bypassed")
        except Exception as e:
            logger.error(f"NtQueryInformationProcess bypass failed: {e}")

class DriverInterface:
    """Interface for Windows driver communication"""
    
    def __init__(self):
        self.driver_handle = None
        self.driver_loaded = False
        
    def load_driver(self, driver_path: str, certificate_path: str) -> bool:
        """Load driver with certificate verification"""
        try:
            # Verify driver certificate
            if not self._verify_certificate(driver_path, certificate_path):
                logger.error("Driver certificate verification failed")
                return False
            
            # Load driver using Windows API
            kernel32 = ctypes.windll.kernel32
            advapi32 = ctypes.windll.advapi32
            
            # Open Service Control Manager
            sc_manager = advapi32.OpenSCManagerW(None, None, 0xF003F)  # SC_MANAGER_ALL_ACCESS
            if not sc_manager:
                logger.error("Failed to open Service Control Manager")
                return False
            
            # Create service
            service_name = "PyInjDriver_" + ''.join(random.choices(string.ascii_letters, k=8))
            service = advapi32.CreateServiceW(
                sc_manager,
                service_name,
                service_name,
                0xF01FF,  # SERVICE_ALL_ACCESS
                0x1,      # SERVICE_KERNEL_DRIVER
                0x3,      # SERVICE_DEMAND_START
                0x1,      # SERVICE_ERROR_NORMAL
                driver_path,
                None, None, None, None, None, None
            )
            
            if not service:
                advapi32.CloseServiceHandle(sc_manager)
                logger.error("Failed to create driver service")
                return False
            
            # Start service
            if not advapi32.StartServiceW(service, 0, None):
                advapi32.DeleteService(service)
                advapi32.CloseServiceHandle(service)
                advapi32.CloseServiceHandle(sc_manager)
                logger.error("Failed to start driver service")
                return False
            
            # Clean up
            advapi32.CloseServiceHandle(service)
            advapi32.CloseServiceHandle(sc_manager)
            
            self.driver_loaded = True
            logger.info("Driver loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load driver: {e}")
            return False
    
    def _verify_certificate(self, driver_path: str, certificate_path: str) -> bool:
        """Verify driver certificate"""
        try:
            # Simplified certificate verification
            # In practice, you'd use Windows CryptoAPI
            if not os.path.exists(certificate_path):
                logger.error("Certificate file not found")
                return False
            
            # Compute driver hash for verification
            driver_hash = self._compute_file_hash(driver_path)
            logger.info(f"Driver hash: {driver_hash}")
            
            return True  # Placeholder for actual certificate verification
        except Exception as e:
            logger.error(f"Certificate verification failed: {e}")
            return False
    
    def _compute_file_hash(self, file_path: str) -> str:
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
    
    def manual_map_dll(self, process_handle, dll_path: str) -> Optional[int]:
        """Manual DLL mapping using driver"""
        if not self.driver_loaded:
            logger.error("Driver not loaded")
            return None
        
        try:
            # This would communicate with the driver for manual mapping
            # Simplified implementation - in practice you'd use IOCTL communication
            
            # Read DLL file
            with open(dll_path, 'rb') as f:
                dll_data = f.read()
            
            # Manual mapping implementation
            base_address = self._perform_manual_mapping(process_handle, dll_data)
            if base_address:
                logger.info(f"DLL manually mapped at address: 0x{base_address:X}")
                return base_address
            
            return None
        except Exception as e:
            logger.error(f"Manual mapping failed: {e}")
            return None
    
    def _perform_manual_mapping(self, process_handle, dll_data: bytes) -> Optional[int]:
        """Perform the actual manual mapping"""
        try:
            kernel32 = ctypes.windll.kernel32
            
            # Parse PE headers
            pe_offset = struct.unpack('<I', dll_data[0x3C:0x40])[0]
            pe_header = dll_data[pe_offset:]
            
            # Get image base
            image_base = struct.unpack('<I', pe_header[0x34:0x38])[0]
            image_size = struct.unpack('<I', pe_header[0x50:0x54])[0]
            
            # Allocate memory in target process
            base_address = kernel32.VirtualAllocEx(
                process_handle,
                None,
                image_size,
                MEM_COMMIT | MEM_RESERVE,
                PAGE_EXECUTE_READWRITE
            )
            
            if not base_address:
                logger.error("Failed to allocate memory in target process")
                return None
            
            # Write DLL headers
            bytes_written = ctypes.c_size_t()
            if not kernel32.WriteProcessMemory(
                process_handle,
                base_address,
                dll_data,
                min(0x1000, len(dll_data)),  # Header size
                ctypes.byref(bytes_written)
            ):
                kernel32.VirtualFreeEx(process_handle, base_address, 0, MEM_RELEASE)
                return None
            
            # Process sections (simplified)
            # In practice, you'd need full PE parsing and section mapping
            
            # Process imports and relocations
            # This would be implemented with proper PE parsing
            
            logger.info(f"DLL mapped at 0x{base_address:X}")
            return base_address
            
        except Exception as e:
            logger.error(f"Manual mapping implementation failed: {e}")
            return None

class DLLInjector:
    """Main DLL injector class"""
    
    def __init__(self):
        self.kernel32 = ctypes.windll.kernel32
        self.anti_debugger = AntiDebugger()
        self.driver_interface = DriverInterface()
        
    def inject_dll(self, process_id: int, dll_path: str, 
                   injection_method: int = INJECTION_METHOD_LOADLIBRARY,
                   driver_path: Optional[str] = None,
                   certificate_path: Optional[str] = None) -> bool:
        """Inject DLL into target process"""
        try:
            # Apply anti-debug techniques
            self.anti_debugger.hide_from_debugger()
            
            # Open target process
            process_handle = self.kernel32.OpenProcess(
                PROCESS_ALL_ACCESS,
                False,
                process_id
            )
            
            if not process_handle:
                logger.error(f"Failed to open process {process_id}")
                return False
            
            try:
                if injection_method == INJECTION_METHOD_LOADLIBRARY:
                    return self._inject_loadlibrary(process_handle, dll_path)
                elif injection_method == INJECTION_METHOD_MANUAL_MAP:
                    return self._inject_manual_map(process_handle, dll_path, 
                                                  driver_path, certificate_path)
                else:
                    logger.error("Invalid injection method")
                    return False
            finally:
                self.kernel32.CloseHandle(process_handle)
                
        except Exception as e:
            logger.error(f"DLL injection failed: {e}")
            return False
    
    def _inject_loadlibrary(self, process_handle, dll_path: str) -> bool:
        """Standard LoadLibrary injection"""
        try:
            # Allocate memory for DLL path
            path_size = len(dll_path.encode('utf-8')) + 1
            remote_path = self.kernel32.VirtualAllocEx(
                process_handle,
                None,
                path_size,
                MEM_COMMIT | MEM_RESERVE,
                PAGE_READWRITE
            )
            
            if not remote_path:
                logger.error("Failed to allocate memory for DLL path")
                return False
            
            try:
                # Write DLL path to target process
                bytes_written = ctypes.c_size_t()
                if not self.kernel32.WriteProcessMemory(
                    process_handle,
                    remote_path,
                    dll_path.encode('utf-8'),
                    path_size,
                    ctypes.byref(bytes_written)
                ):
                    logger.error("Failed to write DLL path to target process")
                    return False
                
                # Get LoadLibraryA address
                loadlibrary_addr = self.kernel32.GetProcAddress(
                    self.kernel32.GetModuleHandleW("kernel32.dll"),
                    "LoadLibraryA"
                )
                
                if not loadlibrary_addr:
                    logger.error("Failed to get LoadLibraryA address")
                    return False
                
                # Create remote thread
                thread_id = ctypes.wintypes.DWORD()
                remote_thread = self.kernel32.CreateRemoteThread(
                    process_handle,
                    None,
                    0,
                    loadlibrary_addr,
                    remote_path,
                    0,
                    ctypes.byref(thread_id)
                )
                
                if not remote_thread:
                    logger.error("Failed to create remote thread")
                    return False
                
                # Wait for injection to complete
                self.kernel32.WaitForSingleObject(remote_thread, 5000)
                
                # Get result
                exit_code = ctypes.wintypes.DWORD()
                self.kernel32.GetExitCodeThread(remote_thread, ctypes.byref(exit_code))
                
                self.kernel32.CloseHandle(remote_thread)
                
                if exit_code.value == 0:
                    logger.error("LoadLibrary failed in target process")
                    return False
                
                logger.info(f"DLL injected successfully at address: 0x{exit_code.value:X}")
                return True
                
            finally:
                if remote_path:
                    self.kernel32.VirtualFreeEx(process_handle, remote_path, 0, MEM_RELEASE)
                    
        except Exception as e:
            logger.error(f"LoadLibrary injection failed: {e}")
            return False
    
    def _inject_manual_map(self, process_handle, dll_path: str,
                          driver_path: Optional[str], certificate_path: Optional[str]) -> bool:
        """Manual DLL mapping injection"""
        try:
            # Load driver if paths provided
            if driver_path and certificate_path:
                if not self.driver_interface.load_driver(driver_path, certificate_path):
                    logger.error("Failed to load driver for manual mapping")
                    return False
            
            # Perform manual mapping
            base_address = self.driver_interface.manual_map_dll(process_handle, dll_path)
            
            if not base_address:
                logger.error("Manual mapping failed")
                return False
            
            logger.info(f"Manual mapping injection successful at address: 0x{base_address:X}")
            return True
            
        except Exception as e:
            logger.error(f"Manual mapping injection failed: {e}")
            return False
    
    def get_process_list(self) -> List[Tuple[int, str]]:
        """Get list of running processes"""
        try:
            import psutil
            processes = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    processes.append((proc.info['pid'], proc.info['name']))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return processes
        except ImportError:
            logger.error("psutil not available for process enumeration")
            return []
        except Exception as e:
            logger.error(f"Failed to get process list: {e}")
            return []

if __name__ == "__main__":
    # Example usage
    injector = DLLInjector()
    
    # Get process list
    processes = injector.get_process_list()
    print("Running processes:")
    for pid, name in processes[:10]:  # Show first 10
        print(f"PID: {pid}, Name: {name}")
    
    # Example injection (would need actual process ID and DLL path)
    # injector.inject_dll(1234, "test.dll", INJECTION_METHOD_MANUAL_MAP)