# Microfinance ERP System

A comprehensive Enterprise Resource Planning (ERP) system designed specifically for microfinance institutions. Built with Django REST Framework backend and React TypeScript frontend.

## 🚀 Features

### Core Modules

#### 1. Customer Management
- Complete customer registration and KYC management
- Customer categorization and profiling
- Document management (ID proof, address proof, photos)
- Customer references and notes
- Advanced search and filtering capabilities

#### 2. Account Management
- Multiple account types (Savings, Current, Fixed Deposits)
- Interest calculation and management
- Account statements generation
- Savings goals tracking
- Account alerts and notifications

#### 3. Loan Management
- Multiple loan products configuration
- Loan application processing workflow
- EMI calculations (Flat rate, Reducing balance)
- Repayment schedule generation
- Collateral and guarantor management
- Loan performance tracking

#### 4. Transaction Processing
- Real-time transaction processing
- Multiple payment modes support
- Cash denomination tracking
- Receipt generation and printing
- Daily closing and reconciliation
- Transaction alerts and monitoring

#### 5. Reports & Analytics
- Comprehensive financial reporting
- Portfolio analysis and metrics
- Collection efficiency reports
- Performance dashboards
- Custom report generation
- Audit logs and compliance reports

## 🛠 Technology Stack

### Backend
- **Django 5.2.5** - Web framework
- **Django REST Framework** - API development
- **SQLite** - Database (easily configurable to PostgreSQL/MySQL)
- **Django CORS Headers** - Cross-origin resource sharing
- **Django Filter** - Advanced filtering
- **Pillow** - Image processing
- **Python Decouple** - Configuration management

### Frontend
- **React 18** with **TypeScript** - UI framework
- **Material-UI (MUI)** - Component library
- **React Router** - Navigation
- **Recharts** - Data visualization
- **Axios** - HTTP client
- **Date-fns** - Date utilities

## 📦 Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd microfinance-erp
```

2. Create and activate virtual environment:
```bash
python -m venv microfinance_env
source microfinance_env/bin/activate  # On Windows: microfinance_env\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Start development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration (Optional)
DATABASE_URL=sqlite:///db.sqlite3

# CORS Configuration
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## 📊 API Documentation

The API documentation is available at:
- Swagger UI: `http://localhost:8000/docs/`
- Django REST Framework Browsable API: `http://localhost:8000/api/`

### Key API Endpoints

#### Customer Management
- `GET/POST /api/customers/` - List/Create customers
- `GET/PUT/DELETE /api/customers/{id}/` - Customer detail operations
- `GET /api/customers/{id}/accounts/` - Customer accounts
- `GET /api/customers/{id}/loans/` - Customer loans
- `GET /api/customers/search/?q={query}` - Search customers

#### Account Management
- `GET/POST /api/accounts/` - List/Create accounts
- `POST /api/accounts/{id}/deposit/` - Deposit money
- `POST /api/accounts/{id}/withdraw/` - Withdraw money
- `POST /api/accounts/{id}/calculate_interest/` - Calculate interest

#### Loan Management
- `GET/POST /api/loans/` - List/Create loans
- `POST /api/loan-applications/{id}/approve/` - Approve application
- `POST /api/loans/{id}/make_payment/` - Record payment
- `GET /api/loan-repayments/overdue/` - Get overdue payments

#### Transaction Management
- `GET/POST /api/transactions/` - List/Create transactions
- `POST /api/transactions/{id}/complete/` - Complete transaction
- `GET /api/transactions/daily_summary/` - Daily summary

## 🏗 Database Schema

### Key Models

#### Customer
- Personal information (name, DOB, gender, contact details)
- Address and employment information
- KYC documents and photos
- Customer category and status

#### Account
- Account number (auto-generated)
- Account type and balance information
- Interest calculations
- Account statements and alerts

#### Loan
- Loan details and terms
- EMI calculations and schedules
- Collateral and guarantor information
- Payment tracking

#### Transaction
- Transaction details and status
- Payment modes and references
- Balance tracking
- Receipt management

## 🎨 UI Features

### Dashboard
- Key performance metrics
- Monthly trends visualization
- Recent transactions
- System alerts
- Portfolio distribution charts

### Customer Management
- Advanced search and filtering
- Customer detail views
- Document management
- Account and loan summaries

### Responsive Design
- Mobile-first approach
- Tablet and desktop optimized
- Touch-friendly interfaces
- Print-friendly reports

## 🔐 Security Features

- User authentication and authorization
- Role-based access control
- Audit logging
- Data validation
- CORS protection
- SQL injection prevention

## 📈 Performance Features

- Database query optimization
- Pagination for large datasets
- Caching for frequently accessed data
- Lazy loading for images
- Efficient API serialization

## 🧪 Testing

### Backend Tests
```bash
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📦 Deployment

### Production Setup

1. Set `DEBUG=False` in environment variables
2. Configure production database (PostgreSQL recommended)
3. Set up static file serving
4. Configure HTTPS
5. Set up backup procedures

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up --build
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the API documentation

## 🗺 Roadmap

### Upcoming Features
- [ ] Mobile app (React Native)
- [ ] Advanced reporting with PDF generation
- [ ] SMS and email notifications
- [ ] Integration with payment gateways
- [ ] Multi-language support
- [ ] Advanced analytics with ML
- [ ] Blockchain integration for transparency

### Version History
- **v1.0.0** - Initial release with core features
- **v1.1.0** - Enhanced reporting and analytics
- **v1.2.0** - Mobile responsiveness improvements

## 🙏 Acknowledgments

- Django and Django REST Framework communities
- React and Material-UI communities
- All contributors and testers

---

**Built with ❤️ for microfinance institutions worldwide**