from symptom_extractor import SymptomExtractor


def print_assessment(text: str) -> None:
    extractor = SymptomExtractor()
    assessment = extractor.assess(text)

    print(f"Input: {assessment.text}")
    print(f"Risk Category: {assessment.risk_category}")
    print(f"Recommendation: {assessment.recommendation}")
    print("Extracted Symptoms:")

    if not assessment.symptoms:
        print("  - No known symptoms detected")
        return

    for symptom in assessment.symptoms:
        status = "negated" if symptom.negated else "active"
        print(f"  - {symptom.symptom} ({symptom.risk_level}, {status})")


if __name__ == "__main__":
    sample_text = (
        "Patient reports fever, persistent cough, fatigue, and mild shortness of breath "
        "for three days. No chest pain."
    )
    print_assessment(sample_text)
