# PY-EXE-DECODER

**A lightweight extractor for PyInstaller executables, for Windows and Linux.**

Made By **T-D-ORGANIZATION**

PY-EXE-DECODER unpacks a PyInstaller-built program and recovers the compiled Python files (`.pyc`) inside it, with their headers repaired so that decompilers can read them.

<a href="https://discord.gg/uakr5NWqhR"><img src="https://img.shields.io/badge/-Discord-5865F2?style=flat&logo=Discord&logoColor=white"></a>

## Features

- Supports PyInstaller 2.0 to 6.22.3
- Reads Windows `.exe` and Linux ELF builds
- Interactive path prompt with drag-and-drop support
- Single file, no third-party packages

## Requirements

Python 2.7 or 3.x. Use the **same major.minor version** that built the target program, otherwise the modules inside the PYZ archive are skipped.

## Usage

```
git clone https://github.com/T-D-Organization/Py-ExE-Decoder.git
```
```
cd Py-ExE-Decoder
```
```
python py-exe-decoder.py
```

To skip the prompt, pass the file directly:

```
python py-exe-decoder.py "C:\\path\\to\\app.exe"
```

| Platform | Command |
|----|----|
| Windows (CMD, PowerShell) | `python py-exe-decoder.py` |
| Git Bash | `winpty python py-exe-decoder.py` (if the prompt does not appear) |
| Linux | `python3 py-exe-decoder.py` |

## Output

Files are written to `<filename>_extracted` in the current folder.

```
app.exe_extracted/
├── app.pyc                  main script
├── PYZ.pyz_extracted/       bundled modules
└── ...                      libraries and data files
```

The names vary with the PyInstaller version.

## Decompiling

PY-EXE-DECODER extracts `.pyc` files. To turn them into `.py` source code, use [PyLingual](https://pylingual.io/):

1. Open <https://pylingual.io/>.
2. Upload a `.pyc` file from the `<filename>_extracted` folder. Start with the main script.
3. Wait for decompilation, then copy or download the `.py` source.

PyLingual supports Python 3.6 and newer. The recovered code may differ from the original or contain errors, so review it before use. Do not upload confidential or private code, because the file is sent to a third-party server.

## Troubleshooting

| Message | What to do |
|---|---|
| `Cookie not found` | The file was not built with PyInstaller, or it is damaged or modified. |
| `PYZ skipped` | Run the tool with the Python version shown in the message. |
| `.encrypted` files | The module is encrypted or damaged and is saved as is. |

## Testing

PyInstaller 6.22.3 was tested with a Linux build on Python 3.12. Windows builds and terminals have been tested on Python 3.15

## Want To Donate Us? 
**Donate Us At:**

- **BTC**
```
16ST2814NjGmP6sbQDa6eiVeStwT72t1LV
```
- **LTC**
```
LYM2Na9xDYEtHAb4Ej3UVEj46PggtgTCJ6
```
- **USDT TRX TRON(TRC20)**
```
TECJGxh4xydzT4PfsQVtbsSTQEjybLmSVw
```

## Responsible Use

Use this tool only on software you own or have permission to analyse, for example to recover lost source code or to study a suspicious file. Never run an unknown executable to inspect it; extraction does not require running it.

## License

Distributed under the **GNU General Public License v3.0**.
