"""Visually proofread two previously missed PZ source tables."""

from __future__ import annotations

import json
from pathlib import Path


OUTPUT = Path(__file__).with_name("pz_remaining_small_root2.json")


def main() -> None:
    data = {
        "purpose": "Line-by-line source comparison of Asset allocation p2 and CME-Core p29",
        "reviewed_pages": [
            {"file_contains": "Asset allocation", "pages": [2]},
            {"file_contains": "CME-Core", "pages": [29]},
        ],
        "tables": [], "false_positives": [],
        "regions": [
            {"file_contains": "Asset allocation", "page": 2,
             "top_y": .747, "bottom_y": .138,
             "rows": [
                 ["Exhibit 1 Case Study of Jane Lennon", ""],
                 ["Name", "Jane Lennon"],
                 ["Occupation and Family Structure", "• She is the morning news anchor for a national broadcasting company, where she has worked for the past 20 years."],
                 ["", "• She is 56 years of age, divorced, and the sole supporter of her two children, Everett, aged 18, and Marshall, aged 14."],
                 ["", "• Marshall suffers from severe medical and developmental issues."],
                 ["Current and Expected Future Employment Income", "• She currently earns $1 million per year as a broadcaster."],
                 ["", "• She plans on retiring in four years. With typical raises in her industry, she estimates that the present value of her pre-retirement income is $4.5 million."],
                 ["Financial Assets and Liabilities", "• She has an investment portfolio worth $8 million, which consists of 30% equities and the remainder in fixed-income securities. She also owns $1 million in shares of the broadcasting company she works for, but she is restricted from selling them for two more years."],
                 ["", "• Her primary residence carries no mortgage and was recently valued at $2 million. She also owns a vacation property worth $3 million, with an outstanding mortgage of $1 million."],
                 ["", "• Her defined-contribution pension plan has vested and is valued at $2.5 million."],
                 ["Aspirational Goals and Extended Liabilities", "• Everett is just beginning university and plans to pursue a medical degree. Lennon plans on paying for his entire education and living expenses as well as providing some assistance in funding his future practice. She believes that these goals will be covered with $1.5 million in present value terms."],
                 ["", "• She has begun the process of setting up a special needs trust to provide lifetime benefits for Marshall that will not interfere with the government benefits that he is eligible to receive. It will be funded with $2 million within the year."],
                 ["", "• She recently received an honorary doctorate from her alma mater and has started the process of endowing a chair in its communications department. She anticipates that the funding will be made available to the university in two years; it has a present value of $1.75 million."],
                 ["", "• The present value of future consumption is estimated to be $9 million."],
             ]},
            {"file_contains": "CME-Core", "page": 29,
             "top_y": .875, "bottom_y": .79,
             "rows": [
                 ["Current industrial sector capitalization rate (\"cap\" rate)", "5.7%"],
                 ["Expected cap rate at the end of the period", "5.5%"],
                 ["NOI growth rate (real)", "1%"],
                 ["Inflation expectation", "1.5%"],
             ]},
        ],
    }
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"{OUTPUT.name}: 2 regions, 18 source rows")


if __name__ == "__main__":
    main()
