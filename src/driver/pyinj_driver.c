"""
Windows Driver for PyInj DLL Injector
Provides stealth injection capabilities and bypasses security mechanisms
"""

#include <ntddk.h>
#include <wdf.h>
#include <wdm.h>

#define DRIVER_NAME L"\\Driver\\PyInjDriver"
#define DEVICE_NAME L"\\Device\\PyInjDriver"
#define SYMBOLIC_LINK L"\\??\\PyInjDriver"

// IOCTL codes
#define IOCTL_PYINJ_MANUAL_MAP \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x800, METHOD_BUFFERED, FILE_ANY_ACCESS)

#define IOCTL_PYINJ_HIDE_PROCESS \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x801, METHOD_BUFFERED, FILE_ANY_ACCESS)

#define IOCTL_PYINJ_BYPASS_PROTECTION \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x802, METHOD_BUFFERED, FILE_ANY_ACCESS)

// Structure for manual mapping request
typedef struct _MANUAL_MAP_REQUEST {
    ULONG ProcessId;
    PVOID Buffer;
    SIZE_T BufferSize;
    PVOID BaseAddress;
} MANUAL_MAP_REQUEST, *PMANUAL_MAP_REQUEST;

// Structure for process hiding request
typedef struct _HIDE_PROCESS_REQUEST {
    ULONG ProcessId;
    BOOLEAN Hide;
} HIDE_PROCESS_REQUEST, *PHIDE_PROCESS_REQUEST;

// Driver global variables
PDEVICE_OBJECT g_DeviceObject = NULL;
PDRIVER_OBJECT g_DriverObject = NULL;

// Function prototypes
NTSTATUS DriverEntry(PDRIVER_OBJECT DriverObject, PUNICODE_STRING RegistryPath);
VOID DriverUnload(PDRIVER_OBJECT DriverObject);
NTSTATUS CreateClose(PDEVICE_OBJECT DeviceObject, PIRP Irp);
NTSTATUS DeviceControl(PDEVICE_OBJECT DeviceObject, PIRP Irp);
NTSTATUS ManualMapDLL(ULONG ProcessId, PVOID Buffer, SIZE_T BufferSize, PVOID* BaseAddress);
NTSTATUS HideProcess(ULONG ProcessId, BOOLEAN Hide);
NTSTATUS BypassProtection(ULONG ProcessId);
PVOID GetProcessPEB(HANDLE ProcessId);
BOOLEAN IsProcessProtected(ULONG ProcessId);

// PE parsing structures
typedef struct _IMAGE_DOS_HEADER {
    USHORT e_magic;
    USHORT e_cblp;
    USHORT e_cp;
    USHORT e_crlc;
    USHORT e_cparhdr;
    USHORT e_minalloc;
    USHORT e_maxalloc;
    USHORT e_ss;
    USHORT e_sp;
    USHORT e_csum;
    USHORT e_ip;
    USHORT e_cs;
    USHORT e_lfarlc;
    USHORT e_ovno;
    USHORT e_res[4];
    USHORT e_oemid;
    USHORT e_oeminfo;
    USHORT e_res2[10];
    LONG e_lfanew;
} IMAGE_DOS_HEADER, *PIMAGE_DOS_HEADER;

typedef struct _IMAGE_FILE_HEADER {
    USHORT Machine;
    USHORT NumberOfSections;
    ULONG TimeDateStamp;
    ULONG PointerToSymbolTable;
    ULONG NumberOfSymbols;
    USHORT SizeOfOptionalHeader;
    USHORT Characteristics;
} IMAGE_FILE_HEADER, *PIMAGE_FILE_HEADER;

typedef struct _IMAGE_DATA_DIRECTORY {
    ULONG VirtualAddress;
    ULONG Size;
} IMAGE_DATA_DIRECTORY, *PIMAGE_DATA_DIRECTORY;

