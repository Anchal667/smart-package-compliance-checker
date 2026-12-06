from flask import Flask, render_template, request
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def index():

    results = {}
    image_filename = None
    score = None
    status = None

    if request.method == "POST":

        # Get product text
        product_text = request.form.get("product_text", "").lower()

        # Get uploaded image
        file = request.files.get("image")

        if file and file.filename != "":
            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"],
                file.filename
            )

            file.save(filepath)
            image_filename = file.filename

        # Compliance checks
        results = {
            "MRP": "mrp" in product_text or "rs" in product_text,

            "Net Quantity": (
                "net wt" in product_text
                or "net quantity" in product_text
                or "net weight" in product_text
            ),

            "Manufacturer Details": (
                "manufactured" in product_text
                or "manufacturer" in product_text
            ),

            "Consumer Care": (
                "customer care" in product_text
                or "consumer care" in product_text
            )
        }

        # Calculate compliance score
        found_items = sum(results.values())
        total_items = len(results)

        score = int((found_items / total_items) * 100)

        # Determine compliance status
        if score == 100:
            status = "COMPLIANT"

        elif score >= 50:
            status = "PARTIALLY COMPLIANT"

        else:
            status = "NON-COMPLIANT"

    return render_template(
        "index.html",
        results=results,
        image_filename=image_filename,
        score=score,
        status=status
    )


if __name__ == "__main__":
    app.run(debug=True)