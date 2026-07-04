import argparse
import json
import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence, Set

try:
    import nltk
    from nltk.stem import WordNetLemmatizer
except ModuleNotFoundError:
    nltk = None
    WordNetLemmatizer = None


NEGATION_TERMS = {
    "no",
    "not",
    "never",
    "without",
    "denies",
    "denied",
    "negative",
}

HIGH_RISK_SIGNALS = {
    "chest pain",
    "shortness of breath",
    "difficulty breathing",
    "severe headache",
    "fainting",
    "loss of consciousness",
    "confusion",
    "slurred speech",
    "weakness on one side",
    "seizure",
    "coughing blood",
    "blood in stool",
}

MODERATE_RISK_SIGNALS = {
    "fever",
    "persistent cough",
    "vomiting",
    "diarrhea",
    "abdominal pain",
    "dizziness",
    "dehydration",
    "wheezing",
    "rash",
    "severe fatigue",
}

MILD_RISK_SIGNALS = {
    "headache",
    "cough",
    "sore throat",
    "runny nose",
    "nausea",
    "fatigue",
    "body ache",
    "body aches",
    "back pain",
    "joint pain",
}

SYMPTOM_LEXICON = sorted(
    HIGH_RISK_SIGNALS | MODERATE_RISK_SIGNALS | MILD_RISK_SIGNALS,
    key=lambda value: len(value.split()),
    reverse=True,
)

SEVERITY_TERMS = {
    "high": {"severe", "intense", "unbearable", "crushing", "worst"},
    "moderate": {"persistent", "recurring", "continuous", "frequent"},
}


@dataclass(frozen=True)
class ExtractedSymptom:
    symptom: str
    risk_level: str
    evidence: str
    negated: bool = False


@dataclass
class Assessment:
    text: str
    symptoms: List[ExtractedSymptom] = field(default_factory=list)
    risk_category: str = "Low"
    recommendation: str = "Monitor symptoms and consider routine medical advice if they persist."

    def to_dict(self) -> Dict[str, object]:
        return {
            "input": self.text,
            "risk_category": self.risk_category,
            "recommendation": self.recommendation,
            "symptoms": [
                {
                    "symptom": symptom.symptom,
                    "risk_level": symptom.risk_level,
                    "evidence": symptom.evidence,
                    "negated": symptom.negated,
                }
                for symptom in self.symptoms
            ],
        }


