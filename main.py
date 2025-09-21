import json
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

with open('database.json', 'r') as f:
    KNOWLEDGE_BASE = json.load(f)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_report():
    try:
        report_data = request.get_json()
        biomarkers = report_data.get('biomarkers', [])
        user_symptoms = report_data.get('symptoms', [])
        gender = report_data.get('gender', 'Male')

        is_deceased = False
        for marker in biomarkers:
            name, value = marker.get('name'), marker.get('value')
            if name in KNOWLEDGE_BASE:
                kb_marker = KNOWLEDGE_BASE[name]
                current_ranges = kb_marker["ranges"].get(gender, kb_marker["ranges"])
                if "Normal" in current_ranges:
                    max_normal = current_ranges["Normal"][1]
                    if value > (max_normal * 11):
                        is_deceased = True
                        break

        if is_deceased:
            return jsonify({"isDeceased": True})

        biomarker_results = []
        symptom_insights = []
        risk_analysis = []

        for marker in biomarkers:
            name, value = marker.get('name'), marker.get('value')
            if name in KNOWLEDGE_BASE:
                kb_marker = KNOWLEDGE_BASE[name]
                status = "Not Classified"

                current_ranges = kb_marker["ranges"].get(gender, kb_marker["ranges"])

                for range_name, values in current_ranges.items():
                    if values[0] <= value <= values[1]:
                        status = range_name
                        break

                biomarker_results.append({
                    "name": name, "value": value, "unit": kb_marker['unit'], "status": status,
                    "interpretation": kb_marker.get('interpretation', {}).get(status, ""),
                    "recommendation": kb_marker.get('recommendation', {}).get(status, "")
                })

                if "symptom_correlation" in kb_marker:
                    correlations = kb_marker["symptom_correlation"].get(status, [])
                    for symptom in user_symptoms:
                        if symptom.lower() in [c.lower() for c in correlations]:
                            insight = f"Your reported **{symptom}** may be linked to your **{status.lower()} {name}** level."
                            if insight not in symptom_insights:
                                symptom_insights.append(insight)

                if "abnormality_diseases" in kb_marker:
                    diseases = kb_marker["abnormality_diseases"].get(status, [])
                    for disease in diseases:
                        if disease not in risk_analysis:
                            risk_analysis.append(disease)

        return jsonify({
            "isDeceased": False,
            "analysisResults": biomarker_results,
            "symptomAnalysis": symptom_insights,
            "riskAnalysis": risk_analysis
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)