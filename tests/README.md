# Test Suite for PyInj DLL Injector

This directory contains unit tests and integration tests for PyInj components.

## Test Structure

### Unit Tests
- `test_injector.py` - Test DLL injection functionality
- `test_pe_parser.py` - Test PE file parsing
- `test_utils.py` - Test utility functions
- `test_anti_debug.py` - Test anti-debug techniques

### Integration Tests
- `test_manual_mapping.py` - Test manual mapping integration
- `test_driver_interface.py` - Test driver communication
- `test_gui.py` - Test GUI functionality

### Test Data
- `test_dlls/` - Sample DLL files for testing
- `test_pes/` - Sample PE files for parser testing

## Running Tests

### Install Test Dependencies
```bash
pip install pytest pytest-mock pytest-cov
```

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Run Specific Test Categories
```bash
# Unit tests only
python -m pytest tests/unit/ -v

# Integration tests only
python -m pytest tests/integration/ -v

# With coverage report
python -m pytest tests/ --cov=src --cov-report=html
```

### Run Tests with Different Configurations
```bash
# Development configuration
python -m pytest tests/ --config=dev

# Production configuration
python -m pytest tests/ --config=prod
```

## Test Environment Setup

### Test Certificate
Generate test certificate for driver tests:
```bash
cd certificates
openssl req -x509 -newkey rsa:2048 -keyout test_key.pem -out test_cert.pem -days 365 -nodes
```

### Test DLLs
Compile test DLLs:
```cmd
cd tests/test_dlls
cl /LD simple_dll.cpp /Fe:simple_dll.dll
cl /LD complex_dll.cpp /Fe:complex_dll.dll
```

## Mock Testing

The test suite uses mocking for:
- Windows API calls
- Process enumeration
- File system operations
- Driver communication

Example mock usage:
```python
from unittest.mock import Mock, patch

@patch('src.injector.ctypes.windll.kernel32')
def test_injection_success(mock_kernel32):
    mock_kernel32.OpenProcess.return_value = Mock()
    mock_kernel32.VirtualAllocEx.return_value = 0x10000000
    # ... test implementation
```

## Test Categories

### Smoke Tests
Basic functionality verification:
- Component initialization
- Configuration loading
- Process enumeration

### Security Tests
Anti-detection and security features:
- Anti-debug techniques
- Certificate verification
- Process hiding

### Performance Tests
Injection performance and resource usage:
- Injection speed
- Memory consumption
- CPU usage

### Compatibility Tests
Cross-platform and version compatibility:
- Windows version compatibility
- Python version compatibility
- Dependency compatibility

## Continuous Integration

The test suite is designed for CI/CD pipelines:

### GitHub Actions Example
```yaml
name: PyInj Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: windows-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    - name: Run tests
      run: python -m pytest tests/ --cov=src
```

## Test Data Management

### Sample Files
- `test_dlls/simple_dll.dll` - Basic test DLL
- `test_dlls/complex_dll.dll` - DLL with imports and exports
- `test_pes/valid_pe.exe` - Valid PE file for parser testing
- `test_pes/invalid_pe.exe` - Invalid PE file for error testing

### Test Configuration
- `test_config.json` - Test-specific configuration
- `mock_responses.json` - Mock API responses

## Debugging Tests

### Verbose Output
```bash
python -m pytest tests/ -v -s
```

### Debug with pdb
```bash
python -m pytest tests/ --pdb
```

### Stop on First Failure
```bash
python -m pytest tests/ -x
```

## Test Coverage

Target coverage areas:
- Core injection logic: 95%
- PE parsing: 90%
- Anti-debug techniques: 85%
- GUI functionality: 80%
- Error handling: 90%

## Writing New Tests

### Test Naming Convention
- Use descriptive test names
- Prefix with `test_`
- Include scenario in name

### Test Structure
```python
def test_specific_scenario():
    # Arrange
    setup_test_environment()
    
    # Act
    result = function_under_test()
    
    # Assert
    assert result == expected_value
```

### Test Cleanup
- Use fixtures for setup/teardown
- Clean up created processes
- Remove temporary files
- Restore system state

## Troubleshooting

### Common Issues
1. **Permission Errors**: Run tests as administrator
2. **Driver Loading**: Ensure test mode signing is enabled
3. **Process Creation**: Check if test processes can be created
4. **Memory Allocation**: Verify sufficient memory for tests

### Debug Mode
Enable debug logging for tests:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```