#!/usr/bin/env python3
"""
Makes the Madinah mushaf page pack (ADR-69) from the King Fahd Complex's own digital copy.

Input: `1441-mushaf-hafs-ai.zip` as https://qurancomplex.gov.sa/files/downloads/1441-mushaf-hafs-ai.zip serves it, whose
SHA-256 the Complex publishes on https://dm.qurancomplex.gov.sa/mushaf-printing. The script refuses any other file.
It holds 604 one-page PDFs (Illustrator files saved as PDF), `NNN___Hafs39__DM.ai`, page 1 to 604.

Output, in the output folder: `pNNN.webp` for each page, `SHA256SUMS`, and `manifest-line.txt`, the line for
`app/src/main/assets/packs/manifest.txt`.

What is done to a page, and nothing else: drawn by poppler's `pdftoppm` at a size that makes the kept part 488 pixels
wide (pages 1 and 2, whose script is set small, 1080); cut to one fixed box for odd pages and one for even pages (the white paper margin outside the frame and the
outer-margin hizb marks is dropped; every mark the page prints is kept, measured over all 604 pages); made black on
white (a pixel lighter than INK_BELOW is white, so the pale green frame and ayah roundels are not kept; the ayah
numbers inside them are); saved as lossless WebP. The founder asked for a pack of 5 to 6 MB (ADR-73); the first pack
was 1080 wide in 16 colours and 57 MB. No pixel of the script or frame is drawn, moved or retouched
by this script. The page's own text is the Complex's, reviewed by its committees (its page, "المراجعة العلمية والشرعية").

Needs: python3 with Pillow (WebP support), poppler's pdftoppm. Usage:

    tools/mushaf/make_pages.py <1441-mushaf-hafs-ai.zip> <output folder> <url prefix>

where <url prefix> is the https folder the pages will be served from, e.g.
https://cdn.jsdelivr.net/gh/senseix21/mumins-day-packs@<commit>/madinah-1441
"""
import hashlib
import io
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
TARGET_WIDTH = 488
# Pages 1 and 2 (al-Fatiha and the opening of al-Baqarah) are set small inside a wide ornament, so they are drawn larger.
OPENING_WIDTH = 1080
# Grey level (0 black, 255 white) below which a pixel is ink. The script is black; the frame's green is lighter.
INK_BELOW = 151


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def page(job):
    """Draws page [number] of [archive] and gives its WebP bytes. One process per page, so pages draw in parallel."""
    archive, number = job
    width = OPENING_WIDTH if number <= 2 else TARGET_WIDTH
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
    reduced = image.point(lambda grey: 0 if grey < INK_BELOW else 255).quantize(2, dither=Image.Dither.NONE)
    buffer = io.BytesIO()
    reduced.save(buffer, "WEBP", lossless=True, quality=100, method=6)
    return number, buffer.getvalue()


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
        for number, webp in pool.imap(page, [(archive, number) for number in range(1, PAGES + 1)]):
            file_name = f"p{number:03d}.webp"
            with open(os.path.join(output, file_name), "wb") as file:
                file.write(webp)
            digest = hashlib.sha256(webp).hexdigest()
            sums.append(f"{digest}  {file_name}")
            fields += [str(len(webp)), digest, f"{prefix}/{file_name}"]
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
