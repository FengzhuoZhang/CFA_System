"""Final formatting pass used for the DOCX question-bank conversions."""

import re


def postprocess(text: str) -> str:
    text = text.replace(
        r'\usepackage{longtable,booktabs}',
        r'\usepackage[margin=0.8in]{geometry}' + '\n'
        + r'\usepackage{longtable,booktabs,array}' + '\n'
        + r'\setlength{\tabcolsep}{3pt}',
    )

    def fixed_width_columns(match: re.Match) -> str:
        count = len(match.group(1))
        column = (
            r'>{\raggedright\arraybackslash}p{'
            + f'{0.88 / count:.5f}'
            + r'\textwidth}'
        )
        return r'\begin{longtable}[]{@{}*{' + str(count) + '}{' + column + r'}@{}}'

    text = re.sub(
        r'\\begin\{longtable\}\[\]\{@\{\}([lcr]+)@\{\}\}',
        fixed_width_columns,
        text,
    )
    return re.sub(r'([A-Za-z]+)-\n\n([a-z]+)', r'\1\2', text)
