Project A: Smart Screenshot Organizer

Student and project

Student: Arkan idrish bhai vohra

Enrollment id: 2024015046

Project type: Desktop automation

Purpose and expected result:-

The program watches a selected screenshots folder, reads text visible in each new screenshot, and uses that text to suggest a meaningful filename and category. It should show the proposed change or use a preview mode so a user can correct OCR mistakes before files are moved or renamed.

Main features:-

1. Monitor a selected folder for new image files.
2. Wait until a screenshot file is fully written before reading it.
3. Use OCR text and simple rules to suggest a category and filename.
4. Move or rename files only according to the user's selected mode.
5. Keep a log and use a safe fallback name when no useful text is found.

Other Features:

1. Preview Mode – Show suggested filenames and categories before making changes.
2. Manual Correction – Allow users to correct OCR mistakes and edit filenames.
3. Auto Rename – Rename screenshots automatically when enabled by the user.
4. Auto Move – Move screenshots into their respective category folders.
5. Activity Log – Maintain a record of renamed and moved screenshots.
6. Safe Fallback Naming – Generate a default filename when no useful text is detected.
7. Duplicate Detection – Identify duplicate screenshot files.
8. Error Handling – Handle unreadable images and OCR errors safely.
9. User Control – Allow users to select preview mode or automatic mode.
10. Organized Storage – Keep screenshots arranged in separate folders according to categories.

References:

1. Python Documentation – Python Official Documentation⁠�
2. Pytesseract (OCR Library) – Pytesseract Documentation⁠�
3. Tesseract OCR – Tesseract Official GitHub⁠�
4. Watchdog Library – Watchdog Documentation⁠�
5. Pillow (Image Processing) – Pillow Documentation⁠�
6. OS Module – Python OS Documentation⁠�
7. Shutil Module – Python Shutil Documentation⁠