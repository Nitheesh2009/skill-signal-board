import tempfile
from pathlib import Path

from flask import Flask, render_template, request

from ranker import extract_text, rank_resumes

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit
ALLOWED = {".pdf", ".txt"}


@app.route("/", methods=["GET", "POST"])
def index():
    results, errors, job = [], [], ""

    if request.method == "POST":
        job = request.form.get("job", "").strip()
        resumes = {}

        for number, file in enumerate(request.files.getlist("resumes"), start=1):
            if not file.filename:
                continue

            suffix = Path(file.filename).suffix.lower()
            if suffix not in ALLOWED:
                errors.append(f"{file.filename}: only PDF or TXT is allowed.")
                continue

            # The temporary folder is deleted automatically after reading
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / f"resume{suffix}"
                file.save(path)
                try:
                    text = extract_text(path)
                except Exception:
                    errors.append(f"{file.filename}: could not read this file.")
                    continue

            if not text.strip():
                errors.append(f"{file.filename}: no text found (it may be a scanned image).")
                continue

            name = file.filename
            if name in resumes:
                name = f"{name} ({number})"
            resumes[name] = text

        if not job:
            errors.append("Enter a job description.")
        elif not resumes:
            errors.append("Upload at least one readable resume.")
        else:
            try:
                results = rank_resumes(job, resumes)
            except ValueError:
                errors.append("Add more detail to the job description.")

    return render_template("index.html", results=results, errors=errors, job=job)


if __name__ == "__main__":
    app.run(debug=True)