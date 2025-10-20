# Expensor - Personal Finance Tracker

A comprehensive personal finance management system built with Python Flask, featuring net worth tracking, budget management, expense categorization, and shared finance groups.

## Features

### 🏠 Dashboard
- **Financial Overview**: Real-time net worth calculation and cash flow analysis
- **User ID Display**: Clear identification of current user session
- **Quick Links**: Easy navigation to all major features
- **Multi-language Support**: English and Spanish interface

### 💼 Portfolio Management
- **Assets Tracking**: Monitor savings and equities
- **Liabilities Management**: Track mortgage and debt
- **Net Worth Calculation**: Automatic calculation of total net worth
- **Visual Charts**: Interactive pie charts showing asset breakdown

### 💰 Budget & Expense Tracking
- **Category Management**: Create and manage expense categories
- **Budget vs Actual**: Compare budgeted amounts with actual spending
- **Overspend Alerts**: Visual indicators for categories over budget
- **Progress Tracking**: Progress bars for top overspent categories

### 👥 Shared Finances
- **Group Creation**: Create shared expense groups with multiple members
- **Expense Splitting**: Split expenses among group members
- **Settlement Calculations**: Automatic calculation of who owes whom
- **Member Management**: Add and manage group members

### 🌐 Internationalization
- **Multi-language Support**: Full English and Spanish translations
- **Language Toggle**: Easy switching between languages
- **Localized Formatting**: Currency and number formatting per locale

## Technology Stack

### Backend
- **Python 3.8+**: Core programming language
- **Flask 2.3.3**: Web framework
- **SQLAlchemy 2.0.21**: Database ORM
- **SQLite**: Database (easily configurable for PostgreSQL/MySQL)
- **Flask-Bcrypt**: Password hashing and security

### Frontend
- **HTML5**: Semantic markup
- **Tailwind CSS**: Utility-first CSS framework
- **JavaScript (ES6+)**: Modern JavaScript features
- **Chart.js**: Interactive charts and visualizations
- **Lucide Icons**: Beautiful, customizable icons

### Database Schema
- **Users**: Authentication and user management
- **Portfolios**: Asset and liability tracking
- **Expenses**: Budget and expense categories
- **Shared Groups**: Collaborative expense management
- **Group Expenses**: Shared expense tracking

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd expensor
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variables** (optional)
   ```bash
   # Create a .env file
   echo "SECRET_KEY=your-secret-key-here" > .env
   echo "DATABASE_URL=sqlite:///expensor.db" >> .env
   ```

5. **Initialize the database**
   ```bash
   python app.py
   ```
   The database will be automatically created on first run.

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key for sessions | Auto-generated |
| `DATABASE_URL` | Database connection string | `sqlite:///expensor.db` |
| `FLASK_ENV` | Flask environment | `development` |

### Database Configuration

The application uses SQLite by default, but can be configured for other databases:

```python
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost/expensor

# MySQL
DATABASE_URL=mysql://user:password@localhost/expensor

# SQLite (default)
DATABASE_URL=sqlite:///expensor.db
```

## Usage

### Getting Started

1. **Register an Account**
   - Navigate to the registration page
   - Create a username, email, and password
   - Log in with your credentials

2. **Set Up Your Portfolio**
   - Go to the Portfolio section
   - Enter your current assets (savings, equities)
   - Enter your liabilities (mortgage, debt)
   - Save your portfolio data

3. **Create Budget Categories**
   - Navigate to the Budget section
   - Add expense categories with budgeted amounts
   - Track actual spending against budgets

4. **Manage Shared Expenses**
   - Create shared groups for collaborative expenses
   - Add group members
   - Record shared expenses and split costs

### Key Features Usage

#### Portfolio Management
- **Assets**: Track savings accounts and investment portfolios
- **Liabilities**: Monitor mortgage balances and outstanding debts
- **Net Worth**: Automatic calculation of total financial position
- **Visualization**: Pie charts showing asset allocation

#### Budget Tracking
- **Categories**: Organize expenses by type (rent, groceries, entertainment)
- **Budgeting**: Set monthly budget limits for each category
- **Tracking**: Record actual spending and compare to budgets
- **Alerts**: Visual indicators for overspent categories

#### Shared Finances
- **Groups**: Create groups for roommates, family, or friends
- **Expenses**: Record shared expenses with descriptions and amounts
- **Splitting**: Automatically split costs among group members
- **Settlements**: Calculate who owes money to whom

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - User login
- `GET /logout` - User logout

### Portfolio
- `GET /portfolio` - View portfolio
- `POST /portfolio/update` - Update portfolio values

### Budget
- `GET /budget` - View budget categories
- `POST /budget/add` - Add new expense category
- `POST /budget/update/<id>` - Update expense category
- `DELETE /budget/delete/<id>` - Delete expense category

### Shared Finances
- `GET /shared` - View shared groups
- `POST /shared/create` - Create new shared group
- `GET /shared/<id>` - View group details
- `POST /shared/<id>/add_expense` - Add expense to group

### Settings
- `GET /language/<lang>` - Change language preference

## Development

### Project Structure
```
expensor/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── templates/            # Jinja2 HTML templates
│   ├── base.html         # Base template
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── dashboard.html    # Main dashboard
│   ├── portfolio.html    # Portfolio management
│   ├── budget.html       # Budget tracking
│   ├── shared.html       # Shared finances
│   ├── shared_group_detail.html  # Group details
│   └── error.html        # Error pages
└── static/               # Static assets
    ├── css/
    │   └── style.css     # Custom styles
    └── js/
        └── app.js        # JavaScript application
```

### Code Style
- **Python**: Follow PEP 8 guidelines
- **JavaScript**: Use ES6+ features and modern syntax
- **HTML**: Semantic markup with accessibility in mind
- **CSS**: Utility-first approach with Tailwind CSS

### Testing
```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py
```

### Code Quality
```bash
# Format code
black app.py

# Check code style
flake8 app.py

# Sort imports
isort app.py
```

## Deployment

### Production Setup

1. **Set production environment variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-production-secret-key
   export DATABASE_URL=postgresql://user:pass@host/db
   ```

2. **Use a production WSGI server**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. **Set up reverse proxy** (nginx example)
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Security Considerations

- **Password Hashing**: Uses Flask-Bcrypt for secure password storage
- **Session Management**: Secure session handling with secret keys
- **Input Validation**: Server-side validation for all user inputs
- **SQL Injection Protection**: SQLAlchemy ORM prevents SQL injection
- **CSRF Protection**: Built-in CSRF protection for forms

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, email support@expensor.com or create an issue in the repository.

## Changelog

### Version 1.0.0
- Initial release
- User authentication and registration
- Portfolio management with net worth tracking
- Budget and expense tracking
- Shared finance groups
- Multi-language support (English/Spanish)
- Responsive design with dark theme
- Interactive charts and visualizations

## Roadmap

### Version 1.1.0
- [ ] Data export functionality (CSV, PDF)
- [ ] Advanced reporting and analytics
- [ ] Mobile app (React Native)
- [ ] Bank account integration
- [ ] Investment tracking enhancements

### Version 1.2.0
- [ ] Goal setting and tracking
- [ ] Bill reminders and notifications
- [ ] Tax reporting features
- [ ] Advanced budgeting tools
- [ ] Multi-currency support

---

**Expensor** - Take control of your personal finances with a modern, intuitive platform designed for individuals and groups.