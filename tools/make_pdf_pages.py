#!/usr/bin/env python3
"""
Makes the Madinah mushaf page pack (ADR-69) from the King Fahd Complex's own digital copy.

Input: `1441-mushaf-hafs-ai.zip` as https://qurancomplex.gov.sa/files/downloads/1441-mushaf-hafs-ai.zip serves it, whose
SHA-256 the Complex publishes on https://dm.qurancomplex.gov.sa/mushaf-printing. The script refuses any other file.
It holds 604 one-page PDFs (Illustrator files saved as PDF), `NNN___Hafs39__DM.ai`, page 1 to 604.

Output, in the output folder: `pNNN.pdf` for each page, `SHA256SUMS`, and `manifest-line.txt`, the line for
`app/src/main/assets/packs/manifest.txt`.

What is done to a page, and nothing else: drawn by poppler's `pdftoppm` at a size that makes the kept part 1440 pixels
wide; cut to one fixed box for odd pages and one for even pages (the white paper margin outside the frame and the
outer-margin hizb marks is dropped; every mark the page prints is kept, measured over all 604 pages); made black on
white (a pixel lighter than INK_BELOW is white, so the pale green frame and ayah roundels are not kept; the ayah
numbers inside them are); coded as lossless JBIG2 by `jbig2 -p` (generic region coding: every pixel is kept; the
symbol mode, which may put one shape in place of a similar one, is never used); wrapped as a one-page PDF, which
Android draws with its own PdfRenderer. No pixel of the script is drawn, moved or retouched by this script. The page's
own text is the Complex's, reviewed by its committees (its page, "المراجعة العلمية والشرعية"). Earlier packs: 16 colours
at 1080 wide as WebP, 57 MB (ADR-69); 488 wide black and white, 6 MB, too coarse to read (ADR-73).

Needs: python3 with Pillow, poppler's pdftoppm, jbig2enc's `jbig2`. Usage:

    tools/mushaf/make_pages.py <1441-mushaf-hafs-ai.zip> <output folder> <url prefix>

where <url prefix> is the https folder the pages will be served from, e.g.
https://cdn.jsdelivr.net/gh/senseix21/mumins-day-packs@<commit>/madinah-1441
"""
import hashlib
import multiprocessing
import os
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image

SOURCE_SHA256 = "c2fa8d93a7c4f689b58eb32756e1ae56cd1b7ce4826f63e09723be8b092224fb"
PAGES = 604
PACK_LINE_HEAD = "mushaf-madinah-1441|mushaf-pages|مصحف المدينة النبوية · Madinah Mushaf (KFGQPC 1441)"

# The page as pdftoppm draws it at 382 pixels wide (its size in points, 382.677 x 547.086), and the box kept on it. The
# boxes hold every non-white pixel of every page of their parity, with 2 pixels to spare (measured 2026-12-04 over all
# 604 pages: odd 21,28..357,516; even 25,28..361,513), and are the same size, so a turn of the page does not move it.
BASE_WIDTH = 382
BOX_WIDTH, BOX_HEIGHT = 340, 492
BOX_LEFT = {1: 19, 0: 23}
BOX_TOP = 26
TARGET_WIDTH = 1440
# Grey level (0 black, 255 white) below which a pixel is ink. The script is black; the frame's green is lighter.
INK_BELOW = 151


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def page(job):
    """Draws page [number] of [archive] and gives its PDF bytes. One process per page, so pages draw in parallel."""
    archive, number = job
    width = TARGET_WIDTH
    scale = width / BOX_WIDTH
    with zipfile.ZipFile(archive) as zipped, tempfile.TemporaryDirectory() as work:
        source = os.path.join(work, "page.pdf")
        with open(source, "wb") as file:
            file.write(zipped.read(f"1441-mushaf-hafs-ai/{number:03d}___Hafs39__DM.ai"))
        # Drawn exactly at the kept box: -x/-y/-W/-H cut in output pixels of a page drawn BASE_WIDTH * scale wide.
        full_width = round(BASE_WIDTH * scale)
        left = round(BOX_LEFT[number % 2] * scale)
        top = round(BOX_TOP * scale)
        height = round(BOX_HEIGHT * scale)
        out = os.path.join(work, "page")
        subprocess.run(
            ["pdftoppm", "-png", "-singlefile", "-scale-to-x", str(full_width), "-scale-to-y", "-1",
             "-x", str(left), "-y", str(top), "-W", str(width), "-H", str(height), source, out],
            check=True,
        )
        image = Image.open(out + ".png").convert("L")
        if image.size != (width, height):
            raise SystemExit(f"page {number}: drawn {image.size}, expected {(width, height)}")
        bits = os.path.join(work, "page.pbm")
        image.point(lambda grey: 0 if grey < INK_BELOW else 255).convert("1").save(bits)
        coded = subprocess.run(["jbig2", "-p", bits], check=True, capture_output=True).stdout
    return number, one_page_pdf(coded, width, height)


def one_page_pdf(coded, width, height):
    """A PDF 1.4 file of one page, [width] x [height] points, whose whole content is the JBIG2 image [coded]."""
    draw = b"q %d 0 0 %d 0 0 cm /I Do Q" % (width, height)
    objects = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Count 1/Kids[3 0 R]>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Resources<</XObject<</I 4 0 R>>>>/Contents 5 0 R>>" % (width, height),
        b"<</Type/XObject/Subtype/Image/Width %d/Height %d/ColorSpace/DeviceGray/BitsPerComponent 1/Filter/JBIG2Decode/Length %d>>stream\n"
        % (width, height, len(coded)) + coded + b"\nendstream",
        b"<</Length %d>>stream\n" % len(draw) + draw + b"\nendstream",
    ]
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for index, body in enumerate(objects):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % (index + 1) + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for offset in offsets:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    archive, output, prefix = sys.argv[1], sys.argv[2], sys.argv[3].rstrip("/")
    if not prefix.startswith("https://"):
        raise SystemExit("the url prefix must be https")
    actual = sha256_of(archive)
    if actual != SOURCE_SHA256:
        raise SystemExit(f"{archive} is not the Complex's file: SHA-256 {actual}, expected {SOURCE_SHA256}")
    os.makedirs(output, exist_ok=True)
    fields = [PACK_LINE_HEAD]
    sums = []
    with multiprocessing.Pool() as pool:
        for number, pdf in pool.imap(page, [(archive, number) for number in range(1, PAGES + 1)]):
            file_name = f"p{number:03d}.pdf"
            with open(os.path.join(output, file_name), "wb") as file:
                file.write(pdf)
            digest = hashlib.sha256(pdf).hexdigest()
            sums.append(f"{digest}  {file_name}")
            fields += [str(len(pdf)), digest, f"{prefix}/{file_name}"]
            if number % 50 == 0:
                print(f"{number} pages", file=sys.stderr)
    with open(os.path.join(output, "SHA256SUMS"), "w", encoding="utf-8") as file:
        file.write("\n".join(sums) + "\n")
    with open(os.path.join(output, "manifest-line.txt"), "w", encoding="utf-8") as file:
        file.write("|".join(fields) + "\n")
    total = sum(int(fields[i]) for i in range(1, len(fields), 3))
    print(f"{PAGES} pages, {total} bytes", file=sys.stderr)


if __name__ == "__main__":
    main()
