# Biometric Integration

ZKTeco Biometric Device Integration for Frappe HRMS.

## Features

- Connect to ZKTeco biometric devices
- Sync attendance records to HRMS Employee Checkin
- Automatic scheduled sync
- REST API for external integrations
- Device user management

## Installation

```bash
bench get-app biometric_integration /path/to/biometric_integration
bench --site your-site install-app biometric_integration
```

## Configuration

1. Go to **Biometric Device** doctype
2. Add your device with IP, port, and password
3. Map employees using `attendance_device_id` field
4. Click **Test Connection** then **Sync Now**

## License

MIT
