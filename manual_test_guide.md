# 🧪 Manual Testing Guide for Smart Tourist Safety System

This guide provides step-by-step instructions for manually testing the Smart Tourist Safety System APIs.

## 🚀 Quick Start

### 1. Start the Application

```bash
# Option 1: Using Docker (Recommended)
docker-compose up -d

# Option 2: Local Development
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/health

## 📋 Test Scenarios

### 🔐 Authentication Testing

#### Test 1: Tourist Registration
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "tourist@example.com",
    "phone": "+911234567890",
    "password": "TestPass123!",
    "full_name": "John Tourist",
    "role": "tourist",
    "nationality": "Indian",
    "emergency_contact": "Emergency Contact",
    "emergency_contact_phone": "+911234567891"
  }'
```

**Expected Result**: Status 201, user created successfully

#### Test 2: Authority Registration
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "authority@example.com",
    "phone": "+911234567892",
    "password": "TestPass123!",
    "full_name": "Police Officer",
    "role": "authority",
    "department": "police",
    "jurisdiction": "Delhi"
  }'
```

**Expected Result**: Status 201, authority user created

#### Test 3: User Login
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "tourist@example.com",
    "password": "TestPass123!"
  }'
```

**Expected Result**: Status 200, JWT token returned

**Save the token** from the response for subsequent requests:
```bash
export TOKEN="your_jwt_token_here"
```

### 🏃‍♂️ Tourist Management Testing

#### Test 4: Get Tourist Profile
```bash
curl -X GET "http://localhost:8000/api/tourists/profile" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, tourist profile data

#### Test 5: Update Tourist Profile
```bash
curl -X PUT "http://localhost:8000/api/tourists/profile" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Updated Tourist",
    "nationality": "American",
    "emergency_contact": "Updated Emergency Contact"
  }'
```

**Expected Result**: Status 200, profile updated

#### Test 6: Generate Digital ID
```bash
curl -X POST "http://localhost:8000/api/tourists/generate-digital-id" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, blockchain digital ID generated

### 📍 Location & Geofencing Testing

#### Test 7: Update Location
```bash
curl -X POST "http://localhost:8000/api/geofencing/update-location" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 28.6139,
    "longitude": 77.2090,
    "accuracy": 10.0,
    "altitude": 100.0,
    "speed": 5.0,
    "heading": 90.0
  }'
```

**Expected Result**: Status 200, location updated with safety status

#### Test 8: Get Current Location
```bash
curl -X GET "http://localhost:8000/api/geofencing/current-location" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, current location data

#### Test 9: Get Geofence Zones
```bash
curl -X GET "http://localhost:8000/api/geofencing/geofence-zones"
```

**Expected Result**: Status 200, list of geofence zones

#### Test 10: Get Safety Status
```bash
curl -X GET "http://localhost:8000/api/geofencing/safety-status" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, safety status and risk assessment

### 🚨 SOS & Emergency Testing

#### Test 11: Trigger SOS Alert
```bash
curl -X POST "http://localhost:8000/api/sos/panic-button" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 28.6139,
    "longitude": 77.2090,
    "description": "Emergency test - need help",
    "location_description": "Near Red Fort, Delhi"
  }'
```

**Expected Result**: Status 200, SOS alert triggered, incident created

#### Test 12: Get Emergency Status
```bash
curl -X GET "http://localhost:8000/api/sos/emergency-status" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, emergency status information

#### Test 13: Report Incident
```bash
curl -X POST "http://localhost:8000/api/sos/report-incident" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "incident_type": "theft",
    "severity": "medium",
    "description": "Wallet stolen at market",
    "location_lat": 28.6139,
    "location_lng": 77.2090,
    "location_description": "Chandni Chowk Market"
  }'
```

**Expected Result**: Status 200, incident reported successfully

#### Test 14: Get Emergency Contacts
```bash
curl -X GET "http://localhost:8000/api/sos/emergency-contacts" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, emergency contact information

### 🤖 AI Monitoring Testing

#### Test 15: Detect Anomalies
```bash
curl -X POST "http://localhost:8000/api/ai-monitoring/detect-anomalies" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "hours_back": 24
  }'
```

**Expected Result**: Status 200, anomaly analysis results

#### Test 16: Analyze Behavior Patterns
```bash
curl -X GET "http://localhost:8000/api/ai-monitoring/behavior-patterns?days_back=7" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, behavior pattern analysis

#### Test 17: Risk Assessment
```bash
curl -X GET "http://localhost:8000/api/ai-monitoring/risk-assessment" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Result**: Status 200, risk assessment results

### 🏛️ Authority Dashboard Testing

**Note**: Use authority token for these tests

#### Test 18: Get Authority Dashboard
```bash
curl -X GET "http://localhost:8000/api/authority/dashboard" \
  -H "Authorization: Bearer $AUTHORITY_TOKEN"
```

