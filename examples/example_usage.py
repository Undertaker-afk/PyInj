"""
Example usage and test scripts for PyInj DLL Injector
"""

import sys
import os
import time
from typing import Optional

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from injector import DLLInjector, INJECTION_METHOD_LOADLIBRARY, INJECTION_METHOD_MANUAL_MAP
from utils import ProcessEnumerator, StealthManager, ConfigurationManager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_test_dll():
    """Create a simple test DLL for demonstration"""
    test_dll_code = r'''
#include <windows.h>
#include <stdio.h>

BOOL APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID lpReserved) {
    switch (ul_reason_for_call) {
    case DLL_PROCESS_ATTACH:
        MessageBoxA(NULL, "Test DLL injected successfully!", "PyInj Test", MB_OK | MB_ICONINFORMATION);
        break;
    case DLL_THREAD_ATTACH:
    case DLL_THREAD_DETACH:
    case DLL_PROCESS_DETACH:
        break;
    }
    return TRUE;
}

extern "C" __declspec(dllexport) void TestFunction() {
    MessageBoxA(NULL, "Test function called from injected DLL!", "PyInj Test", MB_OK);
}
'''
    
    test_dll_path = os.path.join(os.path.dirname(__file__), "test_dll.cpp")
    with open(test_dll_path, 'w') as f:
        f.write(test_dll_code)
    
    logger.info(f"Test DLL source created at: {test_dll_path}")
    logger.info("Compile with: cl /LD test_dll.cpp /Fe:test_dll.dll")
    
    return test_dll_path

def example_basic_injection():
    """Example of basic DLL injection using LoadLibrary"""
    print("=== Basic LoadLibrary Injection Example ===")
    
    # Create injector
    injector = DLLInjector()
    
    # Get process list
    processes = ProcessEnumerator.get_process_list()
    print("Available processes:")
    for i, (pid, name, path) in enumerate(processes[:10]):  # Show first 10
        print(f"{i+1}. PID: {pid}, Name: {name}")
    
    # For this example, we'll use notepad if available
    notepad_pid = ProcessEnumerator.find_process_by_name("notepad.exe")
    if not notepad_pid:
        print("Starting notepad.exe for demonstration...")
        os.system("start notepad.exe")
        time.sleep(2)
        notepad_pid = ProcessEnumerator.find_process_by_name("notepad.exe")
    
    if not notepad_pid:
        print("Could not find or start notepad.exe")
        return False
    
    print(f"Using notepad.exe with PID: {notepad_pid}")
    
    # Create test DLL (you would need to compile it first)
    test_dll_path = "test_dll.dll"
    if not os.path.exists(test_dll_path):
        print(f"Test DLL not found at {test_dll_path}")
        create_test_dll()
        print("Please compile the test DLL and try again")
        return False
    
    # Perform injection
    success = injector.inject_dll(
        process_id=notepad_pid,
        dll_path=test_dll_path,
        injection_method=INJECTION_METHOD_LOADLIBRARY
    )
    
    if success:
        print("✅ LoadLibrary injection successful!")
        return True
    else:
        print("❌ LoadLibrary injection failed!")
        return False

def example_manual_mapping():
    """Example of manual DLL mapping injection"""
    print("\n=== Manual Mapping Injection Example ===")
    
    # Create injector
    injector = DLLInjector()
    
    # Get process list
    processes = ProcessEnumerator.get_process_list()
    
    # Find a target process
    target_pid = ProcessEnumerator.find_process_by_name("notepad.exe")
    if not target_pid:
        print("No target process found")
        return False
    
    print(f"Using target PID: {target_pid}")
    
    # Test DLL path
    test_dll_path = "test_dll.dll"
    if not os.path.exists(test_dll_path):
        print(f"Test DLL not found at {test_dll_path}")
        return False
    
    # Perform manual mapping injection
    success = injector.inject_dll(
        process_id=target_pid,
        dll_path=test_dll_path,
        injection_method=INJECTION_METHOD_MANUAL_MAP,
        driver_path=None,  # Set to driver path if available
        certificate_path=None  # Set to certificate path if available
    )
    
    if success:
        print("✅ Manual mapping injection successful!")
        return True
    else:
        print("❌ Manual mapping injection failed!")
        return False

def example_stealth_operations():
    """Example of stealth operations"""
    print("\n=== Stealth Operations Example ===")
    
    # Apply stealth techniques
    print("Applying stealth techniques...")
    
    # Hide current process
    if StealthManager.hide_current_process():
        print("✅ Current process hidden successfully")
    else:
        print("❌ Failed to hide current process")
    
    # Disable security alerts
    if StealthManager.disable_security_alerts():
        print("✅ Security alerts disabled")
    else:
        print("❌ Failed to disable security alerts")
    
    # Generate random name for operations
    random_name = StealthManager.generate_random_name(12)
    print(f"Generated random name: {random_name}")
    
    return True

