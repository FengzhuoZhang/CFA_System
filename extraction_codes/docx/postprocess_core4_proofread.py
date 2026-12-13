"""Correct three currency-hedging answer tables after the Core 4 DOCX extraction.

The original Pandoc table cells arrive out of order. Each replacement is scoped
to a unique question label and its following section so repeated solution
numbers elsewhere in the document cannot be changed.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / 'extracted_files' / 'Core 4 Derivatives and Risk Management 题目.tex'

CORRECTIONS = [
    (
        r'\subsection{Question 14}\label{question-14-2}',
        14,
        r'\textbf{Choices:} Passive hedging; discretionary hedging; active currency management.',
        r'''\textbf{Answer: Active currency management.} Active currency management is the most appropriate currency management strategy because with this approach, the portfolio manager is supposed to take currency risks and manage them for profit with the primary goal of adding alpha to the portfolio through successful trading. This primary goal differs from the discretionary hedging approach in which the manager's primary duty is to protect the portfolio from currency risk and secondarily seek alpha within limited bounds. While the difference between active currency management and discretionary hedging is one of emphasis more than degree, the bounded discretion that Bhatt has granted Darden (plus or minus 25\% from the neutral position) strongly suggests that Darden is expected to take currency risk and seek alpha with priority over portfolio protection from currency risk.''',
    ),
    (
        r'\subsection{Question 16}\label{question-16-2}',
        16,
        r'\textbf{Choices:} Passive hedging; discretionary hedging; active currency management; currency overlay.',
        r'''\textbf{Answer: Discretionary hedging.}
\begin{enumerate}
\item The portfolio is said to be in its flat natural neutral position because Lee does not have market conviction, which is consistent with a discretionary hedging approach.
\item The currency hedge ratio requirement reflects some discretion with actual portfolio currency risk exposures allowed to vary from the neutral position within a 3\% band.
\end{enumerate}''',
    ),
    (
        r'\subsection{Question 32}\label{question-32}',
        32,
        r'\textbf{Choices:} Static forward; static futures; dynamic forward; dynamic futures.',
        r'''\textbf{Answer: Dynamic Forward.}

\textbf{Static vs. Dynamic Justifications:}
\begin{enumerate}
\item Both Rivera and Delgado are risk averse.
\item The portfolio's IPS requires monthly rebalancing.
\end{enumerate}

\textbf{Forward vs. Futures Justifications:}
\begin{enumerate}
\item A forward contract is less expensive.
\item A forward contract has greater liquidity.
\end{enumerate}''',
    ),
]


def replace_one_table(text: str, replacement: str) -> str:
    patched, count = re.subn(
        r'\\begin\{longtable\}.*?\\end\{longtable\}',
        lambda _: replacement,
        text,
        count=1,
        flags=re.DOTALL,
    )
    if count != 1:
        raise ValueError('Expected exactly one table')
    return patched


def correct(text: str) -> str:
    for marker, question_no, choices, answer in CORRECTIONS:
        if text.count(marker) != 1:
            raise ValueError(f'Expected one question marker: {marker}')
        start = text.index(marker)
        end = text.find(r'\hypertarget{question-', start + len(marker))
        if end < 0:
            end = len(text)
        section = text[start:end]
        solution = rf'\textbf{{Solution {question_no}}}'
        if section.count(solution) != 1:
            raise ValueError(f'Expected one solution marker in question {question_no}')
        before, after = section.split(solution, 1)
        if before.count(r'\begin{longtable}') != 1 or after.count(r'\begin{longtable}') != 1:
            raise ValueError(f'Expected one question and one answer table in question {question_no}')
        before = replace_one_table(before, choices)
        after = replace_one_table(after, answer)
        text = text[:start] + before + solution + after + text[end:]
    exhibit = r'\textbf{Exhibit 1: Selected PSÔL Option Prices (all prices in US dollars)}'
    if text.count(exhibit) != 1:
        raise ValueError('Expected one PSÔL option-price exhibit')
    start = text.index(exhibit)
    end = text.find(r'\hypertarget{question-', start + len(exhibit))
    if end < 0:
        end = len(text)
    section = text[start:end]
    old_header = (r'\textbf{Exercise Price} & \textbf{Market Call} \textbf{Price} & '
                  r'\textbf{Market Put} \textbf{Price} & \textbf{Implied Call} '
                  r'\textbf{Volatility} & \textbf{Implied Put} \textbf{Volatility}\tabularnewline')
    new_header = (r'\textbf{Exercise Price} & \textbf{Market Call Price} & '
                  r'\textbf{Market Put Price} & \textbf{Implied Call Volatility} & '
                  r'\textbf{Implied Put Volatility}\tabularnewline')
    if section.count(old_header) != 1:
        raise ValueError('Expected one option-price header')
    section = section.replace(old_header, new_header, 1)
    for old, new in [('p{0.22000\\textwidth}', 'p{0.22\\textwidth}'),
                     ('p{0.17600\\textwidth}', 'p{0.176\\textwidth}')]:
        if section.count(old) != 1:
            raise ValueError(f'Expected one table width: {old}')
        section = section.replace(old, new, 1)
    text = text[:start] + section + text[end:]
    return text


if __name__ == '__main__':
    TEX.write_text(correct(TEX.read_text()))
    print('Corrected Core 4 answer tables for questions 14, 16, and 32')
