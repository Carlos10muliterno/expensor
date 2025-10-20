"""
Personal Finance Tracker - Simplified Flask Application (No SQLAlchemy)

A comprehensive personal finance management system built with Flask and JSON file storage.
This version avoids SQLAlchemy compatibility issues with Python 3.13.

Author: AI Assistant
Version: 1.0.0
"""

import os
import json
import uuid
import hashlib
import secrets
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple, Any
from decimal import Decimal, ROUND_HALF_UP

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dataclasses import dataclass, asdict

# Initialize Flask application
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))

# Data storage file
DATA_FILE = 'data.json'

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
        'forgot_password': 'Forgot password?',
        'reset_password': 'Reset Password',
        'send_reset_link': 'Send Reset Link',
        'email_or_username': 'Email or Username',
        'back_to_login': 'Back to Login',
        'new_password': 'New Password',
        'confirm_new_password': 'Confirm New Password',
        'reset_link_sent': 'If the account exists, a reset link was generated.',
        'invalid_or_expired_token': 'Invalid or expired reset token.',
        'password_reset_success': 'Password has been reset. Please log in.',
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
        'forgot_password': '¿Olvidaste tu contraseña?',
        'reset_password': 'Restablecer Contraseña',
        'send_reset_link': 'Enviar Enlace de Restablecimiento',
        'email_or_username': 'Correo o Usuario',
        'back_to_login': 'Volver al Inicio de Sesión',
        'new_password': 'Nueva Contraseña',
        'confirm_new_password': 'Confirmar Nueva Contraseña',
        'reset_link_sent': 'Si la cuenta existe, se generó un enlace de restablecimiento.',
        'invalid_or_expired_token': 'Token inválido o expirado.',
        'password_reset_success': 'La contraseña ha sido restablecida. Inicia sesión.',
    }
}

@app.context_processor
def inject_translation_fn():
    """Inject translation helper `t` into all templates.
    Falls back to English if no language is set in session.
    """
    def t(key: str) -> str:
        lang = session.get('language', 'en')
        return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)

    return { 't': t }


@dataclass
class FinancialSummary:
    """Data class for financial summary calculations"""
    total_assets: float
    total_liabilities: float
    net_worth: float
    total_budgeted: float
    total_spent: float
    net_cash_flow: float
    you_owe: float
    owed_to_you: float


