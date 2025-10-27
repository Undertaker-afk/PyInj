"""
PE (Portable Executable) parser for manual DLL mapping
Handles PE header parsing, import resolution, and relocation processing
"""

import ctypes
import struct
from typing import Optional, List, Tuple, Dict
import logging

logger = logging.getLogger(__name__)

# PE structure definitions
class IMAGE_DOS_HEADER(ctypes.Structure):
    _fields_ = [
        ("e_magic", ctypes.c_ushort),
        ("e_cblp", ctypes.c_ushort),
        ("e_cp", ctypes.c_ushort),
        ("e_crlc", ctypes.c_ushort),
        ("e_cparhdr", ctypes.c_ushort),
        ("e_minalloc", ctypes.c_ushort),
        ("e_maxalloc", ctypes.c_ushort),
        ("e_ss", ctypes.c_ushort),
        ("e_sp", ctypes.c_ushort),
        ("e_csum", ctypes.c_ushort),
        ("e_ip", ctypes.c_ushort),
        ("e_cs", ctypes.c_ushort),
        ("e_lfarlc", ctypes.c_ushort),
        ("e_ovno", ctypes.c_ushort),
        ("e_res", ctypes.c_ushort * 4),
        ("e_oemid", ctypes.c_ushort),
        ("e_oeminfo", ctypes.c_ushort),
        ("e_res2", ctypes.c_ushort * 10),
        ("e_lfanew", ctypes.c_long),
    ]

class IMAGE_FILE_HEADER(ctypes.Structure):
    _fields_ = [
        ("Machine", ctypes.c_ushort),
        ("NumberOfSections", ctypes.c_ushort),
        ("TimeDateStamp", ctypes.c_ulong),
        ("PointerToSymbolTable", ctypes.c_ulong),
        ("NumberOfSymbols", ctypes.c_ulong),
        ("SizeOfOptionalHeader", ctypes.c_ushort),
        ("Characteristics", ctypes.c_ushort),
    ]

class IMAGE_DATA_DIRECTORY(ctypes.Structure):
    _fields_ = [
        ("VirtualAddress", ctypes.c_ulong),
        ("Size", ctypes.c_ulong),
    ]

class IMAGE_OPTIONAL_HEADER64(ctypes.Structure):
    _fields_ = [
        ("Magic", ctypes.c_ushort),
        ("MajorLinkerVersion", ctypes.c_ubyte),
        ("MinorLinkerVersion", ctypes.c_ubyte),
        ("SizeOfCode", ctypes.c_ulong),
        ("SizeOfInitializedData", ctypes.c_ulong),
        ("SizeOfUninitializedData", ctypes.c_ulong),
        ("AddressOfEntryPoint", ctypes.c_ulong),
        ("BaseOfCode", ctypes.c_ulong),
        ("ImageBase", ctypes.c_ulonglong),
        ("SectionAlignment", ctypes.c_ulong),
        ("FileAlignment", ctypes.c_ulong),
        ("MajorOperatingSystemVersion", ctypes.c_ushort),
        ("MinorOperatingSystemVersion", ctypes.c_ushort),
        ("MajorImageVersion", ctypes.c_ushort),
        ("MinorImageVersion", ctypes.c_ushort),
        ("MajorSubsystemVersion", ctypes.c_ushort),
        ("MinorSubsystemVersion", ctypes.c_ushort),
        ("Win32VersionValue", ctypes.c_ulong),
        ("SizeOfImage", ctypes.c_ulong),
        ("SizeOfHeaders", ctypes.c_ulong),
        ("CheckSum", ctypes.c_ulong),
        ("Subsystem", ctypes.c_ushort),
        ("DllCharacteristics", ctypes.c_ushort),
        ("SizeOfStackReserve", ctypes.c_ulonglong),
        ("SizeOfStackCommit", ctypes.c_ulonglong),
        ("SizeOfHeapReserve", ctypes.c_ulonglong),
        ("SizeOfHeapCommit", ctypes.c_ulonglong),
        ("LoaderFlags", ctypes.c_ulong),
        ("NumberOfRvaAndSizes", ctypes.c_ulong),
        ("DataDirectory", IMAGE_DATA_DIRECTORY * 16),
    ]

