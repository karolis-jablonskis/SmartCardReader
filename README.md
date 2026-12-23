# SCardReader

A lightweight, standalone Python application for monitoring contactless
smart-card readers and reading NFC card UIDs on Windows.

SCardReader uses **PC/SC** through the
[`pyscard`](https://pyscard.sourceforge.io/) library to detect cards
presented to a reader, retrieve card information, and save scan history
locally.

## Features

-   Monitors available PC/SC smart-card readers.
-   Targets the contactless reader, rather than selecting an unrelated
    contact reader.
-   Detects when a card is presented and removed.
-   Reads the card's ATR (Answer To Reset).
-   Retrieves the card UID using the PC/SC `FF CA 00 00 00` command,
    when supported by the reader and card.
-   Displays UID values in decimal form, including the reversed decimal
    representation used by the application.
-   Saves scan records to a local `scan_history.txt` file.
-   Runs as a standalone terminal application.
-   Can be packaged as a Windows executable with PyInstaller.

> **Compatibility note:** UID retrieval depends on the smart-card
> reader, its driver/firmware, and the card technology. Not every reader
> or card supports the `FF CA 00 00 00` command. The UID returned by a
> reader is not necessarily a globally unique or secure identifier.

## Requirements

-   Windows
-   Python 3.10 or newer (use the version supported by your installed
    `pyscard` release)
-   A PC/SC-compatible contactless smart-card reader
-   The appropriate reader driver
-   The Windows **Smart Card** service
-   Python package: `pyscard`

## Project structure

A typical project layout:

``` text
SCardReader/
├── app.py
├── scan_history.txt       # Created when scan history is saved
├── requirements.txt
├── README.md
└── .venv/                 # Local virtual environment (optional)
```

The history file is stored next to the executable when running a
packaged build, or next to `app.py` when running from source.

## Installation

### 1. Clone the repository

``` powershell
git clone https://github.com/karolis-jablonskis/SmartCardReader.git
cd SmartCardReader
```

### 2. Create and activate a virtual environment

``` powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` powershell
python -m pip install --upgrade pip
pip install pyscard
```

If you maintain a `requirements.txt` file, install from it instead:

``` powershell
pip install -r requirements.txt
```

### 4. Run the application

``` powershell
python app.py
```

Present a supported contactless card to the configured reader. The
application monitors the reader and processes card events.

## Scan history

Scan records are written to:

``` text
scan_history.txt
```

When running from source, the file is stored in the project directory.
When running as a PyInstaller executable, it is stored in the same
directory as the `.exe`.

Keep the executable in a directory where the application has permission
to create and update files.

## Build a Windows executable

Install PyInstaller:

``` powershell
pip install pyinstaller
```

Build the executable:

``` powershell
python -m PyInstaller --clean --noconfirm --onefile --console --icon .\nfclogo.ico --name SCardReader --collect-submodules smartcard --collect-data smartcard --hidden-import=smartcard.CardMonitoring --hidden-import=smartcard.System --hidden-import=smartcard.util app.py
```

The executable will be created at:

``` text
dist\SCardReader.exe
```

You can distribute the executable without distributing the Python source
or virtual environment. The target computer still needs a compatible
smart-card reader and working PC/SC driver/service.

### Build options

-   `--onefile` bundles the application into one executable.
-   `--console` keeps the terminal window visible.
-   `--icon` sets the executable's Windows icon.
-   `--collect-submodules` and `--collect-data` help include `pyscard`
    modules and package data.
-   `--hidden-import` explicitly includes modules that PyInstaller may
    not detect automatically.

To rebuild from a clean PyInstaller state, keep the `--clean` option.

## Troubleshooting

### No reader detected

1.  Connect the reader.
2.  Check that Windows recognizes it in Device Manager.
3.  Confirm that the reader driver is installed.
4.  Check that the Windows Smart Card service is running.
5.  Verify the reader name reported by the PC/SC subsystem.

### UID cannot be read

-   Confirm that the card is supported by the reader.
-   Confirm that the reader supports the `FF CA 00 00 00` UID command.
-   Try another compatible contactless card.
-   Check the reader manufacturer's documentation and driver.

A card can be detected successfully even when its UID cannot be
retrieved.

### Executable does not start or cannot find smart-card modules

Rebuild using the PyInstaller command above. If problems persist, build
and test from the virtual environment before packaging.

### Scan history is not saved

Make sure the executable's directory is writable. Avoid placing it in a
protected Windows directory such as `C:\Program Files` unless
appropriate write permissions are configured.

## Technical overview

SCardReader is built around the following components:

  -----------------------------------------------------------------------
  Component                           Purpose
  ----------------------------------- -----------------------------------
  Python                              Application runtime

  `pyscard`                           Python interface to PC/SC
                                      smart-card services

  `CardMonitor` / `CardObserver`      Detects card insertion and removal
                                      events

  PC/SC reader interface              Communicates with the connected
                                      smart-card reader

  PyInstaller                         Packages the application as a
                                      Windows executable
  -----------------------------------------------------------------------

The application uses a local text file for scan history. It does not
require a web server or database.

## Limitations and security considerations

-   UID reading is dependent on hardware, drivers, and card
    compatibility.
-   A card UID should not be treated as proof of identity or as a secure
    authentication mechanism. Some card technologies allow identifiers
    to be copied or emulated.
-   Scan history is stored locally as plain text. Protect the file if
    the recorded data is sensitive.
-   The application requires access to the Windows PC/SC smart-card
    service.

## License

No license has been specified yet. Unless a license is added to this
repository, all rights remain with the copyright holder and reuse or
redistribution is not automatically granted.

------------------------------------------------------------------------

**Project:** SCardReader\
**Repository:** https://github.com/karolis-jablonskis/SmartCardReader
