#!/bin/bash
# Setup automated backups using cron

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_SCRIPT="$SCRIPT_DIR/backup_neon.sh"
CRON_LOG="/var/log/neon_backup.log"
CRON_SCHEDULE_DAILY="0 2 * * *"  # Daily at 2 AM UTC
CRON_SCHEDULE_HOURLY="0 * * * *"  # Hourly

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Neon Database Backup Cron Setup${NC}"
echo "=================================="

# Check if script exists
if [ ! -f "$BACKUP_SCRIPT" ]; then
    echo -e "${RED}Error: Backup script not found at $BACKUP_SCRIPT${NC}"
    exit 1
fi

# Make script executable
chmod +x "$BACKUP_SCRIPT"
echo -e "${GREEN}✓${NC} Backup script is executable"

# Check if running as root (required for cron setup)
if [ "$EUID" -ne 0 ]; then
    echo -e "${YELLOW}Warning: This script should be run as root to setup cron jobs${NC}"
    echo "Run with: sudo $0"
    exit 1
fi

# Create log directory
mkdir -p "$(dirname "$CRON_LOG")"
touch "$CRON_LOG"
chmod 666 "$CRON_LOG"
echo -e "${GREEN}✓${NC} Log file created: $CRON_LOG"

# Get current user
CURRENT_USER="${SUDO_USER:-$USER}"

# Create cron job for daily backups
echo ""
echo "Setting up daily backup cron job..."
echo "Schedule: $CRON_SCHEDULE_DAILY (2 AM UTC)"

# Create temporary cron file
TEMP_CRON=$(mktemp)
crontab -u "$CURRENT_USER" -l > "$TEMP_CRON" 2>/dev/null || true

# Check if job already exists
if grep -q "$BACKUP_SCRIPT" "$TEMP_CRON"; then
    echo -e "${YELLOW}Warning: Backup cron job already exists${NC}"
    echo "Existing cron entries:"
    grep "$BACKUP_SCRIPT" "$TEMP_CRON" || true
else
    # Add daily backup job
    echo "$CRON_SCHEDULE_DAILY $BACKUP_SCRIPT >> $CRON_LOG 2>&1" >> "$TEMP_CRON"
    crontab -u "$CURRENT_USER" "$TEMP_CRON"
    echo -e "${GREEN}✓${NC} Daily backup cron job added"
fi

# Optional: Setup hourly incremental backups
echo ""
read -p "Setup hourly incremental backups? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Setting up hourly backup cron job..."
    echo "Schedule: $CRON_SCHEDULE_HOURLY (every hour)"
    
    # Create incremental backup script
    INCREMENTAL_SCRIPT="$SCRIPT_DIR/backup_neon_incremental.sh"
    cat > "$INCREMENTAL_SCRIPT" << 'EOF'
#!/bin/bash
# Incremental backup script (hourly)

set -e

BACKUP_DIR="${BACKUP_DIR:-.backups}"
DATABASE_URL="${DATABASE_URL}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ai_seo_agent_incremental_$TIMESTAMP.sql.gz"
LOG_FILE="$BACKUP_DIR/backup_incremental.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $@" >> "$LOG_FILE"
}

log "Starting incremental backup..."

if pg_dump "$DATABASE_URL" 2>> "$LOG_FILE" | gzip > "$BACKUP_FILE"; then
    log "Incremental backup completed: $BACKUP_FILE"
else
    log "Incremental backup failed"
    exit 1
fi

# Keep only last 24 hourly backups
find "$BACKUP_DIR" -name "ai_seo_agent_incremental_*.sql.gz" -type f -mtime +1 -delete
log "Cleaned up old incremental backups"
EOF
    
    chmod +x "$INCREMENTAL_SCRIPT"
    echo -e "${GREEN}✓${NC} Incremental backup script created"
    
    # Add hourly job
    TEMP_CRON=$(mktemp)
    crontab -u "$CURRENT_USER" -l > "$TEMP_CRON" 2>/dev/null || true
    
    if ! grep -q "$INCREMENTAL_SCRIPT" "$TEMP_CRON"; then
        echo "$CRON_SCHEDULE_HOURLY $INCREMENTAL_SCRIPT >> $CRON_LOG 2>&1" >> "$TEMP_CRON"
        crontab -u "$CURRENT_USER" "$TEMP_CRON"
        echo -e "${GREEN}✓${NC} Hourly backup cron job added"
    fi
fi

# Cleanup
rm -f "$TEMP_CRON"

# Display current cron jobs
echo ""
echo -e "${GREEN}Current backup cron jobs:${NC}"
crontab -u "$CURRENT_USER" -l | grep -E "(backup_neon|BACKUP)" || echo "No backup jobs found"

# Test the backup script
echo ""
read -p "Run test backup now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Running test backup..."
    "$BACKUP_SCRIPT"
fi

echo ""
echo -e "${GREEN}Setup completed!${NC}"
echo ""
echo "Backup configuration:"
echo "  Script: $BACKUP_SCRIPT"
echo "  Log file: $CRON_LOG"
echo "  Daily schedule: $CRON_SCHEDULE_DAILY"
echo ""
echo "To view cron logs:"
echo "  tail -f $CRON_LOG"
echo ""
echo "To modify cron jobs:"
echo "  crontab -e"
echo ""
echo "To remove cron jobs:"
echo "  crontab -r"