**Expected Result**: Status 200, dashboard data

#### Test 19: Get Active Tourists
```bash
curl -X GET "http://localhost:8000/api/authority/active-tourists" \
  -H "Authorization: Bearer $AUTHORITY_TOKEN"
```

**Expected Result**: Status 200, list of active tourists

#### Test 20: Get Emergency Alerts
```bash
curl -X GET "http://localhost:8000/api/authority/emergency-alerts" \
  -H "Authorization: Bearer $AUTHORITY_TOKEN"
```

**Expected Result**: Status 200, active emergency alerts

#### Test 21: Get System Stats
```bash
curl -X GET "http://localhost:8000/api/authority/system-stats" \
  -H "Authorization: Bearer $AUTHORITY_TOKEN"
```

**Expected Result**: Status 200, system statistics

### 🔗 Blockchain Testing

#### Test 22: Verify Digital ID
```bash
curl -X GET "http://localhost:8000/api/blockchain/verify/{digital_id_hash}"
```

**Expected Result**: Status 200, digital ID verification result

#### Test 23: Get Blockchain Stats
```bash
curl -X GET "http://localhost:8000/api/blockchain/stats" \
  -H "Authorization: Bearer $AUTHORITY_TOKEN"
```

**Expected Result**: Status 200, blockchain statistics

#### Test 24: Blockchain Health Check
```bash
curl -X GET "http://localhost:8000/api/blockchain/health"
```

**Expected Result**: Status 200, blockchain service health

## 🧪 Automated Testing

### Run All Tests
```bash
python test_runner.py
```

### Run Specific Test Categories
```bash
# Check dependencies
python test_runner.py check

# Run API tests only
python test_runner.py api

# Run specific test file
python test_runner.py specific test_auth.py
```

### Run Tests with Coverage
```bash
pytest tests/ -v --cov=. --cov-report=html
```

## 🔍 Testing Checklist

### ✅ Authentication & Authorization
- [ ] Tourist registration works
- [ ] Authority registration works
- [ ] Login returns valid JWT token
- [ ] Protected endpoints require authentication
- [ ] Role-based access control works
- [ ] Token refresh works

### ✅ Tourist Management
- [ ] Profile retrieval works
- [ ] Profile updates work
- [ ] Digital ID generation works
- [ ] Location history works
- [ ] Statistics work

### ✅ Location & Geofencing
- [ ] Location updates work
- [ ] Current location retrieval works
- [ ] Geofence zone creation works (authority only)
- [ ] Safety status calculation works
- [ ] Violation detection works

### ✅ SOS & Emergency
- [ ] SOS panic button works
- [ ] Emergency status tracking works
- [ ] Incident reporting works
- [ ] Emergency contacts work
- [ ] Incident history works

### ✅ AI Monitoring
- [ ] Anomaly detection works
- [ ] Behavior pattern analysis works
- [ ] Risk assessment works
- [ ] Predictive alerts work

### ✅ Authority Dashboard
- [ ] Dashboard data loads
- [ ] Active tourists list works
- [ ] Emergency alerts work
- [ ] System statistics work
- [ ] Tourist details work

### ✅ Blockchain
- [ ] Digital ID generation works
- [ ] Digital ID verification works
- [ ] Blockchain stats work
- [ ] Health check works

### ✅ Security & Performance
- [ ] Rate limiting works
- [ ] Input validation works
- [ ] SQL injection protection works
- [ ] XSS protection works
- [ ] Response times are acceptable

## 🐛 Common Issues & Solutions

### Issue: Database Connection Error
**Solution**: Ensure PostgreSQL is running and connection string is correct

### Issue: Redis Connection Error
**Solution**: Ensure Redis is running and accessible

### Issue: JWT Token Expired
**Solution**: Re-login to get a new token

### Issue: Permission Denied
**Solution**: Check user role and endpoint permissions

### Issue: Rate Limit Exceeded
**Solution**: Wait for rate limit window to reset or adjust limits

## 📊 Performance Testing

### Load Testing with Apache Bench
```bash
# Test authentication endpoint
ab -n 100 -c 10 -H "Content-Type: application/json" \
  -p auth_data.json http://localhost:8000/api/auth/login

# Test location update endpoint
ab -n 1000 -c 50 -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -p location_data.json http://localhost:8000/api/geofencing/update-location
```

### Memory Usage Monitoring
```bash
# Monitor memory usage
docker stats tourist_safety_app

# Check logs
docker logs tourist_safety_app
```

## 🎯 Success Criteria

- ✅ All API endpoints respond correctly
- ✅ Authentication and authorization work
- ✅ Data persistence works
- ✅ Real-time features work
- ✅ Security measures are effective
- ✅ Performance is acceptable
- ✅ Error handling is proper
- ✅ Documentation is accurate

---

**Happy Testing! 🚀**

For issues or questions, check the logs or create an issue in the repository.

