from ranker import check_skill

# (section, resume line, skill, correct answer decided by a human)
CASES = [
    ("skills", "Python, SQL, Git", "python", "claimed"),
    ("projects", "Built a Flask web app for students.", "flask", "proven"),
    ("projects", "Trained an ML model to detect spam.", "machine learning", "proven"),
    ("education", "Studied deep learning basics.", "deep learning", "claimed"),
    ("projects", "Developed a portfolio site using HTML.", "html", "proven"),
    ("summary", "Interested in computer vision.", "computer vision", "claimed"),
    ("projects", "Built a calculator in Java.", "javascript", "missing"),
    ("projects", "Wrote SQL queries for a library system.", "sql", "proven"),
    ("experience", "Responsible for Docker deployments.", "docker", "proven"),
    ("summary", "I have never used Django.", "django", "missing"),
]

correct = 0
for section, line, skill, expected in CASES:
    got, _ = check_skill(skill, [(section, line)])
    if got == expected:
        correct += 1
    else:
        print(f"WRONG: '{line}' -> expected {expected}, got {got}")

print(f"\nAccuracy: {correct}/{len(CASES)}")