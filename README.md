# PyInj - Advanced DLL Injector

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Windows](https://img.shields.io/badge/platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)

PyInj is a sophisticated Python-based DLL injector designed for malware analysis and security research. It features advanced anti-detection capabilities, manual DLL mapping, and a Windows driver for stealth operations.

## ⚠️ Legal Notice

**FOR EDUCATIONAL AND RESEARCH PURPOSES ONLY**

This tool is intended for legitimate malware analysis, security research, and authorized penetration testing. Users are responsible for ensuring compliance with all applicable laws and regulations. Unauthorized use of this tool may violate computer crime laws.

## ✨ Key Features

### 🔍 Injection Methods
- **LoadLibrary Injection**: Standard DLL injection using LoadLibraryA
- **Manual Mapping**: Advanced manual PE mapping for stealth
- **Driver-Assisted Injection**: Windows driver for enhanced capabilities

### 🛡️ Anti-Detection Features
- **Anti-Debug Bypass**: Bypasses common anti-debugging techniques
- **Process Hiding**: Hide injection process from enumeration
- **Memory Stealth**: Allocate memory in multiple chunks to avoid detection
- **Artifact Cleanup**: Automatically clean injection traces

### 🚀 Advanced Capabilities
- **Certificate-Based Driver Loading**: Verify and load drivers with certificates
- **PE Parser**: Full PE file parsing and manual mapping
- **Import Resolution**: Automatic import table processing
- **Relocation Processing**: Handle base relocations for manual mapping
- **GUI Interface**: User-friendly pyimgui-based interface

## 🚀 Quick Start

### Prerequisites
- Windows 10/11 (64-bit)
- Python 3.8+
- Administrator privileges (recommended)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-repo/pyinj.git
cd pyinj
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the GUI**
```bash
python src/gui.py
```

### Basic Usage

```python
from src.injector import DLLInjector, INJECTION_METHOD_MANUAL_MAP

# Create injector instance
injector = DLLInjector()

# Inject DLL using manual mapping
success = injector.inject_dll(
    process_id=1234,
    dll_path="malware_analysis.dll",
    injection_method=INJECTION_METHOD_MANUAL_MAP,
    driver_path="src/driver/pyinj_driver.sys",
    certificate_path="certificates/driver_cert.pem"
)
```

## 📁 Project Structure

```
pyinj/
├── src/
│   ├── injector.py          # Main injection logic
│   ├── gui.py               # pyimgui-based interface
│   ├── pe_parser.py         # PE file parsing and manual mapping
│   ├── utils.py             # Utility functions
│   └── driver/
│       ├── pyinj_driver.c   # Windows driver source
│       └── README.md        # Driver build instructions
├── config/
│   ├── default_config.json  # Default configuration
│   └── README.md            # Configuration guide
├── certificates/
│   └── README.md            # Certificate management
├── tests/
│   ├── test_injector.py     # Unit tests
│   └── README.md            # Test documentation
├── examples/
│   └── example_usage.py     # Usage examples
├── scripts/
│   └── README.md            # Build scripts
├── requirements.txt         # Python dependencies
├── LICENSE                  # MIT License
└── README.md               # This file
```

## 🔧 Configuration

PyInj uses a JSON configuration file (`pyinj_config.json`) for settings:

```json
{
    "injection_timeout": 30,
    "max_retries": 3,
    "stealth_mode": true,
    "clean_artifacts": true,
    "hide_process": true,
    "bypass_protection": true,
    "default_method": 2,
    "log_level": "INFO"
}
```

## 🛠️ Building the Driver

### Prerequisites
- Windows Driver Kit (WDK)
- Visual Studio 2019/2022
- Code signing certificate (for production)

### Build Steps
```bash
cd src/driver
msbuild pyinj_driver.vcxproj /p:Configuration=Release /p:Platform=x64
```

### Signing the Driver
```bash
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com pyinj_driver.sys
```

## 🎯 Anti-Detection Techniques

### Anti-Debug Bypass
- PEB patching to hide debugger presence
- Bypass `CheckRemoteDebuggerPresent`
- Bypass `NtQueryInformationProcess`
- Hide from debugger detection APIs

### Process Hiding
- PEB process name modification
- Unlink from active process list
- Hook process enumeration APIs
- Hide from task manager

### Memory Stealth
- Allocate memory in small chunks
- Random allocation patterns
- Memory protection modification
- Hide from memory scanners

## 📊 Supported Injection Methods

| Method | Description | Stealth Level | Complexity |
|--------|-------------|---------------|------------|
| LoadLibrary | Standard Windows API injection | Low | Simple |
| Manual Map | Custom PE mapping implementation | High | Advanced |
| Driver-Assisted | Kernel-level injection with driver support | Very High | Expert |

## 🧪 Running Tests

```bash
# Install test dependencies
pip install pytest pytest-mock pytest-cov

# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html
```

## 🐛 Troubleshooting

### Common Issues

1. **"Access Denied" Errors**
   - Run as Administrator
   - Check Windows Defender/AV exclusions
   - Verify target process permissions

2. **Driver Loading Failures**
   - Verify certificate validity
   - Check driver signature enforcement
   - Ensure driver matches Windows version

3. **Injection Failures**
   - Check target process architecture (x64 only)
   - Verify DLL compatibility
   - Check for anti-virus interference

## 🔒 Security Considerations

### Operational Security (OPSEC)
- Use in isolated analysis environments
- Clean all artifacts after analysis
- Monitor for detection by security tools
- Use fresh driver certificates per operation

### Detection Signatures
This tool may be detected by:
- Antivirus software
- EDR solutions
- Memory scanning tools
- Kernel-level security products

### Mitigation Strategies
- Customize source code for unique signatures
- Use legitimate certificates for driver signing
- Implement additional obfuscation techniques
- Use in dedicated analysis environments

## 📚 Documentation

- [Full Documentation](docs/README.md)
- [API Reference](docs/api.md)
- [Configuration Guide](config/README.md)
- [Driver Development](src/driver/README.md)
- [Examples](examples/example_usage.py)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚖️ Disclaimer

This tool is provided for educational and research purposes only. The authors are not responsible for any misuse or illegal activities conducted with this software. Users must comply with all applicable laws and regulations.

## 🙏 Credits

- PE parsing concepts from various research papers
- Anti-debug techniques from security research community
- Windows driver development documentation
- Python ctypes and Windows API documentation

## 📞 Support

For issues and questions:
- [GitHub Issues](https://github.com/your-repo/pyinj/issues)
- [GitHub Discussions](https://github.com/your-repo/pyinj/discussions)
- [Wiki](https://github.com/your-repo/pyinj/wiki)

---

**⚠️ Remember**: Use responsibly and only for legitimate security research purposes!