class DataStore:
    """Simple JSON-based data storage"""
    
    def __init__(self, filename: str = DATA_FILE):
        self.filename = filename
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        """Load data from JSON file"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self._get_default_data()
        return self._get_default_data()
    
    def _get_default_data(self) -> Dict[str, Any]:
        """Get default data structure"""
        return {
            'users': {},
            'portfolios': {},
            'expenses': {},
            'shared_groups': {},
            'group_expenses': {},
            'password_resets': {}
        }
    
    def _save_data(self) -> None:
        """Save data to JSON file"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False, default=str)
        except IOError as e:
            print(f"Error saving data: {e}")

    # Password reset management
    def create_password_reset(self, user_id: str, token: str, expires_at: str) -> None:
        self.data['password_resets'][token] = {
            'user_id': user_id,
            'expires_at': expires_at
        }
        self._save_data()

    def get_password_reset(self, token: str) -> Optional[Dict[str, Any]]:
        return self.data['password_resets'].get(token)

    def delete_password_reset(self, token: str) -> None:
        if token in self.data['password_resets']:
            del self.data['password_resets'][token]
            self._save_data()
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        return self.data['users'].get(user_id)
    
    def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create new user"""
        user_id = str(uuid.uuid4())
        user_data['id'] = user_id
        user_data['created_at'] = datetime.utcnow().isoformat()
        user_data['last_login'] = None
        user_data['language'] = 'en'
        self.data['users'][user_id] = user_data
        self._save_data()
        return user_id
    
    def update_user(self, user_id: str, updates: Dict[str, Any]) -> None:
        """Update user data"""
        if user_id in self.data['users']:
            self.data['users'][user_id].update(updates)
            self._save_data()
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        for user in self.data['users'].values():
            if user.get('username') == username:
                return user
        return None
    
    def get_portfolio(self, user_id: str) -> Dict[str, Any]:
        """Get user portfolio"""
        portfolio = self.data['portfolios'].get(user_id, {
            'assets': {'savings': 0, 'equities_total': 0, 'equities_list': []},
            'liabilities': {'mortgage': 0, 'debt': 0}
        })
        # Backfill legacy shape
        if 'equities_list' not in portfolio['assets']:
            portfolio['assets']['equities_list'] = []
        if 'equities_total' not in portfolio['assets']:
            # If old single equities number exists, map it
            eq_total = float(portfolio['assets'].get('equities', 0))
            portfolio['assets']['equities_total'] = eq_total
            portfolio['assets'].pop('equities', None)
        # Ensure numeric types
        portfolio['assets']['savings'] = float(portfolio['assets'].get('savings', 0))
        portfolio['assets']['equities_total'] = float(portfolio['assets'].get('equities_total', 0))
        portfolio['liabilities']['mortgage'] = float(portfolio['liabilities'].get('mortgage', 0))
        portfolio['liabilities']['debt'] = float(portfolio['liabilities'].get('debt', 0))
        return portfolio
    
    def update_portfolio(self, user_id: str, portfolio_data: Dict[str, Any]) -> None:
        """Update user portfolio"""
        self.data['portfolios'][user_id] = portfolio_data
        self._save_data()

    def add_equity(self, user_id: str, equity: Dict[str, Any]) -> Dict[str, Any]:
        """Add an equity to user's portfolio"""
        portfolio = self.get_portfolio(user_id)
        eq = {
            'id': str(uuid.uuid4()),
            'name': equity.get('name', '').strip(),
            'symbol': equity.get('symbol', '').strip().upper(),
            'value': float(equity.get('value', 0))
        }
        portfolio['assets']['equities_list'].append(eq)
        portfolio['assets']['equities_total'] = sum(item.get('value', 0) for item in portfolio['assets']['equities_list'])
        self.update_portfolio(user_id, portfolio)
        return eq

    def remove_equity(self, user_id: str, equity_id: str) -> bool:
        portfolio = self.get_portfolio(user_id)
        lst = portfolio['assets']['equities_list']
        new_list = [e for e in lst if e.get('id') != equity_id]
        changed = len(new_list) != len(lst)
        if changed:
            portfolio['assets']['equities_list'] = new_list
            portfolio['assets']['equities_total'] = sum(item.get('value', 0) for item in new_list)
            self.update_portfolio(user_id, portfolio)
        return changed
    
    def get_expenses(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user expenses"""
        return self.data['expenses'].get(user_id, [])
    
    def add_expense(self, user_id: str, expense_data: Dict[str, Any]) -> str:
        """Add expense for user"""
        expense_id = str(uuid.uuid4())
        expense_data['id'] = expense_id
        expense_data['user_id'] = user_id
        expense_data['created_at'] = datetime.utcnow().isoformat()
        expense_data['updated_at'] = datetime.utcnow().isoformat()
        
        if user_id not in self.data['expenses']:
            self.data['expenses'][user_id] = []
        
        self.data['expenses'][user_id].append(expense_data)
        self._save_data()
        return expense_id
    
    def update_expense(self, user_id: str, expense_id: str, updates: Dict[str, Any]) -> bool:
        """Update expense"""
        expenses = self.data['expenses'].get(user_id, [])
        for expense in expenses:
            if expense['id'] == expense_id:
                expense.update(updates)
                expense['updated_at'] = datetime.utcnow().isoformat()
                self._save_data()
                return True
        return False
    
    def delete_expense(self, user_id: str, expense_id: str) -> bool:
        """Delete expense"""
        expenses = self.data['expenses'].get(user_id, [])
        for i, expense in enumerate(expenses):
            if expense['id'] == expense_id:
                del expenses[i]
                self._save_data()
                return True
        return False
    
    def get_shared_groups(self, user_id: str) -> List[Dict[str, Any]]:
        """Get shared groups where user is a member"""
        user_groups = []
        for group in self.data['shared_groups'].values():
            if user_id in group.get('members', []):
                user_groups.append(group)
        return user_groups
    
    def create_shared_group(self, group_data: Dict[str, Any]) -> str:
        """Create shared group"""
        group_id = str(uuid.uuid4())
        group_data['id'] = group_id
        group_data['created_at'] = datetime.utcnow().isoformat()
        group_data['updated_at'] = datetime.utcnow().isoformat()
        group_data['expenses'] = []
        
        self.data['shared_groups'][group_id] = group_data
        self._save_data()
        return group_id
    
    def get_shared_group(self, group_id: str) -> Optional[Dict[str, Any]]:
        """Get shared group by ID"""
        return self.data['shared_groups'].get(group_id)
    
    def add_group_expense(self, group_id: str, expense_data: Dict[str, Any]) -> str:
        """Add expense to shared group"""
        expense_id = str(uuid.uuid4())
        expense_data['id'] = expense_id
        expense_data['group_id'] = group_id
        expense_data['created_at'] = datetime.utcnow().isoformat()
        
        if group_id in self.data['shared_groups']:
            if 'expenses' not in self.data['shared_groups'][group_id]:
                self.data['shared_groups'][group_id]['expenses'] = []
            self.data['shared_groups'][group_id]['expenses'].append(expense_data)
            self._save_data()
        
        return expense_id


# Initialize data store
db = DataStore()


def get_translation(key: str, language: str = 'en') -> str:
    """Get translation for a given key and language"""
    return TRANSLATIONS.get(language, TRANSLATIONS['en']).get(key, key)


def format_currency(amount: float, currency: str = 'USD') -> str:
    """Format amount as currency"""
    if not isinstance(amount, (int, float)):
        amount = 0
    try:
        return f"${float(amount):,.2f}"
    except (ValueError, TypeError):
        return "$0.00"


def calculate_financial_summary(user_id: str) -> FinancialSummary:
    """Calculate comprehensive financial summary for a user"""
    # Get portfolio
    portfolio = db.get_portfolio(user_id)
    total_assets = float(portfolio['assets']['savings']) + float(portfolio['assets'].get('equities_total', 0))
    total_liabilities = float(portfolio['liabilities']['mortgage']) + float(portfolio['liabilities']['debt'])
    net_worth = total_assets - total_liabilities
    
    # Get expenses
    expenses = db.get_expenses(user_id)
    total_budgeted = sum(float(exp.get('budgeted_amount', 0)) for exp in expenses)
    total_spent = sum(float(exp.get('spent_amount', 0)) for exp in expenses)
    
    # Calculate net cash flow (savings - total spent)
    net_cash_flow = float(portfolio['assets']['savings']) - total_spent
    
    # Get shared group calculations
    you_owe, owed_to_you = calculate_shared_balances(user_id)
    
    return FinancialSummary(
        total_assets=total_assets,
        total_liabilities=total_liabilities,
        net_worth=net_worth,
        total_budgeted=total_budgeted,
        total_spent=total_spent,
        net_cash_flow=net_cash_flow,
        you_owe=you_owe,
        owed_to_you=owed_to_you
    )


def calculate_shared_balances(user_id: str) -> Tuple[float, float]:
    """Calculate what user owes and what's owed to user in shared groups"""
    you_owe = 0.0
    owed_to_you = 0.0
    
    # Get all groups where user is a member
    groups = db.get_shared_groups(user_id)
    for group in groups:
        for expense in group.get('expenses', []):
            amount = float(expense.get('amount', 0))
            split_list = expense.get('split_among_user_ids', [])
            if not split_list or amount == 0:
                continue
            
            amount_per_person = amount / len(split_list)
            payer = expense.get('paid_by_user_id')
            
            if payer == user_id:
                # User paid, others owe them
                for member_id in split_list:
                    if member_id != user_id:
                        owed_to_you += amount_per_person
            elif user_id in split_list:
                # User owes the person who paid
                you_owe += amount_per_person
    
    return you_owe, owed_to_you


def calculate_group_settlements(group_id: str) -> Dict[str, Dict[str, float]]:
    """Calculate settlement balances for a group"""
    group = db.get_shared_group(group_id)
    if not group:
        return {}
    
    balances = {}
    
    # Initialize balances for all members
    for member_id in group.get('members', []):
        balances[member_id] = {'owes': 0.0, 'owed': 0.0}
    
    # Calculate balances from expenses
    for expense in group.get('expenses', []):
        amount = float(expense.get('amount', 0))
        split_list = expense.get('split_among_user_ids', [])
        if not split_list or amount == 0:
            continue
        
        amount_per_person = amount / len(split_list)
        payer = expense.get('paid_by_user_id')
        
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


def get_current_user() -> Optional[Dict[str, Any]]:
    """Get current logged-in user"""
    if 'user_id' not in session:
        return None
    return db.get_user(session['user_id'])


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
        
        user = db.get_user_by_username(username)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['language'] = user['language']
            db.update_user(user['id'], {'last_login': datetime.utcnow().isoformat()})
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
        
        if db.get_user_by_username(username):
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        # Check if email already exists
        for user in db.data['users'].values():
            if user.get('email') == email:
                flash('Email already exists', 'error')
                return render_template('register.html')
        
        user_data = {
            'username': username,
            'email': email,
            'password_hash': generate_password_hash(password)
        }
        
        user_id = db.create_user(user_data)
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
    
    summary = calculate_financial_summary(user['id'])
    
    return render_template('dashboard.html', 
                         user=user, 
                         summary=summary,
                         t=lambda key: get_translation(key, user['language']))


@app.route('/portfolio')
@login_required
def portfolio():
    """Portfolio management page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    portfolio = db.get_portfolio(user['id'])
    # Compute totals for template
    p_total_assets = float(portfolio['assets']['savings']) + float(portfolio['assets'].get('equities_total', 0))
    p_total_liabilities = float(portfolio['liabilities']['mortgage']) + float(portfolio['liabilities']['debt'])
    p_net_worth = p_total_assets - p_total_liabilities
    
    return render_template('portfolio.html', 
                         user=user, 
                         portfolio=portfolio,
                         p_total_assets=p_total_assets,
                         p_total_liabilities=p_total_liabilities,
                         p_net_worth=p_net_worth,
                         t=lambda key: get_translation(key, user['language']))


@app.route('/portfolio/equities', methods=['POST'])
@login_required
def add_equity_route():
    """Add a single equity (name, symbol, value)"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.json or {}
    name = (data.get('name') or '').strip()
    symbol = (data.get('symbol') or '').strip()
    try:
        value = float(data.get('value', 0))
    except Exception:
        value = 0.0
    if not name or not symbol or value < 0:
        return jsonify({'error': 'Invalid equity payload'}), 400
    eq = db.add_equity(user['id'], { 'name': name, 'symbol': symbol, 'value': value })
    return jsonify({ 'success': True, 'equity': eq, 'portfolio': db.get_portfolio(user['id']) })


@app.route('/portfolio/equities/<equity_id>', methods=['DELETE'])
@login_required
def delete_equity_route(equity_id):
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    ok = db.remove_equity(user['id'], equity_id)
    if not ok:
        return jsonify({'error': 'Equity not found'}), 404
    return jsonify({ 'success': True, 'portfolio': db.get_portfolio(user['id']) })


@app.route('/portfolio/update', methods=['POST'])
@login_required
def update_portfolio():
    """Update portfolio values"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        current = db.get_portfolio(user['id'])
        savings = float(request.json.get('savings', current['assets'].get('savings', 0)))
        mortgage = float(request.json.get('mortgage', current['liabilities'].get('mortgage', 0)))
        debt = float(request.json.get('debt', current['liabilities'].get('debt', 0)))
        # equities_total is derived from list; allow optional override if provided
        equities_list = current['assets'].get('equities_list', [])
        equities_total = sum(item.get('value', 0) for item in equities_list)
        portfolio_data = {
            'assets': {
                'savings': savings,
                'equities_total': equities_total,
                'equities_list': equities_list
            },
            'liabilities': {
                'mortgage': mortgage,
                'debt': debt
            }
        }
        
        db.update_portfolio(user['id'], portfolio_data)
        return jsonify({'success': True, 'portfolio': portfolio_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/budget')
@login_required
def budget():
    """Budget management page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    expenses_raw = db.get_expenses(user['id'])
    # Enrich expenses with computed fields for template
    expenses = []
    for exp in expenses_raw:
        budgeted = float(exp.get('budgeted_amount', 0))
        spent = float(exp.get('spent_amount', 0))
        remaining = budgeted - spent
        is_over_budget = spent > budgeted
        enriched = { **exp, 'budgeted_amount': budgeted, 'spent_amount': spent, 'remaining': remaining, 'is_over_budget': is_over_budget }
        expenses.append(enriched)
    
    # Calculate top overspends
    overspends = []
    for expense in expenses:
        budgeted = float(expense.get('budgeted_amount', 0))
        spent = float(expense.get('spent_amount', 0))
        if spent > budgeted:
            overspends.append({
                'id': expense['id'],
                'category_name': expense['category_name'],
                'budgeted_amount': budgeted,
                'spent_amount': spent,
                'remaining': budgeted - spent,
                'is_over_budget': True
            })
    
    overspends.sort(key=lambda x: x['spent_amount'] - x['budgeted_amount'], reverse=True)
    top_overspends = overspends[:3]
    
    return render_template('budget.html', 
                         user=user, 
                         expenses=expenses,
                         top_overspends=top_overspends,
                         t=lambda key: get_translation(key, user['language']))


@app.route('/budget/add', methods=['POST'])
@login_required
def add_expense():
    """Add new expense category"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        expense_data = {
            'category_name': request.json.get('category_name', '').strip(),
            'budgeted_amount': float(request.json.get('budgeted_amount', 0)),
            'spent_amount': float(request.json.get('spent_amount', 0))
        }
        
        if not expense_data['category_name']:
            return jsonify({'error': 'Category name is required'}), 400
        
        expense_id = db.add_expense(user['id'], expense_data)
        expense_data['id'] = expense_id
        return jsonify({'success': True, 'expense': expense_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/budget/update/<expense_id>', methods=['POST'])
@login_required
def update_expense(expense_id):
    """Update existing expense"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        updates = {
            'category_name': request.json.get('category_name', '').strip(),
            'budgeted_amount': float(request.json.get('budgeted_amount', 0)),
            'spent_amount': float(request.json.get('spent_amount', 0))
        }
        
        success = db.update_expense(user['id'], expense_id, updates)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Expense not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/budget/delete/<expense_id>', methods=['DELETE'])
