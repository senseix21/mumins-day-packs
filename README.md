# mumins-day-packs: `warsh-1442-pdf/`

Files the Mu'mins DAY app downloads when a user taps "Download", fetched through jsDelivr pinned to this commit and used
only if each file's SHA-256 matches the app's own pack manifest. This commit holds one pack and nothing else, because
jsDelivr refuses every file of a commit whose files total more than 50 MB.

## The Madinah Mushaf, riwayah Warsh, page by page

604 one-page PDFs, `p001.pdf` to `p604.pdf`, and `SHA256SUMS`.

**Source.** The King Fahd Glorious Quran Printing Complex (مجمع الملك فهد لطباعة المصحف الشريف), Madinah: its free
digital copy of the Madinah Mushaf, riwayah Warsh, as Illustrator files, `1442-ai-warsh.zip`.

- The Complex's site no longer serves this file (checked 2026-12-05). The bytes used are the Internet Archive's capture
  of the Complex's own URL: <https://web.archive.org/web/20220211170728id_/https://dm.qurancomplex.gov.sa/Download/1442-ai-warsh.zip>
- SHA-256 of that capture: `2a0c65131dac5a922502fb4740034fb4ffc57792a0b6e5c1cc34c5a3339dd5d7`. This is the hash of the capture; the Complex published no hash for this file that
  we found.
- Usage rights: the Complex's page "حقوق الاستخدام", one page for all its digital mushafs, archived at
  <https://web.archive.org/web/20251209054713/https://dm.qurancomplex.gov.sa/rights/>. It grants free use in personal
  and institutional work, websites and computer programs, inside and outside the Kingdom (our reading; the Arabic is
  quoted whole in this repository's `main` branch README).

**What was done to the pages, and nothing else.** Each page was drawn by poppler's `pdftoppm`, cut to one fixed box
that drops only white paper margin, made black on white (the pale frame and ayah roundels are not kept; the script, its
marks and the ayah numbers are), coded as lossless JBIG2 (generic coding only, every pixel kept) and wrapped as a
one-page PDF, 1440 pixels wide. No letter was drawn, moved or retouched. The script is
`tools/mushaf/make_pages.py` in the app's repository.
