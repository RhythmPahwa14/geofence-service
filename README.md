# Geofence Event Processing Service

A Python-based service that monitors vehicle GPS locations and detects when vehicles enter or exit predefined geographic zones. This service provides real-time geofencing capabilities through a REST API interface.

---

## Features

- Real-time GPS location tracking via REST APIs  
- Automatic detection of zone ENTER and EXIT events  
- Vehicle-wise current status tracking  
- Complete event history for each vehicle  
- Timestamp validation to prevent out-of-sequence updates  
- Multi-zone and overlapping zone support  

---

## Technology Stack

- Python 3.10+
- Flask (REST API Framework)
- JSON (Data Format)
- Ray-casting Algorithm for point-in-polygon detection

---

## Project Structure

```
geofence-service/
├── app.py
├── README.md
├── requirements.txt
└── future_improvements.txt
```

---

## Getting Started

### Prerequisites

Ensure that Python 3.10 or above is installed.

Check Python version:

```powershell
python --version
```

---

### Installation & Setup

1. Open PowerShell and navigate to the project folder:

```powershell
cd D:\geofence-service
```

2. Install the required dependency:

```powershell
python -m pip install flask
```

3. Run the application:

```powershell
python app.py
```

4. The service will start at:

```
http://127.0.0.1:5000
```

Keep this terminal open while using the APIs.

---

## API Reference

### 1. Submit Vehicle Location (ENTER / EXIT Detection)

**Method:** POST  
**Endpoint:**

```
/events/location
```

**Headers:**

```
Content-Type: application/json
```

**Request Body:**

```json
{
  "vehicleId": "TX-1",
  "lat": 28.75,
  "lon": 77.15,
  "timestamp": "2025-11-28T12:00:00Z"
}
```

**Response (Zone Entry Example):**

```json
{
  "status": "ok",
  "vehicleId": "TX-1",
  "currentZones": ["zone1"],
  "enteredZones": ["zone1"],
  "exitedZones": []
}
```

---

### 2. Get Vehicle Status

**Method:** GET  
**Endpoint:**

```
/vehicles/{vehicleId}/status
```

**Example:**

```
/vehicles/TX-1/status
```

**Response:**

```json
{
  "vehicleId": "TX-1",
  "lastLocation": {
    "lat": 28.75,
    "lon": 77.15,
    "timestamp": "2025-11-28T12:00:00+00:00"
  },
  "currentZones": ["zone1"]
}
```

---

### 3. Get Vehicle Event History

**Method:** GET  
**Endpoint:**

```
/vehicles/{vehicleId}/events
```

**Example:**

```
/vehicles/TX-1/events
```

**Response:**

```json
[
  {
    "vehicleId": "TX-1",
    "type": "ENTER",
    "zoneId": "zone1",
    "timestamp": "2025-11-28T12:00:00+00:00"
  },
  {
    "vehicleId": "TX-1",
    "type": "EXIT",
    "zoneId": "zone1",
    "timestamp": "2025-11-28T12:10:00+00:00"
  }
]
```

---

## Testing with Postman

1. Create a new request in Postman  
2. Select method (POST or GET)  
3. Enter the API URL  
4. Add header for POST:  
   `Content-Type : application/json`
5. Add request body in raw JSON format  
6. Click **Send** to view the response  

---

## Predefined Zones

- Zone 1: Latitude 28.7 to 28.8, Longitude 77.1 to 77.2  
- Zone 2: Latitude 28.6 to 28.65, Longitude 77.0 to 77.05  

Zones are defined as rectangular polygons in the source code.

---

## System Behavior

### Timestamp Handling
- Timestamps must follow ISO 8601 format  
- Older timestamps are ignored automatically  
- Prevents incorrect event generation  

### Zone Detection
- Ray-casting algorithm is used for accurate detection  
- Vehicles can exist in multiple zones  
- Entry and exit events are detected instantly  

### Data Storage
- All vehicle data is stored in memory  
- No persistent database is used  
- Data resets when the application restarts  

---

## Error Responses

| Error Type | HTTP Code | Description |
|------------|-----------|-------------|
| Invalid JSON | 400 | Malformed request body |
| Invalid Coordinates | 400 | Latitude or longitude out of range |
| Missing Vehicle ID | 400 | vehicleId is missing |
| Invalid Timestamp | 400 | Timestamp format incorrect |
| Vehicle Not Found | 404 | Vehicle data not available |

---

## Performance Considerations

This implementation is suitable for development and low-traffic environments. For large-scale deployment, the following should be added:

- Persistent database storage
- Authentication and authorization
- Rate limiting
- Centralized logging
- Horizontal scaling and load balancing

---

## Development Notes

- In-memory storage is used for simplicity  
- REST-based architecture for easy integration  
- Minimal external dependencies  
- Designed for clarity and extensibility  