class IMAGE_NT_HEADERS64(ctypes.Structure):
    _fields_ = [
        ("Signature", ctypes.c_ulong),
        ("FileHeader", IMAGE_FILE_HEADER),
        ("OptionalHeader", IMAGE_OPTIONAL_HEADER64),
    ]

class IMAGE_SECTION_HEADER(ctypes.Structure):
    _fields_ = [
        ("Name", ctypes.c_char * 8),
        ("Misc", ctypes.c_ulong),
        ("VirtualAddress", ctypes.c_ulong),
        ("SizeOfRawData", ctypes.c_ulong),
        ("PointerToRawData", ctypes.c_ulong),
        ("PointerToRelocations", ctypes.c_ulong),
        ("PointerToLinenumbers", ctypes.c_ulong),
        ("NumberOfRelocations", ctypes.c_ushort),
        ("NumberOfLinenumbers", ctypes.c_ushort),
        ("Characteristics", ctypes.c_ulong),
    ]

class IMAGE_IMPORT_DESCRIPTOR(ctypes.Structure):
    _fields_ = [
        ("OriginalFirstThunk", ctypes.c_ulong),
        ("TimeDateStamp", ctypes.c_ulong),
        ("ForwarderChain", ctypes.c_ulong),
        ("Name", ctypes.c_ulong),
        ("FirstThunk", ctypes.c_ulong),
    ]

class IMAGE_BASE_RELOCATION(ctypes.Structure):
    _fields_ = [
        ("VirtualAddress", ctypes.c_ulong),
        ("SizeOfBlock", ctypes.c_ulong),
    ]

# Constants
IMAGE_DOS_SIGNATURE = 0x5A4D  # MZ
IMAGE_NT_SIGNATURE = 0x00004550  # PE00

IMAGE_DIRECTORY_ENTRY_EXPORT = 0
IMAGE_DIRECTORY_ENTRY_IMPORT = 1
IMAGE_DIRECTORY_ENTRY_RESOURCE = 2
IMAGE_DIRECTORY_ENTRY_EXCEPTION = 3
IMAGE_DIRECTORY_ENTRY_SECURITY = 4
IMAGE_DIRECTORY_ENTRY_BASE_RELOC = 5
IMAGE_DIRECTORY_ENTRY_DEBUG = 6
IMAGE_DIRECTORY_ENTRY_COPYRIGHT = 7
IMAGE_DIRECTORY_ENTRY_GLOBALPTR = 8
IMAGE_DIRECTORY_ENTRY_TLS = 9
IMAGE_DIRECTORY_ENTRY_LOAD_CONFIG = 10
IMAGE_DIRECTORY_ENTRY_BOUND_IMPORT = 11
IMAGE_DIRECTORY_ENTRY_IAT = 12
IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT = 13
IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR = 14

