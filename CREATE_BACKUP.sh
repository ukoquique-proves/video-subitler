#!/bin/bash
# Backup script for Video_Subtitler project
# Excludes large media files and virtual environment

PROJECT_NAME=$(basename "$(pwd)")
BACKUP_DIR="../${PROJECT_NAME}_backup"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo "🔄 Creating backup of $PROJECT_NAME..."
echo "📁 Target: $BACKUP_DIR"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Copy files, excluding large/generated files
rsync -av \
  --exclude='.venv' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='*.pyo' \
  --exclude='*.mp4' \
  --exclude='*.mov' \
  --exclude='*.avi' \
  --exclude='*.mkv' \
  --exclude='*.webm' \
  --exclude='*.mp3' \
  --exclude='*.wav' \
  --exclude='*.flac' \
  --exclude='output/*.mp4' \
  --exclude='output/*.mp3' \
  --exclude='test_*.mp4' \
  --exclude='.git' \
  --exclude='*.log' \
  --exclude='output/gpt_log' \
  --exclude='_model_cache' \
  . "$BACKUP_DIR/"

# Count files
FILE_COUNT=$(find "$BACKUP_DIR" -type f | wc -l)
BACKUP_SIZE=$(du -sh "$BACKUP_DIR" | cut -f1)

echo ""
echo "✅ Backup complete!"
echo "📊 Files: $FILE_COUNT"
echo "📦 Size: $BACKUP_SIZE"
echo "📍 Location: $BACKUP_DIR"
