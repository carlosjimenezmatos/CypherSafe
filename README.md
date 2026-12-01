# CypherSafe

CypherSafe is a desktop password manager developed as part of our Software Engineering group project at Bath Spa University.

The application allows users to store and manage their passwords securely in one place.

## Features

- Account registration and login
- Add, edit and delete passwords
- Search saved passwords
- Automatic website categorisation
- Filter passwords by category
- Master password verification before revealing saved passwords
- Encrypted password storage
- Secure logout

## Technologies Used

- Python 3.12
- CustomTkinter
- SQLite
- Cryptography (Fernet)
- Argon2
- Pillow
- PyInstaller

## Running the Application

### Windows executable

1. Download the CypherSafe ZIP file.
2. Extract the entire folder.
3. Open CypherSafe.exe.
4. Create an account and log in.

Python is not required when using the executable.

### Running from source

Install the required dependencies:

```powershell
pip install -r requirements.txt
```

Start the application:

```powershell
python main.py
```

## Testing

The application passed 51 automated tests covering authentication, encryption, database operations, categorisation and password management.

The Windows executable was also tested to check its functionality and data persistence.

To run the automated tests:

```powershell
python -m unittest discover -s tests -v
```

## Security

Saved passwords are encrypted using Fernet. Master passwords are hashed using Argon2 and are not stored as plain text.

All user data is stored locally.

## Limitations

- Windows executable only.
- No cloud synchronisation.
- No master password recovery.

## Version

1.0.0

Developed for the Software Engineering module at Bath Spa University.