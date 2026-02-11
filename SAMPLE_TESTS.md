# Sample Test Files

## test_python.py
```python
def fibonacci(n):
    """Calculate fibonacci sequence up to n terms"""
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    elif n == 2:
        return [0, 1]
    
    fib = [0, 1]
    for i in range(2, n):
        fib.append(fib[i-1] + fib[i-2])
    
    return fib

# Test the function
result = fibonacci(10)
print("Fibonacci sequence:", result)
```

## test_java.java
```java
public class Calculator {
    public static int add(int a, int b) {
        return a + b;
    }
    
    public static int multiply(int a, int b) {
        return a * b;
    }
    
    public static void main(String[] args) {
        System.out.println("5 + 3 = " + add(5, 3));
        System.out.println("5 * 3 = " + multiply(5, 3));
    }
}
```

## test_cpp.cpp
```cpp
#include <iostream>
#include <vector>

using namespace std;

int findMax(vector<int>& arr) {
    int maxVal = arr[0];
    for (int i = 1; i < arr.size(); i++) {
        if (arr[i] > maxVal) {
            maxVal = arr[i];
        }
    }
    return maxVal;
}

int main() {
    vector<int> numbers = {5, 2, 9, 1, 7, 6};
    cout << "Maximum value: " << findMax(numbers) << endl;
    return 0;
}
```

## test_javascript.js
```javascript
function isPrime(num) {
    if (num <= 1) return false;
    if (num <= 3) return true;
    
    if (num % 2 === 0 || num % 3 === 0) return false;
    
    for (let i = 5; i * i <= num; i += 6) {
        if (num % i === 0 || num % (i + 2) === 0) {
            return false;
        }
    }
    
    return true;
}

// Test
const testNumbers = [2, 3, 4, 5, 17, 20, 29];
testNumbers.forEach(num => {
    console.log(`${num} is ${isPrime(num) ? 'prime' : 'not prime'}`);
});
```

## test_with_errors.py (for error detection testing)
```python
def calculate_average(numbers):
    total = 0
    count = 0
    
    for num in numbers:
        total += num
        count += 1
    
    # Potential division by zero error
    average = total / count
    return average

# Syntax error: missing closing parenthesis
result = calculate_average([1, 2, 3, 4, 5]
print(result)

# Logical error: inefficient loop
sum_val = 0
for i in range(len(numbers)):
    sum_val += numbers[i]  # Should use: for num in numbers
```

These test files can be used to verify all features:
- Code analysis
- Error detection
- Optimization suggestions
- Code execution
- PDF report generation
