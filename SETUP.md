# Setup Guide for Data Structure Visualization Platform Backend

## System Dependencies (Manjaro/Arch-based)

Install the following system packages using `pacman`:

```bash
# Docker for sandbox execution
sudo pacman -S docker

# Python and pip (if not already installed)
sudo pacman -S python python-pip

# Optional: g++ for local development/testing (Docker handles this in production)
sudo pacman -S gcc
```

### Docker Setup

After installing Docker, you need to:

1. **Start and enable Docker service:**
   ```bash
   sudo systemctl start docker
   sudo systemctl enable docker
   ```

2. **Add your user to the docker group** (to run Docker without sudo):
   ```bash
   sudo usermod -aG docker $USER
   ```
   Then log out and log back in (or run `newgrp docker`) for the changes to take effect.

3. **Verify Docker is working:**
   ```bash
   docker --version
   docker ps
   ```

## Python Virtual Environment Setup

1. **Navigate to the backend directory:**
   ```bash
   cd /home/daniel/MEGA/my-git/github/DS-visualization-platform/backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```

4. **Upgrade pip:**
   ```bash
   pip install --upgrade pip
   ```

5. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Backend

1. **Make sure Docker is running:**
   ```bash
   sudo systemctl status docker
   ```

2. **Activate your virtual environment** (if not already active):
   ```bash
   source venv/bin/activate
   ```

3. **Start the FastAPI server:**
   ```bash
   uvicorn main:app --reload
   ```

   Or specify host and port:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Access the API:**
   - API docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc
   - Root endpoint: http://localhost:8000/

## Testing the Setup

You can test if everything is working by:

1. **Check if the server starts:**
   ```bash
   curl http://localhost:8000/
   ```

2. **Test the structures endpoint:**
   ```bash
   curl http://localhost:8000/structures
   ```

3. **Test code execution** (example):
   ```bash
   curl -X POST http://localhost:8000/run \
     -H "Content-Type: application/json" \
     -d '{"code": "st.push(1);\nst.push(2);\nst.push(3);", "language": "cpp"}'
   ```

## Troubleshooting

### Docker Issues

- **"Cannot connect to Docker daemon"**: Make sure Docker service is running (`sudo systemctl start docker`)
- **"Permission denied"**: Add your user to the docker group (see Docker Setup above)
- **Docker image build fails**: The system will automatically fall back to subprocess execution (less secure, for development only)

### Python Issues

- **Import errors**: Make sure you're in the virtual environment and all dependencies are installed
- **Port already in use**: Change the port with `--port 8001` or kill the process using port 8000

### Fallback Mode

If Docker is not available, the system will automatically use subprocess execution. This is less secure and should only be used for development. You'll see a message: "Docker not available, using subprocess executor"

