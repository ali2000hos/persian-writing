#!/usr/bin/env python3
"""update_toc.py — fill a Word file's table of contents with LibreOffice and save a PDF.

Word builds the contents list when the file opens; LibreOffice's --convert-to does not, so a PDF
made that way shows only the placeholder. This opens the .docx in a hidden LibreOffice, updates
every index and exports the PDF. The .docx itself is not changed: deliver the original, not a copy
re-saved by LibreOffice.

Usage:  python3 update_toc.py report.docx [report.pdf]
Needs LibreOffice and its Python bridge (`import uno`; Debian/Ubuntu: python3-uno).
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time


def export_pdf(source, target, timeout=120):
    import uno
    from com.sun.star.beans import PropertyValue

    def prop(name, value):
        p = PropertyValue()
        p.Name, p.Value = name, value
        return p

    office = shutil.which('soffice') or shutil.which('libreoffice')
    if not office:
        raise RuntimeError('LibreOffice (soffice) not found')
    profile = tempfile.mkdtemp(prefix='update_toc_')
    pipe = 'update_toc_%d' % os.getpid()
    proc = subprocess.Popen(
        [office, '--headless', '--norestore', '--nologo',
         '-env:UserInstallation=' + uno.systemPathToFileUrl(profile),
         '--accept=pipe,name=%s;urp;' % pipe],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext(
            'com.sun.star.bridge.UnoUrlResolver', local)
        deadline = time.time() + timeout
        while True:
            try:
                ctx = resolver.resolve('uno:pipe,name=%s;urp;StarOffice.ComponentContext' % pipe)
                break
            except Exception:
                if proc.poll() is not None and proc.returncode != 0 or time.time() > deadline:
                    raise RuntimeError('LibreOffice did not start')
                time.sleep(0.3)
        desktop = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
        doc = desktop.loadComponentFromURL(
            uno.systemPathToFileUrl(os.path.abspath(source)), '_blank', 0, (prop('Hidden', True),))
        try:
            indexes = doc.getDocumentIndexes()
            for _ in range(2):          # the filled list can push the body down: update twice
                for i in range(indexes.getCount()):
                    indexes.getByIndex(i).update()
            count = indexes.getCount()
            doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(target)),
                           (prop('FilterName', 'writer_pdf_Export'),))
        finally:
            doc.close(True)
        try:
            desktop.terminate()
        except Exception:
            pass                        # the bridge closes as the office exits
        return count
    finally:
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(profile, ignore_errors=True)


def main():
    # Windows consoles and pipes often default to cp1252, which has no Persian.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 2
    source = sys.argv[1]
    target = sys.argv[2] if len(sys.argv) == 3 else os.path.splitext(source)[0] + '.pdf'
    try:
        count = export_pdf(source, target)
    except ImportError:
        print('ERROR  no LibreOffice Python bridge (install python3-uno), or open the file in Word')
        return 1
    except RuntimeError as exc:
        print('ERROR  %s' % exc)
        return 1
    print('%d table(s) of contents updated; wrote %s' % (count, target))
    return 0


if __name__ == '__main__':
    sys.exit(main())
