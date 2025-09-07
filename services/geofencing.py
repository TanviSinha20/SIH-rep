"""
Geofencing service for Smart Tourist Safety System
Handles geofence calculations, zone checking, and safety monitoring
"""

import math
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import asyncio

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two points using Haversine formula
    
    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates
        
    Returns:
        Distance in kilometers
    """
    # Convert latitude and longitude from degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Radius of earth in kilometers
    r = 6371
    
    return c * r

def is_point_in_polygon(point: Tuple[float, float], polygon: List[List[float]]) -> bool:
    """
    Check if a point is inside a polygon using ray casting algorithm
    
    Args:
        point: Tuple of (latitude, longitude)
        polygon: List of polygon vertices as [lat, lng] pairs
        
    Returns:
        Boolean indicating if point is inside polygon
    """
    x, y = point
    n = len(polygon)
    inside = False
    
    p1x, p1y = polygon[0]
    for i in range(1, n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    
    return inside

def is_point_in_circle(point: Tuple[float, float], center: Tuple[float, float], radius_km: float) -> bool:
    """
    Check if a point is inside a circular zone
    
    Args:
        point: Tuple of (latitude, longitude)
        center: Tuple of (center_latitude, center_longitude)
        radius_km: Radius in kilometers
        
    Returns:
        Boolean indicating if point is inside circle
    """
    distance = calculate_distance(point[0], point[1], center[0], center[1])
    return distance <= radius_km

async def check_geofence_violation(latitude: float, longitude: float, db) -> Dict:
    """
    Check if a location violates any geofence zones
    
    Args:
        latitude: Current latitude
        longitude: Current longitude
        db: Database session
        
    Returns:
        Dictionary with violation information
    """
    try:
        from config.database import GeofenceZone
        
        # Get all active geofence zones
        zones = db.query(GeofenceZone).filter(GeofenceZone.is_active == True).all()
        
        violations = []
        is_safe = True
        nearest_landmark = None
        
        for zone in zones:
            is_violation = False
            
            # Check circular zones
            if zone.center_lat and zone.center_lng and zone.radius:
                if is_point_in_circle(
                    (latitude, longitude),
                    (zone.center_lat, zone.center_lng),
                    zone.radius
                ):
                    is_violation = True
            
            # Check polygon zones
            elif zone.coordinates and len(zone.coordinates) >= 3:
                if is_point_in_polygon((latitude, longitude), zone.coordinates):
                    is_violation = True
            
            if is_violation:
                # Determine if this is a safety violation
                if zone.zone_type in ["unsafe", "restricted"]:
                    is_safe = False
                    violations.append({
                        "zone_id": str(zone.id),
                        "zone_name": zone.name,
                        "zone_type": zone.zone_type,
                        "alert_level": zone.alert_level,
                        "description": zone.description
                    })
                
                # Set nearest landmark for context
                if not nearest_landmark:
                    nearest_landmark = zone.name
        
        return {
            "is_safe": is_safe,
            "violations": violations,
            "nearest_landmark": nearest_landmark
        }
        
    except Exception as e:
        print(f"Geofence violation check error: {str(e)}")
        return {
            "is_safe": True,
            "violations": [],
            "nearest_landmark": None
        }

def get_nearest_safe_zone(latitude: float, longitude: float, db) -> Optional[Dict]:
    """
    Find the nearest safe zone to a location
    
    Args:
        latitude: Current latitude
        longitude: Current longitude
        db: Database session
        
    Returns:
        Dictionary with nearest safe zone information or None
    """
    try:
        from config.database import GeofenceZone
        
        # Get all active safe zones
        safe_zones = db.query(GeofenceZone).filter(
            GeofenceZone.is_active == True,
            GeofenceZone.zone_type == "safe"
        ).all()
        
        if not safe_zones:
            return None
        
        nearest_zone = None
        min_distance = float('inf')
        
        for zone in safe_zones:
            if zone.center_lat and zone.center_lng:
                distance = calculate_distance(
                    latitude, longitude,
                    zone.center_lat, zone.center_lng
                )
                
                if distance < min_distance:
                    min_distance = distance
                    nearest_zone = zone
        
        if nearest_zone:
            return {
                "zone_id": str(nearest_zone.id),
                "zone_name": nearest_zone.name,
                "distance_km": round(min_distance, 2),
                "center_lat": nearest_zone.center_lat,
                "center_lng": nearest_zone.center_lng,
                "radius": nearest_zone.radius
            }
        
        return None
        
    except Exception as e:
        print(f"Error finding nearest safe zone: {str(e)}")
        return None

def calculate_safety_score(latitude: float, longitude: float, db) -> Dict:
    """
    Calculate a safety score for a location based on nearby zones
    
    Args:
        latitude: Current latitude
        longitude: Current longitude
        db: Database session
        
    Returns:
        Dictionary with safety score and analysis
    """
    try:
        from config.database import GeofenceZone
        
        # Get all zones within 5km radius
        all_zones = db.query(GeofenceZone).filter(GeofenceZone.is_active == True).all()
        
        nearby_zones = []
        for zone in all_zones:
            if zone.center_lat and zone.center_lng:
                distance = calculate_distance(
                    latitude, longitude,
                    zone.center_lat, zone.center_lng
                )
                
                if distance <= 5.0:  # 5km radius
                    nearby_zones.append({
                        "zone": zone,
                        "distance": distance
                    })
        
        # Calculate safety score (0-100, higher is safer)
        safety_score = 100
        risk_factors = []
        
        for zone_info in nearby_zones:
            zone = zone_info["zone"]
            distance = zone_info["distance"]
            
            # Reduce safety score based on zone type and distance
            if zone.zone_type == "unsafe":
                if distance <= 1.0:  # Within 1km
                    safety_score -= 40
                    risk_factors.append(f"Very close to unsafe zone: {zone.name}")
                elif distance <= 2.0:  # Within 2km
                    safety_score -= 20
                    risk_factors.append(f"Near unsafe zone: {zone.name}")
                else:  # Within 5km
                    safety_score -= 10
                    risk_factors.append(f"Approaching unsafe zone: {zone.name}")
            
            elif zone.zone_type == "restricted":
                if distance <= 1.0:
                    safety_score -= 30
                    risk_factors.append(f"Very close to restricted zone: {zone.name}")
                elif distance <= 2.0:
                    safety_score -= 15
                    risk_factors.append(f"Near restricted zone: {zone.name}")
                else:
                    safety_score -= 5
                    risk_factors.append(f"Approaching restricted zone: {zone.name}")
            
            elif zone.zone_type == "safe":
                if distance <= 1.0:
                    safety_score += 10  # Bonus for being in safe zone
                elif distance <= 2.0:
                    safety_score += 5
        
        # Ensure score is between 0 and 100
        safety_score = max(0, min(100, safety_score))
        
        # Determine safety level
        if safety_score >= 80:
            safety_level = "SAFE"
        elif safety_score >= 60:
            safety_level = "CAUTION"
        elif safety_score >= 40:
            safety_level = "WARNING"
        else:
            safety_level = "DANGER"
        
        return {
            "safety_score": round(safety_score, 1),
            "safety_level": safety_level,
            "risk_factors": risk_factors,
            "nearby_zones_count": len(nearby_zones),
            "analysis_timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        print(f"Error calculating safety score: {str(e)}")
        return {
            "safety_score": 50,
            "safety_level": "UNKNOWN",
            "risk_factors": ["Unable to analyze location"],
            "nearby_zones_count": 0,
            "analysis_timestamp": datetime.utcnow().isoformat()
        }

def get_evacuation_route(latitude: float, longitude: float, db) -> Optional[Dict]:
    """
    Get evacuation route to nearest safe zone
    
    Args:
        latitude: Current latitude
        longitude: Current longitude
        db: Database session
        
    Returns:
        Dictionary with evacuation route information or None
    """
    try:
        nearest_safe_zone = get_nearest_safe_zone(latitude, longitude, db)
        
        if not nearest_safe_zone:
            return None
        
        # Calculate bearing (direction) to safe zone
        lat1, lon1 = math.radians(latitude), math.radians(longitude)
        lat2, lon2 = math.radians(nearest_safe_zone["center_lat"]), math.radians(nearest_safe_zone["center_lng"])
        
        dlon = lon2 - lon1
        y = math.sin(dlon) * math.cos(lat2)
        x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
        
        bearing = math.degrees(math.atan2(y, x))
        bearing = (bearing + 360) % 360  # Normalize to 0-360
        
        # Convert bearing to cardinal direction
        directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                     "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        direction_index = int((bearing + 11.25) / 22.5) % 16
        cardinal_direction = directions[direction_index]
        
        return {
            "destination": nearest_safe_zone["zone_name"],
            "distance_km": nearest_safe_zone["distance_km"],
            "bearing_degrees": round(bearing, 1),
            "cardinal_direction": cardinal_direction,
            "destination_coordinates": {
                "latitude": nearest_safe_zone["center_lat"],
                "longitude": nearest_safe_zone["center_lng"]
            },
            "estimated_walking_time_minutes": round(nearest_safe_zone["distance_km"] * 12, 1)  # ~5km/h walking speed
        }
        
    except Exception as e:
        print(f"Error calculating evacuation route: {str(e)}")
        return None
