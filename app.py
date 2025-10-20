"""
Personal Finance Tracker - Flask Application

A comprehensive personal finance management system built with Flask, SQLite, and modern web technologies.
Features include net worth tracking, budget management, expense categorization, and shared finance groups.

Author: AI Assistant
Version: 1.0.0
"""

import os
import uuid
import hashlib
import secrets
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple, Any
from decimal import Decimal, ROUND_HALF_UP

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from werkzeug.security import generate_password_hash, check_password_hash
from dataclasses import dataclass, asdict
import json

# Initialize Flask application
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///expensor.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# Internationalization support
TRANSLATIONS = {
    'en': {
        'dashboard': 'Dashboard',
        'portfolio': 'Portfolio',
        'budget': 'Budget',
        'shared_finances': 'Shared Finances',
        'loading': 'Loading...',
        'user_id': 'User ID',
        'net_worth': 'Net Worth',
        'cash_flow': 'Net Cash Flow',
        'you_owe': 'You Owe',
        'owed_to_you': 'Owed to You',
        'quick_links': 'Quick Links',
        'go_portfolio': 'Portfolio',
        'go_budget': 'Budget',
        'go_shared': 'Shared',
        'language': 'Language',
        'english': 'English',
        'spanish': 'Español',
        'assets': 'Assets',
        'liabilities': 'Liabilities',
        'savings': 'Savings',
        'equities': 'Equities',
        'mortgage': 'Mortgage',
        'debt': 'Debt',
        'save': 'Save',
        'net_worth_breakdown': 'Assets Breakdown',
        'expenses': 'Monthly Expenses',
        'add_category': 'Add Category',
        'category': 'Category',
        'budgeted': 'Budgeted',
        'spent': 'Spent',
        'remaining': 'Remaining',
        'actions': 'Actions',
        'top_overspends': 'Top Overspends',
        'group_name': 'Group Name',
        'create_group': 'Create Group',
        'active_groups': 'Active Groups',
        'members': 'Members (comma-separated)',
        'add_member_hint': 'Enter member IDs/names separated by commas',
        'manage': 'Manage',
        'back': 'Back',
        'add_expense': 'Add Expense',
        'description': 'Description',
        'amount': 'Amount',
        'paid_by': 'Paid By (User ID)',
        'split_among': 'Split Among (comma-separated User IDs)',
        'settlement': 'Settlement',
        'login': 'Login',
        'register': 'Register',
        'logout': 'Logout',
        'username': 'Username',
        'password': 'Password',
        'email': 'Email',
        'welcome': 'Welcome to Expensor',
        'total_assets': 'Total Assets',
        'total_liabilities': 'Total Liabilities',
        'net_worth_calculation': 'Net Worth Calculation',
        'monthly_budget': 'Monthly Budget',
        'total_budgeted': 'Total Budgeted',
        'total_spent': 'Total Spent',
        'budget_remaining': 'Budget Remaining',
        'over_budget': 'Over Budget',
        'under_budget': 'Under Budget',
        'group_expenses': 'Group Expenses',
        'member_balances': 'Member Balances',
        'settle_up': 'Settle Up',
        'edit': 'Edit',
        'delete': 'Delete',
        'cancel': 'Cancel',
        'confirm': 'Confirm',
        'error': 'Error',
        'success': 'Success',
        'warning': 'Warning',
        'info': 'Information',
    },
    'es': {
        'dashboard': 'Panel de Control',
        'portfolio': 'Portafolio',
        'budget': 'Presupuesto',
        'shared_finances': 'Finanzas Compartidas',
        'loading': 'Cargando...',
        'user_id': 'ID de Usuario',
        'net_worth': 'Patrimonio Neto',
        'cash_flow': 'Flujo Neto',
        'you_owe': 'Debes',
        'owed_to_you': 'Te deben',
        'quick_links': 'Accesos rápidos',
        'go_portfolio': 'Portafolio',
        'go_budget': 'Presupuesto',
        'go_shared': 'Compartido',
        'language': 'Idioma',
        'english': 'Inglés',
        'spanish': 'Español',
        'assets': 'Activos',
        'liabilities': 'Pasivos',
        'savings': 'Ahorros',
        'equities': 'Acciones',
        'mortgage': 'Hipoteca',
        'debt': 'Deuda',
        'save': 'Guardar',
        'net_worth_breakdown': 'Desglose de Activos',
        'expenses': 'Gastos Mensuales',
        'add_category': 'Agregar Categoría',
        'category': 'Categoría',
        'budgeted': 'Presupuesto',
        'spent': 'Gastado',
        'remaining': 'Restante',
        'actions': 'Acciones',
        'top_overspends': 'Más sobre-gastados',
        'group_name': 'Nombre del Grupo',
        'create_group': 'Crear Grupo',
        'active_groups': 'Grupos Activos',
        'members': 'Miembros (separados por comas)',
        'add_member_hint': 'Ingrese IDs/nombres separados por comas',
        'manage': 'Gestionar',
        'back': 'Atrás',
        'add_expense': 'Añadir Gasto',
        'description': 'Descripción',
        'amount': 'Monto',
        'paid_by': 'Pagado Por (ID)',
        'split_among': 'Dividir Entre (IDs separados por comas)',
        'settlement': 'Liquidación',
        'login': 'Iniciar Sesión',
        'register': 'Registrarse',
        'logout': 'Cerrar Sesión',
        'username': 'Nombre de Usuario',
        'password': 'Contraseña',
        'email': 'Correo Electrónico',
        'welcome': 'Bienvenido a Expensor',
        'total_assets': 'Total de Activos',
        'total_liabilities': 'Total de Pasivos',
        'net_worth_calculation': 'Cálculo del Patrimonio Neto',
        'monthly_budget': 'Presupuesto Mensual',
        'total_budgeted': 'Total Presupuestado',
        'total_spent': 'Total Gastado',
        'budget_remaining': 'Presupuesto Restante',
        'over_budget': 'Sobre Presupuesto',
        'under_budget': 'Bajo Presupuesto',
        'group_expenses': 'Gastos del Grupo',
        'member_balances': 'Saldos de Miembros',
        'settle_up': 'Liquidar',
        'edit': 'Editar',
        'delete': 'Eliminar',
        'cancel': 'Cancelar',
        'confirm': 'Confirmar',
        'error': 'Error',
        'success': 'Éxito',
        'warning': 'Advertencia',
        'info': 'Información',
    }
}


