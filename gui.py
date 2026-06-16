import tkinter as tk
from tkinter import ttk

from symptom_extractor import SymptomExtractor


class SymptomExtractionGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.extractor = SymptomExtractor()

        root.title("Medical Symptom Extraction System")
        root.geometry("900x620")
        root.minsize(760, 520)

        self._configure_styles()
        self._build_layout()

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f7f9fb")
        style.configure("Header.TLabel", background="#f7f9fb", foreground="#14324a", font=("Segoe UI", 18, "bold"))
        style.configure("Body.TLabel", background="#f7f9fb", foreground="#2f3f4f", font=("Segoe UI", 10))
        style.configure("Risk.TLabel", background="#ffffff", foreground="#14324a", font=("Segoe UI", 14, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build_layout(self) -> None:
        shell = ttk.Frame(self.root, padding=20)
        shell.pack(fill=tk.BOTH, expand=True)

        ttk.Label(shell, text="Medical Symptom Extraction System", style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(
            shell,
            text="Enter unstructured patient complaints to extract symptoms and estimate preliminary risk.",
            style="Body.TLabel",
        ).pack(anchor=tk.W, pady=(4, 16))

        ttk.Label(shell, text="Medical Input", style="Body.TLabel").pack(anchor=tk.W)

        self.input_text = tk.Text(shell, height=7, wrap=tk.WORD, font=("Segoe UI", 11), relief=tk.SOLID, borderwidth=1)
        self.input_text.pack(fill=tk.X, pady=(6, 10))
        self.input_text.insert(
            "1.0",
            "Patient reports fever, persistent cough, fatigue, and mild shortness of breath for three days. No chest pain.",
        )

        button_row = ttk.Frame(shell)
        button_row.pack(fill=tk.X, pady=(0, 16))

        ttk.Button(button_row, text="Analyze", style="Accent.TButton", command=self.analyze).pack(side=tk.LEFT)
        ttk.Button(button_row, text="Clear", command=self.clear).pack(side=tk.LEFT, padx=(8, 0))

        result_frame = ttk.Frame(shell)
        result_frame.pack(fill=tk.BOTH, expand=True)

        self.risk_label = ttk.Label(result_frame, text="Risk Category: Not analyzed", style="Risk.TLabel", padding=12)
        self.risk_label.pack(fill=tk.X)

        columns = ("symptom", "risk", "status", "evidence")
        self.symptom_table = ttk.Treeview(result_frame, columns=columns, show="headings", height=9)
        self.symptom_table.heading("symptom", text="Symptom")
        self.symptom_table.heading("risk", text="Risk")
        self.symptom_table.heading("status", text="Status")
        self.symptom_table.heading("evidence", text="Evidence")
        self.symptom_table.column("symptom", width=180, minwidth=120)
        self.symptom_table.column("risk", width=90, minwidth=70)
        self.symptom_table.column("status", width=90, minwidth=70)
        self.symptom_table.column("evidence", width=480, minwidth=250)
        self.symptom_table.pack(fill=tk.BOTH, expand=True, pady=(12, 12))

        ttk.Label(result_frame, text="Recommendation", style="Body.TLabel").pack(anchor=tk.W)
        self.recommendation = tk.Text(
            result_frame,
            height=3,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            relief=tk.SOLID,
            borderwidth=1,
            state=tk.DISABLED,
        )
        self.recommendation.pack(fill=tk.X, pady=(6, 0))

    def analyze(self) -> None:
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            self.risk_label.configure(text="Risk Category: No input provided")
            self._set_recommendation("Enter a medical complaint to analyze.")
            self._clear_table()
            return

        assessment = self.extractor.assess(text)
        self.risk_label.configure(text=f"Risk Category: {assessment.risk_category}")
        self._set_recommendation(assessment.recommendation)
        self._clear_table()

        if not assessment.symptoms:
            self.symptom_table.insert("", tk.END, values=("No known symptoms detected", "-", "-", "-"))
            return

        for symptom in assessment.symptoms:
            status = "Negated" if symptom.negated else "Active"
            self.symptom_table.insert("", tk.END, values=(symptom.symptom, symptom.risk_level, status, symptom.evidence))

    def clear(self) -> None:
        self.input_text.delete("1.0", tk.END)
        self.risk_label.configure(text="Risk Category: Not analyzed")
        self._set_recommendation("")
        self._clear_table()

    def _set_recommendation(self, text: str) -> None:
        self.recommendation.configure(state=tk.NORMAL)
        self.recommendation.delete("1.0", tk.END)
        self.recommendation.insert("1.0", text)
        self.recommendation.configure(state=tk.DISABLED)

    def _clear_table(self) -> None:
        for item in self.symptom_table.get_children():
            self.symptom_table.delete(item)


def main() -> None:
    root = tk.Tk()
    app = SymptomExtractionGUI(root)
    app.analyze()
    root.mainloop()


if __name__ == "__main__":
    main()
