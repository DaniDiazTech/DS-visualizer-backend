"""
FastAPI backend for Data Structure Visualization Platform.
Provides API endpoints for code execution, visualization, and structure management.
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from models import (
    CodeExecutionRequest,
    ExecutionResult,
    StructureInfo,
    StructureType,
    OperationType,
    VisualizationData,
)
from runner.run_code import run_student_code

app = FastAPI(title="DS visualizer Backend", version="0.2.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """Root endpoint - health check."""
    return {"message": "DS Visualization Platform Backend", "status": "running"}


@app.post("/run", response_model=ExecutionResult)
async def run_code(request: CodeExecutionRequest):
    """
    Execute user code and return structured snapshots.
    
    Receives user code (C++ or Python) and executes it in a sandbox.
    Returns execution results with snapshots of data structure states.
    
    Returns:
        ExecutionResult with status, snapshots, and execution details
    """
    try:
        result = run_student_code(
            student_code=request.code,
            language=request.language,
            structure_type=request.structure_type,
            timeout=request.timeout
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")


@app.post("/visualize", response_model=VisualizationData)
async def visualize(request: CodeExecutionRequest):
    """
    Execute code and return visualization-ready data.
    
    Similar to /run but optimized for visualization frontend.
    Returns structured data with snapshots ready for animation.
    
    Returns:
        VisualizationData with snapshots and visualization metadata
    """
    try:
        result = run_student_code(
            student_code=request.code,
            language=request.language,
            structure_type=request.structure_type,
            timeout=request.timeout
        )
        
        if result.status != "success":
            raise HTTPException(
                status_code=400,
                detail=f"Execution failed: {result.error or result.status}"
            )
        
        # Determine structure type from snapshots or request
        structure_type = request.structure_type
        if not structure_type and result.snapshots:
            structure_type = result.snapshots[0].structure_type
        
        if not structure_type:
            structure_type = StructureType.STACK  # Default
        
        return VisualizationData(
            snapshots=result.snapshots,
            structure_type=structure_type,
            animation_speed=1.0
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Visualization failed: {str(e)}")


@app.get("/structures", response_model=list[StructureInfo])
async def get_structures():
    """
    Get list of supported data structures.
    
    Returns information about all available data structures,
    their operations, and whether templates are available.
    
    Returns:
        List of StructureInfo objects
    """
    structures = [
        StructureInfo(
            type=StructureType.STACK,
            name="Stack",
            description="LIFO (Last In First Out) data structure",
            operations=[
                OperationType.PUSH,
                OperationType.POP,
                OperationType.INIT,
                OperationType.CLEAR,
            ],
            template_available=True,
        ),
        StructureInfo(
            type=StructureType.QUEUE,
            name="Queue",
            description="FIFO (First In First Out) data structure",
            operations=[
                OperationType.ENQUEUE,
                OperationType.DEQUEUE,
                OperationType.INIT,
                OperationType.CLEAR,
            ],
            template_available=False,
        ),
        StructureInfo(
            type=StructureType.TREE,
            name="Tree",
            description="Hierarchical data structure with nodes",
            operations=[
                OperationType.INSERT,
                OperationType.DELETE,
                OperationType.SEARCH,
                OperationType.TRAVERSE,
                OperationType.INIT,
            ],
            template_available=False,
        ),
        StructureInfo(
            type=StructureType.LINKED_LIST,
            name="Linked List",
            description="Linear data structure with nodes connected by pointers",
            operations=[
                OperationType.INSERT,
                OperationType.DELETE,
                OperationType.SEARCH,
                OperationType.TRAVERSE,
                OperationType.INIT,
            ],
            template_available=False,
        ),
        StructureInfo(
            type=StructureType.ARRAY,
            name="Array",
            description="Contiguous memory data structure",
            operations=[
                OperationType.INSERT,
                OperationType.DELETE,
                OperationType.UPDATE,
                OperationType.SEARCH,
                OperationType.INIT,
            ],
            template_available=False,
        ),
        StructureInfo(
            type=StructureType.HASH_TABLE,
            name="Hash Table",
            description="Key-value data structure with hash-based lookup",
            operations=[
                OperationType.INSERT,
                OperationType.DELETE,
                OperationType.SEARCH,
                OperationType.UPDATE,
                OperationType.INIT,
            ],
            template_available=False,
        ),
        StructureInfo(
            type=StructureType.GRAPH,
            name="Graph",
            description="Network of nodes connected by edges",
            operations=[
                OperationType.INSERT,
                OperationType.DELETE,
                OperationType.SEARCH,
                OperationType.TRAVERSE,
                OperationType.INIT,
            ],
            template_available=False,
        ),
        StructureInfo(
            type=StructureType.HEAP,
            name="Heap",
            description="Complete binary tree with heap property",
            operations=[
                OperationType.INSERT,
                OperationType.DELETE,
                OperationType.INIT,
            ],
            template_available=False,
        ),
    ]
    return structures


@app.get("/get_problem")
async def get_problem():
    """
    Get a problem template (legacy endpoint for backward compatibility).
    
    Returns:
        Template code for the problem
    """
    try:
        with open("runner/templates/stack_template.cpp", "r") as f:
            return {"template": f.read()}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Template file not found")
