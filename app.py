from flask import Flask, request, render_template, send_file
import os
from werkzeug.utils import secure_filename

from utils.parser import parse_xpdl
from utils.add_time import addActivityTime
from utils.cycle_time import calculateCT
from utils.exporters import export_csv, export_excel

UPLOAD_FOLDER = "static/results"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/process", methods=["POST"])
def process():
    if "file" not in request.files:
        return "No file uploaded"

    file = request.files["file"]

    if file.filename == "":
        return "No selected file"

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    # Parse Results
    counts, details = parse_xpdl(filepath)

    # Add Activity Time
    modified_path = filepath.replace(".xpdl", "_withTime.xpdl")
    task_count = addActivityTime(filepath, modified_path)

    # Cycle Time
    ct_data = calculateCT(modified_path)

    # CSV / Excel export
    csv_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{filename}_results.csv")
    excel_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{filename}_results.xlsx")

    export_csv({filename: counts}, csv_path)
    export_excel({filename: counts}, excel_path)

    return render_template(
        "results.html",
        filename=filename,
        counts=counts,
        task_count=task_count,
        ct=ct_data,
        csv_path=csv_path,
        excel_path=excel_path,
        modified=modified_path
    )


@app.route("/download/<path:file>")
def download(file):
    return send_file(file, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
