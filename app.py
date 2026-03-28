import os
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

from config import UPLOAD_FOLDER
from data_loader import allopathy_df, ayurveda_df
from ocr_engine import extract_medicines_from_image
from matcher import match_medicines


# ---------- FLASK APP ----------
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ---------- HOME ----------
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


# ---------- MEDICINE NAME SEARCH ----------
@app.route("/medicine", methods=["POST"])
def medicine_search():
    med_name = request.form.get("medicine_name", "").strip().lower()

    if not med_name:
        return render_template("index.html", error="Please enter a medicine name.")

    allo = allopathy_df[
        allopathy_df["name"].str.lower().str.contains(med_name, na=False)
    ]

    if allo.empty:
        return render_template(
            "index.html",
            error="No matching medicine found in allopathic dataset."
        )

    allo_sorted = allo.sort_values("price")
    cheapest = allo_sorted.iloc[0].to_dict()
    allo_list = allo_sorted.to_dict(orient="records")

    return render_template(
        "result.html",
        med_query=med_name,
        allo=allo_list,
        cheapest=cheapest,
        ayur=None,
        mode="medicine"
    )


# ---------- DISEASE / CONDITION SEARCH ----------
@app.route("/disease", methods=["GET", "POST"])
def disease():
    if request.method == "POST":
        dis = request.form.get("disease_name", "").strip().lower()

        if not dis:
            return render_template("disease.html", error="Please enter a disease / condition.")

        # Search allopathy by usage
        allo = allopathy_df[
            allopathy_df["usage"].str.lower().str.contains(dis, na=False)
        ]
        allo_sorted = allo.sort_values("price")
        allo_list = allo_sorted.to_dict(orient="records")
        cheapest = allo_sorted.iloc[0].to_dict() if not allo_sorted.empty else None

        # Search ayurveda by disease
        ayur = ayurveda_df[
            ayurveda_df["disease"].str.lower().str.contains(dis, na=False)
        ]
        ayur_list = ayur.to_dict(orient="records")

        if not allo_list and not ayur_list:
            return render_template("disease.html", error="No matching records found.")

        return render_template(
            "result.html",
            med_query=dis,
            allo=allo_list,
            cheapest=cheapest,
            ayur=ayur_list,
            mode="disease"
        )

    return render_template("disease.html")


# ---------- OCR PRESCRIPTION SEARCH ----------
@app.route("/ocr_search", methods=["POST"])
def ocr_search():
    if "image" not in request.files:
        return render_template("index.html", message="❌ No image uploaded")

    file = request.files["image"]
    if file.filename == "":
        return render_template("index.html", message="❌ No image selected")

    filename = secure_filename(file.filename)
    image_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(image_path)

    # Step 1: Extract medicine names from prescription image
    extracted_names = extract_medicines_from_image(image_path)
    print("EXTRACTED MEDICINES:", extracted_names)

    # Step 2: Match against medicine dataset
    matched_medicines, potential_matches, unmatched_names = match_medicines(extracted_names)

    if not matched_medicines and not potential_matches:
        result_msg = "❌ No matches found in dataset"
    else:
        result_msg = f"✅ {len(matched_medicines)} matched, {len(unmatched_names)} rejected/not found"

    return render_template(
        "index.html",
        text=", ".join(extracted_names) if extracted_names else "No text extracted",
        extracted_list=extracted_names,
        matched_medicines=matched_medicines,
        potential_matches=potential_matches,
        unmatched_names=unmatched_names,
        message=result_msg,
        image_filename=filename
    )


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
