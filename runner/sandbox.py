"""
Docker-based sandbox for safe code execution.
Provides isolation and resource limits for running user code.
"""
import json
import os
import subprocess
import tempfile
import time
from typing import Dict, Optional, Tuple

import docker
from models import ExecutionResult, Snapshot, StructureType


class SandboxExecutor:
    """Manages Docker-based sandbox execution of user code."""
    
    def __init__(self, docker_client: Optional[docker.DockerClient] = None):
        """Initialize the sandbox executor.
        
        Args:
            docker_client: Optional Docker client. If None, creates a new one.
        """
        try:
            self.client = docker_client or docker.from_env()
            self.client.ping()  # Test connection
        except Exception as e:
            raise RuntimeError(f"Failed to connect to Docker: {e}")
        
        self.image_name = "ds-visualizer-sandbox"
        self._ensure_image_exists()
    
    def _ensure_image_exists(self):
        """Ensure the Docker image exists, build if necessary."""
        try:
            self.client.images.get(self.image_name)
        except docker.errors.ImageNotFound:
            print(f"Building Docker image {self.image_name}...")
            self._build_image()
    
    def _build_image(self):
        """Build the Docker image for sandbox execution."""
        dockerfile_content = """FROM gcc:latest

# Install Python and required tools
RUN apt-get update && apt-get install -y \\
    python3 python3-pip \\
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /sandbox

# Create non-root user for security
RUN useradd -m -u 1000 sandbox && chown -R sandbox:sandbox /sandbox
USER sandbox

# Set resource limits via ulimit (handled by Docker run options)
"""
        dockerfile_path = os.path.join(tempfile.gettempdir(), "Dockerfile.sandbox")
        with open(dockerfile_path, "w") as f:
            f.write(dockerfile_content)
        
        try:
            self.client.images.build(
                path=os.path.dirname(dockerfile_path),
                dockerfile=os.path.basename(dockerfile_path),
                tag=self.image_name,
                rm=True
            )
        finally:
            if os.path.exists(dockerfile_path):
                os.remove(dockerfile_path)
    
    def execute_cpp(
        self,
        code: str,
        template_path: str,
        timeout: int = 5,
        memory_limit: str = "128m",
        cpu_limit: float = 1.0
    ) -> ExecutionResult:
        """Execute C++ code in a Docker sandbox.
        
        Args:
            code: User code to execute
            template_path: Path to the C++ template file
            timeout: Execution timeout in seconds
            memory_limit: Memory limit (e.g., "128m")
            cpu_limit: CPU limit (1.0 = 1 CPU core)
        
        Returns:
            ExecutionResult with snapshots and execution status
        """
        # Load template
        with open(template_path, "r") as f:
            template = f.read()
        
        final_code = template.replace("/* STUDENT_CODE */", code)
        
        # Create temporary directory for code
        with tempfile.TemporaryDirectory() as tmpdir:
            code_path = os.path.join(tmpdir, "main.cpp")
            with open(code_path, "w") as f:
                f.write(final_code)
            
            # Copy code into container and execute
            try:
                # First, try to compile
                compile_result = self.client.containers.run(
                    self.image_name,
                    command=["sh", "-c", "cd /sandbox && g++ -std=c++17 -o main main.cpp 2>&1"],
                    volumes={tmpdir: {"bind": "/sandbox", "mode": "rw"}},
                    mem_limit=memory_limit,
                    network_disabled=True,
                    remove=True,
                    detach=False,
                    stdout=True,
                    stderr=True,
                    timeout=10,
                )
                
                compile_output = compile_result.decode('utf-8') if isinstance(compile_result, bytes) else str(compile_result)
                
                # Check if compilation failed (g++ returns non-zero on error, but we check output)
                if "error:" in compile_output.lower() or "undefined" in compile_output.lower():
                    return ExecutionResult(
                        status="compile_error",
                        error=compile_output,
                        stderr=compile_output
                    )
                
                # Compilation succeeded, now run
                run_result = self.client.containers.run(
                    self.image_name,
                    command=["sh", "-c", f"cd /sandbox && timeout {timeout} ./main 2>&1"],
                    volumes={tmpdir: {"bind": "/sandbox", "mode": "rw"}},
                    mem_limit=memory_limit,
                    cpu_period=100000,
                    cpu_quota=int(cpu_limit * 100000),
                    network_disabled=True,
                    remove=True,
                    detach=False,
                    stdout=True,
                    stderr=True,
                    timeout=timeout + 2,
                )
                
                # Parse output
                output = run_result.decode('utf-8') if isinstance(run_result, bytes) else str(run_result)
                stdout_lines = output.split('\n')
                
                # Try to parse snapshots from JSON output
                snapshots = self._parse_snapshots_from_output(stdout_lines)
                
                return ExecutionResult(
                    status="success",
                    snapshots=snapshots,
                    stdout=output,
                    execution_time=None
                )
                
            except docker.errors.ContainerError as e:
                # Container returned non-zero exit code
                error_output = e.stderr.decode('utf-8') if isinstance(e.stderr, bytes) else str(e.stderr)
                if not error_output:
                    error_output = e.stdout.decode('utf-8') if isinstance(e.stdout, bytes) else str(e.stdout)
                
                if "error:" in error_output.lower() or "undefined" in error_output.lower():
                    return ExecutionResult(
                        status="compile_error",
                        error=error_output,
                        stderr=error_output
                    )
                else:
                    return ExecutionResult(
                        status="runtime_error",
                        error=error_output,
                        stderr=error_output
                    )
            
            except docker.errors.APIError as e:
                return ExecutionResult(
                    status="sandbox_error",
                    error=f"Docker API error: {str(e)}"
                )
            
            except Exception as e:
                return ExecutionResult(
                    status="sandbox_error",
                    error=f"Sandbox execution failed: {str(e)}"
                )
    
    def execute_python(
        self,
        code: str,
        timeout: int = 5,
        memory_limit: str = "128m",
        cpu_limit: float = 1.0
    ) -> ExecutionResult:
        """Execute Python code in a Docker sandbox.
        
        Args:
            code: User code to execute
            timeout: Execution timeout in seconds
            memory_limit: Memory limit (e.g., "128m")
            cpu_limit: CPU limit (1.0 = 1 CPU core)
        
        Returns:
            ExecutionResult with snapshots and execution status
        """
        # For Python, we'll need a Python-enabled image
        # For now, use a simple approach with subprocess in a restricted environment
        # In production, use a Python Docker image
        
        with tempfile.TemporaryDirectory() as tmpdir:
            code_path = os.path.join(tmpdir, "main.py")
            with open(code_path, "w") as f:
                f.write(code)
            
            # Use Python Docker image
            python_image = "python:3.11-slim"
            try:
                container = self.client.containers.run(
                    python_image,
                    command=["python3", "/sandbox/main.py"],
                    volumes={tmpdir: {"bind": "/sandbox", "mode": "rw"}},
                    mem_limit=memory_limit,
                    cpu_period=100000,
                    cpu_quota=int(cpu_limit * 100000),
                    network_disabled=True,
                    remove=True,
                    detach=False,
                    stdout=True,
                    stderr=True,
                    timeout=timeout + 2,
                )
                
                output = container.decode('utf-8') if isinstance(container, bytes) else container
                stdout_lines = output.split('\n')
                snapshots = self._parse_snapshots_from_output(stdout_lines)
                
                return ExecutionResult(
                    status="success",
                    snapshots=snapshots,
                    stdout=output
                )
                
            except docker.errors.ContainerError as e:
                error_output = e.stderr.decode('utf-8') if isinstance(e.stderr, bytes) else str(e.stderr)
                if not error_output:
                    error_output = e.stdout.decode('utf-8') if isinstance(e.stdout, bytes) else str(e.stdout)
                return ExecutionResult(
                    status="runtime_error",
                    error=error_output,
                    stderr=error_output
                )
            
            except docker.errors.APIError as e:
                return ExecutionResult(
                    status="sandbox_error",
                    error=f"Docker API error: {str(e)}"
                )
            
            except Exception as e:
                return ExecutionResult(
                    status="sandbox_error",
                    error=f"Sandbox execution failed: {str(e)}"
                )
    
    def _parse_snapshots_from_output(self, output_lines: list) -> list[Snapshot]:
        """Parse snapshots from program output.
        
        Expected format: JSON lines or structured output that can be parsed.
        For now, this is a placeholder that can be extended based on actual output format.
        
        Args:
            output_lines: Lines of output from the executed program
        
        Returns:
            List of Snapshot objects
        """
        snapshots = []
        current_time = time.time()
        
        # Try to parse JSON snapshots
        for i, line in enumerate(output_lines):
            line = line.strip()
            if not line:
                continue
            
            # Try to parse as JSON snapshot
            try:
                data = json.loads(line)
                if isinstance(data, dict) and "elements" in data:
                    snapshot = Snapshot(
                        timestamp=current_time + i * 0.1,  # Simulated timestamps
                        structure_type=StructureType(data.get("structure_type", "stack")),
                        elements=data.get("elements", []),
                        metadata=data.get("metadata", {}),
                        operation=data.get("operation"),
                        operation_details=data.get("operation_details")
                    )
                    snapshots.append(snapshot)
            except json.JSONDecodeError:
                # If not JSON, try to parse simple array format like "[1, 2, 3]"
                if line.startswith("[") and line.endswith("]"):
                    try:
                        elements = json.loads(line)
                        snapshot = Snapshot(
                            timestamp=current_time + i * 0.1,
                            structure_type=StructureType.STACK,
                            elements=elements,
                            metadata={"size": len(elements)}
                        )
                        snapshots.append(snapshot)
                    except json.JSONDecodeError:
                        pass
        
        return snapshots


