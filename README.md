\# Skill Signal Board



A resume ranker that shows the evidence behind each skill.



!\[Skill Signal Board](screenshot.png)



\## Features

\- Ranks PDF or TXT resumes against a job description

\- Marks each skill as \*\*Proven\*\*, \*\*Claimed\*\* or \*\*Missing\*\*, with the resume line as evidence

\- \*\*Priority Mode:\*\* must-have skills count 3 times as much and re-rank candidates live

\- Interview questions for claimed skills

\- Recognizes some other names, such as ML and sklearn

\- Keyword-stuffing warning, blind mode and CSV report



\## How scoring works

Score = 60% skill evidence + 40% TF-IDF text similarity.

Proven earns a full point, Claimed half, Missing zero.



\## Tools

Python, spaCy, scikit-learn, Flask, pypdf, HTML, CSS, JavaScript



\## Run it (Windows)

```powershell

python -m venv venv

.\\venv\\Scripts\\Activate.ps1

pip install -r requirements.txt

python app.py

```

Open http://127.0.0.1:5000



\## Testing

`python test\_accuracy.py` passes 10/10 starter lines. The rules were adjusted using these lines, so this is not a real accuracy figure.



\## Limitations

\- "Proven" means the resume describes using a skill. It does not verify the claim.

\- Only skills in a fixed list are detected.

\- Scanned PDFs cannot be read.

\- Blind mode does not remove names from evidence lines.

\- This is a prototype. A human should make the hiring decision.

