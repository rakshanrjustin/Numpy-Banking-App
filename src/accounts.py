"""
Accounts module for core banking operations
All operations use NumPy arrays for data manipulation
"""

import numpy as np
from .data import bank_data
from typing import Optional, Tuple, List


class AccountManager:
    """Handle core banking operations using NumPy arrays"""
    
    def __init__(self):
        self.data = bank_data
    
    def create_user(self, name: str, email: str, phone: str) -> Tuple[bool, str]:
        """
        Create a new user/customer
        
        Args:
            name: Customer name
            email: Customer email
            phone: Customer phone number
            
        Returns:
            Tuple of (success: bool, customer_id: str or error_message: str)
        """
        try:
            # Validate inputs
            if not name or len(name.strip()) < 2:
                return False, "Name must be at least 2 characters long"
            
            if not email or '@' not in email:
                return False, "Valid email address required"
            
            if not phone or len(phone) < 10:
                return False, "Valid phone number required"
            
            # Check if email already exists
            email_exists = np.any(self.data.customer_emails == email)
            if email_exists:
                return False, "Email already registered"
            
            # Add customer using NumPy operations
            customer_id = self.data.add_customer(name.strip(), email.strip(), phone.strip())
            
            return True, customer_id
            
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
    
    def delete_user(self, customer_id: str) -> Tuple[bool, str]:
        """
        Delete a user/customer
        
        Args:
            customer_id: Customer ID to delete
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Check if customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Check if customer has active accounts
            customer_accounts = self.get_customer_accounts(customer_id)
            if customer_accounts:
                active_accounts = [acc for acc in customer_accounts if acc['balance'] > 0]
                if active_accounts:
                    return False, "Cannot delete customer with active accounts"
            
            # Delete customer
            success = self.data.delete_customer(customer_id)
            if success:
                return True, "Customer deleted successfully"
            else:
                return False, "Failed to delete customer"
                
        except Exception as e:
            return False, f"Error deleting user: {str(e)}"
    
    def create_account(self, customer_id: str, account_type: str, initial_balance: float = 0.0) -> Tuple[bool, str]:
        """
        Create a new account for a customer
        
        Args:
            customer_id: Customer ID
            account_type: Account type (savings, current)
            initial_balance: Initial deposit amount
            
        Returns:
            Tuple of (success: bool, account_number: str or error_message: str)
        """
        try:
            # Validate customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Validate account type
            valid_types = ['savings', 'current']
            if account_type not in valid_types:
                return False, f"Invalid account type. Must be one of: {', '.join(valid_types)}"
            
            # Validate initial balance
            if initial_balance < 0:
                return False, "Initial balance cannot be negative"
            
            # Add account using NumPy operations
            account_number = self.data.add_account(customer_id, account_type, initial_balance)
            
            # Add transaction record if initial balance > 0
            if initial_balance > 0:
                self.data.add_transaction(customer_id, 'credit', initial_balance, 'Initial deposit')
            
            return True, account_number
            
        except Exception as e:
            return False, f"Error creating account: {str(e)}"
    
    def delete_account(self, account_number: str) -> Tuple[bool, str]:
        """
        Delete an account
        
        Args:
            account_number: Account number to delete
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Find account index
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return False, "Account not found"
            
            # Check if account has balance
            if self.data.balances[account_index] > 0:
                return False, "Cannot delete account with positive balance"
            
            # Delete account using NumPy operations
            self.data.account_numbers = np.delete(self.data.account_numbers, account_index)
            self.data.account_types = np.delete(self.data.account_types, account_index)
            self.data.balances = np.delete(self.data.balances, account_index)
            self.data.account_statuses = np.delete(self.data.account_statuses, account_index)
            
            return True, "Account deleted successfully"
            
        except Exception as e:
            return False, f"Error deleting account: {str(e)}"
    
    def credit_money(self, account_number: str, amount: float, description: str = "Credit") -> Tuple[bool, str]:
        """
        Credit money to an account
        
        Args:
            account_number: Account number
            amount: Amount to credit
            description: Transaction description
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate amount
            if amount <= 0:
                return False, "Amount must be positive"
            
            # Find account
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return False, "Account not found"
            
            # Check if account is active
            if not self.data.account_statuses[account_index]:
                return False, "Account is not active"
            
            # Update balance using NumPy
            self.data.balances[account_index] += amount
            
            # Add transaction record
            customer_id = self.data.customer_ids[account_index] if account_index < len(self.data.customer_ids) else "UNKNOWN"
            self.data.add_transaction(customer_id, 'credit', amount, description)
            
            return True, f"Successfully credited ${amount:.2f} to account {account_number}"
            
        except Exception as e:
            return False, f"Error crediting money: {str(e)}"
    
    def debit_money(self, account_number: str, amount: float, description: str = "Debit") -> Tuple[bool, str]:
        """
        Debit money from an account
        
        Args:
            account_number: Account number
            amount: Amount to debit
            description: Transaction description
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate amount
            if amount <= 0:
                return False, "Amount must be positive"
            
            # Find account
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return False, "Account not found"
            
            # Check if account is active
            if not self.data.account_statuses[account_index]:
                return False, "Account is not active"
            
            # Check sufficient balance
            if self.data.balances[account_index] < amount:
                return False, "Insufficient balance"
            
            # Update balance using NumPy
            self.data.balances[account_index] -= amount
            
            # Add transaction record
            customer_id = self.data.customer_ids[account_index] if account_index < len(self.data.customer_ids) else "UNKNOWN"
            self.data.add_transaction(customer_id, 'debit', amount, description)
            
            return True, f"Successfully debited ${amount:.2f} from account {account_number}"
            
        except Exception as e:
            return False, f"Error debiting money: {str(e)}"
    
    def check_balance(self, account_number: str) -> Tuple[bool, float, str]:
        """
        Check account balance
        
        Args:
            account_number: Account number
            
        Returns:
            Tuple of (success: bool, balance: float, message: str)
        """
        try:
            # Find account
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return False, 0.0, "Account not found"
            
            balance = float(self.data.balances[account_index])
            return True, balance, f"Account balance: ${balance:.2f}"
            
        except Exception as e:
            return False, 0.0, f"Error checking balance: {str(e)}"
    
    def transfer_money(self, from_account: str, to_account: str, amount: float, description: str = "Transfer") -> Tuple[bool, str]:
        """
        Transfer money from one account to another
        
        Args:
            from_account: Source account number
            to_account: Destination account number
            amount: Amount to transfer
            description: Transaction description
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate amount
            if amount <= 0:
                return False, "Amount must be positive"
            
            # Check if accounts exist
            from_index = self.data.find_account_index(from_account)
            to_index = self.data.find_account_index(to_account)
            
            if from_index is None:
                return False, "Source account not found"
            if to_index is None:
                return False, "Destination account not found"
            
            # Check if source account is active and has sufficient balance
            if not self.data.account_statuses[from_index]:
                return False, "Source account is not active"
            
            if self.data.balances[from_index] < amount:
                return False, "Insufficient balance in source account"
            
            # Check if destination account is active
            if not self.data.account_statuses[to_index]:
                return False, "Destination account is not active"
            
            # Perform transfer using NumPy operations
            self.data.balances[from_index] -= amount
            self.data.balances[to_index] += amount
            
            # Add transaction records
            from_customer_id = self.data.customer_ids[from_index] if from_index < len(self.data.customer_ids) else "UNKNOWN"
            to_customer_id = self.data.customer_ids[to_index] if to_index < len(self.data.customer_ids) else "UNKNOWN"
            
            self.data.add_transaction(from_customer_id, 'debit', amount, f"Transfer to {to_account}: {description}")
            self.data.add_transaction(to_customer_id, 'credit', amount, f"Transfer from {from_account}: {description}")
            
            return True, f"Successfully transferred ${amount:.2f} from {from_account} to {to_account}"
            
        except Exception as e:
            return False, f"Error transferring money: {str(e)}"
    
    def get_customer_accounts(self, customer_id: str) -> List[dict]:
        """
        Get all accounts for a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            List of account dictionaries
        """
        try:
            accounts = []
            # Find all indices where customer_id matches
            indices = np.where(self.data.customer_ids == customer_id)[0]
            
            for i in indices:
                if i < len(self.data.account_numbers):
                    accounts.append({
                        'account_number': self.data.account_numbers[i],
                        'account_type': self.data.account_types[i],
                        'balance': float(self.data.balances[i]),
                        'status': 'Active' if self.data.account_statuses[i] else 'Inactive'
                    })
            
            return accounts
            
        except Exception as e:
            print(f"Error getting customer accounts: {str(e)}")
            return []
    
    def get_account_details(self, account_number: str) -> Optional[dict]:
        """
        Get detailed information about an account
        
        Args:
            account_number: Account number
            
        Returns:
            Account details dictionary or None
        """
        try:
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return None
            
            customer_id = self.data.customer_ids[account_index] if account_index < len(self.data.customer_ids) else "UNKNOWN"
            customer_data = self.data.get_customer_data(customer_id)
            
            return {
                'account_number': self.data.account_numbers[account_index],
                'account_type': self.data.account_types[account_index],
                'balance': float(self.data.balances[account_index]),
                'status': 'Active' if self.data.account_statuses[account_index] else 'Inactive',
                'customer_id': customer_id,
                'customer_name': customer_data['name'] if customer_data else 'Unknown',
                'customer_email': customer_data['email'] if customer_data else 'Unknown'
            }
            
        except Exception as e:
            print(f"Error getting account details: {str(e)}")
            return None
    
    def get_all_accounts(self) -> List[dict]:
        """
        Get all accounts in the bank
        
        Returns:
            List of all account dictionaries
        """
        try:
            accounts = []
            for i in range(len(self.data.account_numbers)):
                customer_id = self.data.customer_ids[i] if i < len(self.data.customer_ids) else "UNKNOWN"
                customer_data = self.data.get_customer_data(customer_id)
                
                accounts.append({
                    'account_number': self.data.account_numbers[i],
                    'account_type': self.data.account_types[i],
                    'balance': float(self.data.balances[i]),
                    'status': 'Active' if self.data.account_statuses[i] else 'Inactive',
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown'
                })
            
            return accounts
            
        except Exception as e:
            print(f"Error getting all accounts: {str(e)}")
            return []
    
    def activate_account(self, account_number: str) -> Tuple[bool, str]:
        """
        Activate an account
        
        Args:
            account_number: Account number to activate
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return False, "Account not found"
            
            self.data.account_statuses[account_index] = True
            return True, "Account activated successfully"
            
        except Exception as e:
            return False, f"Error activating account: {str(e)}"
    
    def deactivate_account(self, account_number: str) -> Tuple[bool, str]:
        """
        Deactivate an account
        
        Args:
            account_number: Account number to deactivate
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            account_index = self.data.find_account_index(account_number)
            if account_index is None:
                return False, "Account not found"
            
            if self.data.balances[account_index] > 0:
                return False, "Cannot deactivate account with positive balance"
            
            self.data.account_statuses[account_index] = False
            return True, "Account deactivated successfully"
            
        except Exception as e:
            return False, f"Error deactivating account: {str(e)}"


# Global account manager instance
account_manager = AccountManager()
