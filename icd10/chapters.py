"""ICD-10-CM chapter ranges (2025 tabular index)."""

# (start_code, end_code, chapter_number, title) — ordered, compared alphabetically
# on the 3-character category (e.g. "E11" from "E11.9").
CHAPTER_RANGES = [
    ("A00", "B99", 1, "Certain infectious and parasitic diseases"),
    ("C00", "D49", 2, "Neoplasms"),
    ("D50", "D89", 3, "Diseases of the blood and blood-forming organs and certain disorders involving the immune mechanism"),
    ("E00", "E89", 4, "Endocrine, nutritional and metabolic diseases"),
    ("F01", "F99", 5, "Mental, Behavioral and Neurodevelopmental disorders"),
    ("G00", "G99", 6, "Diseases of the nervous system"),
    ("H00", "H59", 7, "Diseases of the eye and adnexa"),
    ("H60", "H95", 8, "Diseases of the ear and mastoid process"),
    ("I00", "I99", 9, "Diseases of the circulatory system"),
    ("J00", "J99", 10, "Diseases of the respiratory system"),
    ("K00", "K95", 11, "Diseases of the digestive system"),
    ("L00", "L99", 12, "Diseases of the skin and subcutaneous tissue"),
    ("M00", "M99", 13, "Diseases of the musculoskeletal system and connective tissue"),
    ("N00", "N99", 14, "Diseases of the genitourinary system"),
    ("O00", "O9A", 15, "Pregnancy, childbirth and the puerperium"),
    ("P00", "P96", 16, "Certain conditions originating in the perinatal period"),
    ("Q00", "Q99", 17, "Congenital malformations, deformations and chromosomal abnormalities"),
    ("R00", "R99", 18, "Symptoms, signs and abnormal clinical findings, not elsewhere classified"),
    ("S00", "T88", 19, "Injury, poisoning and certain other consequences of external causes"),
    ("V00", "Y99", 20, "External causes of morbidity"),
    ("Z00", "Z99", 21, "Factors influencing health status and contact with health services"),
]


def chapter_for_code(code: str):
    category = code.split(".")[0].upper()
    for start, end, number, title in CHAPTER_RANGES:
        if start <= category <= end:
            return {"number": number, "title": title}
    return None
