#!/bin/bash

# Setup script for DS Visualization Platform Backend
# For Manjaro/Arch-based systems

set -e

echo "=== DS Visualization Platform Backend Setup ==="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run this script as root"
   exit 1
fi

# Check for Python
if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null; then
    echo "Python is not installed. Installing..."
    sudo pacman -S python python-pip
else
    echo "✓ Python is installed"
fi

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Installing..."
    sudo pacman -S docker
    echo "Starting Docker service..."
    sudo systemctl start docker
    sudo systemctl enable docker
    echo "Adding user to docker group..."
    sudo usermod -aG docker $USER
    echo "⚠ Please log out and log back in for Docker group changes to take effect"
else
    echo "✓ Docker is installed"
fi

# Check if Docker service is running
if ! sudo systemctl is-active --quiet docker; then
    echo "Starting Docker service..."
    sudo systemctl start docker
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start the server:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Start the server: uvicorn main:app --reload"
echo ""
echo "If you were added to the docker group, please log out and log back in first."

