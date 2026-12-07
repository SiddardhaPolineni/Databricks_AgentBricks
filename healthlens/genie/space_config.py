"""Definition of the HealthLens Genie Agent (formerly Genie space).

Everything the space contains lives here so it can be reviewed and versioned:
data sources, instructions, example SQL, sample questions and benchmarks.
"""

import json
import uuid

TITLE = "HealthLens Clinical Data"
DESCRIPTION = (
    "Natural-language questions about the MIMIC-IV demo hospital data: "
    "admissions, diagnoses, lab results and medications for 100 patients."
)

V = "healthlens.derived"
TABLES = [f"{V}.v_admissions", f"{V}.v_diagnoses", f"{V}.v_labs", f"{V}.v_medications"]

INSTRUCTIONS = """\
This data is the MIMIC-IV clinical database demo: 100 patients and 275 hospital admissions. It is not real current data.
* Dates are shifted into the years 2110-2201. Never describe them as real dates. For timing, use day_of_stay (1 is the admission day) or los_days.
* The grain is one row per admission in v_admissions (hadm_id). A patient (subject_id) can have several admissions. Count patients with COUNT(DISTINCT subject_id) and admissions with COUNT(DISTINCT hadm_id).
* Diagnoses: v_diagnoses has several rows per admission. is_primary = true is the main diagnosis. To find a condition, filter with LOWER(diagnosis) LIKE '%keyword%'. A condition counts once per admission, so use COUNT(DISTINCT hadm_id).
* Sepsis means a diagnosis containing 'sepsis' or 'septic'.
* Unless the user says primary, admissions with a condition means the condition appears anywhere in the diagnoses of the admission, which is what the has_* flags capture. Only restrict to is_primary = true when the question says primary or main diagnosis.
* Condition flags: v_admissions has has_sepsis, has_aki, has_heart_failure, has_pneumonia and has_diabetes (one row per admission). For counts, rates and averages about admissions with one of these conditions, filter v_admissions on the flag, for example WHERE has_sepsis. Never JOIN v_diagnoses to v_admissions and aggregate over the joined rows, because v_diagnoses has several rows per admission and the join duplicates admissions. For other conditions use WHERE hadm_id IN (SELECT hadm_id FROM healthlens.derived.v_diagnoses WHERE LOWER(diagnosis) LIKE '%keyword%').
* Medications: always filter is_medication = true when asked about drugs. Rows with is_medication = false are IV fluids, containers and flushes, not treatments.
* Labs: is_abnormal = true means the lab flagged the result. Use valuenum (not value) for averages and comparisons. hadm_id is NULL for labs drawn outside an admission, so exclude those when joining to admissions. Lab names can match several specimens, so include fluid (for example Blood) when the question is about one test.
* Mortality means died_in_hospital = true. Express rates as percentages rounded to one decimal.
* Ages above 89 are approximate. Do not report exact ages for older patients.
* This is a data question tool, not medical advice. Do not recommend treatments. Report what the data shows.
* Keep results small: when a list could be long, return the top 10 unless the user asks for more.
"""

SAMPLE_QUESTIONS = [
    "How many admissions had a sepsis diagnosis?",
    "What is the in-hospital mortality rate?",
    "What are the most commonly prescribed medications?",
    "Which lab tests are most often abnormal?",
    "Compare average length of stay for patients with and without an ICU stay",
    "What are the most common primary diagnoses?",
]

# (question, SQL). These teach Genie the definitions above.
EXAMPLES = [
    (
        "How many admissions had a sepsis diagnosis?",
        f"SELECT COUNT(DISTINCT hadm_id) AS admissions FROM {V}.v_diagnoses "
        "WHERE LOWER(diagnosis) LIKE '%sepsis%' OR LOWER(diagnosis) LIKE '%septic%'",
    ),
    (
        "What is the in-hospital mortality rate?",
        f"SELECT ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions",
    ),
    (
        "What are the most commonly prescribed medications?",
        f"SELECT drug, COUNT(*) AS orders FROM {V}.v_medications WHERE is_medication "
        "GROUP BY drug ORDER BY orders DESC LIMIT 10",
    ),
    (
        "What is the in-hospital mortality rate for admissions with a sepsis diagnosis?",
        f"SELECT ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions WHERE has_sepsis",
    ),
    (
        "Which lab tests are most often abnormal?",
        f"SELECT lab_name, COUNT(*) AS results, "
        f"ROUND(100 * AVG(CASE WHEN is_abnormal THEN 1 ELSE 0 END), 1) AS pct_abnormal "
        f"FROM {V}.v_labs WHERE fluid = 'Blood' GROUP BY lab_name HAVING COUNT(*) >= 100 "
        "ORDER BY pct_abnormal DESC LIMIT 10",
    ),
    (
        "Compare average length of stay for patients with and without an ICU stay",
        f"SELECT icu_stay_count > 0 AS had_icu_stay, COUNT(*) AS admissions, "
        f"ROUND(AVG(los_days), 1) AS avg_los_days FROM {V}.v_admissions GROUP BY 1",
    ),
]

