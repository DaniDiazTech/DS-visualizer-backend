# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. GET `/`
Health check endpoint.

**Response:**
```json
{
  "message": "DS Visualization Platform Backend",
  "status": "running"
}
```

**Example:**
```bash
curl http://localhost:8000/
```

---

### 2. POST `/run`
Execute user code and return structured snapshots.

**Request Body:**
```json
{
  "code": "string",           // Required: User code to execute
  "language": "cpp",          // Optional: "cpp" or "python" (default: "cpp")
  "structure_type": "stack",  // Optional: Expected data structure type
  "timeout": 5                // Optional: Execution timeout in seconds (default: 5)
}
```

**Response:**
```json
{
  "status": "success" | "compile_error" | "runtime_error" | "timeout" | "sandbox_error",
  "snapshots": [
    {
      "timestamp": 1234567890.123,
      "structure_type": "stack",
      "structure_id": null,
      "elements": [1, 2, 3],
      "metadata": {
        "size": 3,
        "capacity": 10
      },
      "operation": "push",
      "operation_details": {"value": 3}
    }
  ],
  "stdout": "program output",
  "stderr": "error output",
  "error": "error message if failed",
  "execution_time": 0.123
}
```

**Example - C++ Stack:**
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "code": "st.push(1);\nst.printSnapshot(\"push\", \"{\\\"value\\\":1}\");\nst.push(2);\nst.printSnapshot(\"push\", \"{\\\"value\\\":2}\");\nst.pop();\nst.printSnapshot(\"pop\");",
    "language": "cpp",
    "structure_type": "stack"
  }'
```

**Example - Simple Stack Operations:**
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "code": "st.push(10);\nst.push(20);\nst.push(30);",
    "language": "cpp"
  }'
```

---

### 3. POST `/visualize`
Execute code and return visualization-ready data (optimized for frontend).

**Request Body:** (Same as `/run`)
```json
{
  "code": "string",
  "language": "cpp",
  "structure_type": "stack",
  "timeout": 5
}
```

**Response:**
```json
{
  "snapshots": [
    {
      "timestamp": 1234567890.123,
      "structure_type": "stack",
      "elements": [1, 2, 3],
      "metadata": {"size": 3},
      "operation": "push"
    }
  ],
  "structure_type": "stack",
  "animation_speed": 1.0
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/visualize \
  -H "Content-Type: application/json" \
  -d '{
    "code": "st.push(1);\nst.push(2);\nst.push(3);",
    "language": "cpp"
  }'
```

---

### 4. GET `/structures`
Get list of all supported data structures.

**Response:**
```json
[
  {
    "type": "stack",
    "name": "Stack",
    "description": "LIFO (Last In First Out) data structure",
    "operations": ["push", "pop", "init", "clear"],
    "template_available": true
  },
  {
    "type": "queue",
    "name": "Queue",
    "description": "FIFO (First In First Out) data structure",
    "operations": ["enqueue", "dequeue", "init", "clear"],
    "template_available": false
  }
  // ... more structures
]
```

**Example:**
```bash
curl http://localhost:8000/structures
```

---

### 5. GET `/get_problem`
Get a problem template (legacy endpoint).

**Response:**
```json
{
  "template": "C++ template code..."
}
```

**Example:**
```bash
curl http://localhost:8000/get_problem
```

---

## Interactive API Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

You can test all endpoints directly from these pages!

---

## Code Examples

### JavaScript/TypeScript (Frontend)

```javascript
// Execute code
async function runCode(code, language = 'cpp') {
  const response = await fetch('http://localhost:8000/run', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      code: code,
      language: language,
      structure_type: 'stack',
      timeout: 5
    })
  });
  
  const result = await response.json();
  return result;
}

// Get visualization data
async function visualizeCode(code) {
  const response = await fetch('http://localhost:8000/visualize', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      code: code,
      language: 'cpp'
    })
  });
  
  const data = await response.json();
  return data.snapshots; // Array of snapshots for animation
}

// Get available structures
async function getStructures() {
  const response = await fetch('http://localhost:8000/structures');
  const structures = await response.json();
  return structures;
}
```

### Python

```python
import requests

# Execute code
def run_code(code, language='cpp'):
    response = requests.post(
        'http://localhost:8000/run',
        json={
            'code': code,
            'language': language,
            'structure_type': 'stack',
            'timeout': 5
        }
    )
    return response.json()

# Get visualization data
def visualize_code(code):
    response = requests.post(
        'http://localhost:8000/visualize',
        json={'code': code, 'language': 'cpp'}
    )
    return response.json()

# Get structures
def get_structures():
    response = requests.get('http://localhost:8000/structures')
    return response.json()
```

---

## Understanding Snapshots

Each snapshot represents the state of a data structure at a specific point in time:

```json
{
  "timestamp": 1234567890.123,      // When the snapshot was taken
  "structure_type": "stack",        // Type of data structure
  "structure_id": null,             // ID if multiple structures exist
  "elements": [1, 2, 3],            // Current elements in the structure
  "metadata": {                     // Additional properties
    "size": 3,
    "capacity": 10
  },
  "operation": "push",               // Operation that created this snapshot
  "operation_details": {             // Details about the operation
    "value": 3
  }
}
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Success
- `400 Bad Request`: Invalid request or execution failed
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include details:
```json
{
  "detail": "Execution failed: compile_error message"
}
```

---

## C++ Template Usage

When writing C++ code, you have access to a `Stack` object named `st` with:

- `st.push(int x)`: Push element onto stack
- `st.pop()`: Pop element from stack
- `st.printSnapshot(operation, details)`: Capture a snapshot
  - `operation`: String like "push", "pop", "init"
  - `details`: JSON string with operation details (optional)

**Example C++ code:**
```cpp
st.push(1);
st.printSnapshot("push", "{\"value\":1}");
st.push(2);
st.printSnapshot("push", "{\"value\":2}");
st.pop();
st.printSnapshot("pop");
```

