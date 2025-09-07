"""
AI Analysis service for Smart Tourist Safety System
Handles machine learning algorithms for anomaly detection, pattern analysis, and risk assessment
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta
import math
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
import warnings
warnings.filterwarnings('ignore')

def detect_location_anomalies(location_data: List[Dict]) -> Dict[str, Any]:
    """
    Detect anomalies in location tracking data using machine learning
    
    Args:
        location_data: List of location records with timestamp, lat, lng, speed, is_safe
        
    Returns:
        Dictionary with anomaly detection results
    """
    try:
        if len(location_data) < 5:
            return {
                "anomalies": [],
                "risk_level": "low",
                "confidence_score": 0.0,
                "recommendations": ["Insufficient data for anomaly detection"]
            }
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame(location_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Calculate features for anomaly detection
        features = []
        for i in range(len(df)):
            row = df.iloc[i]
            
            # Basic features
            lat = row['latitude']
            lng = row['longitude']
            speed = row['speed'] or 0
            is_safe = 1 if row['is_safe'] else 0
            
            # Calculate distance from previous point
            if i > 0:
                prev_lat = df.iloc[i-1]['latitude']
                prev_lng = df.iloc[i-1]['longitude']
                distance = calculate_distance(lat, lng, prev_lat, prev_lng)
            else:
                distance = 0
            
            # Calculate time difference
            if i > 0:
                time_diff = (row['timestamp'] - df.iloc[i-1]['timestamp']).total_seconds() / 3600  # hours
            else:
                time_diff = 0
            
            # Calculate speed from distance and time
            calculated_speed = distance / max(time_diff, 0.01) if time_diff > 0 else 0
            
            features.append([
                lat, lng, speed, is_safe, distance, time_diff, calculated_speed
            ])
        
        # Convert to numpy array
        X = np.array(features)
        
        # Standardize features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Apply Isolation Forest for anomaly detection
        iso_forest = IsolationForest(contamination=0.1, random_state=42)
        anomaly_labels = iso_forest.fit_predict(X_scaled)
        anomaly_scores = iso_forest.decision_function(X_scaled)
        
        # Identify anomalies
        anomalies = []
        for i, (label, score) in enumerate(zip(anomaly_labels, anomaly_scores)):
            if label == -1:  # Anomaly detected
                anomaly = {
                    "index": i,
                    "timestamp": df.iloc[i]['timestamp'].isoformat(),
                    "latitude": df.iloc[i]['latitude'],
                    "longitude": df.iloc[i]['longitude'],
                    "anomaly_score": float(score),
                    "anomaly_type": classify_anomaly_type(df.iloc[i], features[i])
                }
                anomalies.append(anomaly)
        
        # Calculate risk level
        risk_level = calculate_risk_level(anomalies, len(location_data))
        
        # Generate recommendations
        recommendations = generate_anomaly_recommendations(anomalies, risk_level)
        
        # Calculate confidence score
        confidence_score = min(0.95, max(0.1, len(anomalies) / len(location_data) * 2))
        
        return {
            "anomalies": anomalies,
            "risk_level": risk_level,
            "confidence_score": confidence_score,
            "recommendations": recommendations,
            "total_data_points": len(location_data),
            "anomaly_rate": len(anomalies) / len(location_data)
        }
        
    except Exception as e:
        print(f"Anomaly detection error: {str(e)}")
        return {
            "anomalies": [],
            "risk_level": "low",
            "confidence_score": 0.0,
            "recommendations": ["Error in anomaly detection analysis"]
        }

def analyze_behavior_patterns(location_data: List[Dict]) -> Dict[str, Any]:
    """
    Analyze tourist behavior patterns over time
    
    Args:
        location_data: List of location records
        
    Returns:
        Dictionary with pattern analysis results
    """
    try:
        if len(location_data) < 10:
            return {
                "patterns": {},
                "insights": ["Insufficient data for pattern analysis"],
                "recommendations": ["Continue using the app to build behavior patterns"],
                "confidence_score": 0.0
            }
        
        # Convert to DataFrame
        df = pd.DataFrame(location_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        
        # Analyze movement patterns
        patterns = {}
        
        # Time-based patterns
        patterns['activity_hours'] = analyze_activity_hours(df)
        patterns['movement_speed'] = analyze_movement_speed(df)
        patterns['safety_patterns'] = analyze_safety_patterns(df)
        patterns['location_clusters'] = analyze_location_clusters(df)
        
        # Generate insights
        insights = generate_pattern_insights(patterns, df)
        
        # Generate recommendations
        recommendations = generate_pattern_recommendations(patterns, insights)
        
        # Calculate confidence score
        confidence_score = min(0.95, max(0.3, len(location_data) / 100))
        
        return {
            "patterns": patterns,
            "insights": insights,
            "recommendations": recommendations,
            "confidence_score": confidence_score,
            "analysis_period": {
                "start": df['timestamp'].min().isoformat(),
                "end": df['timestamp'].max().isoformat(),
                "total_points": len(location_data)
            }
        }
        
    except Exception as e:
        print(f"Pattern analysis error: {str(e)}")
        return {
            "patterns": {},
            "insights": ["Error in pattern analysis"],
            "recommendations": ["Unable to analyze patterns at this time"],
            "confidence_score": 0.0
        }

def assess_risk_level(assessment_data: Dict) -> Dict[str, Any]:
    """
    Assess risk level based on multiple factors
    
    Args:
        assessment_data: Dictionary with locations, incidents, and profile data
        
    Returns:
        Dictionary with risk assessment results
    """
    try:
        locations = assessment_data.get("locations", [])
        incidents = assessment_data.get("incidents", [])
        profile = assessment_data.get("profile", {})
        
        # Initialize risk score
        risk_score = 0.0
        risk_factors = []
        
        # Location-based risk factors
        if locations:
            unsafe_locations = sum(1 for loc in locations if not loc.get("is_safe", True))
            unsafe_ratio = unsafe_locations / len(locations)
            
            if unsafe_ratio > 0.3:
                risk_score += 30
                risk_factors.append(f"High ratio of unsafe locations: {unsafe_ratio:.1%}")
            elif unsafe_ratio > 0.1:
                risk_score += 15
                risk_factors.append(f"Some unsafe locations visited: {unsafe_ratio:.1%}")
        
        # Incident-based risk factors
        if incidents:
            high_severity_incidents = sum(1 for inc in incidents if inc.get("severity") in ["high", "critical"])
            if high_severity_incidents > 0:
                risk_score += 40
                risk_factors.append(f"Recent high-severity incidents: {high_severity_incidents}")
            
            total_incidents = len(incidents)
            if total_incidents > 2:
                risk_score += 20
                risk_factors.append(f"Multiple recent incidents: {total_incidents}")
        
        # Profile-based risk factors
        if not profile.get("has_emergency_contact"):
            risk_score += 10
            risk_factors.append("No emergency contact information")
        
        if not profile.get("is_verified"):
            risk_score += 5
            risk_factors.append("Profile not verified")
        
        # Movement pattern risk
        if len(locations) > 5:
            movement_risk = analyze_movement_risk(locations)
            risk_score += movement_risk["risk_score"]
            risk_factors.extend(movement_risk["risk_factors"])
        
        # Determine risk level
        if risk_score >= 70:
            risk_level = "critical"
        elif risk_score >= 50:
            risk_level = "high"
        elif risk_score >= 30:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Generate recommendations
        recommendations = generate_risk_recommendations(risk_level, risk_factors)
        
        # Calculate confidence score
        confidence_score = min(0.95, max(0.2, (len(locations) + len(incidents)) / 50))
        
        return {
            "risk_level": risk_level,
            "risk_score": min(100, risk_score),
            "risk_factors": risk_factors,
            "recommendations": recommendations,
            "confidence_score": confidence_score,
            "assessment_factors": {
                "location_count": len(locations),
                "incident_count": len(incidents),
                "profile_completeness": calculate_profile_completeness(profile)
            }
        }
        
    except Exception as e:
        print(f"Risk assessment error: {str(e)}")
        return {
            "risk_level": "unknown",
            "risk_score": 50.0,
            "risk_factors": ["Error in risk assessment"],
            "recommendations": ["Unable to assess risk at this time"],
            "confidence_score": 0.0
        }

def predict_incidents(location_data: List[Dict], historical_incidents: List[Dict]) -> Dict[str, Any]:
    """
    Predict potential incidents based on patterns
    
    Args:
        location_data: Recent location data
        historical_incidents: Historical incident data
        
    Returns:
        Dictionary with incident predictions
    """
    try:
        # This is a simplified prediction model
        # In production, you would use more sophisticated ML models
        
        predictions = []
        
        # Analyze recent movement patterns
        if len(location_data) > 5:
            recent_speeds = [loc.get("speed", 0) for loc in location_data[-5:]]
            avg_speed = sum(recent_speeds) / len(recent_speeds)
            
            # High speed might indicate panic or emergency
            if avg_speed > 50:  # km/h
                predictions.append({
                    "type": "potential_emergency",
                    "probability": 0.3,
                    "reason": "Unusually high movement speed detected",
                    "recommendation": "Check if tourist is in distress"
                })
        
        # Analyze location safety
        unsafe_locations = [loc for loc in location_data if not loc.get("is_safe", True)]
        if len(unsafe_locations) > 2:
            predictions.append({
                "type": "safety_concern",
                "probability": 0.4,
                "reason": "Multiple unsafe locations visited",
                "recommendation": "Monitor tourist closely"
            })
        
        return {
            "predictions": predictions,
            "overall_risk": "low" if not predictions else "medium",
            "confidence": 0.6
        }
        
    except Exception as e:
        print(f"Incident prediction error: {str(e)}")
        return {
            "predictions": [],
            "overall_risk": "unknown",
            "confidence": 0.0
        }

# Helper functions

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in kilometers"""
    R = 6371  # Earth's radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def classify_anomaly_type(location_record: pd.Series, features: List[float]) -> str:
    """Classify the type of anomaly detected"""
    lat, lng, speed, is_safe, distance, time_diff, calculated_speed = features
    
    if not is_safe:
        return "unsafe_location"
    elif speed > 100:  # Very high speed
        return "high_speed_movement"
    elif distance > 10:  # Large distance jump
        return "location_jump"
    elif calculated_speed > 200:  # Impossible speed
        return "impossible_movement"
    else:
        return "behavioral_anomaly"

