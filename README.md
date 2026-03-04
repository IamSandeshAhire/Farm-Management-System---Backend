# 🌾 Farm Management System - Backend

A Django REST API backend system for managing agricultural farm data.

## 📋 Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Setup Instructions](#setup-instructions)
4. [Database Schema](#database-schema)
5. [API Endpoints](#api-endpoints)
6. [API Documentation](#api-documentation)
7. [Postman Collection](#postman-collection)
8. [Theoretical Answers](#theoretical-answers)
9. [Project Structure](#project-structure)
10. [Best Practices](#best-practices)

---

## 📋 Features

- **Farmer Management**: Create, read, update, delete farmer profiles
- **Farm Management**: Manage farms linked to farmers
- **Crop Tracking**: Track crops with sowing and harvest dates
- **Harvest Records**: Record harvest yields and market prices
- **Dashboard API**: Aggregated statistics including total revenue
- **JWT Authentication**: Secure API access with token-based authentication
- **User Registration**: API endpoint for new user registration
- **Interactive API Documentation**: Swagger UI and OpenAPI 3.0 schema

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **Django 4.2**
- **Django REST Framework**
- **PostgreSQL** (Required)
- **JWT Authentication** (djangorestframework-simplejwt)
- **API Documentation** (drf-spectacular - Swagger/OpenAPI)
- **python-dotenv** (Environment variables)

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.10 or higher
- PostgreSQL 14+ installed and running

### Step 1: Clone and Setup Virtual Environment

```bash
# Navigate to project directory
cd Farm-Management-System---Backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
DB_NAME=farm_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Step 4: Setup PostgreSQL Database

```bash
# Create database (using psql or pgAdmin)
CREATE DATABASE farm_db;

# Make sure PostgreSQL is running
```

### Step 5: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### Step 7: Run Development Server

```bash
python manage.py runserver
```

The server will start at: **http://127.0.0.1:8000/**

---

## 🗄️ Database Schema

### Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│    User     │       │   Farmer    │       │    Farm     │
│  (Django)   │──1:1──│             │──1:N──│             │
└─────────────┘       └─────────────┘       └─────────────┘
                                                    │
                                                    │ 1:N
                                                    ▼
                     ┌─────────────┐       ┌─────────────┐
                     │    Crop     │       │HarvestRecord│
                     │             │◄──────│             │
                     └─────────────┘   N:1  └─────────────┘
```

### Table Definitions

#### 1. User (Django's built-in User model)
| Field | Type | Description |
|-------|------|-------------|
| id | Integer | Primary Key |
| username | Char(150) | Unique username |
| email | Email | User email |
| password | Char(128) | Hashed password |

#### 2. Farmer
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | PK | Primary Key |
| user | OneToOneField | → User, CASCADE | Link to Django User |
| name | Char(200) | Required | Farmer's full name |
| email | EmailField | Unique | Contact email |
| phone | Char(20) | Required | Contact phone |
| location | Char(255) | Required | Farm location |
| created_at | DateTime | Auto | Creation timestamp |
| updated_at | DateTime | Auto | Last update timestamp |

#### 3. Farm
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | PK | Primary Key |
| farmer | ForeignKey | → Farmer, CASCADE | Owner farmer |
| farm_name | Char(200) | Required | Name of farm |
| total_area | Decimal(10,2) | Required | Area in acres |
| soil_type | Char(50) | Choices: clay, sandy, loamy, silty, peaty, chalky, black, red | Soil type |
| created_at | DateTime | Auto | Creation timestamp |
| updated_at | DateTime | Auto | Last update timestamp |

#### 4. Crop
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | PK | Primary Key |
| farm | ForeignKey | → Farm, CASCADE | Parent farm |
| crop_name | Char(200) | Required | Name of crop |
| sowing_date | DateField | Required | Date crop was sown |
| expected_harvest_date | DateField | Required | Expected harvest date |
| status | Char(20) | Choices: Growing, Harvested | Current status |
| created_at | DateTime | Auto | Creation timestamp |
| updated_at | DateTime | Auto | Last update timestamp |

#### 5. HarvestRecord
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | PK | Primary Key |
| crop | ForeignKey | → Crop, CASCADE | Harvested crop |
| harvest_date | DateField | Required | Date of harvest |
| yield_quantity | Decimal(12,2) | Required | Yield in kg |
| market_price_per_kg | Decimal(10,2) | Required | Price per kg |
| created_at | DateTime | Auto | Creation timestamp |
| updated_at | DateTime | Auto | Last update timestamp |

### Relationships

- **User → Farmer**: One-to-One (Each user has one farmer profile)
- **Farmer → Farm**: One-to-Many (A farmer can own multiple farms)
- **Farm → Crop**: One-to-Many (A farm can have multiple crops)
- **Crop → HarvestRecord**: One-to-Many (A crop can have multiple harvests)

---

## 📡 API Endpoints

### Authentication Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/register/` | No | Register new user |
| POST | `/api/token/` | No | Obtain JWT token |
| POST | `/api/token/refresh/` | No | Refresh JWT token |
| POST | `/api/token/verify/` | No | Verify JWT token |

### Farmer Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/farmers/` | No | List all farmers |
| POST | `/api/farmers/` | Yes | Create farmer |
| GET | `/api/farmers/{id}/` | No | Get farmer details |
| PUT | `/api/farmers/{id}/` | Yes | Update farmer |
| DELETE | `/api/farmers/{id}/` | Yes | Delete farmer |

#### Filtering & Search Examples for Farmers

| Parameter | Example | Description |
|-----------|---------|-------------|
| `?search=` | `/api/farmers/?search=john` | Search in name, email, location |

### Farm Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/farms/` | No | List all farms |
| GET | `/api/farms/?farmer={id}` | No | List farms by farmer |
| POST | `/api/farms/` | Yes | Create farm |
| GET | `/api/farms/{id}/` | No | Get farm details |
| PUT | `/api/farms/{id}/` | Yes | Update farm |
| DELETE | `/api/farms/{id}/` | Yes | Delete farm |

#### Filtering & Search Examples for Farms

| Parameter | Example | Description |
|-----------|---------|-------------|
| `?farmer=` | `/api/farms/?farmer=1` | Filter by farmer ID |
| `?search=` | `/api/farms/?search=valley` | Search in farm name, soil type |
| `?soil_type=` | `/api/farms/?soil_type=loamy` | Filter by soil type |
| `?min_area=` | `/api/farms/?min_area=10` | Minimum area in acres |
| `?max_area=` | `/api/farms/?max_area=100` | Maximum area in acres |

### Crop Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/crops/` | No | List all crops |
| GET | `/api/crops/?farm={id}` | No | List crops by farm |
| POST | `/api/crops/` | Yes | Create crop |
| GET | `/api/crops/{id}/` | No | Get crop details |
| PUT | `/api/crops/{id}/` | Yes | Update crop |
| PATCH | `/api/crops/{id}/update_status/` | Yes | Update crop status |
| DELETE | `/api/crops/{id}/` | Yes | Delete crop |

#### Filtering & Search Examples for Crops

| Parameter | Example | Description |
|-----------|---------|-------------|
| `?status=` | `/api/crops/?status=Growing` | Filter by status |
| `?farm=` | `/api/crops/?farm=1` | Filter by farm ID |
| `?search=` | `/api/crops/?search=wheat` | Search in crop name |
| `?sowing_after=` | `/api/crops/?sowing_after=2025-01-01` | Crops sown after date |
| `?sowing_before=` | `/api/crops/?sowing_before=2025-12-31` | Crops sown before date |

### Harvest Record Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/harvest-records/` | No | List all records |
| GET | `/api/harvest-records/?crop={id}` | No | List by crop |
| POST | `/api/harvest-records/` | Yes | Create record |
| GET | `/api/harvest-records/{id}/` | No | Get record details |
| PUT | `/api/harvest-records/{id}/` | Yes | Update record |
| DELETE | `/api/harvest-records/{id}/` | Yes | Delete record |
| GET | `/api/harvest-records/crop_revenue/?crop_id={id}` | No | Revenue by crop |

#### Filtering & Search Examples for Harvest Records

| Parameter | Example | Description |
|-----------|---------|-------------|
| `?crop=` | `/api/harvest-records/?crop=1` | Filter by crop ID |
| `?search=` | `/api/harvest-records/?search=wheat` | Search in crop/farm name |
| `?harvest_after=` | `/api/harvest-records/?harvest_after=2025-01-01` | Harvested after date |
| `?harvest_before=` | `/api/harvest-records/?harvest_before=2025-12-31` | Harvested before date |
| `?min_yield=` | `/api/harvest-records/?min_yield=100` | Minimum yield in kg |
| `?max_yield=` | `/api/harvest-records/?max_yield=1000` | Maximum yield in kg |

### Dashboard Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/dashboard/dashboard/` | No | Dashboard statistics |

---

## 📖 API Documentation

### Swagger/OpenAPI Documentation

The API includes interactive Swagger documentation that allows you to:
- Browse all available endpoints
- Test API calls directly from the browser
- View request/response schemas
- See authentication requirements

**Available Documentation URLs:**

| URL | Description |
|-----|-------------|
| `/api/docs/` | Swagger UI (recommended) |
| `/api/redoc/` | ReDoc alternative UI |
| `/api/schema/` | Raw OpenAPI 3.0 JSON schema |

**Access:** Open `http://127.0.0.1:8000/api/docs/` in your browser.

### Authentication Flow

1. **Register User**: POST `/api/register/`
2. **Get Token**: POST `/api/token/`
3. **Use Token**: Add header `Authorization: Bearer <token>`

### Example API Calls

#### 1. Register User
```bash
POST /api/register/
Content-Type: application/json

{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "securepass123",
    "password_confirm": "securepass123"
}
```

#### 2. Get JWT Token
```bash
POST /api/token/
Content-Type: application/json

{
    "username": "johndoe",
    "password": "securepass123"
}
```

Response:
```json
{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### 3. Create Farmer (Authenticated)
```bash
POST /api/farmers/
Content-Type: application/json
Authorization: Bearer <access_token>

{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "1234567890",
    "location": "New York"
}
```

#### 4. Create Farm (Authenticated)
```bash
POST /api/farms/
Content-Type: application/json
Authorization: Bearer <access_token>

{
    "farmer": 1,
    "farm_name": "Green Valley Farm",
    "total_area": 50.5,
    "soil_type": "loamy"
}
```

#### 5. Create Crop (Authenticated)
```bash
POST /api/crops/
Content-Type: application/json
Authorization: Bearer <access_token>

{
    "farm": 1,
    "crop_name": "Wheat",
    "sowing_date": "2025-10-15",
    "expected_harvest_date": "2026-04-15",
    "status": "Growing"
}
```

#### 6. Create Harvest Record (Authenticated)
```bash
POST /api/harvest-records/
Content-Type: application/json
Authorization: Bearer <access_token>

{
    "crop": 1,
    "harvest_date": "2026-04-15",
    "yield_quantity": 1000,
    "market_price_per_kg": 25
}
```

#### 7. Get Dashboard Statistics
```bash
GET /api/dashboard/dashboard/
```

Response:
```json
{
    "total_farmers": 1,
    "total_farms": 1,
    "total_crops": 1,
    "total_harvested_yield": "1000.00",
    "total_revenue": "25000.00"
}
```

---

## 📦 Postman Collection

### Import Instructions

1. Open Postman
2. Click "Import" button
3. Select "Raw Text" tab
4. Paste the JSON below
5. Click "Import"

### Collection JSON

```json
{
    "info": {
        "name": "Farm Management System API",
        "description": "Django REST API for Farm Management",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "variable": [
        {
            "key": "base_url",
            "value": "http://127.0.0.1:8000"
        },
        {
            "key": "access_token",
            "value": ""
        }
    ],
    "auth": {
        "type": "bearer",
        "bearer": [
            {
                "key": "token",
                "value": "{{access_token}}"
            }
        ]
    },
    "item": [
        {
            "name": "Authentication",
            "item": [
                {
                    "name": "Register User",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/register/",
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "body": {
                            "mode": "raw",
                            "raw": "{\n    \"username\": \"newuser\",\n    \"email\": \"newuser@example.com\",\n    \"password\": \"pass123456\",\n    \"password_confirm\": \"pass123456\"\n}"
                        }
                    }
                },
                {
                    "name": "Get Token",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/token/",
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "body": {
                            "mode": "raw",
                            "raw": "{\n    \"username\": \"admin\",\n    \"password\": \"admin123\"\n}"
                        }
                    }
                }
            ]
        },
        {
            "name": "Farmers",
            "item": [
                {
                    "name": "List Farmers",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/farmers/"
                    }
                },
                {
                    "name": "Create Farmer",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/farmers/",
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "body": {
                            "mode": "raw",
                            "raw": "{\n    \"name\": \"John Doe\",\n    \"email\": \"john@example.com\",\n    \"phone\": \"1234567890\",\n    \"location\": \"New York\"\n}"
                        }
                    }
                }
            ]
        },
        {
            "name": "Farms",
            "item": [
                {
                    "name": "List Farms",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/farms/"
                    }
                },
                {
                    "name": "Create Farm",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/farms/",
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "body": {
                            "mode": "raw",
                            "raw": "{\n    \"farmer\": 1,\n    \"farm_name\": \"Green Valley\",\n    \"total_area\": 50.5,\n    \"soil_type\": \"loamy\"\n}"
                        }
                    }
                }
            ]
        },
        {
            "name": "Crops",
            "item": [
                {
                    "name": "List Crops",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/crops/"
                    }
                },
                {
                    "name": "Create Crop",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/crops/",
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "body": {
                            "mode": "raw",
                            "raw": "{\n    \"farm\": 1,\n    \"crop_name\": \"Wheat\",\n    \"sowing_date\": \"2025-10-15\",\n    \"expected_harvest_date\": \"2026-04-15\",\n    \"status\": \"Growing\"\n}"
                        }
                    }
                }
            ]
        },
        {
            "name": "Harvest Records",
            "item": [
                {
                    "name": "List Harvest Records",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/harvest-records/"
                    }
                },
                {
                    "name": "Create Harvest Record",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/harvest-records/",
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "body": {
                            "mode": "raw",
                            "raw": "{\n    \"crop\": 1,\n    \"harvest_date\": \"2026-04-15\",\n    \"yield_quantity\": 1000,\n    \"market_price_per_kg\": 25\n}"
                        }
                    }
                }
            ]
        },
        {
            "name": "Dashboard",
            "item": [
                {
                    "name": "Get Dashboard Stats",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/dashboard/dashboard/"
                    }
                }
            ]
        }
    ]
}
```

---

## 📚 Theoretical Answers

### 1. Difference between select_related and prefetch_related?

**select_related:**
- Performs a SQL JOIN and fetches related objects in a **single query**
- Used for **ForeignKey** and **OneToOne** relationships (single-valued)
- Reduces queries to 1 (instead of N+1)
- Example: `Farm.objects.select_related('farmer')` - gets farmer in same query

**prefetch_related:**
- Performs **separate queries** for each relationship and joins them in Python
- Used for **ManyToMany** and **reverse ForeignKey** relationships
- Example: `Crop.objects.prefetch_related('harvest_records')` - fetches all harvest records efficiently

**In this project:** Used `select_related('farm', 'farm__farmer')` to prevent N+1 queries.

---

### 2. Django ORM QuerySet Lifecycle

```
QuerySet Creation (lazy)
     ↓
