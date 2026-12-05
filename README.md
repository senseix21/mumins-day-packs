# mumins-day-packs

Files the Mu'mins DAY app downloads when a user taps "Download". The app fetches them through jsDelivr, pinned to one
commit of this repository, and uses a file only if its SHA-256 matches the one listed in the app's own pack manifest.
Nothing here is code, and nothing is changed after it is published: a new version is a new commit and a new manifest line.

## `madinah-1441/`: the Madinah Mushaf, page by page

604 page images, `p001.webp` to `p604.webp`, and `SHA256SUMS`.

**Source.** The King Fahd Glorious Quran Printing Complex (مجمع الملك فهد لطباعة المصحف الشريف), Madinah: its free
digital copy of the Madinah Mushaf, riwayah Hafs, 1441 AH edition, in the hand of Uthman Taha.

- Page: <https://dm.qurancomplex.gov.sa/mushaf-printing>, read 2026-12-04.
- File: <https://qurancomplex.gov.sa/files/downloads/1441-mushaf-hafs-ai.zip>, 443,825,492 bytes, fetched 2026-12-04.
- SHA-256 of that file: `c2fa8d93a7c4f689b58eb32756e1ae56cd1b7ce4826f63e09723be8b092224fb`, equal to the one the
  Complex publishes on its page (`C2FA8D93A7C4F689B58EB32756E1AE56CD1B7CE4826F63E09723BE8B092224FB`).

**Permission.** The Complex's page, section "حقوق الاستخدام" (usage rights), quoted exactly:

> بناء على موافقة معالي وزير الشؤون الإسلامية والدعوة والإرشاد، المشرف العام على مجمع الملك فهد لطباعة المصحف الشريف،
> يتشرف المجمع بإتاحة نسخة رقمية كاملة من مصحف المدينة النبوية المطبوع في المجمع، وذلك بالصيغ التالية:
> رسم المتجهات Illustrator
> ويمكن استخدام النسخة المذكورة مجانا في المجالات الشخصية والأعمال الفردية كافة، وأعمال الجهات الحكومية والجهات
> والمؤسسات الخاصة والأهلية، وأعمال الطباعة الورقية، والنشر المكتبي والإعلامي، ومواقع الإنترنت والبرامج الحاسوبية
> وغيرها، وذلك داخل المملكة العربية السعودية وخارجها.
> والمجمع ليس مسؤولا عن الأخطاء الفنية، أو البرمجية التي تحدث من استخدام النسخة المذكورة.

In English (our reading, not the Complex's words): the copy may be used free of charge in all personal and individual
work, by government bodies and private and civil institutions, in paper printing, desktop and media publishing,
websites, computer programs and the like, inside and outside Saudi Arabia; the Complex is not responsible for technical
or software errors arising from its use.

The same page notes that printing mushafs inside the Kingdom, and importing them for commercial sale, is governed by
royal orders 136/8 (1/2/1406 AH) and 9/ب/46356 (28/9/1424 AH). These files are page images for an app, not printed
copies.

**What was done to the pages, and nothing else.** Each one-page PDF in the Complex's archive was drawn by poppler's
`pdftoppm` (24.02.0) so that the kept part is 1080 pixels wide; cut to one fixed box for odd pages and one for even
pages, which drops only the white paper margin (every mark the page prints, including the outer-margin hizb marks, is
inside the box, measured over all 604 pages); its colours reduced to 16 without dithering; saved as lossless WebP
(Pillow 13.0.0). No letter, mark or ornament was drawn, moved or retouched. The script is
[`tools/make_pages.py`](tools/make_pages.py), a copy of `tools/mushaf/make_pages.py` in the app's repository; it refuses
any input other than the file above, and running it again gives the same bytes.

The text is the Complex's, reviewed by its scientific committees page by page against the printed mushaf (its page,
"المراجعة العلمية والشرعية"). If you find any fault in a page, compare it with the Complex's own file first, and tell us.

## `madinah-1441-small/`: the same mushaf in black and white, about 6 MB

604 page images, `p001.webp` to `p604.webp`, and `SHA256SUMS`: 5,847,136 bytes in all, made 2026-12-04 for people on
slow or metered connections. Same source file, same permission and same fixed boxes as `madinah-1441/` above.

**What was done to the pages, and nothing else.** Each page was drawn by `pdftoppm` so that the kept part is 488 pixels
wide (pages 1 and 2, whose script is set small inside a wide ornament, 1080); every pixel darker than grey level 151
became black and every other pixel white; saved as lossless WebP. This keeps the script, its marks and the ayah
numbers, and drops what the print has in pale green: the page frame and the roundels around the ayah numbers. No
letter or mark was drawn, moved or retouched. The script is [`tools/make_small_pages.py`](tools/make_small_pages.py),
a copy of `tools/mushaf/make_pages.py` in the app's repository; it refuses any input other than the Complex's file.

These pages proved too coarse to read from and the app no longer lists them (2026-12-05); use `madinah-1441-pdf/`.

## `madinah-1441-pdf/`: the same mushaf, sharp, black and white, about 11 MB

604 one-page PDF files, `p001.pdf` to `p604.pdf`, and `SHA256SUMS`: 11,455,437 bytes in all, made 2026-12-05. Same
source file, same permission and same fixed boxes as `madinah-1441/` above.

**What was done to the pages, and nothing else.** Each page was drawn by `pdftoppm` so that the kept part is 1440
pixels wide; every pixel darker than grey level 151 became black and every other pixel white; the picture was coded as
lossless JBIG2 by jbig2enc 0.29 (`jbig2 -p`, generic coding, which keeps every pixel; the symbol mode, which can put
one shape in place of a similar one, is not used) and wrapped as a one-page PDF. This keeps the script, its marks and
the ayah numbers, and drops what the print has in pale green: the page frame and the roundels around the ayah
numbers. No letter or mark was drawn, moved or retouched. The script is
[`tools/make_pdf_pages.py`](tools/make_pdf_pages.py), a copy of `tools/mushaf/make_pages.py` in the app's repository;
it refuses any input other than the Complex's file.
