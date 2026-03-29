import re

class AccountHolderNameExtractor:
    LABELS = [
        "account holder name", "name :", "customer name", "account name", "a/c name"
    ]
    EXCLUDE_WORDS = [
        "bank", "branch", "ifsc", "account", "statement", "india", "tamil", "nadu", "road", "street"
    ]

    def __init__(self, first_page_text):
        self.text = first_page_text
        self.lines = [line.strip() for line in first_page_text.splitlines() if line.strip()]
        self.lines_lower = [line.lower() for line in self.lines]

    def extract(self):
        # Strategy 1: Label-based
        name, score = self._label_based()
        if name:
            return name, score
        # Strategy 2: Positional
        name, score = self._positional()
        if name:
            return name, score
        # Strategy 3: Regex fallback
        name, score = self._regex_fallback()
        if name:
            return name, score
        return None, 0

    def _label_based(self):
        for idx, line in enumerate(self.lines_lower):
            for label in self.LABELS:
                if label in line:
                    # Extract after label
                    parts = self.lines[idx].split(":", 1)
                    if len(parts) > 1:
                        candidate = parts[1].strip()
                    else:
                        candidate = self.lines[idx][self.lines[idx].lower().find(label) + len(label):].strip()
                    if self._is_valid_name(candidate):
                        return candidate, 0.95
        return None, 0

    def _positional(self):
        for line in self.lines[:10]:
            if len(line) > 3 and self._is_title_or_upper(line):
                if not any(ex in line.lower() for ex in self.EXCLUDE_WORDS):
                    if self._is_valid_name(line):
                        return line, 0.7
        return None, 0

    def _regex_fallback(self):
        for line in self.lines[:15]:
            m = re.findall(r'([A-Z][A-Z ]{2,})', line)
            for candidate in m:
                candidate = candidate.strip()
                if self._is_valid_name(candidate):
                    return candidate, 0.5
        return None, 0

    def _is_title_or_upper(self, line):
        return line.isupper() or line.istitle()

    def _is_valid_name(self, name):
        if not name or len(name.split()) < 2:
            return False
        name_l = name.lower()
        if any(ex in name_l for ex in self.EXCLUDE_WORDS):
            return False
        if not re.match(r'^[A-Za-z .,&\-]+$', name):
            return False
        return True
