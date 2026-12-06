from werkzeug.exceptions import RequestEntityTooLarge
from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
from pathlib import Path
from werkzeug.utils import secure_filename
import uuid
from cleaner import clean_dataframe
from io import BytesIO

from database import initialize_db, save_analysis, get_history, get_analysis_by_id, get_dashboard_stats

# Import our validation functions
from validator import analyze_dataframe




# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")

)

initialize_db()


@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(error):
    return jsonify({
        "error": "File is too large. Maximum allowed size is 10 MB."
    }), 413

# Upload configuration
UPLOAD_FOLDER = BASE_DIR / "uploads"

UPLOAD_FOLDER.mkdir(exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"csv", "xlsx"}


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    stats = get_dashboard_stats()

    return render_template(
        "index.html",
        stats=stats
    )

# --------------------------------------------------
# CHECK FILE EXTENSION
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )








# --------------------------------------------------
# UPLOAD AND ANALYZE DATASET
# --------------------------------------------------


# --------------------------------------------------
# UPLOAD AND ANALYZE DATASET
# --------------------------------------------------

@app.route("/upload", methods=["POST"])
def upload_file():

    # Check whether a file was submitted
    if "file" not in request.files:
        return jsonify({"error": "No file was uploaded"}), 400

    file = request.files["file"]

    # Check whether a file was selected
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    # Check file extension
    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only CSV and Excel files are supported"
        }), 400

    # Secure the original filename
    original_filename = secure_filename(file.filename)

    extension = original_filename.rsplit(".", 1)[1].lower()

    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    filepath = Path(app.config["UPLOAD_FOLDER"]) / unique_filename

    try:
        # Save uploaded file
        file.save(filepath)

        # Read CSV or Excel
        if extension == "csv":
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)

        # Check for an empty dataset
        if df.empty:
            filepath.unlink(missing_ok=True)
            return jsonify({
                "error": "The uploaded dataset is empty"
            }), 400
        


        # Limit dataset size
        MAX_ROWS = 100000
        MAX_COLUMNS = 100

        if len(df) > MAX_ROWS:
            filepath.unlink(missing_ok=True)

            return jsonify({
                "error": "Dataset exceeds the maximum limit of 100,000 rows."
            }), 400

        if len(df.columns) > MAX_COLUMNS:
            filepath.unlink(missing_ok=True)

            return jsonify({
                "error": "Dataset exceeds the maximum limit of 100 columns."
            }), 400


        # Prepare dataset preview
        preview = (
            df.head(5)
            .fillna("")
            .astype(str)
            .to_dict(orient="records")
        )

        # Count missing values
        missing_values = {
            str(column): int(count)
            for column, count in df.isnull().sum().items()
        }

        # Analyze dataset quality
        validation_results = analyze_dataframe(df)

        # Get quality score
        quality = validation_results["quality_score"]

        # Save analysis to SQLite
        save_analysis({
            "filename": original_filename,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "quality_score": quality["score"],
            "quality_rating": quality["rating"],
            "duplicates": validation_results["duplicates"]["count"],
            "missing_values": sum(validation_results["missing_values"].values()),
            "invalid_emails": validation_results["invalid_emails"]["count"],
            "invalid_ages": validation_results["invalid_ages"]["count"]
        })

        print("ANALYSIS SAVED TO DATABASE")

        # Return results to JavaScript
        return jsonify({
            "message": "Dataset uploaded successfully",
            "filename": original_filename,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": [str(column) for column in df.columns],
            "missing_values": missing_values,
            "preview": preview,
            "validation": validation_results
        })

    except Exception as error:

        if filepath.exists():
            filepath.unlink()

        print("UPLOAD ERROR:", error)

        return jsonify({
            "error": "Could not process this file. Check its format and contents."
        }), 400


# --------------------------------------------------
# ANALYSIS HISTORY
# --------------------------------------------------