QuerySet Methods (filter, exclude, etc.)
     ↓
Query Evaluation (when iterated)
     ↓
SQL Compilation
     ↓
Database Query Execution
     ↓
Result Caching
```

**Key Points:**
- QuerySets are **lazy** - don't hit database until evaluated
- Methods like `filter()`, `exclude()` return new QuerySets
- `.get()` returns single object
- `.first()` / `.last()` - first/last object
- `.count()` - counts without loading all objects

---

### 3. Database Normalization

**Normal Forms Applied:**

- **1NF (First Normal Form):** Atomic values, unique columns
- **2NF (Second Normal Form):** All non-key columns depend on entire primary key
- **3NF (Third Normal Form):** No transitive dependencies

**Tables follow 3NF:**
- `Farmer` ↔ `User` (1:1)
- `Farm` → `Farmer` (Many:1)
- `Crop` → `Farm` (Many:1)
- `HarvestRecord` → `Crop` (Many:1)

---

### 4. Authentication vs Authorization

| Aspect | Authentication | Authorization |
|--------|----------------|---------------|
| **What** | Who are you? | What can you do? |
| **Process** | Verifying identity | Checking permissions |
| **Example** | Login with password | Can delete farmers? |

**In this project:**
- **Authentication:** JWT tokens via `/api/token/`
- **Authorization:** `IsAuthenticatedOrReadOnly` permission class

---

### 5. Database Indexes

**Where to add indexes:**

```python
# In models.py
class Farm(models.Model):
    farm_name = models.CharField(max_length=200, db_index=True)