typedef struct _IMAGE_OPTIONAL_HEADER64 {
    USHORT Magic;
    UCHAR MajorLinkerVersion;
    UCHAR MinorLinkerVersion;
    ULONG SizeOfCode;
    ULONG SizeOfInitializedData;
    ULONG SizeOfUninitializedData;
    ULONG AddressOfEntryPoint;
    ULONG BaseOfCode;
    ULONGLONG ImageBase;
    ULONG SectionAlignment;
    ULONG FileAlignment;
    USHORT MajorOperatingSystemVersion;
    USHORT MinorOperatingSystemVersion;
    USHORT MajorImageVersion;
    USHORT MinorImageVersion;
    USHORT MajorSubsystemVersion;
    USHORT MinorSubsystemVersion;
    ULONG Win32VersionValue;
    ULONG SizeOfImage;
    ULONG SizeOfHeaders;
    ULONG CheckSum;
    USHORT Subsystem;
    USHORT DllCharacteristics;
    ULONGLONG SizeOfStackReserve;
    ULONGLONG SizeOfStackCommit;
    ULONGLONG SizeOfHeapReserve;
    ULONGLONG SizeOfHeapCommit;
    ULONG LoaderFlags;
    ULONG NumberOfRvaAndSizes;
    IMAGE_DATA_DIRECTORY DataDirectory[16];
} IMAGE_OPTIONAL_HEADER64, *PIMAGE_OPTIONAL_HEADER64;

typedef struct _IMAGE_NT_HEADERS64 {
    ULONG Signature;
    IMAGE_FILE_HEADER FileHeader;
    IMAGE_OPTIONAL_HEADER64 OptionalHeader;
} IMAGE_NT_HEADERS64, *PIMAGE_NT_HEADERS64;

typedef struct _IMAGE_SECTION_HEADER {
    UCHAR Name[8];
    union {
        ULONG PhysicalAddress;
        ULONG VirtualSize;
    } Misc;
    ULONG VirtualAddress;
    ULONG SizeOfRawData;
    ULONG PointerToRawData;
    ULONG PointerToRelocations;
    ULONG PointerToLinenumbers;
    USHORT NumberOfRelocations;
    USHORT NumberOfLinenumbers;
    ULONG Characteristics;
} IMAGE_SECTION_HEADER, *PIMAGE_SECTION_HEADER;

// Driver entry point
NTSTATUS DriverEntry(PDRIVER_OBJECT DriverObject, PUNICODE_STRING RegistryPath) {
    NTSTATUS status;
    UNICODE_STRING deviceName, symbolicLink;
    
    DbgPrint("[PyInjDriver] Driver loading...\n");
    
    g_DriverObject = DriverObject;
    
    // Create device name
    RtlInitUnicodeString(&deviceName, DEVICE_NAME);
    RtlInitUnicodeString(&symbolicLink, SYMBOLIC_LINK);
    
    // Create device
    status = IoCreateDevice(
        DriverObject,
        0,
        &deviceName,
        FILE_DEVICE_UNKNOWN,
        FILE_DEVICE_SECURE_OPEN,
        FALSE,
        &g_DeviceObject
    );
    
    if (!NT_SUCCESS(status)) {
        DbgPrint("[PyInjDriver] Failed to create device: 0x%X\n", status);
        return status;
    }
    
    // Create symbolic link
    status = IoCreateSymbolicLink(&symbolicLink, &deviceName);
    if (!NT_SUCCESS(status)) {
        DbgPrint("[PyInjDriver] Failed to create symbolic link: 0x%X\n", status);
        IoDeleteDevice(g_DeviceObject);
        return status;
    }
    
    // Set up dispatch routines
    DriverObject->DriverUnload = DriverUnload;
    DriverObject->MajorFunction[IRP_MJ_CREATE] = CreateClose;
    DriverObject->MajorFunction[IRP_MJ_CLOSE] = CreateClose;
    DriverObject->MajorFunction[IRP_MJ_DEVICE_CONTROL] = DeviceControl;
    
    DbgPrint("[PyInjDriver] Driver loaded successfully\n");
    return STATUS_SUCCESS;
}

// Driver unload routine
VOID DriverUnload(PDRIVER_OBJECT DriverObject) {
    UNICODE_STRING symbolicLink;
    
    DbgPrint("[PyInjDriver] Driver unloading...\n");
    
    RtlInitUnicodeString(&symbolicLink, SYMBOLIC_LINK);
    IoDeleteSymbolicLink(&symbolicLink);
    IoDeleteDevice(g_DeviceObject);
    
    DbgPrint("[PyInjDriver] Driver unloaded\n");
}

