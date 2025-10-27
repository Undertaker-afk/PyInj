# Build Scripts for PyInj

This directory contains build scripts for different platforms and configurations.

## Windows Build Script (build.bat)

```batch
@echo off
echo Building PyInj DLL Injector...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    exit /b 1
)

REM Build driver if Visual Studio is available
where msbuild >nul 2>&1
if not errorlevel 1 (
    echo Building Windows driver...
    cd src\driver
    msbuild pyinj_driver.vcxproj /p:Configuration=Release /p:Platform=x64
    if errorlevel 1 (
        echo Warning: Driver build failed, continuing...
    )
    cd ..\..
) else (
    echo Warning: MSBuild not found, skipping driver build
)

REM Create distribution directory
echo Creating distribution...
if not exist dist mkdir dist
if not exist dist\src mkdir dist\src
if not exist dist\config mkdir dist\config

REM Copy files
xcopy src\*.py dist\src\ /Y
xcopy config\*.json dist\config\ /Y
copy requirements.txt dist\
copy README.md dist\
copy LICENSE dist\

REM Copy driver if built
if exist src\driver\x64\Release\pyinj_driver.sys (
    copy src\driver\x64\Release\pyinj_driver.sys dist\
)

echo Build completed successfully!
echo Distribution files are in the 'dist' directory
```

## Linux/Mac Build Script (build.sh)

```bash
#!/bin/bash

echo "Building PyInj DLL Injector..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

# Create distribution directory
echo "Creating distribution..."
mkdir -p dist/src
mkdir -p dist/config

# Copy files
cp src/*.py dist/src/
cp config/*.json dist/config/
cp requirements.txt dist/
cp README.md dist/
cp LICENSE dist/

echo "Build completed successfully!"
echo "Distribution files are in the 'dist' directory"
echo "Note: Windows driver requires Windows build environment"
```

## Driver Build Script (build_driver.bat)

```batch
@echo off
echo Building PyInj Windows Driver...

REM Check if WDK is installed
where msbuild >nul 2>&1
if errorlevel 1 (
    echo Error: MSBuild not found. Install Visual Studio with WDK.
    exit /b 1
)

REM Check if certificate exists
if not exist certificates\pyinj_test.pfx (
    echo Warning: Test certificate not found. Generating...
    powershell -ExecutionPolicy Bypass -File scripts\generate_cert.ps1
)

cd src\driver

REM Clean previous build
if exist x64 rmdir /s /q x64
if exist Release rmdir /s /q Release

REM Build driver
echo Building driver...
msbuild pyinj_driver.sln /p:Configuration=Release /p:Platform=x64

if errorlevel 1 (
    echo Error: Driver build failed
    exit /b 1
)

REM Sign driver if certificate exists
if exist ..\..\certificates\pyinj_test.pfx (
    echo Signing driver...
    signtool sign /f ..\..\certificates\pyinj_test.pfx /p password /t http://timestamp.digicert.com x64\Release\pyinj_driver.sys
    if errorlevel 1 (
        echo Warning: Driver signing failed
    )
)

cd ..\..

echo Driver build completed!
echo Driver binary: src\driver\x64\Release\pyinj_driver.sys
```

## Test Script (test.bat)

```batch
@echo off
echo Running PyInj tests...

REM Check if build exists
if not exist dist\src\injector.py (
    echo Error: Build not found. Run build.bat first.
    exit /b 1
)

REM Run basic tests
echo Running basic functionality tests...
python -m pytest tests\ -v

if errorlevel 1 (
    echo Error: Tests failed
    exit /b 1
)

echo All tests passed!
```

## Clean Script (clean.bat)

```batch
@echo off
echo Cleaning build artifacts...

REM Remove distribution directory
if exist dist rmdir /s /q dist

REM Remove Python cache
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
del /s /q *.pyc

REM Remove driver build artifacts
if exist src\driver\x64 rmdir /s /q src\driver\x64
if exist src\driver\Release rmdir /s /q src\driver\Release
del /s /q src\driver\*.obj src\driver\*.pdb src\driver\*.ilk

REM Remove temporary files
del /s /q *.tmp *.log *.bak

echo Clean completed!
```

## Usage

1. **Full Build**: `build.bat` (Windows) or `./build.sh` (Linux/Mac)
2. **Driver Only**: `build_driver.bat`
3. **Run Tests**: `test.bat`
4. **Clean Build**: `clean.bat`

## Requirements

- Python 3.8+
- Visual Studio 2019/2022 (for driver)
- Windows Driver Kit (WDK) 10 (for driver)
- Windows SDK (for driver signing)

## Output

Build artifacts are placed in the `dist` directory:
- `src/` - Python source files
- `config/` - Configuration files
- `pyinj_driver.sys` - Compiled driver (if built)
- `requirements.txt` - Dependencies
- `README.md` - Documentation
- `LICENSE` - License file