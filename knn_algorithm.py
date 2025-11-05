import math
from datetime import datetime

class KNNMatcher:
    def __init__(self):
        self.blood_group_compatibility = {
            'A+': ['A+', 'AB+'],
            'A-': ['A+', 'A-', 'AB+', 'AB-'],
            'B+': ['B+', 'AB+'],
            'B-': ['B+', 'B-', 'AB+', 'AB-'],
            'AB+': ['AB+'],
            'AB-': ['AB+', 'AB-'],
            'O+': ['O+', 'A+', 'B+', 'AB+'],
            'O-': ['O+', 'O-', 'A+', 'A-', 'B+', 'B-', 'AB+', 'AB-']
        }
    
    def calculate_distance(self, donor, patient_data):
        """Calculate similarity score between donor and patient requirements"""
        score = 0
        
        # Blood group compatibility (most important)
        if donor['blood_group'] in self.blood_group_compatibility.get(patient_data['blood_group'], []):
            score += 50
        else:
            return 0  # Incompatible blood groups
        
        # Location proximity (simplified - in real app use geolocation)
        if patient_data.get('location') and donor['location']:
            if patient_data['location'].lower() in donor['location'].lower():
                score += 20
        
        # Donation recency (prefer donors who haven't donated recently)
        if donor['last_donation_date']:
            last_donation = datetime.strptime(donor['last_donation_date'], '%Y-%m-%d')
            days_since_donation = (datetime.now() - last_donation).days
            if days_since_donation >= 90:  # 3 months gap
                score += 15
            elif days_since_donation >= 60:
                score += 10
            elif days_since_donation >= 30:
                score += 5
        
        # Health status
        health_bonus = {
            'Excellent': 10,
            'Good': 8,
            'Fair': 5,
            'Poor': 0
        }
        score += health_bonus.get(donor['health_status'], 0)
        
        # Age preference (18-40 preferred)
        age = donor['age']
        if 18 <= age <= 30:
            score += 5
        elif 31 <= age <= 40:
            score += 3
        elif 41 <= age <= 50:
            score += 1
        
        return score
    
    def find_best_matches(self, patient_data, donors, k=5):
        """Find k best matching donors using KNN approach"""
        scored_donors = []
        
        for donor in donors:
            score = self.calculate_distance(donor, patient_data)
            if score > 0:  # Only include compatible donors
                scored_donors.append({
                    **donor,
                    'match_score': score,
                    'compatibility': 'High' if score >= 70 else 'Medium' if score >= 50 else 'Low'
                })
        
        # Sort by score descending and return top k
        scored_donors.sort(key=lambda x: x['match_score'], reverse=True)
        return scored_donors[:k]