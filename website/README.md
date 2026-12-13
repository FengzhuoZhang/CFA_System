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

The site has three work areas:

- **Notes:** all five note books, organized by chapter and original PDF page;
  the left contents panel jumps to a selected page. Tables, formulas, and
  diagrams are rendered in the browser.
- **Tests:** six question banks, retaining their learning-module sections and
  shared case material. A multiple-choice answer with a reliable source key is
  graded as soon as it is submitted, then the correct answer and solution are
  shown. Written responses and uncertain-key questions are saved and can show
  the source solution without automatic grading.
- **Wrong questions:** every incorrectly answered graded question remains in
  the set until you remove it. The exam mode retakes the full set with answers
  hidden until each submission. Answer history is available in the site.

Answers and the wrong-question set are saved in
`website/data/progress.sqlite3`. The browser login uses a server-side session
cookie; the session signing key is stored in `website/data/.session_secret`.
Both files are excluded from Git. Keep a backup of the SQLite file if you want
to move your progress to another computer.

The website content is generated from the proofread LaTeX files in
`extracted_files`. To regenerate it after editing those files, run:

```sh
python3 website/build_notes.py
python3 website/build_questions.py
```

Those commands require Pandoc. Serving the already generated site requires
only Python 3.12 or newer. The generated content uses native browser MathML
and does not depend on a CDN.

Run `python3 website/qa_questions.py` after rebuilding to check question order,
sections, vignettes, answer keys, and tables. The results and coverage counts
are recorded in `website/question_qa.md`. Restart the server to load newly
generated content.