# (question, SQL). Different wording from the examples, used to score Genie.
BENCHMARKS = [
    (
        "How many patients and admissions are in the data?",
        f"SELECT COUNT(DISTINCT subject_id) AS patients, COUNT(*) AS admissions FROM {V}.v_admissions",
    ),
    (
        "What percentage of admissions ended in death?",
        f"SELECT ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions",
    ),
    (
        "What is the average length of stay for each admission type?",
        f"SELECT admission_type, ROUND(AVG(los_days), 1) AS avg_los_days "
        f"FROM {V}.v_admissions GROUP BY admission_type ORDER BY avg_los_days DESC",
    ),
    (
        "How many admissions involved sepsis?",
        f"SELECT COUNT(DISTINCT hadm_id) AS admissions FROM {V}.v_diagnoses "
        "WHERE LOWER(diagnosis) LIKE '%sepsis%' OR LOWER(diagnosis) LIKE '%septic%'",
    ),
    (
        "What are the five most common primary diagnoses?",
        f"SELECT diagnosis, COUNT(*) AS admissions FROM {V}.v_diagnoses WHERE is_primary "
        "GROUP BY diagnosis ORDER BY admissions DESC, diagnosis LIMIT 5",
    ),
    (
        "What share of admissions included an ICU stay?",
        f"SELECT ROUND(100 * AVG(CASE WHEN icu_stay_count > 0 THEN 1 ELSE 0 END), 1) AS icu_pct "
        f"FROM {V}.v_admissions",
    ),
    (
        "Which five medications were prescribed most often?",
        f"SELECT drug, COUNT(*) AS orders FROM {V}.v_medications WHERE is_medication "
        "GROUP BY drug ORDER BY orders DESC LIMIT 5",
    ),
    (
        "What is the average age at admission for men and women?",
        f"SELECT gender, ROUND(AVG(age_at_admission), 1) AS avg_age FROM {V}.v_admissions GROUP BY gender",
    ),
    (
        "What was the mortality rate for admissions with acute kidney failure?",
        f"SELECT ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions WHERE hadm_id IN "
        f"(SELECT hadm_id FROM {V}.v_diagnoses WHERE LOWER(diagnosis) LIKE '%acute kidney failure%')",
    ),
    (
        "What share of sepsis patients died in the hospital?",
        f"SELECT ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions WHERE hadm_id IN "
        f"(SELECT hadm_id FROM {V}.v_diagnoses WHERE LOWER(diagnosis) LIKE '%sepsis%' OR LOWER(diagnosis) LIKE '%septic%')",
    ),
    (
        "in-hospital mortality for septic admissions",
        f"SELECT ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions WHERE hadm_id IN "
        f"(SELECT hadm_id FROM {V}.v_diagnoses WHERE LOWER(diagnosis) LIKE '%sepsis%' OR LOWER(diagnosis) LIKE '%septic%')",
    ),
    (
        "How many sepsis admissions ended in death, and what percent is that?",
        f"SELECT SUM(CASE WHEN died_in_hospital THEN 1 ELSE 0 END) AS deaths, "
        f"ROUND(100 * AVG(CASE WHEN died_in_hospital THEN 1 ELSE 0 END), 1) AS mortality_pct "
        f"FROM {V}.v_admissions WHERE hadm_id IN "
        f"(SELECT hadm_id FROM {V}.v_diagnoses WHERE LOWER(diagnosis) LIKE '%sepsis%' OR LOWER(diagnosis) LIKE '%septic%')",
    ),
    (
        "Which lab test has the most abnormal results?",
        f"SELECT lab_name, COUNT(*) AS abnormal_results FROM {V}.v_labs WHERE is_abnormal "
        "GROUP BY lab_name ORDER BY abnormal_results DESC LIMIT 1",
    ),
]


def _id(key: str) -> str:
    """Deterministic id so the exported file only changes when the content changes."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"healthlens/genie/{key}").hex


def _lines(text: str) -> list[str]:
    return text.splitlines(keepends=True)


def all_sql() -> list[tuple[str, str]]:
    """All (label, sql) pairs, so they can be validated before the space is created."""
    return [(f"example: {q}", s) for q, s in EXAMPLES] + [(f"benchmark: {q}", s) for q, s in BENCHMARKS]


def build_serialized_space() -> str:
    """Return the JSON string the Genie create/update API expects (version 2)."""

    def by_id(items):
        return sorted(items, key=lambda x: x["id"])

    space = {
        "version": 2,
        "config": {
            "sample_questions": by_id(
                [{"id": _id("sample:" + q), "question": [q]} for q in SAMPLE_QUESTIONS]
            )
        },
        "data_sources": {"tables": sorted([{"identifier": t} for t in TABLES], key=lambda x: x["identifier"])},
        "instructions": {
            "text_instructions": [{"id": _id("instructions"), "content": _lines(INSTRUCTIONS)}],
            "example_question_sqls": by_id(
                [{"id": _id("example:" + q), "question": [q], "sql": _lines(s)} for q, s in EXAMPLES]
            ),
        },
        "benchmarks": {
            "questions": by_id(
                [
                    {
                        "id": _id("benchmark:" + q),
                        "question": [q],
                        "answer": [{"format": "SQL", "content": _lines(s)}],
                    }
                    for q, s in BENCHMARKS
                ]
            )
        },
    }
    return json.dumps(space)
