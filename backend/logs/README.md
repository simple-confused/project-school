# Logging Directory

This directory contains application log files for the Multi-School Management System.

## Log Files

### 1. **general.log**
- **Purpose**: General application activities and info-level messages
- **Rotation**: 10 MB max, 5 backup files
- **Contains**: General API requests, successful operations, system info

### 2. **auth.log**
- **Purpose**: Authentication and user management activities
- **Rotation**: 10 MB max, 5 backup files
- **Contains**:
  - User registration (schools, students, staff)
  - Login attempts (success and failure)
  - Logout events
  - User account creation
  - Token refresh activities

### 3. **api.log**
- **Purpose**: API-specific operations
- **Rotation**: 10 MB max, 5 backup files
- **Contains**:
  - CRUD operations (Create, Read, Update, Delete)
  - Dashboard access logs
  - API endpoint hits
  - Query operations

### 4. **security.log**
- **Purpose**: Security-related events and warnings
- **Rotation**: 10 MB max, 10 backup files
- **Contains**:
  - Permission denied attempts
  - Invalid login attempts
  - Duplicate resource creation attempts
  - Unauthorized access attempts
  - Data deletion attempts
  - Subscription violations

### 5. **errors.log**
- **Purpose**: Application errors and exceptions
- **Rotation**: 10 MB max, 10 backup files
- **Contains**:
  - Exception stack traces
  - Database errors
  - Validation failures
  - System errors

## Log Format

All logs follow this format:
```
[LEVEL] TIMESTAMP | MODULE | FUNCTION:LINE | MESSAGE
```

Example:
```
[INFO] 2025-06-15 10:30:45 | school.auth | post:45 | User login successful | User: admin (ID: 1) | Role: superuser | IP: 127.0.0.1
```

## Log Levels

- **DEBUG**: Detailed information for debugging (not used in production)
- **INFO**: General informational messages about system operation
- **WARNING**: Warning messages for non-critical issues
- **ERROR**: Error messages for serious problems
- **CRITICAL**: Critical issues requiring immediate attention

## Viewing Logs

### View real-time logs:
```bash
# Linux/Mac
tail -f logs/general.log

# Windows PowerShell
Get-Content logs\general.log -Wait -Tail 50
```

### Search logs:
```bash
# Linux/Mac
grep "ERROR" logs/errors.log

# Windows PowerShell
Select-String -Path logs\errors.log -Pattern "ERROR"
```

### View last 100 lines:
```bash
# Linux/Mac
tail -100 logs/api.log

# Windows PowerShell
Get-Content logs\api.log -Tail 100
```

## Important Notes

1. **Do NOT commit log files to Git**: These files are gitignored
2. **Log Rotation**: Old logs are automatically renamed (e.g., `general.log.1`, `general.log.2`)
3. **Disk Space**: Monitor log directory size, especially `errors.log` and `security.log`
4. **Sensitive Data**: Logs intentionally avoid logging passwords or sensitive personal data
5. **Production**: In production, consider using centralized logging (e.g., ELK Stack, CloudWatch)

## Maintenance

### Clear old logs:
```bash
# Linux/Mac
rm logs/*.log.*

# Windows PowerShell
Remove-Item logs\*.log.*
```

### Archive logs:
```bash
# Create a backup archive
tar -czf logs_backup_$(date +%Y%m%d).tar.gz logs/
```

## Log Monitoring Best Practices

1. Regularly check `errors.log` for application issues
2. Monitor `security.log` for suspicious activities
3. Use `auth.log` to track user activities and audit trails
4. Review `api.log` for performance bottlenecks
5. Set up alerts for critical errors in production
