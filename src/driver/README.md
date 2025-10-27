# PyInj Build Configuration

## Visual Studio Project Files for Windows Driver

This directory contains Visual Studio project files for building the PyInj Windows driver.

## Build Requirements

- Visual Studio 2019/2022 with C++ support
- Windows Driver Kit (WDK) 10 or later
- Code signing certificate (for production builds)

## Build Steps

1. Install Visual Studio with Windows Driver Development
2. Install Windows Driver Kit (WDK)
3. Open `pyinj_driver.sln` in Visual Studio
4. Select Release configuration and x64 platform
5. Build the solution

## Manual Build Commands

```cmd
# From Developer Command Prompt for VS
cd src/driver
msbuild pyinj_driver.vcxproj /p:Configuration=Release /p:Platform=x64
```

## Driver Signing

For testing (with test signing):
```cmd
bcdedit /set testsigning on
signtool sign /v /s my /n "Test Certificate" pyinj_driver.sys
```

For production:
```cmd
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com pyinj_driver.sys
```