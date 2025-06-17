### Script was create for VM Linux (10.100.250.9) that we have on bastion
### The purpose is always upddate the project with flask
### I was created a script to perform a daily git pull in a specific directory

#!/bin/bash
set -e
set -x

# Directory Repo on vm
REPO_DIR="/opt/lib/lib-messages-service"

# Save log of the day
LOG_DIR="/opt/logs_daily_pull/"
LOG_FILE="$LOG_DIR/daily_git_pull.log"


# Create directory if not exist
mkdir -p "$LOG_DIR"

# Starting git
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Starting git pull..." >> "$LOG_FILE" 2>&1
echo "Current directory: $(pwd)" >> "$LOG_FILE" 2>&1
echo "Repo directory: $REPO_DIR" >> "$LOG_FILE" 2>&1

# Change directory
cd "$REPO_DIR" || { echo "Error: directory not found." >> "$LOG_FILE" 2>&1; exit 1;}>

# Git Pull
if git pull origin homolog; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Git pull finished successfully." >> "$LOG_FILE" 2>&1
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Error: Git pull failed." >> "$LOG_FILE" 2>&1
    exit 1
fi


set +x
