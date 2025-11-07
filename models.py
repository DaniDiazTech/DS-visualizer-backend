"""
Data models for the Data Structure Visualization Platform.
Defines the schema for snapshots, operations, and structure types.
"""
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class StructureType(str, Enum):
    """Supported data structure types."""
    STACK = "stack"
    QUEUE = "queue"
    TREE = "tree"
    LINKED_LIST = "linked_list"
    ARRAY = "array"
    HASH_TABLE = "hash_table"
    GRAPH = "graph"
    HEAP = "heap"


class OperationType(str, Enum):
    """Common operations on data structures."""
    PUSH = "push"
    POP = "pop"
    PEEK = "peek"  # For stack/queue peek operations
    ENQUEUE = "enqueue"
    DEQUEUE = "dequeue"
    INSERT = "insert"
    DELETE = "delete"
    SEARCH = "search"
    UPDATE = "update"
    TRAVERSE = "traverse"
    INIT = "init"
    CLEAR = "clear"


class Snapshot(BaseModel):
    """Represents a snapshot of a data structure at a specific point in time."""
    timestamp: float = Field(..., description="Timestamp when the snapshot was taken (in seconds)")
    structure_type: StructureType = Field(..., description="Type of data structure")
    structure_id: Optional[str] = Field(None, description="Identifier for the structure (if multiple)")
    elements: List[Any] = Field(..., description="Current elements in the structure")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata (e.g., size, capacity, properties)")
    operation: Optional[OperationType] = Field(None, description="Operation that led to this snapshot")
    operation_details: Optional[Dict[str, Any]] = Field(None, description="Details about the operation (e.g., value pushed, index accessed)")


class ExecutionResult(BaseModel):
    """Result of code execution."""
    status: str = Field(..., description="Status: 'success', 'compile_error', 'runtime_error', 'timeout', 'sandbox_error'")
    snapshots: List[Snapshot] = Field(default_factory=list, description="List of snapshots captured during execution")
    stdout: Optional[str] = Field(None, description="Standard output from execution")
    stderr: Optional[str] = Field(None, description="Standard error from execution")
    error: Optional[str] = Field(None, description="Error message if execution failed")
    execution_time: Optional[float] = Field(None, description="Execution time in seconds")


class CodeExecutionRequest(BaseModel):
    """Request model for code execution."""
    code: str = Field(..., description="User code to execute")
    language: str = Field(default="cpp", description="Programming language: 'cpp' or 'python'")
    structure_type: Optional[StructureType] = Field(None, description="Expected data structure type")
    timeout: int = Field(default=5, description="Execution timeout in seconds")


class StructureInfo(BaseModel):
    """Information about a supported data structure."""
    type: StructureType
    name: str
    description: str
    operations: List[OperationType]
    template_available: bool = Field(default=False, description="Whether a template is available")


class VisualizationData(BaseModel):
    """Data for visualization."""
    snapshots: List[Snapshot] = Field(..., description="List of snapshots to visualize")
    structure_type: StructureType = Field(..., description="Type of structure being visualized")
    animation_speed: Optional[float] = Field(default=1.0, description="Animation speed multiplier")