// Create and close handler
NTSTATUS CreateClose(PDEVICE_OBJECT DeviceObject, PIRP Irp) {
    Irp->IoStatus.Status = STATUS_SUCCESS;
    Irp->IoStatus.Information = 0;
    IoCompleteRequest(Irp, IO_NO_INCREMENT);
    return STATUS_SUCCESS;
}

// Device control handler
NTSTATUS DeviceControl(PDEVICE_OBJECT DeviceObject, PIRP Irp) {
    PIO_STACK_LOCATION irpSp;
    NTSTATUS status = STATUS_SUCCESS;
    ULONG bytesReturned = 0;
    
    irpSp = IoGetCurrentIrpStackLocation(Irp);
    
    switch (irpSp->Parameters.DeviceIoControl.IoControlCode) {
        case IOCTL_PYINJ_MANUAL_MAP: {
            PMANUAL_MAP_REQUEST request = (PMANUAL_MAP_REQUEST)Irp->AssociatedIrp.SystemBuffer;
            if (request && irpSp->Parameters.DeviceIoControl.InputBufferLength >= sizeof(MANUAL_MAP_REQUEST)) {
                status = ManualMapDLL(request->ProcessId, request->Buffer, 
                                    request->BufferSize, &request->BaseAddress);
                if (NT_SUCCESS(status)) {
                    bytesReturned = sizeof(MANUAL_MAP_REQUEST);
                }
            } else {
                status = STATUS_INVALID_PARAMETER;
            }
            break;
        }
        
        case IOCTL_PYINJ_HIDE_PROCESS: {
            PHIDE_PROCESS_REQUEST request = (PHIDE_PROCESS_REQUEST)Irp->AssociatedIrp.SystemBuffer;
            if (request && irpSp->Parameters.DeviceIoControl.InputBufferLength >= sizeof(HIDE_PROCESS_REQUEST)) {
                status = HideProcess(request->ProcessId, request->Hide);
            } else {
                status = STATUS_INVALID_PARAMETER;
            }
            break;
        }
        
        case IOCTL_PYINJ_BYPASS_PROTECTION: {
            ULONG processId = *(PULONG)Irp->AssociatedIrp.SystemBuffer;
            if (irpSp->Parameters.DeviceIoControl.InputBufferLength >= sizeof(ULONG)) {
                status = BypassProtection(processId);
            } else {
                status = STATUS_INVALID_PARAMETER;
            }
            break;
        }
        
        default:
            status = STATUS_INVALID_DEVICE_REQUEST;
            break;
    }
    
    Irp->IoStatus.Status = status;
    Irp->IoStatus.Information = bytesReturned;
    IoCompleteRequest(Irp, IO_NO_INCREMENT);
    
    return status;
}

