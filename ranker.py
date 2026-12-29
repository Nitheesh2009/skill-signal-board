import re
import unicodedata
import spacy
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

nlp = spacy.load("en_core_web_sm")

SKILLS = [
    "python", "java", "c++", "javascript", "html", "css", "sql",
    "flask", "django", "react", "git", "docker",
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "keras", "scikit-learn", "pandas", "numpy",
]

PROOF_HEADINGS = {
    "experience", "work experience", "projects", "academic projects",
    "internship", "internships",
}
OTHER_HEADINGS = {
    "skills", "technical skills", "education", "certifications",
    "summary", "objective", "achievements", "hobbies",
}
ACTIONS = re.compile(
    r"\b(built|developed|created|designed|implemented|trained|deployed|used|"
    r"automated|analy[sz]ed|wrote|maintained|managed|optimi[sz]ed|responsible for)\b",
    re.IGNORECASE,
)
POINTS = {"proven": 1.0, "claimed": 0.5, "missing": 0.0}


def extract_text(path):
    """Read text from a PDF or TXT file."""
    if str(path).lower().endswith(".pdf"):
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    with open(path, encoding="utf-8", errors="ignore") as file:
        return file.read()


def clean(text):
    """Keep meaningful words in their base form."""
    doc = nlp(text.lower())
    return " ".join(t.lemma_ for t in doc if t.is_alpha and not t.is_stop)

ALIASES = {
    "machine learning": ["ml"],
    "scikit-learn": ["sklearn", "scikit learn"],
    "javascript": ["js"],
    "nlp": ["natural language processing"],
    "sql": ["mysql", "postgresql", "sqlite"],
}


def has_skill(skill, text):
    """Check the skill name and its other common names."""
    text = text.lower()
    for name in [skill] + ALIASES.get(skill, []):
        pattern = rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9+#])"
        if re.search(pattern, text):
            return True
    return False


def find_skills(text):
    return {skill for skill in SKILLS if has_skill(skill, text)}


def hide_contacts(line):
    """Remove emails, links and phone numbers from evidence lines."""
    line = re.sub(r"\S+@\S+", "[hidden]", line)
    line = re.sub(r"(https?://|www\.|linkedin\.com|github\.com)\S*", "[hidden]", line)
    return re.sub(r"\+?\d[\d\s-]{8,}\d", "[hidden]", line)

def split_lines(text):
    """Return (section, sentence) pairs."""
    text = unicodedata.normalize("NFKC", text)  # splits joined letters like "fl"
    section = ""
    pairs = []
    for line in text.splitlines():
        heading = line.split(":")[0].strip().lower()
        if heading in PROOF_HEADINGS | OTHER_HEADINGS:
            section = heading
        for sentence in re.split(r"(?<=[.!?])\s+", line.strip()):
            if sentence:
                pairs.append((section, sentence))
    return pairs


NEGATED = re.compile(
    r"\b(never (used|worked|learn\w*)|no experience (in|with)|"
    r"(have not|haven['’]t) (used|worked|learn\w*)|not familiar with)\b"
    r".*?(?=\bbut\b|[.;]|$)",
    re.IGNORECASE,
)


def check_skill(skill, pairs):
    """Proven needs an action word outside the skills list."""
    status, evidence = "missing", ""
    for section, sentence in pairs:
        usable = NEGATED.sub("", sentence)  # ignore "never used ..." parts
        if not has_skill(skill, usable):
            continue
        in_skill_list = section in {"skills", "technical skills"}
        if not in_skill_list and ACTIONS.search(usable):
            return "proven", hide_contacts(sentence)
        if status == "missing":
            status, evidence = "claimed", hide_contacts(sentence)
    return status, evidence
def find_stuffing(text, limit=8):
    """Return skills repeated suspiciously often."""
    text = unicodedata.normalize("NFKC", text).lower()
    warnings = []
    for skill in SKILLS:
        pattern = rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9+#])"
        count = len(re.findall(pattern, text))
        if count > limit:
            warnings.append(f"'{skill}' appears {count} times")
    return warnings


def rank_resumes(job_description, resumes):
    """resumes is a dictionary: {name: resume text}"""
    documents = [clean(job_description)] + [clean(t) for t in resumes.values()]
    vectors = TfidfVectorizer().fit_transform(documents)
    similarities = cosine_similarity(vectors[0], vectors[1:])[0]

    required = sorted(find_skills(job_description))
    results = []

    for (name, text), similarity in zip(resumes.items(), similarities):
        pairs = split_lines(text)
        signals = []
        for skill in required:
            status, evidence = check_skill(skill, pairs)
            signals.append({"skill": skill, "status": status, "evidence": evidence})

        if required:
            skill_score = sum(POINTS[s["status"]] for s in signals) / len(required)
            score = 0.6 * skill_score + 0.4 * similarity
        else:
            score = similarity

        results.append({
            "name": name,
            "score": round(float(score) * 100, 1),
            "signals": signals,
            "warnings": find_stuffing(text),
            "matched": [s["skill"] for s in signals if s["status"] != "missing"],
            "missing": [s["skill"] for s in signals if s["status"] == "missing"],
        })

    return sorted(results, key=lambda r: r["score"], reverse=True)


if __name__ == "__main__":
    job = "We need a Python developer with Flask, SQL and machine learning skills."
    sample = {
        "Asha": "Built a Flask web app in Python with SQL. Studied machine learning.",
        "Ravi": "Designed websites using HTML, CSS and JavaScript.",
    }
    for result in rank_resumes(job, sample):
        print(result["name"], result["score"])
        for signal in result["signals"]:
            print("  ", signal["skill"], "->", signal["status"])
