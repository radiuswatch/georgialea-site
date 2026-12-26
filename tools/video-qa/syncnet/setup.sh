#!/bin/sh
# One-time setup for the SyncNet lip sync check (about 250 MB with PyTorch for CPU).
set -e
cd "$(dirname "$0")"
pip install -q torch --index-url https://download.pytorch.org/whl/cpu
pip install -q python_speech_features scipy opencv-python-headless
mkdir -p data
[ -s data/syncnet_v2.model ] || curl -s -o data/syncnet_v2.model https://www.robots.ox.ac.uk/~vgg/software/lipsync/data/syncnet_v2.model
echo "SyncNet ready"