@login_required
def delete_expense(expense_id):
    """Delete expense category"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        success = db.delete_expense(user['id'], expense_id)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Expense not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


# Password recovery
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Initiate password reset by username or email"""
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        # Find user by username or email
        user = None
        if identifier:
            user = db.get_user_by_username(identifier)
            if not user:
                for u in db.data['users'].values():
                    if u.get('email') == identifier:
                        user = u
                        break
        if user:
            token = secrets.token_urlsafe(32)
            expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
            db.create_password_reset(user['id'], token, expires_at)
            # In real app, email the URL below. Here, flash it for demo.
            flash(get_translation('reset_link_sent', session.get('language','en')), 'success')
            flash(f"Reset URL: {url_for('reset_password', token=token, _external=True)}", 'info')
        else:
            # Do not leak existence
            flash(get_translation('reset_link_sent', session.get('language','en')), 'success')
        return redirect(url_for('forgot_password'))
    return render_template('forgot_password.html')


@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password with a valid token"""
    record = db.get_password_reset(token)
    if not record:
        flash(get_translation('invalid_or_expired_token', session.get('language','en')), 'error')
        return redirect(url_for('forgot_password'))
    # Check expiry
    try:
        if datetime.fromisoformat(record['expires_at']) < datetime.utcnow():
            db.delete_password_reset(token)
            flash(get_translation('invalid_or_expired_token', session.get('language','en')), 'error')
            return redirect(url_for('forgot_password'))
    except Exception:
        db.delete_password_reset(token)
        flash(get_translation('invalid_or_expired_token', session.get('language','en')), 'error')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if not password or password != confirm:
            flash('Passwords do not match', 'error')
            return render_template('reset_password.html')
        user_id = record['user_id']
        user = db.get_user(user_id)
        if not user:
            db.delete_password_reset(token)
            flash(get_translation('invalid_or_expired_token', session.get('language','en')), 'error')
            return redirect(url_for('forgot_password'))
        user['password_hash'] = generate_password_hash(password)
        db.update_user(user_id, user)
        db.delete_password_reset(token)
        flash(get_translation('password_reset_success', session.get('language','en')), 'success')
        return redirect(url_for('login'))
    return render_template('reset_password.html')


@app.route('/shared')
@login_required
def shared():
    """Shared finances page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    groups = db.get_shared_groups(user['id'])
    
    return render_template('shared.html', 
                         user=user, 
                         groups=groups,
                         t=lambda key: get_translation(key, user['language']))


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
        if user['id'] not in members:
            members.append(user['id'])  # Add creator as member
        
        group_data = {
            'name': name,
            'creator_id': user['id'],
            'members': members
        }
        
        group_id = db.create_shared_group(group_data)
        group_data['id'] = group_id
        return jsonify({'success': True, 'group': group_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/shared/<group_id>')
@login_required
def shared_group_detail(group_id):
    """Shared group detail page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    group = db.get_shared_group(group_id)
    if not group or user['id'] not in group.get('members', []):
        flash('Group not found or access denied', 'error')
        return redirect(url_for('shared'))
    
    settlements = calculate_group_settlements(group_id)
    
    return render_template('shared_group_detail.html', 
                         user=user, 
                         group=group,
                         settlements=settlements,
                         t=lambda key: get_translation(key, user['language']))


@app.route('/shared/<group_id>/add_expense', methods=['POST'])
@login_required
def add_group_expense(group_id):
    """Add expense to shared group"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        group = db.get_shared_group(group_id)
        if not group or user['id'] not in group.get('members', []):
            return jsonify({'error': 'Group not found or access denied'}), 404
        
        expense_data = {
            'description': request.json.get('description', '').strip(),
            'amount': float(request.json.get('amount', 0)),
            'paid_by_user_id': request.json.get('paid_by_user_id', '').strip(),
            'split_among_user_ids': [member.strip() for member in request.json.get('split_among', '').split(',') if member.strip()]
        }
        
        if not all([expense_data['description'], expense_data['amount'], expense_data['paid_by_user_id'], expense_data['split_among_user_ids']]):
            return jsonify({'error': 'All fields are required'}), 400
        
        expense_id = db.add_group_expense(group_id, expense_data)
        expense_data['id'] = expense_id
        return jsonify({'success': True, 'expense': expense_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/language/<language>')
def change_language(language):
    """Change user language preference (works when logged out too)"""
    user = get_current_user()
    if language in TRANSLATIONS:
        session['language'] = language
        if user:
            db.update_user(user['id'], {'language': language})
        flash(f'Language changed to {language.upper()}', 'success')
    return redirect(request.referrer or url_for('login'))


# Template filters
@app.template_filter('currency')
def currency_filter(amount):
    """Template filter for currency formatting"""
    return format_currency(amount)


@app.template_filter('translate')
def translate_filter(key):
    """Template filter for translations"""
    user = get_current_user()
    language = user['language'] if user else 'en'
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
    return render_template('error.html', 
                         error_code=500, 
                         error_message='Internal server error'), 500


if __name__ == '__main__':
    # Run application
    print("Starting Expensor Personal Finance Tracker...")
    print("Access the application at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