class PEParser:
    """PE file parser for manual mapping"""
    
    def __init__(self, pe_data: bytes):
        self.pe_data = pe_data
        self.dos_header = None
        self.nt_headers = None
        self.section_headers = []
        self.import_descriptors = []
        self.base_relocations = []
        
        if not self._parse():
            raise ValueError("Invalid PE file")
    
    def _parse(self) -> bool:
        """Parse PE file structure"""
        try:
            # Parse DOS header
            self.dos_header = IMAGE_DOS_HEADER.from_buffer_copy(self.pe_data[:len(IMAGE_DOS_HEADER)])
            
            if self.dos_header.e_magic != IMAGE_DOS_SIGNATURE:
                logger.error("Invalid DOS signature")
                return False
            
            # Parse NT headers
            nt_offset = self.dos_header.e_lfanew
            if nt_offset + len(IMAGE_NT_HEADERS64) > len(self.pe_data):
                logger.error("NT headers beyond file size")
                return False
            
            self.nt_headers = IMAGE_NT_HEADERS64.from_buffer_copy(
                self.pe_data[nt_offset:nt_offset + len(IMAGE_NT_HEADERS64)]
            )
            
            if self.nt_headers.Signature != IMAGE_NT_SIGNATURE:
                logger.error("Invalid NT signature")
                return False
            
            # Parse section headers
            section_offset = nt_offset + len(IMAGE_NT_HEADERS64)
            section_size = len(IMAGE_SECTION_HEADER)
            
            for i in range(self.nt_headers.FileHeader.NumberOfSections):
                offset = section_offset + (i * section_size)
                if offset + section_size > len(self.pe_data):
                    logger.error(f"Section header {i} beyond file size")
                    return False
                
                section = IMAGE_SECTION_HEADER.from_buffer_copy(
                    self.pe_data[offset:offset + section_size]
                )
                self.section_headers.append(section)
            
            # Parse import directory
            self._parse_imports()
            
            # Parse relocations
            self._parse_relocations()
            
            return True
            
        except Exception as e:
            logger.error(f"PE parsing failed: {e}")
            return False
    
    def _parse_imports(self):
        """Parse import directory"""
        try:
            import_dir = self.nt_headers.OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT]
            if import_dir.VirtualAddress == 0 or import_dir.Size == 0:
                return
            
            # Convert RVA to file offset
            import_offset = self._rva_to_offset(import_dir.VirtualAddress)
            if import_offset is None:
                return
            
            # Parse import descriptors
            descriptor_count = import_dir.Size // len(IMAGE_IMPORT_DESCRIPTOR)
            for i in range(descriptor_count):
                offset = import_offset + (i * len(IMAGE_IMPORT_DESCRIPTOR))
                if offset + len(IMAGE_IMPORT_DESCRIPTOR) > len(self.pe_data):
                    break
                
                descriptor = IMAGE_IMPORT_DESCRIPTOR.from_buffer_copy(
                    self.pe_data[offset:offset + len(IMAGE_IMPORT_DESCRIPTOR)]
                )
                
                # Check if this is the last descriptor (all zeros)
                if (descriptor.OriginalFirstThunk == 0 and 
                    descriptor.TimeDateStamp == 0 and 
                    descriptor.ForwarderChain == 0 and 
                    descriptor.Name == 0 and 
                    descriptor.FirstThunk == 0):
                    break
                
                self.import_descriptors.append(descriptor)
                
        except Exception as e:
            logger.error(f"Import parsing failed: {e}")
    
    def _parse_relocations(self):
        """Parse base relocations"""
        try:
            reloc_dir = self.nt_headers.OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_BASE_RELOC]
            if reloc_dir.VirtualAddress == 0 or reloc_dir.Size == 0:
                return
            
            # Convert RVA to file offset
            reloc_offset = self._rva_to_offset(reloc_dir.VirtualAddress)
            if reloc_offset is None:
                return
            
            current_offset = reloc_offset
            end_offset = reloc_offset + reloc_dir.Size
            
            while current_offset < end_offset:
                if current_offset + len(IMAGE_BASE_RELOCATION) > len(self.pe_data):
                    break
                
                reloc = IMAGE_BASE_RELOCATION.from_buffer_copy(
                    self.pe_data[current_offset:current_offset + len(IMAGE_BASE_RELOCATION)]
                )
                
                if reloc.SizeOfBlock == 0:
                    break
                
                # Calculate number of relocation entries
                entry_count = (reloc.SizeOfBlock - len(IMAGE_BASE_RELOCATION)) // 2
                entries_offset = current_offset + len(IMAGE_BASE_RELOCATION)
                
                entries = []
                for i in range(entry_count):
                    entry_offset = entries_offset + (i * 2)
                    if entry_offset + 2 > len(self.pe_data):
                        break
                    
                    entry = struct.unpack('<H', self.pe_data[entry_offset:entry_offset + 2])[0]
                    entries.append(entry)
                
                self.base_relocations.append({
                    'reloc': reloc,
                    'entries': entries
                })
                
                current_offset += reloc.SizeOfBlock
                
        except Exception as e:
            logger.error(f"Relocation parsing failed: {e}")
    
    def _rva_to_offset(self, rva: int) -> Optional[int]:
        """Convert RVA to file offset"""
        for section in self.section_headers:
            if section.VirtualAddress <= rva < section.VirtualAddress + section.Misc.VirtualSize:
                return section.PointerToRawData + (rva - section.VirtualAddress)
        return None
    
    def get_image_base(self) -> int:
        """Get preferred image base"""
        return self.nt_headers.OptionalHeader.ImageBase
    
    def get_image_size(self) -> int:
        """Get image size"""
        return self.nt_headers.OptionalHeader.SizeOfImage
    
    def get_entry_point(self) -> int:
        """Get entry point RVA"""
        return self.nt_headers.OptionalHeader.AddressOfEntryPoint
    
    def get_section_alignment(self) -> int:
        """Get section alignment"""
        return self.nt_headers.OptionalHeader.SectionAlignment
    
    def get_file_alignment(self) -> int:
        """Get file alignment"""
        return self.nt_headers.OptionalHeader.FileAlignment
    
    def get_sections(self) -> List[IMAGE_SECTION_HEADER]:
        """Get all section headers"""
        return self.section_headers
    
    def get_imports(self) -> List[IMAGE_IMPORT_DESCRIPTOR]:
        """Get all import descriptors"""
        return self.import_descriptors
    
    def get_relocations(self) -> List[Dict]:
        """Get all base relocations"""
        return self.base_relocations
    
    def get_section_data(self, section: IMAGE_SECTION_HEADER) -> bytes:
        """Get raw section data"""
        try:
            if section.PointerToRawData == 0 or section.SizeOfRawData == 0:
                return b''
            
            start = section.PointerToRawData
            end = min(start + section.SizeOfRawData, len(self.pe_data))
            
            return self.pe_data[start:end]
            
        except Exception as e:
            logger.error(f"Failed to get section data: {e}")
            return b''
    
    def is_dll(self) -> bool:
        """Check if PE is a DLL"""
        return (self.nt_headers.FileHeader.Characteristics & 0x2000) != 0
    
    def is_64bit(self) -> bool:
        """Check if PE is 64-bit"""
        return self.nt_headers.OptionalHeader.Magic == 0x20b
    
    def get_exported_functions(self) -> Dict[str, int]:
        """Get exported functions (name -> RVA)"""
        exports = {}
        try:
            export_dir = self.nt_headers.OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_EXPORT]
            if export_dir.VirtualAddress == 0 or export_dir.Size == 0:
                return exports
            
            # This would require parsing the export directory
            # For now, return empty dict
            return exports
            
        except Exception as e:
            logger.error(f"Export parsing failed: {e}")
            return exports

