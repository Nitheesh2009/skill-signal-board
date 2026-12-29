\# Skill Signal Board



An AI resume ranker that shows the evidence behind each skill.



\## Features

\- Ranks multiple PDF or TXT resumes against a job description

\- Marks each required skill as \*\*Proven\*\*, \*\*Claimed\*\* or \*\*Missing\*\*

\- Tap a skill to see the resume line behind it

\- Blind mode hides file names on screen

\- Warns about possible keyword stuffing

\- Downloads a CSV report



\## How scoring works

Score = 60% skill evidence + 40% TF-IDF text similarity.



\- Proven (skill in a sentence with an action word, such as "built"): full point

\- Claimed (skill only mentioned): half point

\- Missing: zero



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



\## Limitations

\- "Proven" means the resume describes using the skill. It does not verify the claim.

\- Only skills in a fixed list are detected.

\- Scanned (image) PDFs cannot be read.

\- Blind mode does not remove names from evidence lines.

\- This is a prototype. A human should make the hiring decision.

