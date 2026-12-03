import math
import os

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Illustrative rates in INR; update these assumptions to model another provider.
PRICING_RATES = {
    "storage_per_gb_month": 2.0,
    "bandwidth_per_gb": 5.0,
    "compute_per_stream_hour": 3.0,
}


def calculate_cost(video_size_gb, viewers, streaming_hours, storage_months):
    """Return a cost breakdown using the illustrative rates above."""
    storage_cost = (
        video_size_gb * storage_months * PRICING_RATES["storage_per_gb_month"]
    )
    bandwidth_cost = (
        video_size_gb * viewers * PRICING_RATES["bandwidth_per_gb"]
    )
    compute_cost = (
        viewers
        * streaming_hours
        * PRICING_RATES["compute_per_stream_hour"]
    )
    total_cost = storage_cost + bandwidth_cost + compute_cost

    return {
        "storage": storage_cost,
        "bandwidth": bandwidth_cost,
        "compute": compute_cost,
        "total": total_cost,
        "per_stream": total_cost / viewers,
        "rates": PRICING_RATES,
    }


def validate_inputs(data):
    """Parse and validate request values, returning a safe calculation input."""
    fields = {
        "video_size_gb": ("Video size", 10000),
        "viewers": ("Number of viewers", 1000000),
        "streaming_hours": ("Streaming duration", 10000),
        "storage_months": ("Storage duration", 1200),
    }
    values = {}

    for key, (label, maximum) in fields.items():
        raw_value = data.get(key)
        try:
            value = float(raw_value)
        except (TypeError, ValueError):
            raise ValueError("{} must be a valid number.".format(label))

        if not math.isfinite(value):
            raise ValueError("{} must be a finite number.".format(label))
        if value <= 0:
            raise ValueError("{} must be greater than zero.".format(label))
        if value > maximum:
            raise ValueError("{} must not exceed {}.".format(label, maximum))
        if key == "viewers" and not value.is_integer():
            raise ValueError("Number of viewers must be a whole number.")

        values[key] = int(value) if key == "viewers" else value

    return values


@app.get("/")
def index():
    return render_template("index.html", rates=PRICING_RATES)


@app.post("/api/estimate")
def estimate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Please submit the estimate form with valid values."}), 400

    try:
        values = validate_inputs(data)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    result = calculate_cost(**values)
    if not all(math.isfinite(value) for value in result.values() if isinstance(value, (int, float))):
        return jsonify({"error": "The estimate is too large to calculate. Try smaller values."}), 400
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)
