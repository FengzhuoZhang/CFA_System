# CFA study website

Run from the project root:

```sh
python3 website/server.py
```

Before starting, put the site password in `website/data/.site_password` (one
line), or set the `CFA_SITE_PASSWORD` environment variable. The local password
file is ignored by Git so a public source repository does not reveal it.
Open `http://127.0.0.1:8000` after starting the server. It listens on this
computer only by default. To use another port, pass `--port 8080`.

The site has these work areas:

- **Notes:** each of the five note books reads as one continuous page, with the
  source PDFs' bullet nesting restored. The left contents panel lists the
  first-level topic titles and scrolls to each topic in that page. Tables,
  formulas, and diagrams are rendered in the browser.
- **Tests:** six question banks, retaining their learning-module sections and
  shared case material. A multiple-choice answer with a reliable source key is
  graded as soon as it is submitted, then the correct answer and solution are
  shown. Written responses and uncertain-key questions are saved and can show
  the source solution without automatic grading.
- **2022-2025 mock, 2026 mock, and PZ exams:** separate pages retain each
  source's exam and section structure. Questions show their paired source answer
  after a response. A/B/C questions with an explicit source key are graded
  automatically; written responses can be marked correct or incorrect after
  reviewing the answer.
- **Wrong questions:** incorrect answers from every question bank appear in one
  set until you remove them. Exam mode retakes the full set with answers hidden
  until each submission. Written responses must be self graded before moving to
  the next question. Answer history is available in the site.

Answers and the wrong-question set are saved in
`website/data/progress.sqlite3`. The browser login uses a server-side session
cookie; the session signing key is stored in `website/data/.session_secret`.
Both files are excluded from Git. Keep a backup of the SQLite file if you want
to move your progress to another computer.

The website content is generated from the proofread LaTeX files in
`extracted_files`. The PDF bullet geometry is saved in
`website/data/note_bullets.json`, because most original bullets are vector
circles rather than LaTeX `\item` commands. To rebuild the bullet map after
changing the source PDFs or LaTeX, use the Python environment from
`extraction_codes/requirements.txt` and run
`python3 extraction_codes/pdf/extract_note_bullets.py`. Its coverage report is
`extraction_codes/qa/note_bullets_report.json`.

To regenerate the website content, run:

```sh
python3 website/build_notes.py
python3 website/build_questions.py
python3 website/build_exam_questions.py
```

Those commands require Pandoc. Serving the already generated site requires
only Python 3.12 or newer. The generated content uses native browser MathML
and does not depend on a CDN.

`build_exam_questions.py` reads the paired per-question records in
`extraction_codes/qa/*_items.json`. Exam titles in the website use the
original question PDF filenames, without the `.pdf` extension. Run the matching
scripts in `extraction_codes/pdf` after changing the mock or PZ source PDFs.
Then rebuild the exam website data and restart the server. Source scans and
proofreading records remain in `original_files` and `extraction_codes`.

The note hierarchy validation is recorded in `website/note_hierarchy_qa.md`.

Run `python3 website/qa_questions.py` after rebuilding to check question order,
sections, vignettes, answer keys, and tables. The results and coverage counts
are recorded in `website/question_qa.md`. Restart the server to load newly
generated content.