# Fallback executor using subprocess (for development/testing when Docker is not available)
class SubprocessExecutor:
    """Fallback executor using subprocess (less secure, for development only)."""
    
    def execute_cpp(self, code: str, template_path: str, timeout: int = 5) -> ExecutionResult:
        """Execute C++ code using subprocess (not sandboxed)."""
        import subprocess
        import tempfile
        import os
        import time
        from models import ExecutionResult, Snapshot, StructureType
        
        with open(template_path, "r") as f:
            template = f.read()
        
        final_code = template.replace("/* STUDENT_CODE */", code)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            cpp_path = os.path.join(tmpdir, "main.cpp")
            exe_path = os.path.join(tmpdir, "main.out")
            
            with open(cpp_path, "w") as f:
                f.write(final_code)
            
            # Compile
            compile_proc = subprocess.run(
                ["g++", "-std=c++17", cpp_path, "-o", exe_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            
            if compile_proc.returncode != 0:
                return ExecutionResult(
                    status="compile_error",
                    error=compile_proc.stderr
                )
            
            # Run
            try:
                start_time = time.time()
                run_proc = subprocess.run(
                    [exe_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=timeout,
                )
                execution_time = time.time() - start_time
                
                # Parse snapshots from output
                output_lines = run_proc.stdout.split('\n')
                snapshots = self._parse_snapshots_from_output(output_lines)
                
                return ExecutionResult(
                    status="success",
                    snapshots=snapshots,
                    stdout=run_proc.stdout,
                    stderr=run_proc.stderr,
                    execution_time=execution_time
                )
            
            except subprocess.TimeoutExpired:
                return ExecutionResult(
                    status="timeout",
                    error="Execution exceeded timeout limit"
                )
    
    def _parse_snapshots_from_output(self, output_lines: list) -> list[Snapshot]:
        """Parse snapshots from output (same as SandboxExecutor)."""
        import json
        import time
        from models import Snapshot, StructureType
        
        snapshots = []
        current_time = time.time()
        
        for i, line in enumerate(output_lines):
            line = line.strip()
            if not line:
                continue
            
            try:
                data = json.loads(line)
                if isinstance(data, dict) and "elements" in data:
                    snapshot = Snapshot(
                        timestamp=current_time + i * 0.1,
                        structure_type=StructureType(data.get("structure_type", "stack")),
                        elements=data.get("elements", []),
                        metadata=data.get("metadata", {}),
                        operation=data.get("operation"),
                        operation_details=data.get("operation_details")
                    )
                    snapshots.append(snapshot)
            except json.JSONDecodeError:
                if line.startswith("[") and line.endswith("]"):
                    try:
                        elements = json.loads(line)
                        snapshot = Snapshot(
                            timestamp=current_time + i * 0.1,
                            structure_type=StructureType.STACK,
                            elements=elements,
                            metadata={"size": len(elements)}
                        )
                        snapshots.append(snapshot)
                    except json.JSONDecodeError:
                        pass
        
        return snapshots