@dataclass
class FinancialSummary:
    """Data class for financial summary calculations"""
    total_assets: Decimal
    total_liabilities: Decimal
    net_worth: Decimal
    total_budgeted: Decimal
    total_spent: Decimal
    net_cash_flow: Decimal
    you_owe: Decimal
    owed_to_you: Decimal


class User(db.Model):
    """User model for authentication and user management"""
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    language = db.Column(db.String(2), default='en')
    
    # Relationships
    portfolio = db.relationship('Portfolio', backref='user', uselist=False, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='user', cascade='all, delete-orphan')
    shared_groups = db.relationship('SharedGroup', backref='creator', cascade='all, delete-orphan')
    
    def __repr__(self) -> str:
        return f'<User {self.username}>'
    
    def set_password(self, password: str) -> None:
        """Hash and set user password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'language': self.language
        }


class Portfolio(db.Model):
    """Portfolio model for tracking assets and liabilities"""
    __tablename__ = 'portfolios'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, unique=True)
    
    # Assets
    savings = db.Column(db.Numeric(15, 2), default=0)
    equities = db.Column(db.Numeric(15, 2), default=0)
    
    # Liabilities
    mortgage = db.Column(db.Numeric(15, 2), default=0)
    debt = db.Column(db.Numeric(15, 2), default=0)
    
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f'<Portfolio {self.user_id}>'
    
    @property
    def total_assets(self) -> Decimal:
        """Calculate total assets"""
        return Decimal(str(self.savings or 0)) + Decimal(str(self.equities or 0))
    
    @property
    def total_liabilities(self) -> Decimal:
        """Calculate total liabilities"""
        return Decimal(str(self.mortgage or 0)) + Decimal(str(self.debt or 0))
    
    @property
    def net_worth(self) -> Decimal:
        """Calculate net worth (assets - liabilities)"""
        return self.total_assets - self.total_liabilities
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert portfolio to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'assets': {
                'savings': float(self.savings or 0),
                'equities': float(self.equities or 0)
            },
            'liabilities': {
                'mortgage': float(self.mortgage or 0),
                'debt': float(self.debt or 0)
            },
            'total_assets': float(self.total_assets),
            'total_liabilities': float(self.total_liabilities),
            'net_worth': float(self.net_worth),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Expense(db.Model):
    """Expense model for budget tracking"""
    __tablename__ = 'expenses'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    category_name = db.Column(db.String(100), nullable=False)
    budgeted_amount = db.Column(db.Numeric(15, 2), default=0)
    spent_amount = db.Column(db.Numeric(15, 2), default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f'<Expense {self.category_name}>'
    
    @property
    def remaining(self) -> Decimal:
        """Calculate remaining budget"""
        return Decimal(str(self.budgeted_amount or 0)) - Decimal(str(self.spent_amount or 0))
    
    @property
    def is_over_budget(self) -> bool:
        """Check if expense is over budget"""
        return self.remaining < 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert expense to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_name': self.category_name,
            'budgeted_amount': float(self.budgeted_amount or 0),
            'spent_amount': float(self.spent_amount or 0),
            'remaining': float(self.remaining),
            'is_over_budget': self.is_over_budget,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class SharedGroup(db.Model):
    """Shared group model for collaborative expense tracking"""
    __tablename__ = 'shared_groups'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    creator_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    members = db.Column(db.Text)  # JSON string of member IDs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    expenses = db.relationship('GroupExpense', backref='group', cascade='all, delete-orphan')
    
    def __repr__(self) -> str:
        return f'<SharedGroup {self.name}>'
    
    @property
    def member_list(self) -> List[str]:
        """Get list of member IDs"""
        if not self.members:
            return []
        try:
            return json.loads(self.members)
        except (json.JSONDecodeError, TypeError):
            return []
    
    @member_list.setter
    def member_list(self, value: List[str]) -> None:
        """Set list of member IDs"""
        self.members = json.dumps(value)
    
    def add_member(self, member_id: str) -> None:
        """Add a member to the group"""
        members = self.member_list
        if member_id not in members:
            members.append(member_id)
            self.member_list = members
    
    def remove_member(self, member_id: str) -> None:
        """Remove a member from the group"""
        members = self.member_list
        if member_id in members:
            members.remove(member_id)
            self.member_list = members
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert shared group to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'creator_id': self.creator_id,
            'members': self.member_list,
            'expenses': [expense.to_dict() for expense in self.expenses],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class GroupExpense(db.Model):
    """Group expense model for shared expense tracking"""
    __tablename__ = 'group_expenses'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = db.Column(db.String(36), db.ForeignKey('shared_groups.id'), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(15, 2), nullable=False)
    paid_by_user_id = db.Column(db.String(36), nullable=False)
    split_among_user_ids = db.Column(db.Text)  # JSON string of user IDs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f'<GroupExpense {self.description}>'
    
    @property
    def split_list(self) -> List[str]:
        """Get list of user IDs to split among"""
        if not self.split_among_user_ids:
            return []
        try:
            return json.loads(self.split_among_user_ids)
        except (json.JSONDecodeError, TypeError):
            return []
    
    @split_list.setter
    def split_list(self, value: List[str]) -> None:
        """Set list of user IDs to split among"""
        self.split_among_user_ids = json.dumps(value)
    
    @property
    def amount_per_person(self) -> Decimal:
        """Calculate amount per person"""
        split_count = len(self.split_list)
        if split_count == 0:
            return Decimal('0')
        return Decimal(str(self.amount)) / split_count
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert group expense to dictionary"""
        return {
            'id': self.id,
            'group_id': self.group_id,
            'description': self.description,
            'amount': float(self.amount),
            'paid_by_user_id': self.paid_by_user_id,
            'split_among_user_ids': self.split_list,
            'amount_per_person': float(self.amount_per_person),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


def get_translation(key: str, language: str = 'en') -> str:
    """Get translation for a given key and language"""
    return TRANSLATIONS.get(language, TRANSLATIONS['en']).get(key, key)


def format_currency(amount: float, currency: str = 'USD') -> str:
    """Format amount as currency"""
    if not isinstance(amount, (int, float, Decimal)):
        amount = 0
    try:
        return f"${float(amount):,.2f}"
    except (ValueError, TypeError):
        return "$0.00"


def calculate_financial_summary(user_id: str) -> FinancialSummary:
    """Calculate comprehensive financial summary for a user"""
    # Get portfolio
    portfolio = Portfolio.query.filter_by(user_id=user_id).first()
    if not portfolio:
        portfolio = Portfolio(user_id=user_id)
        db.session.add(portfolio)
        db.session.commit()
    
    # Get expenses
    expenses = Expense.query.filter_by(user_id=user_id).all()
    total_budgeted = sum(Decimal(str(exp.budgeted_amount or 0)) for exp in expenses)
    total_spent = sum(Decimal(str(exp.spent_amount or 0)) for exp in expenses)
    
    # Calculate net cash flow (savings - total spent)
    net_cash_flow = Decimal(str(portfolio.savings or 0)) - total_spent
    
    # Get shared group calculations
    you_owe, owed_to_you = calculate_shared_balances(user_id)
    
    return FinancialSummary(
        total_assets=portfolio.total_assets,
        total_liabilities=portfolio.total_liabilities,
        net_worth=portfolio.net_worth,
        total_budgeted=total_budgeted,
        total_spent=total_spent,
        net_cash_flow=net_cash_flow,
        you_owe=you_owe,
        owed_to_you=owed_to_you
    )


def calculate_shared_balances(user_id: str) -> Tuple[Decimal, Decimal]:
    """Calculate what user owes and what's owed to user in shared groups"""
    you_owe = Decimal('0')
    owed_to_you = Decimal('0')
    
    # Get all groups where user is a member
    groups = SharedGroup.query.all()
    for group in groups:
        if user_id in group.member_list:
            for expense in group.expenses:
                amount = Decimal(str(expense.amount))
                split_list = expense.split_list
                if not split_list:
                    continue
                
                amount_per_person = amount / len(split_list)
                
                if expense.paid_by_user_id == user_id:
                    # User paid, others owe them
                    for member_id in split_list:
                        if member_id != user_id:
                            owed_to_you += amount_per_person
                elif user_id in split_list:
                    # User owes the person who paid
                    you_owe += amount_per_person
    
    return you_owe, owed_to_you


def calculate_group_settlements(group_id: str) -> Dict[str, Dict[str, Decimal]]:
    """Calculate settlement balances for a group"""
    group = SharedGroup.query.get(group_id)
    if not group:
        return {}
    
    balances = {}
    
    # Initialize balances for all members
    for member_id in group.member_list:
        balances[member_id] = {'owes': Decimal('0'), 'owed': Decimal('0')}
    
    # Calculate balances from expenses
    for expense in group.expenses:
        amount = Decimal(str(expense.amount))
        split_list = expense.split_list
        if not split_list:
            continue
        
        amount_per_person = amount / len(split_list)
        payer = expense.paid_by_user_id
        
        for member_id in split_list:
            if member_id != payer:
                balances[member_id]['owes'] += amount_per_person
                balances[payer]['owed'] += amount_per_person
    
    return balances


# Authentication decorators
def login_required(f):
    """Decorator to require user login"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user() -> Optional[User]:
    """Get current logged-in user"""
    if 'user_id' not in session:
        return None
    return User.query.get(session['user_id'])


# Routes
@app.route('/')
def index():
    """Redirect to dashboard if logged in, otherwise to login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please fill in all fields', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['language'] = user.language
            user.last_login = datetime.utcnow()
            db.session.commit()
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not all([username, email, password, confirm_password]):
            flash('Please fill in all fields', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('register.html')
        
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard with financial overview"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    summary = calculate_financial_summary(user.id)
    
    return render_template('dashboard.html', 
                         user=user, 
                         summary=summary,
                         t=lambda key: get_translation(key, user.language))


@app.route('/portfolio')
@login_required
def portfolio():
    """Portfolio management page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    portfolio = Portfolio.query.filter_by(user_id=user.id).first()
    if not portfolio:
        portfolio = Portfolio(user_id=user.id)
        db.session.add(portfolio)
        db.session.commit()
    
    return render_template('portfolio.html', 
                         user=user, 
                         portfolio=portfolio,
                         t=lambda key: get_translation(key, user.language))


@app.route('/portfolio/update', methods=['POST'])
@login_required
def update_portfolio():
    """Update portfolio values"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        portfolio = Portfolio.query.filter_by(user_id=user.id).first()
        if not portfolio:
            portfolio = Portfolio(user_id=user.id)
            db.session.add(portfolio)
        
        # Update values
        portfolio.savings = Decimal(str(request.json.get('savings', 0)))
        portfolio.equities = Decimal(str(request.json.get('equities', 0)))
        portfolio.mortgage = Decimal(str(request.json.get('mortgage', 0)))
        portfolio.debt = Decimal(str(request.json.get('debt', 0)))
        portfolio.updated_at = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'success': True, 'portfolio': portfolio.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@app.route('/budget')
@login_required
def budget():
    """Budget management page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    expenses = Expense.query.filter_by(user_id=user.id).order_by(Expense.category_name).all()
    
    # Calculate top overspends
    overspends = [exp for exp in expenses if exp.is_over_budget]
    overspends.sort(key=lambda x: x.spent_amount - x.budgeted_amount, reverse=True)
    top_overspends = overspends[:3]
    
    return render_template('budget.html', 
                         user=user, 
                         expenses=expenses,
                         top_overspends=top_overspends,
                         t=lambda key: get_translation(key, user.language))


@app.route('/budget/add', methods=['POST'])
@login_required
def add_expense():
    """Add new expense category"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        category_name = request.json.get('category_name', '').strip()
        budgeted_amount = Decimal(str(request.json.get('budgeted_amount', 0)))
        spent_amount = Decimal(str(request.json.get('spent_amount', 0)))
        
        if not category_name:
            return jsonify({'error': 'Category name is required'}), 400
        
        expense = Expense(
            user_id=user.id,
            category_name=category_name,
            budgeted_amount=budgeted_amount,
            spent_amount=spent_amount
        )
        
        db.session.add(expense)
        db.session.commit()
        
        return jsonify({'success': True, 'expense': expense.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@app.route('/budget/update/<expense_id>', methods=['POST'])
@login_required
def update_expense(expense_id):
    """Update existing expense"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        expense = Expense.query.filter_by(id=expense_id, user_id=user.id).first()
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        expense.category_name = request.json.get('category_name', expense.category_name).strip()
        expense.budgeted_amount = Decimal(str(request.json.get('budgeted_amount', expense.budgeted_amount)))
        expense.spent_amount = Decimal(str(request.json.get('spent_amount', expense.spent_amount)))
        expense.updated_at = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'success': True, 'expense': expense.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@app.route('/budget/delete/<expense_id>', methods=['DELETE'])
@login_required
def delete_expense(expense_id):
    """Delete expense category"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        expense = Expense.query.filter_by(id=expense_id, user_id=user.id).first()
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        db.session.delete(expense)
        db.session.commit()
        
        return jsonify({'success': True})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@app.route('/shared')
@login_required
def shared():
    """Shared finances page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Get groups where user is a member
    all_groups = SharedGroup.query.all()
    user_groups = [group for group in all_groups if user.id in group.member_list]
    
    return render_template('shared.html', 
                         user=user, 
                         groups=user_groups,
                         t=lambda key: get_translation(key, user.language))


@app.route('/shared/create', methods=['POST'])
@login_required
def create_shared_group():
    """Create new shared group"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        name = request.json.get('name', '').strip()
        members_csv = request.json.get('members', '').strip()
        
        if not name:
            return jsonify({'error': 'Group name is required'}), 400
        
        # Parse members
        members = [member.strip() for member in members_csv.split(',') if member.strip()]
        if user.id not in members:
            members.append(user.id)  # Add creator as member
        
        group = SharedGroup(
            name=name,
            creator_id=user.id,
            members=json.dumps(members)
        )
        
        db.session.add(group)
        db.session.commit()
        
        return jsonify({'success': True, 'group': group.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@app.route('/shared/<group_id>')
@login_required
def shared_group_detail(group_id):
    """Shared group detail page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    group = SharedGroup.query.get(group_id)
    if not group or user.id not in group.member_list:
        flash('Group not found or access denied', 'error')
        return redirect(url_for('shared'))
    
    settlements = calculate_group_settlements(group_id)
    
    return render_template('shared_group_detail.html', 
                         user=user, 
                         group=group,
                         settlements=settlements,
                         t=lambda key: get_translation(key, user.language))


@app.route('/shared/<group_id>/add_expense', methods=['POST'])
@login_required
def add_group_expense(group_id):
    """Add expense to shared group"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        group = SharedGroup.query.get(group_id)
        if not group or user.id not in group.member_list:
            return jsonify({'error': 'Group not found or access denied'}), 404
        
        description = request.json.get('description', '').strip()
        amount = Decimal(str(request.json.get('amount', 0)))
        paid_by_user_id = request.json.get('paid_by_user_id', '').strip()
        split_csv = request.json.get('split_among', '').strip()
        
        if not all([description, amount, paid_by_user_id, split_csv]):
            return jsonify({'error': 'All fields are required'}), 400
        
        # Parse split list
        split_list = [member.strip() for member in split_csv.split(',') if member.strip()]
        if not split_list:
            return jsonify({'error': 'At least one member must be specified for splitting'}), 400
        
        expense = GroupExpense(
            group_id=group_id,
            description=description,
            amount=amount,
            paid_by_user_id=paid_by_user_id,
            split_among_user_ids=json.dumps(split_list)
        )
        
        db.session.add(expense)
        db.session.commit()
        
        return jsonify({'success': True, 'expense': expense.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@app.route('/language/<language>')
@login_required
def change_language(language):
    """Change user language preference"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    if language in TRANSLATIONS:
        user.language = language
        session['language'] = language
        db.session.commit()
        flash(f'Language changed to {language.upper()}', 'success')
    
    return redirect(request.referrer or url_for('dashboard'))


# Template filters
@app.template_filter('currency')
def currency_filter(amount):
    """Template filter for currency formatting"""
    return format_currency(amount)


@app.template_filter('translate')
def translate_filter(key):
    """Template filter for translations"""
    user = get_current_user()
    language = user.language if user else 'en'
    return get_translation(key, language)


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template('error.html', 
                         error_code=404, 
                         error_message='Page not found'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return render_template('error.html', 
                         error_code=500, 
                         error_message='Internal server error'), 500


# Database initialization
def init_db():
    """Initialize database with tables"""
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")


if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run application
    app.run(debug=True, host='0.0.0.0', port=5000)