class Crop(models.Model):
    crop_name = models.CharField(max_length=200, db_index=True)
    status = models.CharField(max_length=20, db_index=True)

class HarvestRecord(models.Model):
    harvest_date = models.DateField(db_index=True)
```

---

### 6. Scaling to 1 Million Users

1. **Database:** Read replicas, connection pooling (pgBouncer)
2. **Caching:** Redis/Memcached for frequently accessed data
3. **Horizontal Scaling:** Multiple app servers with load balancer
4. **API Optimization:** Selective field fetching, pagination, rate limiting
5. **Async Processing:** Celery for background tasks

---

### 7. Connection Pooling in Django

```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'CONN_MAX_AGE': 600,  # 10 minutes
    }
}
```

**CONN_MAX_AGE:**
- 0 (default) - no pooling
- 600 - connections kept for 10 minutes
- Use **pgBouncer** for production

---

### 8. PostgreSQL vs MySQL

| Feature | PostgreSQL | MySQL |
|---------|------------|-------|
| ACID Compliance | Full | Partial |
| JSON Support | Native JSONB | JSON only |
| Complex Queries | Superior | Limited |
| Concurrency | MVCC | Table-level locking |

**Why PostgreSQL:**
- Better data integrity
- Superior aggregation functions (dashboard)
- JSON support for flexible metadata
- Better for future GIS features

---

## 🏗️ Project Structure

```
farm_project/
├── farm_project/
│   ├── __init__.py
│   ├── settings.py       # Django settings (loads from .env)
│   ├── urls.py           # Main URL configuration
│   ├── wsgi.py           # WSGI configuration
│   └── asgi.py           # ASGI configuration
├── farms/
│   ├── __init__.py
│   ├── admin.py           # Django admin configuration
│   ├── apps.py           # App configuration
│   ├── models.py         # Database models
│   ├── serializers.py    # DRF serializers
│   ├── views.py          # API views
│   ├── urls.py           # App URLs
│   ├── tests.py         # Unit tests
│   └── migrations/       # Database migrations
├── .env                  # Environment variables (not in git)
├── .gitignore           # Git ignore rules
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

---

## ✅ Best Practices Implemented

- ✅ Proper database normalization (3NF)
- ✅ JWT authentication with djangorestframework-simplejwt
- ✅ Pagination for list APIs (10 items per page)
- ✅ N+1 query prevention using `select_related`
- ✅ ORM aggregation for dashboard statistics
- ✅ Proper HTTP status codes
- ✅ Input validation through serializers
- ✅ Environment variables for sensitive data
- ✅ CORS allowed origins configured
- ✅ Production security settings (when DEBUG=False)

---


