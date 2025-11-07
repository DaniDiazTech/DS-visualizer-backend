#include <bits/stdc++.h>
#include <iomanip>
using namespace std;

struct Stack {
    int arr[10];
    int top = -1;

    void push(int x) {
        if (top < 9) arr[++top] = x;
        string op = "push";  // Just the operation type, not the full call
        string details = "{\"value\":" + to_string(x) + ",\"description\":\"push(" + to_string(x) + ")\"}";
        printSnapshot(op, details);
    }

    void pop() {
        int popped = (top >= 0) ? arr[top] : -1;
        if (top >= 0) --top;
        string op = "pop";  // Just the operation type
        string details = "{\"popped\":" + to_string(popped) + ",\"description\":\"pop()\"}";
        printSnapshot(op, details);
    }

    int peek() {
        if (top >= 0) {
            string op = "peek";  // Now supported in OperationType enum
            string details = "{\"value\":" + to_string(arr[top]) + ",\"description\":\"peek()\"}";
            printSnapshot(op, details);
            return arr[top];
        }
        return -1;
    }

    vector<int> snapshot() {
        return vector<int>(arr, arr + top + 1);
    }
    
    void printSnapshot(const string& operation = "", const string& details = "") {
        cout << "{";
        cout << "\"structure_type\":\"stack\",";
        cout << "\"elements\":[";
        for (int i = 0; i <= top; i++) {
            cout << arr[i];
            if (i < top) cout << ",";
        }
        cout << "],";
        cout << "\"metadata\":{";
        cout << "\"size\":" << (top + 1) << ",";
        cout << "\"capacity\":10";
        cout << "}";
        if (!operation.empty()) {
            cout << ",\"operation\":\"" << operation << "\"";
        }
        if (!details.empty()) {
            cout << ",\"operation_details\":" << details;
        }
        cout << "}" << endl;
    }
};

int main() {
    Stack st;
    
    // Initial snapshot
    st.printSnapshot("init");

    // ---- STUDENT CODE AREA START ----
    /* STUDENT_CODE */
    // ---- STUDENT CODE AREA END ----

    return 0;
}
