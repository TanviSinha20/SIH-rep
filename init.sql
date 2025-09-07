-- Smart Tourist Safety Monitoring & Incident Response System
-- Database initialization script

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS tourist_safety;

-- Use the database
\c tourist_safety;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- Create custom types
CREATE TYPE user_role AS ENUM ('tourist', 'authority', 'admin');
CREATE TYPE incident_type AS ENUM ('sos', 'theft', 'medical', 'lost', 'harassment', 'accident', 'other');
CREATE TYPE incident_severity AS ENUM ('low', 'medium', 'high', 'critical');
CREATE TYPE incident_status AS ENUM ('reported', 'acknowledged', 'in_progress', 'resolved', 'closed', 'cancelled');
CREATE TYPE zone_type AS ENUM ('safe', 'unsafe', 'restricted');
CREATE TYPE alert_level AS ENUM ('low', 'medium', 'high', 'critical');
CREATE TYPE analysis_type AS ENUM ('anomaly_detection', 'pattern_analysis', 'risk_assessment');
CREATE TYPE notification_type AS ENUM ('sms', 'push', 'email', 'emergency');
CREATE TYPE notification_status AS ENUM ('sent', 'delivered', 'failed');

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_tourist_profiles_user_id ON tourist_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_tourist_profiles_digital_id_hash ON tourist_profiles(digital_id_hash);
CREATE INDEX IF NOT EXISTS idx_location_tracking_tourist_id ON location_tracking(tourist_id);
CREATE INDEX IF NOT EXISTS idx_location_tracking_timestamp ON location_tracking(timestamp);
CREATE INDEX IF NOT EXISTS idx_incidents_tourist_id ON incidents(tourist_id);
CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
CREATE INDEX IF NOT EXISTS idx_incidents_created_at ON incidents(created_at);
CREATE INDEX IF NOT EXISTS idx_geofence_zones_zone_type ON geofence_zones(zone_type);
CREATE INDEX IF NOT EXISTS idx_geofence_zones_is_active ON geofence_zones(is_active);
CREATE INDEX IF NOT EXISTS idx_ai_analysis_analysis_type ON ai_analysis(analysis_type);
CREATE INDEX IF NOT EXISTS idx_ai_analysis_created_at ON ai_analysis(created_at);

-- Create full-text search indexes
CREATE INDEX IF NOT EXISTS idx_incidents_description_fts ON incidents USING gin(to_tsvector('english', description));
CREATE INDEX IF NOT EXISTS idx_users_full_name_fts ON users USING gin(to_tsvector('english', full_name));

-- Create spatial indexes for geolocation queries
CREATE INDEX IF NOT EXISTS idx_location_tracking_coords ON location_tracking USING gist(ll_to_earth(latitude, longitude));
CREATE INDEX IF NOT EXISTS idx_incidents_coords ON incidents USING gist(ll_to_earth(location_lat, location_lng));

