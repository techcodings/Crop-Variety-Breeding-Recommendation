
from flask import Flask, render_template, jsonify, request
import time
from data.synthetic_varieties import SyntheticVarietyGenerator
from models.recommender_gnn import VarietyRecommender
from utils.mock_br import get_genetic_summary

app = Flask(__name__)
gen = SyntheticVarietyGenerator(seed=2025, n_varieties=30)
rec = VarietyRecommender()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/varieties')
def api_varieties():
    return jsonify({'timestamp': int(time.time()), 'varieties': gen.get_varieties(), 'locations': gen.get_locations()})

@app.route('/api/history')
def api_history():
    return jsonify({'history': gen.get_history(), 'yield_db': gen.get_historical_yields()})

@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    body = request.json or {}
    crop = body.get('crop', 'rice')
    location_id = int(body.get('location_id', 0))
    prefs = body.get('preferred', [])
    climate = gen.get_climate_summary(location_id)
    soil = gen.get_soil_summary(location_id)
    genetic_summary = get_genetic_summary()
    target = body.get('target_yield')
    diseases = body.get('disease_concerns')
    sow = body.get('sowing_date')
    recommendations = rec.recommend(crop=crop, location_id=location_id, climate=climate, soil=soil, preferred=prefs, genetic_summary=genetic_summary, varieties=gen.get_varieties(), target_yield=target, disease_concerns=diseases, sowing_date=sow)
    return jsonify({'recommendations': recommendations})



@app.route('/api/upload_soil', methods=['POST'])
def upload_soil():
    # Accept a soil test CSV upload (multipart/form-data). For prototype we only acknowledge receipt.
    f = None
    try:
        f = request.files.get('file')
        if f:
            # In a production app we'd parse and store the file. Here we just return filename and size.
            content = f.read()
            return jsonify({'status':'received','filename': getattr(f,'filename',None),'size': len(content)}), 201
        else:
            return jsonify({'status':'no_file'}), 400
    except Exception as e:
        return jsonify({'status':'error','error': str(e)}), 500
if __name__=='__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
