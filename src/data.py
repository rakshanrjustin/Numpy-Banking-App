"""
Data storage module for Banking Management Application
All data is stored using NumPy arrays only - no dictionaries or databases
"""

import numpy as np
from typing import Optional, Tuple, List


class BankingData:
    """
    Centralized data storage using NumPy arrays only
    Each row/index represents a single customer
    """
    
    def __init__(self):
        # Customer information arrays
        self.customer_ids = np.array([], dtype='U10')  # Customer ID strings
        self.customer_names = np.array([], dtype='U50')  # Customer names
        self.customer_emails = np.array([], dtype='U50')  # Customer emails
        self.customer_phones = np.array([], dtype='U15')  # Customer phone numbers
        
        # Account information arrays
        self.account_numbers = np.array([], dtype='U10')  # Account numbers
        self.account_types = np.array([], dtype='U20')  # Account types (savings, current)
        self.balances = np.array([], dtype=np.float64)  # Account balances
        self.account_statuses = np.array([], dtype=bool)  # Account active status
        
        # Loan information arrays
        self.loan_ids = np.array([], dtype='U10')  # Loan IDs
        self.loan_customer_ids = np.array([], dtype='U10')  # Customer IDs for loans
        self.loan_types = np.array([], dtype='U20')  # Loan types (personal, home, gold)
        self.loan_amounts = np.array([], dtype=np.float64)  # Loan amounts
        self.loan_interest_rates = np.array([], dtype=np.float64)  # Interest rates
        self.loan_terms = np.array([], dtype=int)  # Loan terms in months
        self.loan_statuses = np.array([], dtype='U10')  # Loan statuses (pending, approved, active, closed)
        self.loan_emis = np.array([], dtype=np.float64)  # Monthly EMIs
        self.loan_paid_amounts = np.array([], dtype=np.float64)  # Amount paid
        self.loan_remaining_balances = np.array([], dtype=np.float64)  # Remaining balances
        
        # Fixed Deposit arrays
        self.fd_ids = np.array([], dtype='U10')  # FD IDs
        self.fd_customer_ids = np.array([], dtype='U10')  # Customer IDs for FDs
        self.fd_amounts = np.array([], dtype=np.float64)  # FD amounts
        self.fd_interest_rates = np.array([], dtype=np.float64)  # FD interest rates
        self.fd_terms = np.array([], dtype=int)  # FD terms in months
        self.fd_maturity_amounts = np.array([], dtype=np.float64)  # Maturity amounts
        self.fd_statuses = np.array([], dtype='U10')  # FD statuses (active, matured)
        
        # Recurring Deposit arrays
        self.rd_ids = np.array([], dtype='U10')  # RD IDs
        self.rd_customer_ids = np.array([], dtype='U10')  # Customer IDs for RDs
        self.rd_monthly_amounts = np.array([], dtype=np.float64)  # Monthly RD amounts
        self.rd_interest_rates = np.array([], dtype=np.float64)  # RD interest rates
        self.rd_terms = np.array([], dtype=int)  # RD terms in months
        self.rd_maturity_amounts = np.array([], dtype=np.float64)  # Maturity amounts
        self.rd_months_paid = np.array([], dtype=int)  # Months paid
        self.rd_statuses = np.array([], dtype='U10')  # RD statuses (active, matured)
        
        # Gold Loan arrays
        self.gold_loan_ids = np.array([], dtype='U10')  # Gold loan IDs
        self.gold_loan_customer_ids = np.array([], dtype='U10')  # Customer IDs
        self.gold_loan_amounts = np.array([], dtype=np.float64)  # Gold loan amounts
        self.gold_loan_gold_weights = np.array([], dtype=np.float64)  # Gold weight in grams
        self.gold_loan_interest_rates = np.array([], dtype=np.float64)  # Interest rates
        self.gold_loan_terms = np.array([], dtype=int)  # Loan terms
        self.gold_loan_statuses = np.array([], dtype='U10')  # Loan statuses
        self.gold_loan_emis = np.array([], dtype=np.float64)  # Monthly EMIs
        self.gold_loan_paid_amounts = np.array([], dtype=np.float64)  # Amount paid
        
        # Document verification arrays
        self.document_customer_ids = np.array([], dtype='U10')  # Customer IDs
        self.document_types = np.array([], dtype='U20')  # Document types (aadhaar, pan, passport)
        self.document_numbers = np.array([], dtype='U20')  # Document numbers
        self.document_statuses = np.array([], dtype='U10')  # Verification statuses (pending, verified, rejected)
        self.document_submission_dates = np.array([], dtype='U20')  # Submission dates
        
        # Transaction arrays
        self.transaction_ids = np.array([], dtype='U10')  # Transaction IDs
        self.transaction_customer_ids = np.array([], dtype='U10')  # Customer IDs
        self.transaction_types = np.array([], dtype='U10')  # Transaction types (credit, debit, transfer)
        self.transaction_amounts = np.array([], dtype=np.float64)  # Transaction amounts
        self.transaction_descriptions = np.array([], dtype='U50')  # Transaction descriptions
        self.transaction_dates = np.array([], dtype='U20')  # Transaction dates
        
        # Initialize with some sample data
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with some sample data for demonstration"""
        # Sample customers
        sample_customers = [
            ('CUST001', 'John Doe', 'john@example.com', '9876543210'),
            ('CUST002', 'Jane Smith', 'jane@example.com', '9876543211'),
            ('CUST003', 'Bob Johnson', 'bob@example.com', '9876543212')
        ]
        
        for cust_id, name, email, phone in sample_customers:
            self.customer_ids = np.append(self.customer_ids, cust_id)
            self.customer_names = np.append(self.customer_names, name)
            self.customer_emails = np.append(self.customer_emails, email)
            self.customer_phones = np.append(self.customer_phones, phone)
        
        # Sample accounts
        sample_accounts = [
            ('ACC001', 'savings', 5000.0, True),
            ('ACC002', 'savings', 10000.0, True),
            ('ACC003', 'current', 2000.0, True)
        ]
        
        for acc_num, acc_type, balance, status in sample_accounts:
            self.account_numbers = np.append(self.account_numbers, acc_num)
            self.account_types = np.append(self.account_types, acc_type)
            self.balances = np.append(self.balances, balance)
            self.account_statuses = np.append(self.account_statuses, status)
    
    def find_customer_index(self, customer_id: str) -> Optional[int]:
        """Find customer index by ID using NumPy operations"""
        indices = np.where(self.customer_ids == customer_id)[0]
        return int(indices[0]) if len(indices) > 0 else None
    
    def find_account_index(self, account_number: str) -> Optional[int]:
        """Find account index by account number using NumPy operations"""
        indices = np.where(self.account_numbers == account_number)[0]
        return int(indices[0]) if len(indices) > 0 else None
    
    def find_loan_index(self, loan_id: str) -> Optional[int]:
        """Find loan index by loan ID using NumPy operations"""
        indices = np.where(self.loan_ids == loan_id)[0]
        return int(indices[0]) if len(indices) > 0 else None
    
    def generate_id(self, prefix: str) -> str:
        """Generate unique ID with prefix"""
        import random
        import time
        timestamp = str(int(time.time()))[-6:]
        random_num = str(random.randint(100, 999))
        return f"{prefix}{timestamp}{random_num}"
    
    def add_customer(self, name: str, email: str, phone: str) -> str:
        """Add new customer to arrays"""
        customer_id = self.generate_id('CUST')
        self.customer_ids = np.append(self.customer_ids, customer_id)
        self.customer_names = np.append(self.customer_names, name)
        self.customer_emails = np.append(self.customer_emails, email)
        self.customer_phones = np.append(self.customer_phones, phone)
        return customer_id
    
    def add_account(self, customer_id: str, account_type: str, initial_balance: float) -> str:
        """Add new account to arrays"""
        account_number = self.generate_id('ACC')
        self.account_numbers = np.append(self.account_numbers, account_number)
        self.account_types = np.append(self.account_types, account_type)
        self.balances = np.append(self.balances, initial_balance)
        self.account_statuses = np.append(self.account_statuses, True)
        return account_number
    
    def add_loan(self, customer_id: str, loan_type: str, amount: float, 
                 interest_rate: float, term_months: int) -> str:
        """Add new loan to arrays"""
        loan_id = self.generate_id('LOAN')
        self.loan_ids = np.append(self.loan_ids, loan_id)
        self.loan_customer_ids = np.append(self.loan_customer_ids, customer_id)
        self.loan_types = np.append(self.loan_types, loan_type)
        self.loan_amounts = np.append(self.loan_amounts, amount)
        self.loan_interest_rates = np.append(self.loan_interest_rates, interest_rate)
        self.loan_terms = np.append(self.loan_terms, term_months)
        self.loan_statuses = np.append(self.loan_statuses, 'pending')
        
        # Calculate EMI
        monthly_rate = interest_rate / 12 / 100
        if monthly_rate == 0:
            emi = amount / term_months
        else:
            emi = amount * monthly_rate * (1 + monthly_rate) ** term_months / ((1 + monthly_rate) ** term_months - 1)
        
        self.loan_emis = np.append(self.loan_emis, emi)
        self.loan_paid_amounts = np.append(self.loan_paid_amounts, 0.0)
        self.loan_remaining_balances = np.append(self.loan_remaining_balances, amount)
        
        return loan_id
    
    def add_fixed_deposit(self, customer_id: str, amount: float, 
                         interest_rate: float, term_months: int) -> str:
        """Add new fixed deposit"""
        fd_id = self.generate_id('FD')
        self.fd_ids = np.append(self.fd_ids, fd_id)
        self.fd_customer_ids = np.append(self.fd_customer_ids, customer_id)
        self.fd_amounts = np.append(self.fd_amounts, amount)
        self.fd_interest_rates = np.append(self.fd_interest_rates, interest_rate)
        self.fd_terms = np.append(self.fd_terms, term_months)
        
        # Calculate maturity amount
        monthly_rate = interest_rate / 12 / 100
        maturity_amount = amount * (1 + monthly_rate) ** term_months
        self.fd_maturity_amounts = np.append(self.fd_maturity_amounts, maturity_amount)
        self.fd_statuses = np.append(self.fd_statuses, 'active')
        
        return fd_id
    
    def add_recurring_deposit(self, customer_id: str, monthly_amount: float,
                             interest_rate: float, term_months: int) -> str:
        """Add new recurring deposit"""
        rd_id = self.generate_id('RD')
        self.rd_ids = np.append(self.rd_ids, rd_id)
        self.rd_customer_ids = np.append(self.rd_customer_ids, customer_id)
        self.rd_monthly_amounts = np.append(self.rd_monthly_amounts, monthly_amount)
        self.rd_interest_rates = np.append(self.rd_interest_rates, interest_rate)
        self.rd_terms = np.append(self.rd_terms, term_months)
        
        # Calculate maturity amount for RD
        monthly_rate = interest_rate / 12 / 100
        total_amount = 0.0
        for month in range(1, term_months + 1):
            remaining_months = term_months - month + 1
            amount_with_interest = monthly_amount * (1 + monthly_rate) ** remaining_months
            total_amount += amount_with_interest
        
        self.rd_maturity_amounts = np.append(self.rd_maturity_amounts, total_amount)
        self.rd_months_paid = np.append(self.rd_months_paid, 0)
        self.rd_statuses = np.append(self.rd_statuses, 'active')
        
        return rd_id
    
    def add_gold_loan(self, customer_id: str, amount: float, gold_weight: float,
                      interest_rate: float, term_months: int) -> str:
        """Add new gold loan"""
        gold_loan_id = self.generate_id('GL')
        self.gold_loan_ids = np.append(self.gold_loan_ids, gold_loan_id)
        self.gold_loan_customer_ids = np.append(self.gold_loan_customer_ids, customer_id)
        self.gold_loan_amounts = np.append(self.gold_loan_amounts, amount)
        self.gold_loan_gold_weights = np.append(self.gold_loan_gold_weights, gold_weight)
        self.gold_loan_interest_rates = np.append(self.gold_loan_interest_rates, interest_rate)
        self.gold_loan_terms = np.append(self.gold_loan_terms, term_months)
        self.gold_loan_statuses = np.append(self.gold_loan_statuses, 'pending')
        
        # Calculate EMI
        monthly_rate = interest_rate / 12 / 100
        if monthly_rate == 0:
            emi = amount / term_months
        else:
            emi = amount * monthly_rate * (1 + monthly_rate) ** term_months / ((1 + monthly_rate) ** term_months - 1)
        
        self.gold_loan_emis = np.append(self.gold_loan_emis, emi)
        self.gold_loan_paid_amounts = np.append(self.gold_loan_paid_amounts, 0.0)
        
        return gold_loan_id
    
    def add_document(self, customer_id: str, doc_type: str, doc_number: str) -> str:
        """Add document for verification"""
        doc_id = self.generate_id('DOC')
        # For simplicity, we'll use the same ID as the document ID
        self.document_customer_ids = np.append(self.document_customer_ids, customer_id)
        self.document_types = np.append(self.document_types, doc_type)
        self.document_numbers = np.append(self.document_numbers, doc_number)
        self.document_statuses = np.append(self.document_statuses, 'pending')
        
        import datetime
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        self.document_submission_dates = np.append(self.document_submission_dates, today)
        
        return doc_id
    
    def add_transaction(self, customer_id: str, transaction_type: str, 
                       amount: float, description: str) -> str:
        """Add transaction record"""
        transaction_id = self.generate_id('TXN')
        self.transaction_ids = np.append(self.transaction_ids, transaction_id)
        self.transaction_customer_ids = np.append(self.transaction_customer_ids, customer_id)
        self.transaction_types = np.append(self.transaction_types, transaction_type)
        self.transaction_amounts = np.append(self.transaction_amounts, amount)
        self.transaction_descriptions = np.append(self.transaction_descriptions, description)
        
        import datetime
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        self.transaction_dates = np.append(self.transaction_dates, today)
        
        return transaction_id
    
    def delete_customer(self, customer_id: str) -> bool:
        """Delete customer and all related data"""
        index = self.find_customer_index(customer_id)
        if index is None:
            return False
        
        # Remove customer data
        self.customer_ids = np.delete(self.customer_ids, index)
        self.customer_names = np.delete(self.customer_names, index)
        self.customer_emails = np.delete(self.customer_emails, index)
        self.customer_phones = np.delete(self.customer_phones, index)
        
        # Note: In a real system, you'd also clean up related data
        # For simplicity, we're just removing the customer record
        
        return True
    
    def get_customer_data(self, customer_id: str) -> Optional[dict]:
        """Get all data for a customer"""
        index = self.find_customer_index(customer_id)
        if index is None:
            return None
        
        return {
            'customer_id': self.customer_ids[index],
            'name': self.customer_names[index],
            'email': self.customer_emails[index],
            'phone': self.customer_phones[index]
        }
    
    def get_all_customers(self) -> List[dict]:
        """Get all customers as list of dictionaries"""
        customers = []
        for i in range(len(self.customer_ids)):
            customers.append({
                'customer_id': self.customer_ids[i],
                'name': self.customer_names[i],
                'email': self.customer_emails[i],
                'phone': self.customer_phones[i]
            })
        return customers
    
    def get_customer_accounts(self, customer_id: str) -> List[dict]:
        """Get all accounts for a customer"""
        accounts = []
        indices = np.where(self.customer_ids == customer_id)[0]
        
        for i in indices:
            if i < len(self.account_numbers):
                accounts.append({
                    'account_number': self.account_numbers[i],
                    'account_type': self.account_types[i],
                    'balance': self.balances[i],
                    'status': 'Active' if self.account_statuses[i] else 'Inactive'
                })
        
        return accounts
    
    def get_bank_summary(self) -> dict:
        """Get bank summary statistics using NumPy operations"""
        return {
            'total_customers': len(self.customer_ids),
            'total_accounts': len(self.account_numbers),
            'total_balance': np.sum(self.balances),
            'average_balance': np.mean(self.balances) if len(self.balances) > 0 else 0,
            'total_loans': len(self.loan_ids),
            'total_loan_amount': np.sum(self.loan_amounts),
            'total_fds': len(self.fd_ids),
            'total_fd_amount': np.sum(self.fd_amounts),
            'total_rds': len(self.rd_ids),
            'total_rd_monthly': np.sum(self.rd_monthly_amounts),
            'total_gold_loans': len(self.gold_loan_ids),
            'total_gold_loan_amount': np.sum(self.gold_loan_amounts)
        }


# Global data instance
bank_data = BankingData()
