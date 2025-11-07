"""
Code execution module with sandbox support.
Handles execution of user code in a safe environment.
"""
import os
from typing import Optional

from models import CodeExecutionRequest, ExecutionResult, StructureType
from runner.sandbox import SandboxExecutor, SubprocessExecutor

TEMPLATE_PATH = "runner/templates/stack_template.cpp"

# Global executor instance (lazy initialization)
_executor: Optional[SandboxExecutor | SubprocessExecutor] = None


def get_executor() -> SandboxExecutor | SubprocessExecutor:
    """Get or create the code executor.
    
    Tries to use Docker-based sandbox first, falls back to subprocess if Docker is unavailable.
    
    Returns:
        SandboxExecutor or SubprocessExecutor instance
    """
    global _executor
    if _executor is None:
        try:
            _executor = SandboxExecutor()
            print("Using Docker-based sandbox executor")
        except Exception as e:
            print(f"Docker not available, using subprocess executor: {e}")
            _executor = SubprocessExecutor()
    return _executor


def run_student_code(
    student_code: str,
    language: str = "cpp",
    structure_type: Optional[StructureType] = None,
    timeout: int = 5
) -> ExecutionResult:
    """Execute student code and return structured results with snapshots.
    
    Args:
        student_code: User code to execute
        language: Programming language ("cpp" or "python")
        structure_type: Expected data structure type (optional)
        timeout: Execution timeout in seconds
    
    Returns:
        ExecutionResult with snapshots and execution status
    """
    executor = get_executor()
    
    if language == "cpp":
        template_path = TEMPLATE_PATH
        if not os.path.exists(template_path):
            return ExecutionResult(
                status="sandbox_error",
                error=f"Template file not found: {template_path}"
            )
        
        if isinstance(executor, SandboxExecutor):
            result = executor.execute_cpp(student_code, template_path, timeout=timeout)
        else:
            result = executor.execute_cpp(student_code, template_path, timeout=timeout)
    
    elif language == "python":
        if isinstance(executor, SandboxExecutor):
            result = executor.execute_python(student_code, timeout=timeout)
        else:
            # Subprocess executor doesn't support Python yet
            return ExecutionResult(
                status="sandbox_error",
                error="Python execution requires Docker sandbox"
            )
    
    else:
        return ExecutionResult(
            status="sandbox_error",
            error=f"Unsupported language: {language}"
        )
    
    # If structure_type was provided, update snapshots
    if structure_type and result.snapshots:
        for snapshot in result.snapshots:
            snapshot.structure_type = structure_type
    
    return result