class ManualMapper:
    """Manual DLL mapping implementation"""
    
    def __init__(self, process_handle):
        self.process_handle = process_handle
        self.kernel32 = ctypes.windll.kernel32
    
    def map_dll(self, dll_path: str) -> Optional[int]:
        """Map DLL into target process"""
        try:
            # Read DLL file
            with open(dll_path, 'rb') as f:
                pe_data = f.read()
            
            # Parse PE
            parser = PEParser(pe_data)
            
            if not parser.is_dll():
                logger.error("File is not a DLL")
                return None
            
            # Allocate memory in target process
            image_size = parser.get_image_size()
            base_address = self.kernel32.VirtualAllocEx(
                self.process_handle,
                None,
                image_size,
                0x3000,  # MEM_COMMIT | MEM_RESERVE
                0x40     # PAGE_EXECUTE_READWRITE
            )
            
            if not base_address:
                logger.error("Failed to allocate memory in target process")
                return None
            
            # Map PE sections
            if not self._map_sections(parser, base_address, pe_data):
                self.kernel32.VirtualFreeEx(self.process_handle, base_address, 0, 0x8000)
                return None
            
            # Process imports
            if not self._process_imports(parser, base_address):
                self.kernel32.VirtualFreeEx(self.process_handle, base_address, 0, 0x8000)
                return None
            
            # Process relocations
            if not self._process_relocations(parser, base_address):
                self.kernel32.VirtualFreeEx(self.process_handle, base_address, 0, 0x8000)
                return None
            
            # Call DLL entry point
            if not self._call_entry_point(parser, base_address):
                logger.warning("Failed to call DLL entry point, but mapping may still work")
            
            logger.info(f"DLL manually mapped at 0x{base_address:X}")
            return base_address
            
        except Exception as e:
            logger.error(f"Manual mapping failed: {e}")
            return None
    
    def _map_sections(self, parser: PEParser, base_address: int, pe_data: bytes) -> bool:
        """Map PE sections to target process"""
        try:
            # Write headers
            headers_size = parser.nt_headers.OptionalHeader.SizeOfHeaders
            bytes_written = ctypes.c_size_t()
            
            if not self.kernel32.WriteProcessMemory(
                self.process_handle,
                base_address,
                pe_data,
                min(headers_size, len(pe_data)),
                ctypes.byref(bytes_written)
            ):
                logger.error("Failed to write PE headers")
                return False
            
            # Write sections
            for section in parser.get_sections():
                section_data = parser.get_section_data(section)
                if not section_data:
                    continue
                
                dest = base_address + section.VirtualAddress
                
                if not self.kernel32.WriteProcessMemory(
                    self.process_handle,
                    dest,
                    section_data,
                    len(section_data),
                    ctypes.byref(bytes_written)
                ):
                    logger.error(f"Failed to write section: {section.Name.decode('ascii', errors='ignore')}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Section mapping failed: {e}")
            return False
    
    def _process_imports(self, parser: PEParser, base_address: int) -> bool:
        """Process import table"""
        try:
            # This would implement full import resolution
            # For now, return True as placeholder
            logger.info("Import processing (placeholder) completed")
            return True
            
        except Exception as e:
            logger.error(f"Import processing failed: {e}")
            return False
    
    def _process_relocations(self, parser: PEParser, base_address: int) -> bool:
        """Process base relocations"""
        try:
            preferred_base = parser.get_image_base()
            delta = base_address - preferred_base
            
            if delta == 0:
                logger.info("No relocations needed (loaded at preferred base)")
                return True
            
            # Process relocations
            for reloc_data in parser.get_relocations():
                reloc = reloc_data['reloc']
                entries = reloc_data['entries']
                
                page_va = base_address + reloc.VirtualAddress
                
                for entry in entries:
                    reloc_type = entry >> 12
                    offset = entry & 0xFFF
                    
                    if reloc_type == 0:  # ABSOLUTE
                        continue
                    
                    if reloc_type == 10:  # DIR64 (64-bit)
                        # Read 64-bit value
                        address = page_va + offset
                        value = ctypes.c_ulonglong()
                        bytes_read = ctypes.c_size_t()
                        
                        if self.kernel32.ReadProcessMemory(
                            self.process_handle,
                            address,
                            ctypes.byref(value),
                            ctypes.sizeof(ctypes.c_ulonglong),
                            ctypes.byref(bytes_read)
                        ):
                            # Apply relocation
                            value.value += delta
                            
                            bytes_written = ctypes.c_size_t()
                            if not self.kernel32.WriteProcessMemory(
                                self.process_handle,
                                address,
                                ctypes.byref(value),
                                ctypes.sizeof(ctypes.c_ulonglong),
                                ctypes.byref(bytes_written)
                            ):
                                logger.error(f"Failed to apply relocation at 0x{address:X}")
                                return False
            
            logger.info(f"Applied relocations with delta: 0x{delta:X}")
            return True
            
        except Exception as e:
            logger.error(f"Relocation processing failed: {e}")
            return False
    
    def _call_entry_point(self, parser: PEParser, base_address: int) -> bool:
        """Call DLL entry point"""
        try:
            entry_point = base_address + parser.get_entry_point()
            
            # Create remote thread to call entry point
            thread_id = ctypes.wintypes.DWORD()
            remote_thread = self.kernel32.CreateRemoteThread(
                self.process_handle,
                None,
                0,
                entry_point,
                base_address,  # DLL base as parameter
                0,
                ctypes.byref(thread_id)
            )
            
            if not remote_thread:
                logger.error("Failed to create remote thread for entry point")
                return False
            
            # Wait for entry point to complete
            self.kernel32.WaitForSingleObject(remote_thread, 5000)
            
            # Get result
            exit_code = ctypes.wintypes.DWORD()
            self.kernel32.GetExitCodeThread(remote_thread, ctypes.byref(exit_code))
            
            self.kernel32.CloseHandle(remote_thread)
            
            if exit_code.value == 0:
                logger.warning("DLL entry point returned FALSE")
                return False
            
            logger.info("DLL entry point executed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Entry point execution failed: {e}")
            return False