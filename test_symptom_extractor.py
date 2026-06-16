import unittest

from symptom_extractor import SymptomExtractor


class SymptomExtractorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.extractor = SymptomExtractor()

    def test_high_risk_red_flag_symptom(self) -> None:
        assessment = self.extractor.assess("Patient reports chest pain and shortness of breath.")

        self.assertEqual(assessment.risk_category, "High")
        self.assertIn("chest pain", {symptom.symptom for symptom in assessment.symptoms})

    def test_negated_high_risk_symptom_does_not_raise_risk(self) -> None:
        assessment = self.extractor.assess("I have a headache but no chest pain.")

        self.assertEqual(assessment.risk_category, "Low")
        chest_pain = next(symptom for symptom in assessment.symptoms if symptom.symptom == "chest pain")
        self.assertTrue(chest_pain.negated)

    def test_multiple_moderate_symptoms_raise_to_high(self) -> None:
        assessment = self.extractor.assess("Severe abdominal pain with vomiting and dizziness.")

        self.assertEqual(assessment.risk_category, "High")

    def test_sentence_evidence_is_readable(self) -> None:
        assessment = self.extractor.assess("Patient has fever and cough. No chest pain.")
        fever = next(symptom for symptom in assessment.symptoms if symptom.symptom == "fever")

        self.assertEqual(fever.evidence, "Patient has fever and cough.")


if __name__ == "__main__":
    unittest.main()
