# Inventory Management System

A Flask-based REST API for managing retail inventory with real OpenFoodFacts API integration.

## Features
- Full CRUD operations
- OpenFoodFacts API integration
- CLI for easy interaction
- In-memory data storage using Python list
- Unit tests with pytest and mocking

## Setup Instructions

### 1. Navigate to Project Directory
```bash
cd ~/Desktop/inventory-management-system
```

### 2. Create & Activate Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate     
```

### 3. Install Dependencies
```bash
pip install flask requests pytest
pip freeze > requirements.txt
```

### 4. Run the Application

**Terminal 1: Start the Flask API**
```bash
python app.py
```

**Terminal 2: Use the CLI** (new terminal, after activating venv)
```bash
python cli.py --help
```

## CLI Usage Examples

```bash
# List all items
python cli.py list

# Add item manually
python cli.py add "Custom Laptop" -q 5 -p 899.99

# Add item using real OpenFoodFacts API
python cli.py add "Organic Almond Milk" -q 50 -p 4.99 -b 3017624010701

# View item
python cli.py get 1

# Update quantity
python cli.py update 1 -q 30

# Delete item
python cli.py delete 1
```

## API Endpoints
- `GET /inventory` - Get all items
- `GET /inventory/<id>` - Get single item
- `POST /inventory` - Add new item
- `PATCH /inventory/<id>` - Update item
- `DELETE /inventory/<id>` - Delete item

## Testing
```bash
pytest test_app.py -v
```



---

