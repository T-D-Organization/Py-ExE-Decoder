#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PY-EXE-DECODER v3.1  -  PyInstaller archive extractor (PyInstaller 2.0 - 6.22.3)
Made By T-D-ORGANIZATION

Based on PyInstaller Extractor by Extreme Coders.

Checks: Tested with PyInstaller 2.0 to 6.22.3.

Licensed under the GNU General Public License v3.0.

Usage:
    python py-exe-decoder.py              (asks for the file path in terminal)
    python py-exe-decoder.py <filename>
"""

from __future__ import print_function

import marshal
import os
import re
import shutil
import struct
import sys
import zlib
from uuid import uuid4

VERSION = '3.1'
MAX_PYINSTALLER = '6.22.3'
EMPTY_MAGIC = b'\0' * 4

# Banner colours (R;G;B), bright red at the top to dark red at the bottom
GRADIENT = ('255;65;65', '230;57;57', '205;49;52',
            '180;40;44', '155;31;36', '135;26;31')

BANNER_FULL = (
    u"██████╗ ██╗   ██╗     ███████╗██╗  ██╗███████╗    ██████╗ ███████╗ ██████╗ ██████╗ ██████╗ ███████╗██████╗",
    u"██╔══██╗╚██╗ ██╔╝     ██╔════╝╚██╗██╔╝██╔════╝    ██╔══██╗██╔════╝██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔══██╗",
    u"██████╔╝ ╚████╔╝█████╗█████╗   ╚███╔╝ █████╗█████╗██║  ██║█████╗  ██║     ██║   ██║██║  ██║█████╗  ██████╔╝",
    u"██╔═══╝   ╚██╔╝ ╚════╝██╔══╝   ██╔██╗ ██╔══╝╚════╝██║  ██║██╔══╝  ██║     ██║   ██║██║  ██║██╔══╝  ██╔══██╗",
    u"██║        ██║        ███████╗██╔╝ ██╗███████╗    ██████╔╝███████╗╚██████╗╚██████╔╝██████╔╝███████╗██║  ██║",
    u"╚═╝        ╚═╝        ╚══════╝╚═╝  ╚═╝╚══════╝    ╚═════╝ ╚══════╝ ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝",
)
BANNER_TOP = (
    u"██████╗ ██╗   ██╗     ███████╗██╗  ██╗███████╗",
    u"██╔══██╗╚██╗ ██╔╝     ██╔════╝╚██╗██╔╝██╔════╝",
    u"██████╔╝ ╚████╔╝█████╗█████╗   ╚███╔╝ █████╗█████╗",
    u"██╔═══╝   ╚██╔╝ ╚════╝██╔══╝   ██╔██╗ ██╔══╝╚════╝",
    u"██║        ██║        ███████╗██╔╝ ██╗███████╗",
    u"╚═╝        ╚═╝        ╚══════╝╚═╝  ╚═╝╚══════╝",
)
BANNER_BOTTOM = (
    u"██████╗ ███████╗ ██████╗ ██████╗ ██████╗ ███████╗██████╗",
    u"██╔══██╗██╔════╝██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔══██╗",
    u"██║  ██║█████╗  ██║     ██║   ██║██║  ██║█████╗  ██████╔╝",
    u"██║  ██║██╔══╝  ██║     ██║   ██║██║  ██║██╔══╝  ██╔══██╗",
    u"██████╔╝███████╗╚██████╗╚██████╔╝██████╔╝███████╗██║  ██║",
    u"╚═════╝ ╚══════╝ ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝",
)


# ---------------------------------------------------------------- terminal UI

def _enable_color():
    """Return True if ANSI colours can be used on this terminal."""
    if 'NO_COLOR' in os.environ:
        return False
    # Git Bash (mintty) uses pipes, so isatty() can be False there.
    mintty = bool(os.environ.get('MSYSTEM'))
    if not (sys.stdout.isatty() or mintty):
        return False
    if os.name == 'nt' and sys.stdout.isatty():
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                return mintty
            # 0x0004 = ENABLE_VIRTUAL_TERMINAL_PROCESSING
            return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
        except Exception:
            return False
    return True


def _enable_unicode():
    """Return True if the block-letter banner can be printed."""
    try:
        if os.environ.get('MSYSTEM') and hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
        u''.join(BANNER_FULL).encode(sys.stdout.encoding or 'ascii')
        return True
    except (UnicodeError, LookupError, ValueError):
        return False


USE_COLOR = _enable_color()


def paint(text, code):
    """Wrap text in an ANSI colour code when colour is available."""
    return u'\033[{0}m{1}\033[0m'.format(code, text) if USE_COLOR else text


def say(text=''):
    """Print a line, replacing characters the console cannot display."""
    try:
        print(text)
    except UnicodeError:
        print(text.encode('ascii', 'replace').decode('ascii'))
    sys.stdout.flush()


def info(msg):
    say(paint('  [*] ', '96') + msg)


def ok(msg):
    say(paint('  [+] ', '92') + msg)


def warn(msg):
    say(paint('  [!] ', '93') + msg)


def error(msg):
    say(paint('  [x] ' + msg, '91'))


def _terminal_width():
    try:
        return shutil.get_terminal_size().columns
    except (AttributeError, OSError, ValueError):
        return 80


def banner():
    """Show the gradient logo, sized to fit the terminal."""
    say()
    if not _enable_unicode():
        say(paint('  PY-EXE-DECODER', '1;91'))
    else:
        wide = _terminal_width() >= max(map(len, BANNER_FULL)) + 2
        blocks = (BANNER_FULL,) if wide else (BANNER_TOP, BANNER_BOTTOM)
        for block in blocks:
            for row, colour in zip(block, GRADIENT):
                say(u'  ' + paint(row, '38;2;' + colour))
    say()
    say(paint('  Made By T-D-ORGANIZATION', '1;97'))
    say('  v{0}  |  PyInstaller 2.0 - {1}  |  Windows & Linux'.format(
        VERSION, MAX_PYINSTALLER))
    say(paint('  ' + '-' * 58, '91'))
    say()


def progress(done, total):
    """Draw a progress bar on interactive terminals."""
    if not sys.stdout.isatty() or total == 0:
        return
    filled = 30 * done // total
    bar = '#' * filled + '-' * (30 - filled)
    sys.stdout.write('\r  [{0}] {1}/{2}'.format(paint(bar, '91'), done, total))
    if done == total:
        sys.stdout.write('\n')
    sys.stdout.flush()


# ---------------------------------------------------------------- extractor

class ArchiveError(Exception):
    """Raised when the input is not a readable PyInstaller archive."""
    pass


class CTOCEntry(object):
    """One entry in the CArchive table of contents."""
    def __init__(self, position, csize, usize, flag, typecode, name):
        self.position = position
        self.csize = csize
        self.usize = usize
        self.flag = flag
        self.typecode = typecode
        self.name = name


class PyInstArchive(object):
    """Reader and extractor for a PyInstaller executable."""
    PYINST20_COOKIE_SIZE = 24
    PYINST21_COOKIE_SIZE = 24 + 64
    MAGIC = b'MEI\014\013\012\013\016'

    def __init__(self, path):
        self.filePath = os.path.abspath(path)
        self.pycMagic = EMPTY_MAGIC
        self.barePycList = []
        self.entryPoints = []
        self.failed = 0
        self.pyzSkipped = False
        self.outDir = os.path.join(os.getcwd(), os.path.basename(path) + '_extracted')

    def extract(self):
        """Extract the whole archive into the output directory."""
        with open(self.filePath, 'rb') as self.fPtr:
            self.fPtr.seek(0, os.SEEK_END)
            self.fileSize = self.fPtr.tell()
            self._findCookie()
            self._readCookie()
            self._parseTOC()
            self._extractFiles()

    def _findCookie(self):
        """Search backwards from the end of the file for the magic cookie."""
        chunk = 8192
        end = self.fileSize
        while end >= len(self.MAGIC):
            start = max(0, end - chunk)
            self.fPtr.seek(start)
            offset = self.fPtr.read(end - start).rfind(self.MAGIC)
            if offset != -1:
                self.cookiePos = start + offset
                return
            if start == 0:
                break
            end = start + len(self.MAGIC) - 1
        raise ArchiveError('Cookie not found. This is not a PyInstaller file, '
                           'or it is damaged/modified.')

    def _readCookie(self):
        """Read the Python version and archive layout from the cookie."""
        self.fPtr.seek(self.cookiePos + self.PYINST20_COOKIE_SIZE)
        if b'python' in self.fPtr.read(64).lower():
            fmt, size, label = '!8sIIii64s', self.PYINST21_COOKIE_SIZE, '2.1+'
        else:
            fmt, size, label = '!8siiii', self.PYINST20_COOKIE_SIZE, '2.0'

        self.fPtr.seek(self.cookiePos)
        fields = struct.unpack(fmt, self.fPtr.read(size))
        length, toc, tocLen, pyver = fields[1:5]

        self.pymaj, self.pymin = divmod(pyver, 100 if pyver >= 100 else 10)
        tail = self.fileSize - self.cookiePos - size
        self.overlayPos = self.fileSize - (length + tail)
        self.tocPos = self.overlayPos + toc
        self.tocSize = tocLen

        ok('PyInstaller format : ' + label)
        ok('Python version     : {0}.{1}'.format(self.pymaj, self.pymin))
        ok('Package size       : {0} bytes'.format(length))

    def _parseTOC(self):
        """Load the CArchive table of contents."""
        self.fPtr.seek(self.tocPos)
        self.tocList = []
        parsed = 0
        head = struct.calcsize('!iIIIBc')

        while parsed < self.tocSize:
            (entrySize,) = struct.unpack('!i', self.fPtr.read(4))
            if entrySize < head:
                raise ArchiveError('Table of contents is damaged.')
            pos, csize, usize, flag, typecode, name = struct.unpack(
                '!IIIBc{0}s'.format(entrySize - head),
                self.fPtr.read(entrySize - 4))
            try:
                name = name.decode('utf-8').rstrip('\0')
            except UnicodeDecodeError:
                name = str(uuid4())
                warn('Invalid file name, using ' + name)
            self.tocList.append(CTOCEntry(self.overlayPos + pos, csize, usize,
                                          flag, typecode, name or str(uuid4())))
            parsed += entrySize

        ok('Files in CArchive  : {0}'.format(len(self.tocList)))

    def _safePath(self, base, name):
        """Keep every written file inside base."""
        parts = []
        for part in re.split(r'[\\/]+', name):
            if part in ('', '.'):
                continue
            part = part.replace('..', '__')
            if os.name == 'nt':
                part = re.sub(r'[<>:"|?*\x00-\x1f]', '_', part)
            parts.append(part)
        return os.path.join(base, *(parts or [str(uuid4())]))

    def _unique(self, path):
        """Return a path that does not overwrite an existing file."""
        if not os.path.exists(path):
            return path
        root, ext = os.path.splitext(path)
        return '{0}_{1}{2}'.format(root, uuid4().hex[:8], ext)

    def _makeParent(self, path):
        parent = os.path.dirname(path)
        if not os.path.isdir(parent):
            os.makedirs(parent)

    def _write(self, path, data):
        self._makeParent(path)
        with open(path, 'wb') as f:
            f.write(data)

    def _writePyc(self, path, data):
        """Write a code object as a .pyc file with a suitable header."""
        if (self.pymaj, self.pymin) >= (3, 7):
            header = b'\0' * 12   # bit field + timestamp/hash (PEP 552)
        elif (self.pymaj, self.pymin) >= (3, 3):
            header = b'\0' * 8    # timestamp + size
        else:
            header = b'\0' * 4    # timestamp
        self._write(path, self.pycMagic + header + data)
        if self.pycMagic == EMPTY_MAGIC:
            self.barePycList.append(path)  # magic is filled in later

    def _extractFiles(self):
        """Extract every CArchive entry, then any embedded PYZ archive."""
        info('Extracting to: ' + self.outDir)
        if not os.path.isdir(self.outDir):
            os.makedirs(self.outDir)

        pyzFiles = []
        total = len(self.tocList)
        for number, entry in enumerate(self.tocList, 1):
            progress(number, total)
            # d = dependency, o = runtime option: these are not files
            if entry.typecode in (b'd', b'o'):
                continue
            try:
                self.fPtr.seek(entry.position)
                data = self.fPtr.read(entry.csize)
                if entry.flag == 1:
                    data = zlib.decompress(data)
                    if len(data) != entry.usize:
                        warn('Size mismatch: ' + entry.name)

                isModule = entry.typecode in (b's', b'm', b'M')
                path = self._safePath(self.outDir, entry.name + ('.pyc' if isModule else ''))
                path = self._unique(path)

                if entry.typecode in (b'm', b'M') and data[2:4] == b'\r\n':
                    # PyInstaller < 5.3 stored the pyc header itself
                    if self.pycMagic == EMPTY_MAGIC:
                        self.pycMagic = data[:4]
                    self._write(path, data)
                elif isModule:
                    self._writePyc(path, data)
                    if entry.typecode == b's':
                        self.entryPoints.append(entry.name + '.pyc')
                else:
                    self._write(path, data)
                    if entry.typecode in (b'z', b'Z'):
                        pyzFiles.append(path)
            except (zlib.error, EnvironmentError) as exc:
                self.failed += 1
                say('')
                warn('Failed: {0} ({1})'.format(entry.name, exc))

        for path in pyzFiles:
            try:
                self._extractPyz(path)
            except Exception as exc:
                self.failed += 1
                warn('Could not read PYZ archive: {0}'.format(exc))

        for path in self.barePycList:
            with open(path, 'r+b') as f:
                f.write(self.pycMagic)

    def _extractPyz(self, path):
        """Extract the modules stored in a PYZ archive."""
        dirName = path + '_extracted'
        if not os.path.isdir(dirName):
            os.makedirs(dirName)

        with open(path, 'rb') as f:
            if f.read(4) != b'PYZ\0':
                raise ArchiveError('bad PYZ signature')
            magic = f.read(4)
            if self.pycMagic not in (EMPTY_MAGIC, magic):
                warn('PYZ pyc magic differs from CArchive')
            self.pycMagic = magic

            if (self.pymaj, self.pymin) != tuple(sys.version_info[:2]):
                self.pyzSkipped = True
                warn('PYZ skipped: this program needs Python {0}.{1}, you are using {2}.{3}'
                     .format(self.pymaj, self.pymin, *sys.version_info[:2]))
                return

            (tocPos,) = struct.unpack('!i', f.read(4))
            f.seek(tocPos)
            toc = dict(marshal.load(f))  # list since 3.1, dict before
            ok('Files in PYZ       : {0}'.format(len(toc)))

            for number, (key, value) in enumerate(toc.items(), 1):
                progress(number, len(toc))
                ispkg, pos, length = value
                if isinstance(key, bytes):
                    key = key.decode('utf-8', 'replace')
                name = key.replace('..', '__').replace('.', '/')
                name += '/__init__.pyc' if ispkg == 1 else '.pyc'
                filePath = self._safePath(dirName, name)

                f.seek(pos)
                data = f.read(length)
                try:
                    if length:
                        data = zlib.decompress(data)
                except zlib.error:
                    self.failed += 1
                    self._write(filePath + '.encrypted', data)
                    continue
                self._writePyc(filePath, data)


# ---------------------------------------------------------------- program

def cleanPath(text):
    """Accept paths that were typed, pasted or dragged into any terminal."""
    text = text.strip()
    if text.startswith('& '):          # PowerShell drag and drop
        text = text[2:].strip()
    if len(text) > 1 and text[0] == text[-1] and text[0] in '"\'':
        text = text[1:-1]
    if os.name == 'nt':
        match = re.match(r'^/([a-zA-Z])/(.*)$', text)   # Git Bash: /c/Users/..
        if match:
            text = '{0}:/{1}'.format(match.group(1), match.group(2))
    elif not os.path.exists(text):
        text = text.replace('\\ ', ' ')
    return os.path.expandvars(os.path.expanduser(text))


def decode(path):
    """Extract one executable. Return True on complete success."""
    if not os.path.isfile(path):
        error('File not found: ' + path)
        return False
    info('Processing: ' + path)
    arch = PyInstArchive(path)
    try:
        arch.extract()
    except (ArchiveError, EnvironmentError, struct.error) as exc:
        error(str(exc))
        return False

    say('')
    if arch.pyzSkipped:
        warn('PARTIAL extraction. Run again with Python {0}.{1} to get the PYZ modules.'
             .format(arch.pymaj, arch.pymin))
    elif arch.failed:
        warn('Finished with {0} error(s), see messages above.'.format(arch.failed))
    else:
        ok(paint('Extraction successful!', '1;92'))
    for name in arch.entryPoints:
        if not name.startswith('pyi'):
            ok('Main script (probably): ' + paint(name, '1;93'))
    ok('Output folder: ' + arch.outDir)
    info('Now use a Python decompiler on the .pyc files.')
    return not (arch.failed or arch.pyzSkipped)


def ask(prompt):
    """Read a line of input on both Python 2 and 3."""
    reader = raw_input if sys.version_info[0] == 2 else input  # noqa: F821
    sys.stdout.write(prompt)
    sys.stdout.flush()
    return reader()


def main():
    """Entry point: handle arguments or run the interactive prompt."""
    banner()
    try:
        if len(sys.argv) > 1:
            return 0 if decode(cleanPath(' '.join(sys.argv[1:]))) else 1
        while True:
            text = ask(paint('  Enter .exe file path (q = quit): ', '1;96'))
            if text.strip().lower() in ('q', 'quit', 'exit'):
                return 0
            if text.strip():
                decode(cleanPath(text))
                say('')
    except (KeyboardInterrupt, EOFError):
        say('')
        return 0


if __name__ == '__main__':
    sys.exit(main())
