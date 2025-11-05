from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import mysql.connector
from knn_algorithm import KNNMatcher
from database import DatabaseManager
import os

app = Flask(__name__)
CORS(app)

# Initialize database and KNN matcher
db = DatabaseManager()
knn_matcher = KNNMatcher()

@app.route('/')
def home():
    return jsonify({"message": "Blood Bank Management System API", "status": "running"})

@app.route('/api/donors/register', methods=['POST'])
def register_donor():
    try:
        data = request.json
        required_fields = ['name', 'blood_group', 'email', 'phone', 'location', 'age']
        
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"}), 400
        
        donor_id = db.register_donor(
            data['name'],
            data['blood_group'],
            data['email'],
            data['phone'],
            data['location'],
            data['age'],
            data.get('last_donation_date', None),
            data.get('health_status', 'Good')
        )
        
        return jsonify({
            "message": "Donor registered successfully",
            "donor_id": donor_id
        }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/donors/search', methods=['POST'])
def search_donors():
    try:
        data = request.json
        blood_group = data.get('blood_group')
        location = data.get('location', '')
        max_donors = data.get('max_donors', 5)
        
        if not blood_group:
            return jsonify({"error": "Blood group is required"}), 400
        
        # Get all eligible donors
        all_donors = db.get_eligible_donors(blood_group)
        
        if not all_donors:
            return jsonify({"donors": []})
        
        # Use KNN to find best matches
        matched_donors = knn_matcher.find_best_matches(
            patient_data={
                'blood_group': blood_group,
                'location': location
            },
            donors=all_donors,
            k=max_donors
        )
        
        return jsonify({
            "donors": matched_donors,
            "total_matched": len(matched_donors)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/blood/inventory', methods=['GET'])
def get_inventory():
    try:
        inventory = db.get_blood_inventory()
        return jsonify({"inventory": inventory})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/requests/create', methods=['POST'])
def create_request():
    try:
        data = request.json
        required_fields = ['patient_name', 'blood_group', 'units_required', 'hospital', 'urgency']
        
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"}), 400
        
        request_id = db.create_blood_request(
            data['patient_name'],
            data['blood_group'],
            data['units_required'],
            data['hospital'],
            data['urgency'],
            data.get('contact_number', ''),
            data.get('location', '')
        )
        
        return jsonify({
            "message": "Blood request created successfully",
            "request_id": request_id
        }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/donors/all', methods=['GET'])
def get_all_donors():
    try:
        donors = db.get_all_donors()
        return jsonify({"donors": donors})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/requests/all', methods=['GET'])
def get_all_requests():
    try:
        requests = db.get_all_requests()
        return jsonify({"requests": requests})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)