@app.route("/history")
def history():

    analyses = get_history()

    return render_template(
        "history.html",
        analyses=analyses
    )




    
    

    # Secure the original filename
    original_filename = secure_filename(file.filename)

    extension = original_filename.rsplit(".", 1)[1].lower()

    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    filepath = Path(app.config["UPLOAD_FOLDER"]) / unique_filename

    try:
        # Save uploaded file
        file.save(filepath)

        # Read CSV or Excel
        if extension == "csv":
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)

        # Check for an empty dataset
        if df.empty:
            filepath.unlink(missing_ok=True)

            return jsonify({
                "error": "The uploaded dataset is empty"
            }), 400

        # Prepare dataset preview
        preview = (
            df.head(5)
            .fillna("")
            .astype(str)
            .to_dict(orient="records")
        )

        # Count missing values in each column
        missing_values = {
            str(column): int(count)
            for column, count in df.isnull().sum().items()
        }

        # Analyze dataset quality


        # Analyze dataset quality
        validation_results = analyze_dataframe(df)

        # Get quality score
        quality = validation_results["quality_score"]

        # Save analysis results to SQLite
        save_analysis({
            "filename": original_filename,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "quality_score": quality["score"],
            "quality_rating": quality["rating"],
            "duplicates": validation_results["duplicates"]["count"],
            "missing_values": sum(validation_results["missing_values"].values()),
            "invalid_emails": validation_results["invalid_emails"]["count"],
            "invalid_ages": validation_results["invalid_ages"]["count"]
        })
        
        print("ANALYSIS SAVED TO DATABASE")





 

















        # Return all results to JavaScript
        return jsonify({
            "message": "Dataset uploaded successfully",
            "filename": original_filename,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": [str(column) for column in df.columns],
            "missing_values": missing_values,
            "preview": preview,
            "validation": validation_results
        })

    except Exception as error:

        # Remove uploaded file if processing fails
        if filepath.exists():
            filepath.unlink()

        print("UPLOAD ERROR:", error)

        return jsonify({
            "error": "Could not process this file. Check its format and contents."
        }), 400



@app.route("/history/<int:analysis_id>")
def analysis_details(analysis_id):

    analysis = get_analysis_by_id(analysis_id)

    if analysis is None:
        return "Analysis not found", 404

    return render_template(
        "analysis_details.html",
        analysis=analysis
    )




# --------------------------------------------------
# COMPARE DATASETS
# --------------------------------------------------

@app.route("/compare", methods=["GET", "POST"])
def compare():

    analyses = get_history()

    if request.method == "POST":

        first_id = request.form.get("first_id")
        second_id = request.form.get("second_id")

        if not first_id or not second_id:
            return render_template(
                "compare.html",
                analyses=analyses,
                error="Please select two datasets."
            )

        if first_id == second_id:
            return render_template(
                "compare.html",
                analyses=analyses,
                error="Please select two different datasets."
            )

        first_analysis = get_analysis_by_id(int(first_id))
        second_analysis = get_analysis_by_id(int(second_id))

        if not first_analysis or not second_analysis:
            return render_template(
                "compare.html",
                analyses=analyses,
                error="One or both datasets were not found."
            )

        return render_template(
            "compare.html",
            analyses=analyses,
            first=first_analysis,
            second=second_analysis
        )

    return render_template(
        "compare.html",
        analyses=analyses
    )

      



    
    


# --------------------------------------------------
# RUN FLASK APPLICATION
# --------------------------------------------------

# --------------------------------------------------
# CLEAN AND DOWNLOAD DATASET
# --------------------------------------------------

@app.route("/clean", methods=["POST"])
def clean_file():

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only CSV and Excel files are supported"
        }), 400

    try:

        # Read uploaded file directly into memory
        extension = file.filename.rsplit(".", 1)[1].lower()

        if extension == "csv":
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        if df.empty:
            return jsonify({
                "error": "The dataset is empty"
            }), 400

        # Clean the dataset
        cleaned_df, cleaning_report = clean_dataframe(df)

        # Convert cleaned dataset into CSV
        output = BytesIO()

        cleaned_df.to_csv(
            output,
            index=False,
            encoding="utf-8-sig"
        )

        output.seek(0)

        original_name = secure_filename(file.filename)

        base_name = original_name.rsplit(".", 1)[0]

        download_name = f"{base_name}_cleaned.csv"

        return send_file(
            output,
            mimetype="text/csv",
            as_attachment=True,
            download_name=download_name
        )

    except Exception as error:

        print("CLEANING ERROR:", error)

        return jsonify({
            "error": "Could not clean this dataset"
        }), 400


if __name__ == "__main__":
    app.run(debug=True)
