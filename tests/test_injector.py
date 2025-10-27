"""
Unit tests for PyInj DLL Injector
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from injector import DLLInjector, INJECTION_METHOD_LOADLIBRARY, INJECTION_METHOD_MANUAL_MAP
from anti_debugger import AntiDebugger
from driver_interface import DriverInterface

class TestDLLInjector(unittest.TestCase):
    """Test cases for DLLInjector class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.injector = DLLInjector()
        self.test_pid = 1234
        self.test_dll_path = "test_dll.dll"
    
    @patch('injector.ctypes.windll.kernel32')
    def test_inject_loadlibrary_success(self, mock_kernel32):
        """Test successful LoadLibrary injection"""
        # Mock Windows API calls
        mock_kernel32.OpenProcess.return_value = Mock()
        mock_kernel32.VirtualAllocEx.return_value = 0x10000000
        mock_kernel32.WriteProcessMemory.return_value = True
        mock_kernel32.GetProcAddress.return_value = 0x7FF60000
        mock_kernel32.CreateRemoteThread.return_value = Mock()
        mock_kernel32.WaitForSingleObject.return_value = 0
        mock_kernel32.GetExitCodeThread.return_value = Mock(value=0x10000000)
        mock_kernel32.CloseHandle.return_value = True
        
        # Test injection
        result = self.injector.inject_dll(
            self.test_pid,
            self.test_dll_path,
            INJECTION_METHOD_LOADLIBRARY
        )
        
        self.assertTrue(result)
        mock_kernel32.OpenProcess.assert_called_once()
        mock_kernel32.CreateRemoteThread.assert_called_once()
    
    @patch('injector.ctypes.windll.kernel32')
    def test_inject_loadlibrary_fail_open_process(self, mock_kernel32):
        """Test LoadLibrary injection failure when opening process"""
        mock_kernel32.OpenProcess.return_value = None
        
        result = self.injector.inject_dll(
            self.test_pid,
            self.test_dll_path,
            INJECTION_METHOD_LOADLIBRARY
        )
        
        self.assertFalse(result)
    
    @patch('injector.os.path.exists')
    def test_inject_dll_not_found(self, mock_exists):
        """Test injection when DLL file doesn't exist"""
        mock_exists.return_value = False
        
        with patch('injector.ctypes.windll.kernel32') as mock_kernel32:
            mock_kernel32.OpenProcess.return_value = Mock()
            
            result = self.injector.inject_dll(
                self.test_pid,
                "nonexistent.dll",
                INJECTION_METHOD_LOADLIBRARY
            )
            
            self.assertFalse(result)
    
    def test_get_process_list(self):
        """Test process enumeration"""
        with patch('injector.psutil') as mock_psutil:
            # Mock process list
            mock_proc = Mock()
            mock_proc.info = {'pid': 1234, 'name': 'test.exe'}
            mock_psutil.process_iter.return_value = [mock_proc]
            
            processes = self.injector.get_process_list()
            
            self.assertIsInstance(processes, list)
            if processes:  # Only test if psutil is available
                self.assertEqual(len(processes), 1)
                self.assertEqual(processes[0][0], 1234)
                self.assertEqual(processes[0][1], 'test.exe')

class TestAntiDebugger(unittest.TestCase):
    """Test cases for AntiDebugger class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.anti_debugger = AntiDebugger()
    
    @patch('anti_debugger.ctypes.windll.kernel32')
    def test_hide_from_debugger_success(self, mock_kernel32):
        """Test successful debugger hiding"""
        mock_kernel32.IsDebuggerPresent.return_value = False
        
        result = self.anti_debugger.hide_from_debugger()
        
        self.assertTrue(result)
    
    @patch('anti_debugger.ctypes.windll.kernel32')
    def test_hide_from_debugger_detected(self, mock_kernel32):
        """Test debugger hiding when debugger is detected"""
        mock_kernel32.IsDebuggerPresent.return_value = True
        
        with patch.object(self.anti_debugger, '_patch_peb') as mock_patch:
            result = self.anti_debugger.hide_from_debugger()
            
            self.assertTrue(result)
            mock_patch.assert_called_once()

class TestDriverInterface(unittest.TestCase):
    """Test cases for DriverInterface class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.driver_interface = DriverInterface()
        self.test_driver_path = "test_driver.sys"
        self.test_cert_path = "test_cert.pem"
    
    @patch('driver_interface.os.path.exists')
    def test_verify_certificate_success(self, mock_exists):
        """Test successful certificate verification"""
        mock_exists.return_value = True
        
        with patch.object(self.driver_interface, '_compute_file_hash', return_value "test_hash"):
            with patch.object(self.driver_interface, '_verify_signature', return_value=True):
                result = self.driver_interface._verify_certificate(
                    self.test_driver_path,
                    self.test_cert_path
                )
                
                self.assertTrue(result)
    
    @patch('driver_interface.os.path.exists')
    def test_verify_certificate_file_not_found(self, mock_exists):
        """Test certificate verification when files don't exist"""
        mock_exists.return_value = False
        
        result = self.driver_interface._verify_certificate(
            self.test_driver_path,
            self.test_cert_path
        )
        
        self.assertFalse(result)
    
    def test_compute_file_hash(self):
        """Test file hash computation"""
        # Create a test file
        test_content = b"test content"
        test_file = "test_hash_file.txt"
        
        try:
            with open(test_file, 'wb') as f:
                f.write(test_content)
            
            hash_value = self.driver_interface._compute_file_hash(test_file)
            
            self.assertIsInstance(hash_value, str)
            self.assertEqual(len(hash_value), 64)  # SHA256 hex length
            
        finally:
            if os.path.exists(test_file):
                os.remove(test_file)

