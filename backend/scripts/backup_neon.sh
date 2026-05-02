#!/bin/bash
# Neon Database Backup Script
# Performs daily full backups and maintains backup history

set -e

# Configuration
BACKUP_DIR="${BACKUP_DIR:-.backups}"
DATABASE_URL="${DATABASE_URL}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ai_seo_agent_$TIMESTAMP.sql.gz"
LOG_FILE="$BACKUP_DIR/backup.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging function
log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    case $level in
        INFO)
            echo -e "${GREEN}[INFO]${NC} $timestamp - $message" | tee -a "$LOG_FILE"
            ;;
        WARN)
            echo -e "${YELLOW}[WARN]${NC} $timestamp - $message" | tee -a "$LOG_FILE"
            ;;
        ERROR)
            echo -e "${RED}[ERROR]${NC} $timestamp - $message" | tee -a "$LOG_FILE"
            ;;
    esac
}

# Error handler
error_exit() {
    log ERROR "$1"
    exit 1
}

# Check prerequisites
check_prerequisites() {
    log INFO "Checking prerequisites..."
    
    if ! command -v pg_dump &> /dev/null; then
        error_exit "pg_dump not found. Please install PostgreSQL client tools."
    fi
    
    if [ -z "$DATABASE_URL" ]; then
        error_exit "DATABASE_URL environment variable not set"
    fi
    
    log INFO "Prerequisites check passed"
}

# Create backup directory
create_backup_dir() {
    if [ ! -d "$BACKUP_DIR" ]; then
        log INFO "Creating backup directory: $BACKUP_DIR"
        mkdir -p "$BACKUP_DIR"
    fi
}

# Perform backup
perform_backup() {
    log INFO "Starting backup..."
    log INFO "Backup file: $BACKUP_FILE"
    
    if pg_dump "$DATABASE_URL" 2>> "$LOG_FILE" | gzip > "$BACKUP_FILE"; then
        log INFO "Backup completed successfully"
        return 0
    else
        error_exit "Backup failed"
    fi
}

# Verify backup
verify_backup() {
    log INFO "Verifying backup..."
    
    if [ ! -f "$BACKUP_FILE" ]; then
        error_exit "Backup file not found: $BACKUP_FILE"
    fi
    
    local file_size=$(du -h "$BACKUP_FILE" | cut -f1)
    log INFO "Backup size: $file_size"
    
    # Check if file is valid gzip
    if gzip -t "$BACKUP_FILE" 2>> "$LOG_FILE"; then
        log INFO "Backup integrity verified"
        return 0
    else
        error_exit "Backup file is corrupted"
    fi
}

# Cleanup old backups
cleanup_old_backups() {
    log INFO "Cleaning up backups older than $RETENTION_DAYS days..."
    
    local count=0
    while IFS= read -r file; do
        log INFO "Removing old backup: $(basename $file)"
        rm -f "$file"
        ((count++))
    done < <(find "$BACKUP_DIR" -name "ai_seo_agent_*.sql.gz" -type f -mtime +$RETENTION_DAYS)
    
    if [ $count -gt 0 ]; then
        log INFO "Removed $count old backup(s)"
    else
        log INFO "No old backups to remove"
    fi
}

# Generate backup report
generate_report() {
    log INFO "Generating backup report..."
    
    local backup_count=$(find "$BACKUP_DIR" -name "ai_seo_agent_*.sql.gz" -type f | wc -l)
    local total_size=$(du -sh "$BACKUP_DIR" | cut -f1)
    
    log INFO "Backup report:"
    log INFO "  Total backups: $backup_count"
    log INFO "  Total size: $total_size"
    log INFO "  Latest backup: $(basename $BACKUP_FILE)"
    
    # List recent backups
    log INFO "Recent backups:"
    find "$BACKUP_DIR" -name "ai_seo_agent_*.sql.gz" -type f -printf '%T@ %p\n' | \
        sort -rn | head -5 | while read -r timestamp file; do
        local size=$(du -h "$file" | cut -f1)
        local date=$(date -d @${timestamp%.*} '+%Y-%m-%d %H:%M:%S')
        log INFO "  $date - $(basename $file) ($size)"
    done
}

# Main execution
main() {
    log INFO "=========================================="
    log INFO "Neon Database Backup Script"
    log INFO "=========================================="
    
    check_prerequisites
    create_backup_dir
    perform_backup
    verify_backup
    cleanup_old_backups
    generate_report
    
    log INFO "=========================================="
    log INFO "Backup process completed successfully"
    log INFO "=========================================="
}

# Run main function
main "$@"
