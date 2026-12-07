# CypherSafe

CypherSafe is a desktop password manager developed using
C++17 and the Qt 6 framework.

## Features

- Master password authentication
- Encrypted password storage
- Add, edit and delete password entries
- Password visibility controls
- Master password verification before revealing passwords
- Automatic website categorisation
- Account searching and category filtering
- Automatic website icons with local caching
- Desktop graphical user interface

## Technologies

- C++17
- Qt 6
- SQLite
- OpenSSL
- Argon2
- CMake
- Ninja

## Installation

1. Download the latest Windows release from GitHub Releases.
2. Extract the ZIP archive.
3. Open CypherSafe.exe.
4. Create an account and master password.

Keep the executable and its accompanying libraries together.

## Build from Source

The project requires a C++17 compiler, Qt 6, CMake,
Ninja, SQLite, OpenSSL and Argon2.

```powershell
cmake -S cpp -B cpp/build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build cpp/build --parallel
```

## Privacy

Password entries are stored locally.

Website icons are retrieved automatically over HTTPS.
This may disclose website domains to external servers.
Downloaded icons are cached locally.

## Project Information

Developed as part of the Software Engineering group
project at Bath Spa University.

## Version History

- v2.0.0 - C++ and Qt desktop implementation.
- v1.0.0 - Original Python implementation.