-- Create composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_incidents_tourist_status ON incidents(tourist_id, status);
CREATE INDEX IF NOT EXISTS idx_location_tracking_tourist_timestamp ON location_tracking(tourist_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_ai_analysis_tourist_type ON ai_analysis((input_data->>'tourist_id'), analysis_type);

-- Create partial indexes for active records
CREATE INDEX IF NOT EXISTS idx_users_active ON users(id) WHERE is_active = true;
CREATE INDEX IF NOT EXISTS idx_geofence_zones_active ON geofence_zones(id) WHERE is_active = true;
CREATE INDEX IF NOT EXISTS idx_incidents_active ON incidents(id) WHERE status IN ('reported', 'acknowledged', 'in_progress');

-- Create function for calculating distance between two points
CREATE OR REPLACE FUNCTION calculate_distance(lat1 FLOAT, lon1 FLOAT, lat2 FLOAT, lon2 FLOAT)
RETURNS FLOAT AS $$
BEGIN
    RETURN earth_distance(ll_to_earth(lat1, lon1), ll_to_earth(lat2, lon2));
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Create function for updating updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create triggers for automatic timestamp updates
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tourist_profiles_updated_at BEFORE UPDATE ON tourist_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_authority_profiles_updated_at BEFORE UPDATE ON authority_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_geofence_zones_updated_at BEFORE UPDATE ON geofence_zones
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_incidents_updated_at BEFORE UPDATE ON incidents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create function for cleaning up old data
CREATE OR REPLACE FUNCTION cleanup_old_data()
RETURNS VOID AS $$
BEGIN
    -- Delete location tracking data older than 30 days
    DELETE FROM location_tracking WHERE timestamp < CURRENT_TIMESTAMP - INTERVAL '30 days';
    
    -- Delete old notification logs (older than 90 days)
    DELETE FROM notification_logs WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '90 days';
    
    -- Delete old AI analyses (older than 1 year)
    DELETE FROM ai_analysis WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '1 year';
    
    -- Delete old system metrics (older than 1 year)
    DELETE FROM system_metrics WHERE timestamp < CURRENT_TIMESTAMP - INTERVAL '1 year';
END;
$$ LANGUAGE plpgsql;

-- Create function for getting tourist safety score
CREATE OR REPLACE FUNCTION get_tourist_safety_score(tourist_uuid UUID)
RETURNS INTEGER AS $$
DECLARE
    safety_score INTEGER := 100;
    recent_incidents INTEGER;
    unsafe_locations INTEGER;
BEGIN
    -- Count recent incidents (last 24 hours)
    SELECT COUNT(*) INTO recent_incidents
    FROM incidents
    WHERE tourist_id = tourist_uuid
    AND created_at >= CURRENT_TIMESTAMP - INTERVAL '24 hours';
    
    -- Deduct points for incidents
    safety_score := safety_score - (recent_incidents * 10);
    
    -- Count unsafe locations (last 24 hours)
    SELECT COUNT(*) INTO unsafe_locations
    FROM location_tracking
    WHERE tourist_id = tourist_uuid
    AND is_inside_safe_zone = false
    AND timestamp >= CURRENT_TIMESTAMP - INTERVAL '24 hours';
    
    -- Deduct points for unsafe locations
    safety_score := safety_score - (unsafe_locations * 2);
    
    -- Ensure score is between 0 and 100
    RETURN GREATEST(0, LEAST(100, safety_score));
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Create function for finding nearby geofence zones
CREATE OR REPLACE FUNCTION find_nearby_zones(lat FLOAT, lon FLOAT, radius_meters FLOAT)
RETURNS TABLE(
    zone_id UUID,
    zone_name VARCHAR,
    zone_type zone_type,
    distance_meters FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        gz.id,
        gz.name,
        gz.zone_type,
        calculate_distance(lat, lon, gz.center_lat, gz.center_lng) * 1000 as distance_meters
    FROM geofence_zones gz
    WHERE gz.is_active = true
    AND gz.center_lat IS NOT NULL
    AND gz.center_lng IS NOT NULL
    AND calculate_distance(lat, lon, gz.center_lat, gz.center_lng) * 1000 <= radius_meters
    ORDER BY distance_meters;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Create view for active tourists with latest location
CREATE OR REPLACE VIEW active_tourists AS
SELECT 
    tp.id as tourist_id,
    u.full_name,
    u.email,
    u.phone,
    tp.nationality,
    tp.is_verified,
    tp.digital_id_hash,
    lt.latitude as last_latitude,
    lt.longitude as last_longitude,
    lt.timestamp as last_location_update,
    lt.is_inside_safe_zone as last_location_safe,
    get_tourist_safety_score(tp.id) as safety_score
FROM tourist_profiles tp
JOIN users u ON tp.user_id = u.id
LEFT JOIN LATERAL (
    SELECT latitude, longitude, timestamp, is_inside_safe_zone
    FROM location_tracking
    WHERE tourist_id = tp.id
    ORDER BY timestamp DESC
    LIMIT 1
) lt ON true
WHERE u.is_active = true;

-- Create view for incident statistics
CREATE OR REPLACE VIEW incident_stats AS
SELECT 
    DATE_TRUNC('day', created_at) as date,
    incident_type,
    severity,
    status,
    COUNT(*) as count
FROM incidents
GROUP BY DATE_TRUNC('day', created_at), incident_type, severity, status;

-- Create view for authority performance
CREATE OR REPLACE VIEW authority_performance AS
SELECT 
    ap.id as authority_id,
    u.full_name as authority_name,
    ap.department,
    COUNT(i.id) as total_incidents,
    COUNT(CASE WHEN i.status = 'resolved' THEN 1 END) as resolved_incidents,
    AVG(EXTRACT(EPOCH FROM (i.resolved_at - i.created_at))/3600) as avg_resolution_time_hours
FROM authority_profiles ap
JOIN users u ON ap.user_id = u.id
LEFT JOIN incidents i ON ap.id = i.assigned_authority_id
GROUP BY ap.id, u.full_name, ap.department;

-- Insert sample data for testing
INSERT INTO users (id, email, phone, password_hash, full_name, role, is_active) VALUES
    (uuid_generate_v4(), 'admin@touristsafety.com', '+911234567890', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2G', 'System Admin', 'admin', true),
    (uuid_generate_v4(), 'police@touristsafety.com', '+911234567891', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2G', 'Police Officer', 'authority', true),
    (uuid_generate_v4(), 'tourist@example.com', '+911234567892', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2G', 'John Tourist', 'tourist', true);

-- Insert sample geofence zones
INSERT INTO geofence_zones (id, name, zone_type, description, center_lat, center_lng, radius, is_active, alert_level) VALUES
    (uuid_generate_v4(), 'Tourist Information Center', 'safe', 'Safe zone around tourist information center', 28.6139, 77.2090, 500, true, 'low'),
    (uuid_generate_v4(), 'High Crime Area', 'unsafe', 'Area with high crime rate - avoid after dark', 28.6200, 77.2200, 1000, true, 'critical'),
    (uuid_generate_v4(), 'Government Building', 'restricted', 'Restricted area - government building', 28.6100, 77.2000, 200, true, 'high');

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE tourist_safety TO tourist_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO tourist_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO tourist_user;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO tourist_user;

-- Create scheduled job for cleanup (requires pg_cron extension)
-- SELECT cron.schedule('cleanup-old-data', '0 2 * * *', 'SELECT cleanup_old_data();');

COMMIT;
