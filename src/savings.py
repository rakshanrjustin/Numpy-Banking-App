"""
Savings module for Fixed Deposit (FD) and Recurring Deposit (RD) products
All operations use NumPy arrays for data manipulation and calculations
"""

import numpy as np
from .data import bank_data
from typing import Optional, Tuple, List
import datetime


class SavingsManager:
    """Handle savings products (FD/RD) using NumPy arrays and vectorized operations"""
    
    def __init__(self):
        self.data = bank_data
        self.fd_rates = {
            6: 5.5,    # 6 months FD rate
            12: 6.5,   # 1 year FD rate
            24: 7.0,   # 2 years FD rate
            36: 7.5,   # 3 years FD rate
            60: 8.0    # 5 years FD rate
        }
        self.rd_rate = 6.5  # Standard RD rate
    
    def create_fd(self, customer_id: str, amount: float, term_months: int) -> Tuple[bool, str]:
        """
        Create a Fixed Deposit
        
        Args:
            customer_id: Customer ID
            amount: FD amount
            term_months: FD term in months
            
        Returns:
            Tuple of (success: bool, fd_id: str or error_message: str)
        """
        try:
            # Validate customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Validate amount
            if amount < 1000:
                return False, "Minimum FD amount is $1,000"
            
            if amount > 1000000:
                return False, "Maximum FD amount is $1,000,000"
            
            # Validate term
            valid_terms = list(self.fd_rates.keys())
            if term_months not in valid_terms:
                return False, f"Invalid term. Must be one of: {', '.join(map(str, valid_terms))} months"
            
            # Check customer's account balance
            customer_accounts = self.data.get_customer_accounts(customer_id)
            if not customer_accounts:
                return False, "Customer has no account to debit FD amount from"
            
            account_number = customer_accounts[0]['account_number']
            from .accounts import account_manager
            
            # Check account balance
            success, balance, message = account_manager.check_balance(account_number)
            if not success:
                return False, "Unable to verify account balance"
            
            if balance < amount:
                return False, f"Insufficient account balance. Available: ${balance:.2f}, Required: ${amount:.2f}"
            
            # Debit FD amount from account
            success, message = account_manager.debit_money(account_number, amount, f"Fixed Deposit creation")
            if not success:
                return False, f"Failed to debit FD amount: {message}"
            
            # Get interest rate for the term
            interest_rate = self.fd_rates[term_months]
            
            # Add FD using NumPy operations
            fd_id = self.data.add_fixed_deposit(customer_id, amount, interest_rate, term_months)
            
            return True, fd_id
            
        except Exception as e:
            return False, f"Error creating Fixed Deposit: {str(e)}"
    
    def calculate_fd_interest(self, fd_id: str) -> Tuple[bool, float, float, str]:
        """
        Calculate Fixed Deposit interest and maturity amount
        
        Args:
            fd_id: Fixed Deposit ID
            
        Returns:
            Tuple of (success: bool, interest_amount: float, maturity_amount: float, message: str)
        """
        try:
            # Find FD
            fd_indices = np.where(self.data.fd_ids == fd_id)[0]
            if len(fd_indices) == 0:
                return False, 0.0, 0.0, "Fixed Deposit not found"
            
            fd_index = fd_indices[0]
            
            # Get FD details
            principal = self.data.fd_amounts[fd_index]
            annual_rate = self.data.fd_interest_rates[fd_index]
            term_months = self.data.fd_terms[fd_index]
            
            # Calculate interest using compound interest formula with NumPy
            monthly_rate = annual_rate / 12 / 100
            maturity_amount = principal * np.power(1 + monthly_rate, term_months)
            interest_amount = maturity_amount - principal
            
            return True, float(interest_amount), float(maturity_amount), f"Interest calculated: ${interest_amount:.2f}, Maturity: ${maturity_amount:.2f}"
            
        except Exception as e:
            return False, 0.0, 0.0, f"Error calculating FD interest: {str(e)}"
    
    def create_rd(self, customer_id: str, monthly_amount: float, term_months: int) -> Tuple[bool, str]:
        """
        Create a Recurring Deposit
        
        Args:
            customer_id: Customer ID
            monthly_amount: Monthly RD amount
            term_months: RD term in months
            
        Returns:
            Tuple of (success: bool, rd_id: str or error_message: str)
        """
        try:
            # Validate customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Validate monthly amount
            if monthly_amount < 100:
                return False, "Minimum monthly RD amount is $100"
            
            if monthly_amount > 50000:
                return False, "Maximum monthly RD amount is $50,000"
            
            # Validate term
            if term_months < 6 or term_months > 60:
                return False, "RD term must be between 6 and 60 months"
            
            # Check customer's account balance for first installment
            customer_accounts = self.data.get_customer_accounts(customer_id)
            if not customer_accounts:
                return False, "Customer has no account to debit RD amount from"
            
            account_number = customer_accounts[0]['account_number']
            from .accounts import account_manager
            
            # Check account balance for first installment
            success, balance, message = account_manager.check_balance(account_number)
            if not success:
                return False, "Unable to verify account balance"
            
            if balance < monthly_amount:
                return False, f"Insufficient account balance for first installment. Available: ${balance:.2f}, Required: ${monthly_amount:.2f}"
            
            # Debit first installment
            success, message = account_manager.debit_money(account_number, monthly_amount, f"RD first installment")
            if not success:
                return False, f"Failed to debit first installment: {message}"
            
            # Add RD using NumPy operations
            rd_id = self.data.add_recurring_deposit(customer_id, monthly_amount, self.rd_rate, term_months)
            
            # Update months paid to 1 (first installment paid)
            rd_indices = np.where(self.data.rd_ids == rd_id)[0]
            if len(rd_indices) > 0:
                self.data.rd_months_paid[rd_indices[0]] = 1
            
            return True, rd_id
            
        except Exception as e:
            return False, f"Error creating Recurring Deposit: {str(e)}"
    
    def calculate_rd_interest(self, rd_id: str) -> Tuple[bool, float, float, str]:
        """
        Calculate Recurring Deposit interest and maturity amount
        
        Args:
            rd_id: Recurring Deposit ID
            
        Returns:
            Tuple of (success: bool, interest_amount: float, maturity_amount: float, message: str)
        """
        try:
            # Find RD
            rd_indices = np.where(self.data.rd_ids == rd_id)[0]
            if len(rd_indices) == 0:
                return False, 0.0, 0.0, "Recurring Deposit not found"
            
            rd_index = rd_indices[0]
            
            # Get RD details
            monthly_amount = self.data.rd_monthly_amounts[rd_index]
            annual_rate = self.data.rd_interest_rates[rd_index]
            term_months = self.data.rd_terms[rd_index]
            
            # Calculate RD maturity amount using NumPy vectorized operations
            monthly_rate = annual_rate / 12 / 100
            total_amount = np.float64(0.0)
            
            # Vectorized calculation for all months
            months_array = np.arange(1, term_months + 1)
            remaining_months_array = term_months - months_array + 1
            amounts_with_interest = monthly_amount * np.power(1 + monthly_rate, remaining_months_array)
            total_amount = np.sum(amounts_with_interest)
            
            total_contributions = monthly_amount * term_months
            interest_amount = total_amount - total_contributions
            
            return True, float(interest_amount), float(total_amount), f"Interest calculated: ${interest_amount:.2f}, Maturity: ${total_amount:.2f}"
            
        except Exception as e:
            return False, 0.0, 0.0, f"Error calculating RD interest: {str(e)}"
    
    def pay_rd_installment(self, rd_id: str) -> Tuple[bool, str]:
        """
        Pay monthly RD installment
        
        Args:
            rd_id: Recurring Deposit ID
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Find RD
            rd_indices = np.where(self.data.rd_ids == rd_id)[0]
            if len(rd_indices) == 0:
                return False, "Recurring Deposit not found"
            
            rd_index = rd_indices[0]
            
            # Check RD status
            if self.data.rd_statuses[rd_index] != 'active':
                return False, f"Cannot pay installment for RD with status: {self.data.rd_statuses[rd_index]}"
            
            # Check if all installments are already paid
            months_paid = self.data.rd_months_paid[rd_index]
            total_months = self.data.rd_terms[rd_index]
            
            if months_paid >= total_months:
                return False, "All installments already paid"
            
            # Get customer and account details
            customer_id = self.data.rd_customer_ids[rd_index]
            monthly_amount = self.data.rd_monthly_amounts[rd_index]
            
            customer_accounts = self.data.get_customer_accounts(customer_id)
            if not customer_accounts:
                return False, "Customer has no account to debit installment from"
            
            account_number = customer_accounts[0]['account_number']
            from .accounts import account_manager
            
            # Check account balance
            success, balance, message = account_manager.check_balance(account_number)
            if not success:
                return False, "Unable to verify account balance"
            
            if balance < monthly_amount:
                return False, f"Insufficient account balance. Available: ${balance:.2f}, Required: ${monthly_amount:.2f}"
            
            # Debit installment amount
            success, message = account_manager.debit_money(account_number, monthly_amount, f"RD installment {months_paid + 1}")
            if not success:
                return False, f"Failed to debit installment: {message}"
            
            # Update months paid using NumPy
            self.data.rd_months_paid[rd_index] += 1
            
            # Check if RD is matured
            if self.data.rd_months_paid[rd_index] >= total_months:
                self.data.rd_statuses[rd_index] = 'matured'
                return True, f"Final installment paid. RD has matured"
            
            return True, f"Installment {months_paid + 1} paid successfully"
            
        except Exception as e:
            return False, f"Error paying RD installment: {str(e)}"
    
    def get_customer_fds(self, customer_id: str) -> List[dict]:
        """
        Get all Fixed Deposits for a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            List of FD dictionaries
        """
        try:
            fds = []
            # Find all FD indices for this customer
            fd_indices = np.where(self.data.fd_customer_ids == customer_id)[0]
            
            for i in fd_indices:
                fds.append({
                    'fd_id': self.data.fd_ids[i],
                    'amount': float(self.data.fd_amounts[i]),
                    'interest_rate': float(self.data.fd_interest_rates[i]),
                    'term_months': int(self.data.fd_terms[i]),
                    'maturity_amount': float(self.data.fd_maturity_amounts[i]),
                    'status': self.data.fd_statuses[i],
                    'interest_earned': float(self.data.fd_maturity_amounts[i] - self.data.fd_amounts[i])
                })
            
            return fds
            
        except Exception as e:
            print(f"Error getting customer FDs: {str(e)}")
            return []
    
    def get_customer_rds(self, customer_id: str) -> List[dict]:
        """
        Get all Recurring Deposits for a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            List of RD dictionaries
        """
        try:
            rds = []
            # Find all RD indices for this customer
            rd_indices = np.where(self.data.rd_customer_ids == customer_id)[0]
            
            for i in rd_indices:
                total_contributions = self.data.rd_monthly_amounts[i] * self.data.rd_months_paid[i]
                rds.append({
                    'rd_id': self.data.rd_ids[i],
                    'monthly_amount': float(self.data.rd_monthly_amounts[i]),
                    'interest_rate': float(self.data.rd_interest_rates[i]),
                    'term_months': int(self.data.rd_terms[i]),
                    'months_paid': int(self.data.rd_months_paid[i]),
                    'maturity_amount': float(self.data.rd_maturity_amounts[i]),
                    'status': self.data.rd_statuses[i],
                    'total_contributions': float(total_contributions),
                    'remaining_installments': int(self.data.rd_terms[i] - self.data.rd_months_paid[i])
                })
            
            return rds
            
        except Exception as e:
            print(f"Error getting customer RDs: {str(e)}")
            return []
    
    def get_all_fds(self) -> List[dict]:
        """
        Get all Fixed Deposits in the bank
        
        Returns:
            List of all FD dictionaries
        """
        try:
            all_fds = []
            
            for i in range(len(self.data.fd_ids)):
                customer_id = self.data.fd_customer_ids[i]
                customer_data = self.data.get_customer_data(customer_id)
                
                all_fds.append({
                    'fd_id': self.data.fd_ids[i],
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'amount': float(self.data.fd_amounts[i]),
                    'interest_rate': float(self.data.fd_interest_rates[i]),
                    'term_months': int(self.data.fd_terms[i]),
                    'maturity_amount': float(self.data.fd_maturity_amounts[i]),
                    'status': self.data.fd_statuses[i],
                    'interest_earned': float(self.data.fd_maturity_amounts[i] - self.data.fd_amounts[i])
                })
            
            return all_fds
            
        except Exception as e:
            print(f"Error getting all FDs: {str(e)}")
            return []
    
    def get_all_rds(self) -> List[dict]:
        """
        Get all Recurring Deposits in the bank
        
        Returns:
            List of all RD dictionaries
        """
        try:
            all_rds = []
            
            for i in range(len(self.data.rd_ids)):
                customer_id = self.data.rd_customer_ids[i]
                customer_data = self.data.get_customer_data(customer_id)
                total_contributions = self.data.rd_monthly_amounts[i] * self.data.rd_months_paid[i]
                
                all_rds.append({
                    'rd_id': self.data.rd_ids[i],
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'monthly_amount': float(self.data.rd_monthly_amounts[i]),
                    'interest_rate': float(self.data.rd_interest_rates[i]),
                    'term_months': int(self.data.rd_terms[i]),
                    'months_paid': int(self.data.rd_months_paid[i]),
                    'maturity_amount': float(self.data.rd_maturity_amounts[i]),
                    'status': self.data.rd_statuses[i],
                    'total_contributions': float(total_contributions),
                    'remaining_installments': int(self.data.rd_terms[i] - self.data.rd_months_paid[i])
                })
            
            return all_rds
            
        except Exception as e:
            print(f"Error getting all RDs: {str(e)}")
            return []
    
    def get_savings_statistics(self) -> dict:
        """
        Get savings products statistics
        
        Returns:
            Savings statistics dictionary
        """
        try:
            total_fds = len(self.data.fd_ids)
            total_rds = len(self.data.rd_ids)
            
            # Calculate FD statistics using NumPy
            if total_fds > 0:
                total_fd_amount = np.sum(self.data.fd_amounts)
                total_fd_maturity = np.sum(self.data.fd_maturity_amounts)
                total_fd_interest = total_fd_maturity - total_fd_amount
                average_fd_amount = np.mean(self.data.fd_amounts)
                
                # Count FDs by status
                active_fds = len(np.where(self.data.fd_statuses == 'active')[0])
                matured_fds = len(np.where(self.data.fd_statuses == 'matured')[0])
            else:
                total_fd_amount = 0.0
                total_fd_maturity = 0.0
                total_fd_interest = 0.0
                average_fd_amount = 0.0
                active_fds = 0
                matured_fds = 0
            
            # Calculate RD statistics using NumPy
            if total_rds > 0:
                total_rd_monthly = np.sum(self.data.rd_monthly_amounts)
                total_rd_maturity = np.sum(self.data.rd_maturity_amounts)
                total_rd_contributions = np.sum(self.data.rd_monthly_amounts * self.data.rd_months_paid)
                average_rd_monthly = np.mean(self.data.rd_monthly_amounts)
                
                # Count RDs by status
                active_rds = len(np.where(self.data.rd_statuses == 'active')[0])
                matured_rds = len(np.where(self.data.rd_statuses == 'matured')[0])
            else:
                total_rd_monthly = 0.0
                total_rd_maturity = 0.0
                total_rd_contributions = 0.0
                average_rd_monthly = 0.0
                active_rds = 0
                matured_rds = 0
            
            return {
                'total_fds': total_fds,
                'active_fds': active_fds,
                'matured_fds': matured_fds,
                'total_fd_amount': float(total_fd_amount),
                'total_fd_maturity': float(total_fd_maturity),
                'total_fd_interest': float(total_fd_interest),
                'average_fd_amount': float(average_fd_amount),
                'total_rds': total_rds,
                'active_rds': active_rds,
                'matured_rds': matured_rds,
                'total_rd_monthly': float(total_rd_monthly),
                'total_rd_maturity': float(total_rd_maturity),
                'total_rd_contributions': float(total_rd_contributions),
                'average_rd_monthly': float(average_rd_monthly),
                'total_savings_value': float(total_fd_amount + total_rd_contributions),
                'total_maturity_value': float(total_fd_maturity + total_rd_maturity)
            }
            
        except Exception as e:
            print(f"Error getting savings statistics: {str(e)}")
            return {
                'total_fds': 0,
                'active_fds': 0,
                'matured_fds': 0,
                'total_fd_amount': 0.0,
                'total_fd_maturity': 0.0,
                'total_fd_interest': 0.0,
                'average_fd_amount': 0.0,
                'total_rds': 0,
                'active_rds': 0,
                'matured_rds': 0,
                'total_rd_monthly': 0.0,
                'total_rd_maturity': 0.0,
                'total_rd_contributions': 0.0,
                'average_rd_monthly': 0.0,
                'total_savings_value': 0.0,
                'total_maturity_value': 0.0
            }
    
    def get_fd_details(self, fd_id: str) -> Optional[dict]:
        """
        Get detailed information about a Fixed Deposit
        
        Args:
            fd_id: Fixed Deposit ID
            
        Returns:
            FD details dictionary or None
        """
        try:
            fd_indices = np.where(self.data.fd_ids == fd_id)[0]
            if len(fd_indices) == 0:
                return None
            
            fd_index = fd_indices[0]
            customer_id = self.data.fd_customer_ids[fd_index]
            customer_data = self.data.get_customer_data(customer_id)
            
            return {
                'fd_id': self.data.fd_ids[fd_index],
                'customer_id': customer_id,
                'customer_name': customer_data['name'] if customer_data else 'Unknown',
                'customer_email': customer_data['email'] if customer_data else 'Unknown',
                'amount': float(self.data.fd_amounts[fd_index]),
                'interest_rate': float(self.data.fd_interest_rates[fd_index]),
                'term_months': int(self.data.fd_terms[fd_index]),
                'maturity_amount': float(self.data.fd_maturity_amounts[fd_index]),
                'status': self.data.fd_statuses[fd_index],
                'interest_earned': float(self.data.fd_maturity_amounts[fd_index] - self.data.fd_amounts[fd_index])
            }
            
        except Exception as e:
            print(f"Error getting FD details: {str(e)}")
            return None
    
    def get_rd_details(self, rd_id: str) -> Optional[dict]:
        """
        Get detailed information about a Recurring Deposit
        
        Args:
            rd_id: Recurring Deposit ID
            
        Returns:
            RD details dictionary or None
        """
        try:
            rd_indices = np.where(self.data.rd_ids == rd_id)[0]
            if len(rd_indices) == 0:
                return None
            
            rd_index = rd_indices[0]
            customer_id = self.data.rd_customer_ids[rd_index]
            customer_data = self.data.get_customer_data(customer_id)
            
            total_contributions = self.data.rd_monthly_amounts[rd_index] * self.data.rd_months_paid[rd_index]
            
            return {
                'rd_id': self.data.rd_ids[rd_index],
                'customer_id': customer_id,
                'customer_name': customer_data['name'] if customer_data else 'Unknown',
                'customer_email': customer_data['email'] if customer_data else 'Unknown',
                'monthly_amount': float(self.data.rd_monthly_amounts[rd_index]),
                'interest_rate': float(self.data.rd_interest_rates[rd_index]),
                'term_months': int(self.data.rd_terms[rd_index]),
                'months_paid': int(self.data.rd_months_paid[rd_index]),
                'maturity_amount': float(self.data.rd_maturity_amounts[rd_index]),
                'status': self.data.rd_statuses[rd_index],
                'total_contributions': float(total_contributions),
                'remaining_installments': int(self.data.rd_terms[rd_index] - self.data.rd_months_paid[rd_index])
            }
            
        except Exception as e:
            print(f"Error getting RD details: {str(e)}")
            return None


# Global savings manager instance
savings_manager = SavingsManager()