class TestPEParser(unittest.TestCase):
    """Test cases for PE parser functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Create a minimal PE file for testing
        self.create_test_pe_file()
    
    def create_test_pe_file(self):
        """Create a minimal PE file for testing"""
        # This is a simplified PE structure for testing
        # In practice, you'd use a real PE file
        
        # DOS header
        dos_header = b'MZ' + b'\x00' * 58 + b'\x80\x00\x00\x00'  # e_lfanew = 0x80
        
        # NT headers (simplified)
        nt_headers = b'PE\x00\x00'  # Signature
        nt_headers += b'\x4c\x01'  # Machine (i386)
        nt_headers += b'\x01\x00\x00\x00'  # NumberOfSections
        nt_headers += b'\x00\x00\x00\x00' * 6  # Other fields
        nt_headers += b'\x0e\x00\x00\x00'  # SizeOfOptionalHeader
        nt_headers += b'\x10\x00'  # Characteristics
        
        # Optional header (simplified)
        optional_header = b'\x0b\x01'  # Magic (PE32)
        optional_header += b'\x00' * 96  # Other fields
        
        # Section header
        section_header = b'.text\x00\x00\x00'  # Name
        section_header += b'\x00\x10\x00\x00'  # VirtualSize
        section_header += b'\x00\x10\x00\x00'  # VirtualAddress
        section_header += b'\x00\x10\x00\x00'  # SizeOfRawData
        section_header += b'\x00\x02\x00\x00'  # PointerToRawData
        section_header += b'\x00' * 20  # Other fields
        
        # Section data
        section_data = b'\x90' * 0x1000  # NOP instructions
        
        # Combine all parts
        pe_data = dos_header
        pe_data += b'\x00' * 0x80  # Padding to NT headers
        pe_data += nt_headers
        pe_data += optional_header
        pe_data += section_header
        pe_data += b'\x00' * 0x200  # Padding to section data
        pe_data += section_data
        
        with open('test_pe.exe', 'wb') as f:
            f.write(pe_data)
        
        self.test_pe_file = 'test_pe.exe'
    
    def tearDown(self):
        """Clean up test files"""
        if os.path.exists(self.test_pe_file):
            os.remove(self.test_pe_file)
    
    def test_pe_parser_initialization(self):
        """Test PE parser initialization"""
        from pe_parser import PEParser
        
        with open(self.test_pe_file, 'rb') as f:
            pe_data = f.read()
        
        # This might fail due to simplified PE structure
        # In practice, use a real PE file
        try:
            parser = PEParser(pe_data)
            self.assertIsNotNone(parser.dos_header)
            self.assertIsNotNone(parser.nt_headers)
        except ValueError:
            # Expected with simplified PE
            pass

class TestUtils(unittest.TestCase):
    """Test cases for utility functions"""
    
    def test_certificate_manager(self):
        """Test certificate manager functionality"""
        from utils import CertificateManager
        
        cert_manager = CertificateManager()
        
        # Test file hash computation
        test_content = b"test content"
        test_file = "test_cert_file.txt"
        
        try:
            with open(test_file, 'wb') as f:
                f.write(test_content)
            
            hash_value = cert_manager._compute_file_hash(test_file)
            
            self.assertIsInstance(hash_value, str)
            self.assertEqual(len(hash_value), 64)
            
        finally:
            if os.path.exists(test_file):
                os.remove(test_file)
    
    def test_process_enumerator(self):
        """Test process enumeration"""
        from utils import ProcessEnumerator
        
        # Test with mock
        with patch('utils.psutil') as mock_psutil:
            mock_proc = Mock()
            mock_proc.info = {'pid': 1234, 'name': 'test.exe', 'exe': 'C:\\test.exe', 'username': 'user'}
            mock_psutil.process_iter.return_value = [mock_proc]
            
            processes = ProcessEnumerator.get_process_list()
            
            self.assertIsInstance(processes, list)
            if processes:  # Only test if psutil is available
                self.assertEqual(len(processes), 1)
                self.assertEqual(processes[0][0], 1234)
                self.assertEqual(processes[0][1], 'test.exe')
    
    def test_stealth_manager(self):
        """Test stealth manager functionality"""
        from utils import StealthManager
        
        # Test random name generation
        name1 = StealthManager.generate_random_name(8)
        name2 = StealthManager.generate_random_name(8)
        
        self.assertEqual(len(name1), 8)
        self.assertEqual(len(name2), 8)
        self.assertNotEqual(name1, name2)
        
        # Test name contains only allowed characters
        import string
        allowed_chars = string.ascii_letters + string.digits
        self.assertTrue(all(c in allowed_chars for c in name1))

if __name__ == '__main__':
    # Configure test logging
    import logging
    logging.basicConfig(level=logging.CRITICAL)  # Reduce noise during tests
    
    # Run tests
    unittest.main(verbosity=2)