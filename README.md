# Wholesale Real Estate Lead Generation & CRM Platform

A full-stack web application for real estate wholesaling that replicates paid tools like BatchLeads/PropStream using free public county records. The app handles the entire wholesale workflow: data ingestion, lead filtering, skip tracing, outreach tracking, and deal pipeline management.

## Target Market
- **Primary**: Indianapolis, Indiana (Marion County)
- **Architecture**: Designed to support additional counties/markets

## Features

### Data Management
- **Property Database**: Store and manage property records with comprehensive details
- **Owner Tracking**: Track property owners with mailing addresses and portfolio info
- **Transaction History**: Record sales history with deed types and pricing
- **Mortgage Tracking**: Track mortgages with automated balance estimation

### Lead Filtering
- **Quick Filters**: Absentee owner, high equity, free & clear, tax delinquent, etc.
- **Range Filters**: Value, equity, bedrooms, sqft, year built, years owned
- **Location Filters**: Zip code, city, radius search
- **Calculated Fields**: Equity %, years owned, tired landlord detection

### CRM Features
- **Lead Pipeline**: Track leads through stages (New → Contacted → Appointment → Contract → Closed)
- **Skip Trace Management**: Store and manage phone/email data
- **Activity Logging**: One-click call/SMS/email outcome logging
- **Follow-up Tracking**: Schedule and track follow-ups

### Deal Management
- **Kanban Board**: Drag-and-drop deal pipeline
- **Deal Tracking**: Purchase price, assignment fee, key dates
- **Buyer/Seller Linking**: Connect deals to buyer and seller leads

### Analytics
- **Dashboard Metrics**: Lead counts, conversion rates, deal metrics
- **Pipeline Visualization**: Charts showing lead and deal distribution
- **Performance Tracking**: Contact rates, appointment rates, close rates

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 15 with PostGIS
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Task Queue**: Celery with Redis
- **Geocoding**: Nominatim (OpenStreetMap) / Census Bureau

### Frontend
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: TanStack Query (React Query)
- **UI Components**: Headless UI, Heroicons
- **Charts**: Recharts
- **Maps**: Leaflet

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Deployment**: Railway/Render compatible

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Quick Start with Docker

1. Clone the repository:
```bash
git clone <repository-url>
cd wholesale-crm
```

2. Start all services:
```bash
docker-compose up -d
```

3. Access the application:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Local Development

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL=postgresql://wholesale:wholesale_dev@localhost:5432/wholesale_crm
export REDIS_URL=redis://localhost:6379/0

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Data Import

### Sample Data
Generate sample Indianapolis property data for testing:

```bash
cd scripts/data-ingestion
pip install faker
python generate_sample_data.py
```

This creates `sample_properties.csv` with 1000 realistic Indianapolis properties.

### Importing Data

1. Navigate to **Import Data** in the sidebar
2. Upload a CSV or Excel file
3. Map your columns to the system fields
4. Click **Start Import**

### Supported Data Sources

- **Marion County Assessor**: Property characteristics, values, ownership
- **County Recorder**: Deed transfers, mortgages, liens
- **Custom Spreadsheets**: Any property data with address and parcel ID

## API Documentation

### Key Endpoints

#### Properties
- `GET /api/properties` - List properties with filters
- `GET /api/properties/{id}` - Get property details
- `POST /api/properties` - Create property
- `GET /api/properties/filter-options` - Get filter dropdown options

#### Leads
- `GET /api/leads/sellers` - List seller leads
- `GET /api/leads/buyers` - List buyer leads
- `POST /api/leads` - Create lead
- `POST /api/leads/bulk` - Create leads from properties
- `POST /api/leads/{id}/skip-trace` - Update skip trace data
- `POST /api/leads/{id}/activities` - Log outreach activity

#### Deals
- `GET /api/deals` - List deals
- `POST /api/deals` - Create deal
- `PATCH /api/deals/{id}` - Update deal status

#### Analytics
- `GET /api/analytics/dashboard` - Dashboard metrics

Full API documentation available at `/docs` when running the backend.

## Project Structure

```
/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/      # API routes
│   │   ├── core/               # Config, database
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # Business logic
│   │   └── jobs/               # Celery tasks
│   ├── alembic/                # Database migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── common/         # Reusable UI components
│   │   │   ├── leads/          # Lead components
│   │   │   ├── properties/     # Property components
│   │   │   └── deals/          # Deal components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API clients
│   │   ├── hooks/              # Custom hooks
│   │   └── types/              # TypeScript types
│   └── package.json
├── scripts/
│   └── data-ingestion/         # Data import scripts
└── docker-compose.yml
```

## Configuration

### Environment Variables

#### Backend
| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | postgresql://wholesale:wholesale_dev@localhost:5432/wholesale_crm |
| REDIS_URL | Redis connection string | redis://localhost:6379/0 |
| SECRET_KEY | JWT secret key | dev-secret-key-change-in-production |
| ENVIRONMENT | development/production | development |

#### Frontend
| Variable | Description | Default |
|----------|-------------|---------|
| VITE_API_URL | Backend API URL | http://localhost:8000 |

## Roadmap

### Phase 1: Core Data & Filtering ✅
- [x] Database schema
- [x] CSV import with column mapping
- [x] Property list with filters
- [x] Property detail view

### Phase 2: Lead Management ✅
- [x] Lead creation from properties
- [x] Lead pipeline
- [x] Skip trace data entry
- [x] Activity logging

### Phase 3: Buyer Module ✅
- [x] Cash buyer filters
- [x] Buyer lead pipeline
- [x] Buyer criteria tracking

### Phase 4: Outreach & Automation
- [ ] SMS templates
- [ ] Call scripts
- [ ] Direct mail export
- [ ] Twilio integration

### Phase 5: Analytics & Polish
- [x] Dashboard metrics
- [x] Charts and visualizations
- [ ] Geographic heatmaps
- [ ] Mobile responsiveness improvements

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For questions or support, please open an issue on GitHub.
