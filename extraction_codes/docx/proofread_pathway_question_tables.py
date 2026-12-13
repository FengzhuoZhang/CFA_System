from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'extracted_files' / 'Pathway-Portfolio Management 题库.tex'
text = path.read_text()

def replace_question_table(anchor: str, solution: str, replacement: str) -> None:
    global text
    a = text.index(anchor)
    b = text.index(solution, a)
    start = text.index(r'\begin{longtable}', a)
    end = text.index(r'\end{longtable}', start) + len(r'\end{longtable}')
    assert end < b, anchor
    text = text[:start] + replacement + text[end:]

replace_question_table(
    r'\textbf{Determine} which trades are \emph{most likely} to exhibit the greatest execution risk and market impact.',
    r'\textbf{Solution 13}',
    r'\textbf{Choices:} For execution risk and market impact, select one trade from ABC, DEF, or XYZ for each.',
)
replace_question_table(
    r'\subsection{Question 21}\label{question-21-3}',
    r'\textbf{Solution 21}',
    r'\textbf{Choices:} Pre-Trade; Intraday; Post-Trade; Price Target.',
)
replace_question_table(
    r'\subsection{Question 24}\label{question-24-2}',
    r'\textbf{Solution 24}',
    r'\textbf{Choices:} POV; VWAP; TWAP.',
)
replace_question_table(
    r'\subsection{Question 25}\label{question-25-2}',
    r'\textbf{Solution 25}',
    r'\textbf{For each comment, mark Correct or Incorrect and justify the choice.}',
)
replace_question_table(
    r'\subsection{Question 1}\label{question-1-7}',
    r'\textbf{Solution 1}',
    r'\textbf{Choices:} Cash; Fixed Income; Public Equity; Private Equity; Real Assets.',
)
replace_question_table(
    r'\subsection{Question 3}\label{question-3-7}',
    r'\textbf{Solution 3}',
    r'\textbf{For each statement, mark Correct or Incorrect and justify the choice.}',
)
replace_question_table(
    r'\subsection{Question 12}\label{question-12-7}',
    r'\textbf{Solution 12}',
    r'\textbf{Choices:} Cash Market; Derivatives Market.',
)

path.write_text(text)
print('Proofread seven Pathway question-bank response tables')