class SymptomExtractor:
    def __init__(self, lexicon: Sequence[str] = SYMPTOM_LEXICON) -> None:
        self.lexicon = list(lexicon)
        self.lemmatizer = WordNetLemmatizer() if WordNetLemmatizer else None

    def assess(self, text: str) -> Assessment:
        normalized_text = self._normalize(text)
        symptoms = self._extract_symptoms(text, normalized_text)
        risk_category = self._assign_risk(symptoms, normalized_text)
        recommendation = self._recommend(risk_category)

        return Assessment(
            text=text,
            symptoms=symptoms,
            risk_category=risk_category,
            recommendation=recommendation,
        )

    def _extract_symptoms(self, original_text: str, normalized_text: str) -> List[ExtractedSymptom]:
        matches: List[ExtractedSymptom] = []
        occupied_spans: List[range] = []

        for symptom in self.lexicon:
            pattern = re.compile(rf"\b{re.escape(symptom)}\b", flags=re.IGNORECASE)
            for match in pattern.finditer(normalized_text):
                span = range(match.start(), match.end())
                if any(self._overlaps(span, existing) for existing in occupied_spans):
                    continue

                evidence = self._evidence_for(original_text, symptom, match.start(), match.end())
                negated = self._is_negated(normalized_text, match.start())
                matches.append(
                    ExtractedSymptom(
                        symptom=symptom,
                        risk_level=self._symptom_risk(symptom),
                        evidence=evidence,
                        negated=negated,
                    )
                )
                occupied_spans.append(span)

        return sorted(matches, key=lambda item: original_text.lower().find(item.symptom.lower()))

    def _assign_risk(self, symptoms: Iterable[ExtractedSymptom], normalized_text: str) -> str:
        active_symptoms = [symptom for symptom in symptoms if not symptom.negated]
        active_names = {symptom.symptom for symptom in active_symptoms}

        if active_names & HIGH_RISK_SIGNALS:
            return "High"

        if len(active_names & MODERATE_RISK_SIGNALS) >= 2:
            return "High"

        if active_names & MODERATE_RISK_SIGNALS:
            return "Moderate"

        if active_names & MILD_RISK_SIGNALS:
            if self._contains_severity(normalized_text, SEVERITY_TERMS["high"]):
                return "Moderate"
            return "Low"

        return "Low"

    def _symptom_risk(self, symptom: str) -> str:
        if symptom in HIGH_RISK_SIGNALS:
            return "High"
        if symptom in MODERATE_RISK_SIGNALS:
            return "Moderate"
        return "Low"

    def _recommend(self, risk_category: str) -> str:
        if risk_category == "High":
            return "Seek urgent medical evaluation, especially if symptoms are sudden, severe, or worsening."
        if risk_category == "Moderate":
            return "Schedule a clinical consultation soon and monitor for escalation."
        return "Monitor symptoms and consider routine medical advice if they persist."

    def _normalize(self, text: str) -> str:
        tokens = self._tokenize(text.lower())
        lemmas = []
        for token in tokens:
            if re.fullmatch(r"[a-z]+", token):
                lemmas.append(self._lemmatize(token))
            else:
                lemmas.append(token)
        return " ".join(lemmas)

    def _tokenize(self, text: str) -> List[str]:
        if nltk is None:
            return re.findall(r"[a-zA-Z]+|[0-9]+|[^\w\s]", text)

        try:
            return nltk.word_tokenize(text)
        except LookupError:
            return re.findall(r"[a-zA-Z]+|[0-9]+|[^\w\s]", text)

    def _lemmatize(self, token: str) -> str:
        if self.lemmatizer is None:
            return token

        try:
            return self.lemmatizer.lemmatize(token)
        except LookupError:
            return token

    def _is_negated(self, text: str, match_start: int) -> bool:
        before = text[max(0, match_start - 45) : match_start]
        tokens = before.split()
        return any(token.strip(".,;:") in NEGATION_TERMS for token in tokens[-5:])

    def _contains_severity(self, text: str, severity_terms: Set[str]) -> bool:
        return any(re.search(rf"\b{re.escape(term)}\b", text) for term in severity_terms)

    def _evidence_for(self, original_text: str, symptom: str, start: int, end: int) -> str:
        sentence_pattern = re.compile(r"[^.!?]*\b" + re.escape(symptom) + r"\b[^.!?]*[.!?]?", re.IGNORECASE)
        sentence_match = sentence_pattern.search(original_text)
        if sentence_match:
            return sentence_match.group(0).strip()

        return original_text[max(0, start - 35) : end + 35].strip()

    def _overlaps(self, current: range, existing: range) -> bool:
        return current.start < existing.stop and existing.start < current.stop


def assess_texts(texts: Sequence[str]) -> List[Dict[str, object]]:
    extractor = SymptomExtractor()
    return [extractor.assess(text).to_dict() for text in texts if text.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract medical symptoms and assign risk categories.")
    parser.add_argument("text", nargs="*", help="Free-text medical complaint.")
    parser.add_argument("--file", help="Path to a text file with one medical input per line.")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output.")
    args = parser.parse_args()

    inputs: List[str] = []
    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            inputs.extend(line.strip() for line in handle if line.strip())
    if args.text:
        inputs.append(" ".join(args.text))

    if not inputs:
        parser.error("Provide text directly or use --file.")

    indent = 2 if args.pretty else None
    print(json.dumps(assess_texts(inputs), indent=indent))


if __name__ == "__main__":
    main()
