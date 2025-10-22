# Django Flight Routes System

A Django web application implementing a binary tree structure for managing airport flight routes with advanced search and analysis capabilities.

## Features

- ✈️ Binary tree structure for airport route management
- ➕ Add new airport routes with validation
- ✏️ Edit existing airport information
- 🗑️ Delete airports (leaf nodes only)
- 🔍 Find Nth node in left/right subtree
- 📏 Identify longest route by duration
- 🗺️ Calculate shortest path between airports

## Requirements

- Python 3.8+
- Django 4.2+

## Installation

1. **Clone or download the project**

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser** (optional)
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open browser: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Sample Data

To test the system, create this tree structure:

```
Airport A (root)
├── Left (150km) → Airport B
│   ├── Left (100km) → Airport D
│   └── Right (120km) → Airport E
└── Right (250km) → Airport C
    ├── Left (80km) → Airport F
    └── Right (200km) → Airport G
```

Add airports in this order:
1. Airport A (position: root)
2. Airport B (parent: A, position: left, duration: 150)
3. Airport C (parent: A, position: right, duration: 250)
4. Airport D (parent: B, position: left, duration: 100)
5. Airport E (parent: B, position: right, duration: 120)
6. Airport F (parent: C, position: left, duration: 80)
7. Airport G (parent: C, position: right, duration: 200)

## Usage

### Add Route
1. Navigate to "Add Route"
2. Enter airport code, name (optional)
3. Select parent airport (leave empty for root)
4. Choose position (left/right/root)
5. Enter duration if not root
6. Click "Add Airport"

### Edit Route
1. Go to homepage
2. Click "Edit" next to any airport
3. Modify name or duration
4. Click "Save Changes"

### Delete Route
1. Go to homepage
2. Click "Delete" next to any airport
3. Confirm deletion (only works for leaf nodes)

### Search Nth Node (Question 1)
1. Navigate to "Search Node"
2. Select root airport
3. Choose direction (left/right)
4. Enter position N
5. Click "Search"

### View Longest Route (Question 2)
1. Navigate to "Longest Route"
2. Results displayed automatically

### Find Shortest Path (Question 3)
1. Navigate to "Shortest Path"
2. Select start airport
3. Select destination airport
4. Click "Find Shortest Path"

## Project Structure

```
flight_routes_project/
├── routes/
│   ├── models.py          # Airport model with tree structure
│   ├── forms.py           # Form definitions
│   ├── views.py           # View functions
│   ├── utils.py           # Algorithm implementations
│   ├── urls.py            # URL routing
│   ├── admin.py           # Admin configuration
│   └── templates/         # HTML templates
└── flight_routes_project/
    ├── settings.py        # Django settings
    └── urls.py            # Project URL configuration
```

## License

MIT License - Educational Project

## Author

Django Machine Test Submission

