# Quick Start Guide
**For teams receiving this system**

See [HANDOFF.md](HANDOFF.md) for comprehensive external team documentation.

---

## 5-Minute Implementation

### Step 1: Copy Structure
```bash
cp -r core/ your_project/
```

### Step 2: Choose Your Stack
Pick your language/framework and implement these 5 core interfaces:

#### A. Input Validator
```
validate(raw_input) -> {valid, data, errors}
```

#### B. Business Logic
```
process(validated_data) -> result
```

#### C. Output Formatter
```
format(result) -> external_response
```

#### D. Retry Handler
```
retry(operation, max_attempts) -> result
```

#### E. Logger
```
log(level, message, context) -> void
```

### Step 3: Wire It Together
```
function handle_request(request):
    # Input
    validation = validate(request.body)
    if not validation.valid:
        return error_response(validation.errors)
    
    # Logic
    result = process(validation.data)
    
    # Output
    response = format(result)
    
    # Telemetry
    log('INFO', 'Request processed', {request_id: request.id})
    
    return response
```

---

## Example Implementations

### Python FastAPI
```python
# inputs/validator.py
from pydantic import BaseModel

class UserInput(BaseModel):
    email: str
    name: str

def validate_user_input(data: dict):
    try:
        user = UserInput(**data)
        return {"valid": True, "data": user, "errors": []}
    except ValidationError as e:
        return {"valid": False, "data": None, "errors": e.errors()}

# logic/processor.py
def process_user_creation(user: UserInput):
    # Pure business logic
    user_id = generate_id()
    created_at = current_timestamp()
    return {
        "id": user_id,
        "email": user.email,
        "name": user.name,
        "created_at": created_at
    }

# outputs/formatter.py
def format_user_response(result: dict):
    return {
        "status": "success",
        "data": result
    }

# main.py
from fastapi import FastAPI
app = FastAPI()

@app.post("/users")
def create_user(request: dict):
    validation = validate_user_input(request)
    if not validation["valid"]:
        return {"status": "error", "errors": validation["errors"]}
    
    result = process_user_creation(validation["data"])
    return format_user_response(result)
```

### JavaScript Express
```javascript
// inputs/validator.js
const validateUserInput = (data) => {
  const errors = [];
  if (!data.email) errors.push('email required');
  if (!data.name) errors.push('name required');
  
  return {
    valid: errors.length === 0,
    data: errors.length === 0 ? data : null,
    errors
  };
};

// logic/processor.js
const processUserCreation = (user) => {
  return {
    id: generateId(),
    email: user.email,
    name: user.name,
    createdAt: new Date().toISOString()
  };
};

// outputs/formatter.js
const formatUserResponse = (result) => {
  return {
    status: 'success',
    data: result
  };
};

// server.js
const express = require('express');
const app = express();

app.post('/users', (req, res) => {
  const validation = validateUserInput(req.body);
  if (!validation.valid) {
    return res.status(400).json({
      status: 'error',
      errors: validation.errors
    });
  }
  
  const result = processUserCreation(validation.data);
  res.json(formatUserResponse(result));
});
```

### Go
```go
// inputs/validator.go
package inputs

type UserInput struct {
    Email string `json:"email"`
    Name  string `json:"name"`
}

func ValidateUserInput(data map[string]interface{}) (*UserInput, []string) {
    errors := []string{}
    
    email, ok := data["email"].(string)
    if !ok || email == "" {
        errors = append(errors, "email required")
    }
    
    name, ok := data["name"].(string)
    if !ok || name == "" {
        errors = append(errors, "name required")
    }
    
    if len(errors) > 0 {
        return nil, errors
    }
    
    return &UserInput{Email: email, Name: name}, nil
}

// logic/processor.go
package logic

type UserResult struct {
    ID        string
    Email     string
    Name      string
    CreatedAt string
}

func ProcessUserCreation(input *inputs.UserInput) *UserResult {
    return &UserResult{
        ID:        generateID(),
        Email:     input.Email,
        Name:      input.Name,
        CreatedAt: time.Now().Format(time.RFC3339),
    }
}

// outputs/formatter.go
package outputs

func FormatUserResponse(result *logic.UserResult) map[string]interface{} {
    return map[string]interface{}{
        "status": "success",
        "data":   result,
    }
}

// main.go
func createUserHandler(w http.ResponseWriter, r *http.Request) {
    var data map[string]interface{}
    json.NewDecoder(r.Body).Decode(&data)
    
    user, errors := inputs.ValidateUserInput(data)
    if len(errors) > 0 {
        w.WriteHeader(400)
        json.NewEncoder(w).Encode(map[string]interface{}{
            "status": "error",
            "errors": errors,
        })
        return
    }
    
    result := logic.ProcessUserCreation(user)
    response := outputs.FormatUserResponse(result)
    json.NewEncoder(w).Encode(response)
}
```

---

## Testing Your Implementation

### Unit Test (Logic Layer)
```python
def test_process_user_creation():
    # Arrange
    user_input = UserInput(email="test@example.com", name="Test")
    
    # Act
    result = process_user_creation(user_input)
    
    # Assert
    assert result["email"] == "test@example.com"
    assert result["id"] is not None
```

### Integration Test
```python
def test_create_user_endpoint():
    # Arrange
    client = TestClient(app)
    payload = {"email": "test@example.com", "name": "Test"}
    
    # Act
    response = client.post("/users", json=payload)
    
    # Assert
    assert response.status_code == 200
    assert response.json()["status"] == "success"
```

---

## Next Steps

1. ✅ Copy structure
2. ✅ Implement core interfaces
3. ✅ Write basic tests
4. 🔲 Add failsafes (retries, circuit breakers)
5. 🔲 Add telemetry (logging, metrics)
6. 🔲 Add more complex business logic
7. 🔲 Deploy and monitor

---

## Common Questions

**Q: Do I need all layers for a simple script?**
A: No. For < 100 LOC, combine layers. But keep logic separate from I/O.

**Q: Can I use existing libraries?**
A: Yes! Use FastAPI, Express, Gin, etc. This scaffold works with any framework.

**Q: Where do database models go?**
A: Domain models in `/logic`, database schemas in `/outputs`.

**Q: How do I handle authentication?**
A: Add auth validation in `/inputs`, pass user context to `/logic`.

**Q: What about frontend?**
A: Same principles apply! Inputs = form validation, Logic = state management, Outputs = API calls.

---

Ready to build? Start with one endpoint/feature and expand from there.