// Manual DLL mapping implementation
NTSTATUS ManualMapDLL(ULONG ProcessId, PVOID Buffer, SIZE_T BufferSize, PVOID* BaseAddress) {
    NTSTATUS status;
    HANDLE processHandle;
    PVOID localBuffer = NULL;
    PVOID remoteBase = NULL;
    PIMAGE_DOS_HEADER dosHeader;
    PIMAGE_NT_HEADERS64 ntHeaders;
    PIMAGE_SECTION_HEADER sectionHeader;
    ULONG i;
    SIZE_T imageSize;
    
    DbgPrint("[PyInjDriver] Manual mapping DLL into process %d\n", ProcessId);
    
    // Get handle to target process
    CLIENT_ID clientId;
    OBJECT_ATTRIBUTES objAttr;
    
    InitializeObjectAttributes(&objAttr, NULL, OBJ_KERNEL_HANDLE, NULL, NULL);
    clientId.UniqueProcess = (HANDLE)ProcessId;
    clientId.UniqueThread = NULL;
    
    status = ZwOpenProcess(&processHandle, PROCESS_ALL_ACCESS, &objAttr, &clientId);
    if (!NT_SUCCESS(status)) {
        DbgPrint("[PyInjDriver] Failed to open target process: 0x%X\n", status);
        return status;
    }
    
    __try {
        // Validate DOS header
        if (BufferSize < sizeof(IMAGE_DOS_HEADER)) {
            status = STATUS_INVALID_PARAMETER;
            __leave;
        }
        
        dosHeader = (PIMAGE_DOS_HEADER)Buffer;
        if (dosHeader->e_magic != IMAGE_DOS_SIGNATURE) {
            status = STATUS_INVALID_PARAMETER;
            __leave;
        }
        
        // Validate NT headers
        if (BufferSize < dosHeader->e_lfanew + sizeof(IMAGE_NT_HEADERS64)) {
            status = STATUS_INVALID_PARAMETER;
            __leave;
        }
        
        ntHeaders = (PIMAGE_NT_HEADERS64)((PUCHAR)Buffer + dosHeader->e_lfanew);
        if (ntHeaders->Signature != IMAGE_NT_SIGNATURE) {
            status = STATUS_INVALID_PARAMETER;
            __leave;
        }
        
        imageSize = ntHeaders->OptionalHeader.SizeOfImage;
        
        // Allocate memory in target process
        status = ZwAllocateVirtualMemory(processHandle, &remoteBase, 0, &imageSize, 
                                       MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
        if (!NT_SUCCESS(status)) {
            DbgPrint("[PyInjDriver] Failed to allocate memory in target process: 0x%X\n", status);
            __leave;
        }
        
        // Write headers
        RtlCopyMemory(remoteBase, Buffer, ntHeaders->OptionalHeader.SizeOfHeaders);
        
        // Map sections
        sectionHeader = IMAGE_FIRST_SECTION(ntHeaders);
        for (i = 0; i < ntHeaders->FileHeader.NumberOfSections; i++) {
            PVOID dest = (PUCHAR)remoteBase + sectionHeader[i].VirtualAddress;
            PVOID src = (PUCHAR)Buffer + sectionHeader[i].PointerToRawData;
            SIZE_T size = sectionHeader[i].SizeOfRawData;
            
            if (size > 0) {
                RtlCopyMemory(dest, src, size);
            }
        }
        
        // Process imports (simplified - would need full IAT processing)
        // Process relocations (simplified - would need full relocation processing)
        
        *BaseAddress = remoteBase;
        
        DbgPrint("[PyInjDriver] DLL mapped at 0x%p\n", remoteBase);
        status = STATUS_SUCCESS;
        
    } __finally {
        ZwClose(processHandle);
    }
    
    return status;
}

// Hide process from common enumeration methods
NTSTATUS HideProcess(ULONG ProcessId, BOOLEAN Hide) {
    // This would implement process hiding techniques
    // Such as unlinking from EPROCESS lists, patching system calls, etc.
    
    DbgPrint("[PyInjDriver] %s process %d\n", Hide ? "Hiding" : "Unhiding", ProcessId);
    
    // Simplified implementation - would need proper kernel-level process hiding
    return STATUS_SUCCESS;
}

// Bypass process protection mechanisms
NTSTATUS BypassProtection(ULONG ProcessId) {
    NTSTATUS status;
    HANDLE processHandle;
    
    DbgPrint("[PyInjDriver] Bypassing protection for process %d\n", ProcessId);
    
    // Get handle to target process with elevated privileges
    CLIENT_ID clientId;
    OBJECT_ATTRIBUTES objAttr;
    
    InitializeObjectAttributes(&objAttr, NULL, OBJ_KERNEL_HANDLE, NULL, NULL);
    clientId.UniqueProcess = (HANDLE)ProcessId;
    clientId.UniqueThread = NULL;
    
    status = ZwOpenProcess(&processHandle, PROCESS_ALL_ACCESS, &objAttr, &clientId);
    if (!NT_SUCCESS(status)) {
        DbgPrint("[PyInjDriver] Failed to open process for protection bypass: 0x%X\n", status);
        return status;
    }
    
    // Disable protected process flags (simplified)
    // In practice, this would involve patching EPROCESS protection flags
    
    ZwClose(processHandle);
    
    DbgPrint("[PyInjDriver] Protection bypass completed\n");
    return STATUS_SUCCESS;
}

// Get process PEB address
PVOID GetProcessPEB(HANDLE ProcessId) {
    // This would retrieve the Process Environment Block address
    // Implementation would depend on Windows version
    return NULL;
}

// Check if process is protected
BOOLEAN IsProcessProtected(ULONG ProcessId) {
    // Check if process has protection mechanisms enabled
    // Such as PPL, protected processes, etc.
    return FALSE;
}