def example_driver_usage():
    """Example of driver-assisted injection"""
    print("\n=== Driver-Assisted Injection Example ===")
    
    # Check if driver files exist
    driver_path = "src/driver/pyinj_driver.sys"
    certificate_path = "certificates/driver_cert.pem"
    
    if not os.path.exists(driver_path):
        print(f"Driver not found at {driver_path}")
        print("Please compile the driver first")
        return False
    
    if not os.path.exists(certificate_path):
        print(f"Certificate not found at {certificate_path}")
        print("Please generate a certificate for the driver")
        return False
    
    # Create injector
    injector = DLLInjector()
    
    # Get target process
    target_pid = ProcessEnumerator.find_process_by_name("notepad.exe")
    if not target_pid:
        print("No target process found")
        return False
    
    # Test DLL path
    test_dll_path = "test_dll.dll"
    if not os.path.exists(test_dll_path):
        print(f"Test DLL not found at {test_dll_path}")
        return False
    
    # Perform driver-assisted injection
    success = injector.inject_dll(
        process_id=target_pid,
        dll_path=test_dll_path,
        injection_method=INJECTION_METHOD_MANUAL_MAP,
        driver_path=driver_path,
        certificate_path=certificate_path
    )
    
    if success:
        print("✅ Driver-assisted injection successful!")
        return True
    else:
        print("❌ Driver-assisted injection failed!")
        return False

def example_configuration():
    """Example of configuration management"""
    print("\n=== Configuration Management Example ===")
    
    # Load configuration
    config = ConfigurationManager()
    
    # Show current configuration
    print("Current configuration:")
    for key, value in config.config.items():
        print(f"  {key}: {value}")
    
    # Modify configuration
    config.set("stealth_mode", True)
    config.set("injection_timeout", 60)
    config.set("log_level", "DEBUG")
    
    # Save configuration
    if config.save_config():
        print("✅ Configuration saved successfully")
    else:
        print("❌ Failed to save configuration")
    
    return True

def example_process_enumeration():
    """Example of enhanced process enumeration"""
    print("\n=== Process Enumeration Example ===")
    
    # Get process list with system processes
    all_processes = ProcessEnumerator.get_process_list(include_system=True)
    print(f"Total processes found: {len(all_processes)}")
    
    # Get process list without system processes
    user_processes = ProcessEnumerator.get_process_list(include_system=False)
    print(f"User processes found: {len(user_processes)}")
    
    # Find specific processes
    browsers = []
    for pid, name, path in user_processes:
        if any(browser in name.lower() for browser in ['chrome', 'firefox', 'edge', 'opera']):
            browsers.append((pid, name))
    
    print("Found browsers:")
    for pid, name in browsers:
        print(f"  PID: {pid}, Name: {name}")
    
    # Search for process by name
    notepad_pid = ProcessEnumerator.find_process_by_name("notepad.exe", exact_match=True)
    if notepad_pid:
        print(f"Found notepad.exe with PID: {notepad_pid}")
    else:
        print("notepad.exe not found")
    
    return True

def cleanup_example():
    """Example cleanup operations"""
    print("\n=== Cleanup Example ===")
    
    # Clean artifacts
    if StealthManager.clean_artifacts():
        print("✅ Artifacts cleaned successfully")
    else:
        print("❌ Failed to clean artifacts")
    
    # Remove test files
    test_files = ["test_dll.cpp", "test_dll.dll", "test_dll.obj", "test_dll.exp"]
    for file in test_files:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"Removed: {file}")
            except:
                print(f"Failed to remove: {file}")
    
    return True

def main():
    """Main example function"""
    print("PyInj DLL Injector - Example Usage")
    print("=" * 50)
    
    try:
        # Check Windows platform
        if sys.platform != "win32":
            print("Error: PyInj requires Windows to run")
            return False
        
        # Check administrator privileges
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                print("Warning: Running without administrator privileges")
        except:
            print("Warning: Could not check administrator privileges")
        
        # Run examples
        examples = [
            ("Process Enumeration", example_process_enumeration),
            ("Configuration Management", example_configuration),
            ("Stealth Operations", example_stealth_operations),
            ("Basic LoadLibrary Injection", example_basic_injection),
            ("Manual Mapping Injection", example_manual_mapping),
            ("Driver-Assisted Injection", example_driver_usage),
            ("Cleanup", cleanup_example),
        ]
        
        results = {}
        for name, func in examples:
            try:
                print(f"\n🚀 Running: {name}")
                results[name] = func()
            except Exception as e:
                print(f"❌ {name} failed with error: {e}")
                results[name] = False
        
        # Summary
        print("\n" + "=" * 50)
        print("Example Results Summary:")
        for name, success in results.items():
            status = "✅" if success else "❌"
            print(f"{status} {name}")
        
        return all(results.values())
        
    except KeyboardInterrupt:
        print("\n\nExample interrupted by user")
        return False
    except Exception as e:
        print(f"\nExample failed with error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)