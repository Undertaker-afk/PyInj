# PyInj Configuration Guide

This directory contains configuration files and templates for PyInj DLL Injector.

## Configuration Files

### default_config.json
Default configuration with all available options and their default values.

### User Configuration
Create a `pyinj_config.json` file in the root directory or use the GUI to modify settings.

## Configuration Options

### Injection Settings
- `injection_timeout`: Maximum time to wait for injection (seconds)
- `max_retries`: Maximum number of injection retry attempts
- `default_method`: Default injection method (1=LoadLibrary, 2=Manual Map)

### Anti-Debug Settings
- `patch_peb`: Patch Process Environment Block to hide debugger
- `bypass_check_remote_debugger`: Bypass CheckRemoteDebuggerPresent API
- `bypass_nt_query_information`: Bypass NtQueryInformationProcess checks

### Memory Settings
- `allocate_in_chunks`: Allocate memory in small chunks for stealth
- `chunk_size`: Size of memory chunks (bytes)
- `random_allocation`: Use random allocation patterns

### Driver Settings
- `verify_certificate`: Verify driver certificate before loading
- `certificate_path`: Path to driver certificate file
- `auto_load`: Automatically load driver when needed

### GUI Settings
- `window_width`: Initial window width
- `window_height`: Initial window height
- `auto_refresh_interval`: Process list refresh interval (seconds)

### Security Settings
- `require_admin`: Require administrator privileges
- `check_signatures`: Verify DLL signatures before injection
- `allowed_processes`: List of allowed target processes (empty = all)
- `blocked_processes`: List of blocked target processes

## Environment-Specific Configurations

### Development Environment
```json
{
    "log_level": "DEBUG",
    "stealth_mode": false,
    "require_admin": false
}
```

### Production Environment
```json
{
    "log_level": "ERROR",
    "stealth_mode": true,
    "clean_artifacts": true,
    "require_admin": true
}
```

### Analysis Lab Environment
```json
{
    "log_level": "INFO",
    "stealth_mode": true,
    "auto_refresh_processes": true,
    "show_system_processes": false
}
```