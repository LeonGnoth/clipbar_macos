# ClipBar

Lightweight macOS menu bar clipboard manager. Stores the last 10 copied items with timestamp and source app info.

## Features

- Menu bar icon ("CB") with click-to-open history
- Stores last 10 clipboard entries
- Shows timestamp + source app for each entry
- One-click to re-copy any entry
- Clear history option
- No Dock icon (runs as accessory app)

## Requirements

- macOS 12+ (Monterey or later)
- Python 3.8+
- `pyobjc-framework-Cocoa` (see `requirements.txt`)

## Installation

```bash
# Clone the repo
git clone https://github.com/LeonGnoth/clipbar_macos.git
cd clipbar_macos

# Install dependencies (recommended: use a virtual environment)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Option 1: Run directly

```bash
python3 clipboard_manager.py
```

### Option 2: Use the .app bundle

Double-click `ClipboardManager.app`. This calls `/usr/bin/python3` and launches the script.

> **Note:** The `.app` bundle expects `clipboard_manager.py` to be in the same directory (repo root). Do not move the bundle without adjusting `ClipboardManager.app/Contents/MacOS/run`.

### How it works

1. "CB" appears in the menu bar
2. Copy anything — it's automatically saved
3. Click "CB" — see history with timestamps and source apps
4. Click any entry — copies it back to clipboard
5. "Clear History" resets all entries

## Project Structure

```
.
├── clipboard_manager.py          # Main application
├── requirements.txt              # Python dependencies
├── ClipboardManager.app/         # macOS .app wrapper bundle
│   └── Contents/
│       ├── Info.plist            # App metadata
│       └── MacOS/run             # Shell launcher script
└── README.md
```

## Notes

- Logs are written to `/tmp/clipboard_manager.log` (not persisted across reboots)
- No special macOS permissions required (uses standard Pasteboard API)
- The app polls the clipboard every 0.5 seconds

## License

MIT