def calculate_risk_level(anomalies: List[Dict], total_points: int) -> str:
    """Calculate overall risk level based on anomalies"""
    if not anomalies:
        return "low"
    
    anomaly_rate = len(anomalies) / total_points
    
    if anomaly_rate > 0.3:
        return "critical"
    elif anomaly_rate > 0.2:
        return "high"
    elif anomaly_rate > 0.1:
        return "medium"
    else:
        return "low"

def generate_anomaly_recommendations(anomalies: List[Dict], risk_level: str) -> List[str]:
    """Generate recommendations based on detected anomalies"""
    recommendations = []
    
    if risk_level in ["high", "critical"]:
        recommendations.append("Immediate attention required - contact tourist")
        recommendations.append("Monitor location more frequently")
    
    unsafe_anomalies = [a for a in anomalies if a.get("anomaly_type") == "unsafe_location"]
    if unsafe_anomalies:
        recommendations.append("Tourist has visited unsafe areas - provide safety guidance")
    
    speed_anomalies = [a for a in anomalies if "speed" in a.get("anomaly_type", "")]
    if speed_anomalies:
        recommendations.append("Unusual movement patterns detected - check if assistance needed")
    
    if not recommendations:
        recommendations.append("Continue normal monitoring")
    
    return recommendations

def analyze_activity_hours(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze activity patterns by hour of day"""
    hour_counts = df['hour'].value_counts().sort_index()
    
    return {
        "most_active_hour": int(hour_counts.idxmax()),
        "least_active_hour": int(hour_counts.idxmin()),
        "activity_distribution": hour_counts.to_dict()
    }

def analyze_movement_speed(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze movement speed patterns"""
    speeds = df['speed'].dropna()
    
    if len(speeds) == 0:
        return {"average_speed": 0, "max_speed": 0, "speed_pattern": "no_data"}
    
    return {
        "average_speed": float(speeds.mean()),
        "max_speed": float(speeds.max()),
        "speed_pattern": "normal" if speeds.mean() < 20 else "fast"
    }

def analyze_safety_patterns(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze safety zone patterns"""
    safe_ratio = df['is_safe'].mean()
    
    return {
        "safe_zone_ratio": float(safe_ratio),
        "safety_level": "high" if safe_ratio > 0.8 else "medium" if safe_ratio > 0.5 else "low"
    }

def analyze_location_clusters(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze location clustering patterns"""
    if len(df) < 5:
        return {"cluster_count": 0, "main_areas": []}
    
    # Simple clustering based on coordinates
    coords = df[['latitude', 'longitude']].values
    
    # Use DBSCAN for clustering
    clustering = DBSCAN(eps=0.01, min_samples=3).fit(coords)
    
    cluster_count = len(set(clustering.labels_)) - (1 if -1 in clustering.labels_ else 0)
    
    return {
        "cluster_count": cluster_count,
        "main_areas": cluster_count
    }

def generate_pattern_insights(patterns: Dict, df: pd.DataFrame) -> List[str]:
    """Generate insights from pattern analysis"""
    insights = []
    
    activity_hours = patterns.get("activity_hours", {})
    if activity_hours.get("most_active_hour", 0) > 22:
        insights.append("Tourist is most active during late evening hours")
    
    safety_patterns = patterns.get("safety_patterns", {})
    if safety_patterns.get("safety_level") == "low":
        insights.append("Tourist frequently visits areas outside safe zones")
    
    movement_speed = patterns.get("movement_speed", {})
    if movement_speed.get("speed_pattern") == "fast":
        insights.append("Tourist tends to move at higher speeds")
    
    if not insights:
        insights.append("Normal tourist behavior patterns detected")
    
    return insights

def generate_pattern_recommendations(patterns: Dict, insights: List[str]) -> List[str]:
    """Generate recommendations based on pattern analysis"""
    recommendations = []
    
    safety_patterns = patterns.get("safety_patterns", {})
    if safety_patterns.get("safety_level") == "low":
        recommendations.append("Consider staying in safer areas more frequently")
    
    activity_hours = patterns.get("activity_hours", {})
    if activity_hours.get("most_active_hour", 0) > 22:
        recommendations.append("Be extra cautious during late evening activities")
    
    recommendations.append("Continue using the safety monitoring system")
    
    return recommendations

def analyze_movement_risk(locations: List[Dict]) -> Dict[str, Any]:
    """Analyze movement patterns for risk factors"""
    risk_score = 0
    risk_factors = []
    
    # Check for erratic movement
    if len(locations) > 3:
        distances = []
        for i in range(1, len(locations)):
            prev = locations[i-1]
            curr = locations[i]
            dist = calculate_distance(
                prev["latitude"], prev["longitude"],
                curr["latitude"], curr["longitude"]
            )
            distances.append(dist)
        
        if max(distances) > 50:  # Large jumps
            risk_score += 15
            risk_factors.append("Large location jumps detected")
    
    return {
        "risk_score": risk_score,
        "risk_factors": risk_factors
    }

def generate_risk_recommendations(risk_level: str, risk_factors: List[str]) -> List[str]:
    """Generate recommendations based on risk level"""
    recommendations = []
    
    if risk_level == "critical":
        recommendations.append("Immediate intervention required")
        recommendations.append("Contact emergency services if needed")
    elif risk_level == "high":
        recommendations.append("High risk detected - monitor closely")
        recommendations.append("Consider contacting tourist")
    elif risk_level == "medium":
        recommendations.append("Moderate risk - continue monitoring")
        recommendations.append("Stay alert for any changes")
    else:
        recommendations.append("Low risk - normal monitoring")
    
    return recommendations

def calculate_profile_completeness(profile: Dict) -> float:
    """Calculate profile completeness score"""
    required_fields = ["nationality", "has_emergency_contact", "is_verified"]
    completed_fields = sum(1 for field in required_fields if profile.get(field))
    return completed_fields / len(required_fields)
