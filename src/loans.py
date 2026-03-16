"""
Loans module for loan management system
All operations use NumPy arrays for data manipulation and calculations
"""

import numpy as np
from .data import bank_data
from typing import Optional, Tuple, List
import datetime


class LoanManager:
    """Handle loan management using NumPy arrays and vectorized operations"""
    
    def __init__(self):
        self.data = bank_data
        self.loan_types = {
            'personal': {'min_amount': 1000, 'max_amount': 50000, 'min_term': 6, 'max_term': 60, 'base_rate': 12.0},
            'home': {'min_amount': 100000, 'max_amount': 5000000, 'min_term': 12, 'max_term': 360, 'base_rate': 8.5},
            'gold': {'min_amount': 5000, 'max_amount': 500000, 'min_term': 3, 'max_term': 36, 'base_rate': 10.0}
        }
    
    def apply_loan(self, customer_id: str, loan_type: str, amount: float, term_months: int) -> Tuple[bool, str]:
        """
        Apply for a new loan
        
        Args:
            customer_id: Customer ID
            loan_type: Type of loan (personal, home, gold)
            amount: Loan amount
            term_months: Loan term in months
            
        Returns:
            Tuple of (success: bool, loan_id: str or error_message: str)
        """
        try:
            # Validate customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Validate loan type
            if loan_type not in self.loan_types:
                return False, f"Invalid loan type. Must be one of: {', '.join(self.loan_types.keys())}"
            
            # Validate loan parameters
            loan_config = self.loan_types[loan_type]
            
            if amount < loan_config['min_amount'] or amount > loan_config['max_amount']:
                return False, f"Amount must be between ${loan_config['min_amount']:,.2f} and ${loan_config['max_amount']:,.2f}"
            
            if term_months < loan_config['min_term'] or term_months > loan_config['max_term']:
                return False, f"Term must be between {loan_config['min_term']} and {loan_config['max_term']} months"
            
            # Check customer's existing loans
            existing_loans = self.get_customer_loans(customer_id)
            active_loans = [loan for loan in existing_loans if loan['status'] in ['approved', 'active']]
            
            if len(active_loans) >= 3:
                return False, "Customer already has maximum number of active loans"
            
            # Calculate interest rate (base rate + credit score adjustment)
            interest_rate = self._calculate_interest_rate(customer_id, loan_type, amount, term_months)
            
            # Add loan using NumPy operations
            loan_id = self.data.add_loan(customer_id, loan_type, amount, interest_rate, term_months)
            
            return True, loan_id
            
        except Exception as e:
            return False, f"Error applying for loan: {str(e)}"
    
    def _calculate_interest_rate(self, customer_id: str, loan_type: str, amount: float, term_months: int) -> float:
        """
        Calculate interest rate based on customer profile and loan parameters
        
        Args:
            customer_id: Customer ID
            loan_type: Type of loan
            amount: Loan amount
            term_months: Loan term
            
        Returns:
            Calculated interest rate
        """
        base_rate = self.loan_types[loan_type]['base_rate']
        
        # Simple risk-based pricing (in real system, would use credit score)
        customer_loans = self.get_customer_loans(customer_id)
        existing_active_loans = len([loan for loan in customer_loans if loan['status'] in ['approved', 'active']])
        
        # Add risk premium based on existing loans
        risk_premium = existing_active_loans * 0.5
        
        # Term adjustment (longer terms get slightly higher rates)
        term_adjustment = (term_months - 12) * 0.01 if term_months > 12 else 0
        
        # Amount adjustment (larger amounts get slightly better rates)
        amount_adjustment = -0.1 if amount > 100000 else 0
        
        final_rate = base_rate + risk_premium + term_adjustment + amount_adjustment
        return max(final_rate, 5.0)  # Minimum 5% rate
    
    def approve_loan(self, loan_id: str) -> Tuple[bool, str]:
        """
        Approve a pending loan
        
        Args:
            loan_id: Loan ID to approve
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Find loan
            loan_index = self.data.find_loan_index(loan_id)
            if loan_index is None:
                return False, "Loan not found"
            
            # Check loan status
            current_status = self.data.loan_statuses[loan_index]
            if current_status != 'pending':
                return False, f"Cannot approve loan with status: {current_status}"
            
            # Update loan status using NumPy
            self.data.loan_statuses[loan_index] = 'approved'
            
            # Credit loan amount to customer's account
            customer_id = self.data.loan_customer_ids[loan_index]
            loan_amount = self.data.loan_amounts[loan_index]
            
            # Find customer's account and credit the amount
            customer_accounts = self.data.get_customer_accounts(customer_id)
            if customer_accounts:
                account_number = customer_accounts[0]['account_number']  # Use first account
                from .accounts import account_manager
                success, message = account_manager.credit_money(account_number, loan_amount, f"Loan disbursement - {loan_id}")
                if not success:
                    return False, f"Loan approved but failed to credit account: {message}"
            
            # Change status to active after disbursement
            self.data.loan_statuses[loan_index] = 'active'
            
            return True, f"Loan {loan_id} approved and amount ${loan_amount:,.2f} disbursed"
            
        except Exception as e:
            return False, f"Error approving loan: {str(e)}"
    
    def reject_loan(self, loan_id: str, reason: str = "Loan application rejected") -> Tuple[bool, str]:
        """
        Reject a pending loan
        
        Args:
            loan_id: Loan ID to reject
            reason: Rejection reason
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Find loan
            loan_index = self.data.find_loan_index(loan_id)
            if loan_index is None:
                return False, "Loan not found"
            
            # Check loan status
            current_status = self.data.loan_statuses[loan_index]
            if current_status != 'pending':
                return False, f"Cannot reject loan with status: {current_status}"
            
            # Update loan status using NumPy
            self.data.loan_statuses[loan_index] = 'rejected'
            
            return True, f"Loan {loan_id} rejected: {reason}"
            
        except Exception as e:
            return False, f"Error rejecting loan: {str(e)}"
    
    def calculate_emi(self, loan_id: str) -> Tuple[bool, float, str]:
        """
        Calculate EMI for a loan
        
        Args:
            loan_id: Loan ID
            
        Returns:
            Tuple of (success: bool, emi_amount: float, message: str)
        """
        try:
            # Find loan
            loan_index = self.data.find_loan_index(loan_id)
            if loan_index is None:
                return False, 0.0, "Loan not found"
            
            # Get loan details
            principal = self.data.loan_amounts[loan_index]
            annual_rate = self.data.loan_interest_rates[loan_index]
            term_months = self.data.loan_terms[loan_index]
            
            # Calculate EMI using NumPy
            monthly_rate = annual_rate / 12 / 100
            
            if monthly_rate == 0:
                emi = principal / term_months
            else:
                # EMI = P * r * (1 + r)^n / ((1 + r)^n - 1)
                emi = principal * monthly_rate * np.power(1 + monthly_rate, term_months) / (np.power(1 + monthly_rate, term_months) - 1)
            
            return True, float(emi), f"EMI calculated: ${emi:.2f}"
            
        except Exception as e:
            return False, 0.0, f"Error calculating EMI: {str(e)}"
    
    def pay_loan(self, loan_id: str, payment_amount: float) -> Tuple[bool, str]:
        """
        Make a payment towards a loan
        
        Args:
            loan_id: Loan ID
            payment_amount: Payment amount
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate payment amount
            if payment_amount <= 0:
                return False, "Payment amount must be positive"
            
            # Find loan
            loan_index = self.data.find_loan_index(loan_id)
            if loan_index is None:
                return False, "Loan not found"
            
            # Check loan status
            current_status = self.data.loan_statuses[loan_index]
            if current_status not in ['approved', 'active']:
                return False, f"Cannot make payment on loan with status: {current_status}"
            
            # Get loan details
            emi_amount = self.data.loan_emis[loan_index]
            remaining_balance = self.data.loan_remaining_balances[loan_index]
            
            # Validate payment amount
            if payment_amount < emi_amount:
                return False, f"Payment amount must be at least the EMI amount: ${emi_amount:.2f}"
            
            if payment_amount > remaining_balance:
                return False, f"Payment amount exceeds remaining balance: ${remaining_balance:.2f}"
            
            # Get customer and check account balance
            customer_id = self.data.loan_customer_ids[loan_index]
            customer_accounts = self.data.get_customer_accounts(customer_id)
            
            if not customer_accounts:
                return False, "Customer has no account to debit payment from"
            
            account_number = customer_accounts[0]['account_number']
            from .accounts import account_manager
            
            # Check account balance
            success, balance, message = account_manager.check_balance(account_number)
            if not success:
                return False, "Unable to verify account balance"
            
            if balance < payment_amount:
                return False, f"Insufficient account balance. Available: ${balance:.2f}, Required: ${payment_amount:.2f}"
            
            # Debit payment from account
            success, message = account_manager.debit_money(account_number, payment_amount, f"Loan payment - {loan_id}")
            if not success:
                return False, f"Failed to debit payment: {message}"
            
            # Update loan payment details using NumPy
            self.data.loan_paid_amounts[loan_index] += payment_amount
            self.data.loan_remaining_balances[loan_index] -= payment_amount
            
            # Check if loan is fully paid
            if self.data.loan_remaining_balances[loan_index] <= 0:
                self.data.loan_statuses[loan_index] = 'closed'
                self.data.loan_remaining_balances[loan_index] = 0
                return True, f"Loan {loan_id} fully paid and closed"
            
            return True, f"Payment of ${payment_amount:.2f} processed successfully for loan {loan_id}"
            
        except Exception as e:
            return False, f"Error making loan payment: {str(e)}"
    
    def get_customer_loans(self, customer_id: str) -> List[dict]:
        """
        Get all loans for a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            List of loan dictionaries
        """
        try:
            loans = []
            # Find all loan indices for this customer
            loan_indices = np.where(self.data.loan_customer_ids == customer_id)[0]
            
            for i in loan_indices:
                loans.append({
                    'loan_id': self.data.loan_ids[i],
                    'loan_type': self.data.loan_types[i],
                    'amount': float(self.data.loan_amounts[i]),
                    'interest_rate': float(self.data.loan_interest_rates[i]),
                    'term_months': int(self.data.loan_terms[i]),
                    'emi': float(self.data.loan_emis[i]),
                    'paid_amount': float(self.data.loan_paid_amounts[i]),
                    'remaining_balance': float(self.data.loan_remaining_balances[i]),
                    'status': self.data.loan_statuses[i]
                })
            
            return loans
            
        except Exception as e:
            print(f"Error getting customer loans: {str(e)}")
            return []
    
    def get_all_loans(self) -> List[dict]:
        """
        Get all loans in the bank
        
        Returns:
            List of all loan dictionaries
        """
        try:
            all_loans = []
            
            for i in range(len(self.data.loan_ids)):
                customer_id = self.data.loan_customer_ids[i]
                customer_data = self.data.get_customer_data(customer_id)
                
                all_loans.append({
                    'loan_id': self.data.loan_ids[i],
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'loan_type': self.data.loan_types[i],
                    'amount': float(self.data.loan_amounts[i]),
                    'interest_rate': float(self.data.loan_interest_rates[i]),
                    'term_months': int(self.data.loan_terms[i]),
                    'emi': float(self.data.loan_emis[i]),
                    'paid_amount': float(self.data.loan_paid_amounts[i]),
                    'remaining_balance': float(self.data.loan_remaining_balances[i]),
                    'status': self.data.loan_statuses[i]
                })
            
            return all_loans
            
        except Exception as e:
            print(f"Error getting all loans: {str(e)}")
            return []
    
    def get_pending_loans(self) -> List[dict]:
        """
        Get all loans pending approval
        
        Returns:
            List of pending loan dictionaries
        """
        try:
            pending_loans = []
            # Find all pending loans
            pending_indices = np.where(self.data.loan_statuses == 'pending')[0]
            
            for i in pending_indices:
                customer_id = self.data.loan_customer_ids[i]
                customer_data = self.data.get_customer_data(customer_id)
                
                pending_loans.append({
                    'loan_id': self.data.loan_ids[i],
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'loan_type': self.data.loan_types[i],
                    'amount': float(self.data.loan_amounts[i]),
                    'interest_rate': float(self.data.loan_interest_rates[i]),
                    'term_months': int(self.data.loan_terms[i]),
                    'emi': float(self.data.loan_emis[i]),
                    'application_date': datetime.datetime.now().strftime('%Y-%m-%d')  # Simplified
                })
            
            return pending_loans
            
        except Exception as e:
            print(f"Error getting pending loans: {str(e)}")
            return []
    
    def get_loan_statistics(self) -> dict:
        """
        Get loan portfolio statistics
        
        Returns:
            Loan statistics dictionary
        """
        try:
            total_loans = len(self.data.loan_ids)
            
            if total_loans == 0:
                return {
                    'total_loans': 0,
                    'active_loans': 0,
                    'pending_loans': 0,
                    'closed_loans': 0,
                    'rejected_loans': 0,
                    'total_loan_amount': 0.0,
                    'total_outstanding': 0.0,
                    'average_loan_size': 0.0,
                    'weighted_average_rate': 0.0
                }
            
            # Count loans by status using NumPy
            active_count = len(np.where(self.data.loan_statuses == 'active')[0])
            pending_count = len(np.where(self.data.loan_statuses == 'pending')[0])
            closed_count = len(np.where(self.data.loan_statuses == 'closed')[0])
            rejected_count = len(np.where(self.data.loan_statuses == 'rejected')[0])
            
            # Calculate totals using NumPy
            total_loan_amount = np.sum(self.data.loan_amounts)
            total_outstanding = np.sum(self.data.loan_remaining_balances)
            average_loan_size = np.mean(self.data.loan_amounts)
            
            # Calculate weighted average interest rate
            if total_loan_amount > 0:
                weighted_avg_rate = np.sum(self.data.loan_amounts * self.data.loan_interest_rates) / total_loan_amount
            else:
                weighted_avg_rate = 0.0
            
            return {
                'total_loans': total_loans,
                'active_loans': active_count,
                'pending_loans': pending_count,
                'closed_loans': closed_count,
                'rejected_loans': rejected_count,
                'total_loan_amount': float(total_loan_amount),
                'total_outstanding': float(total_outstanding),
                'average_loan_size': float(average_loan_size),
                'weighted_average_rate': float(weighted_avg_rate)
            }
            
        except Exception as e:
            print(f"Error getting loan statistics: {str(e)}")
            return {
                'total_loans': 0,
                'active_loans': 0,
                'pending_loans': 0,
                'closed_loans': 0,
                'rejected_loans': 0,
                'total_loan_amount': 0.0,
                'total_outstanding': 0.0,
                'average_loan_size': 0.0,
                'weighted_average_rate': 0.0
            }
    
    def get_loan_details(self, loan_id: str) -> Optional[dict]:
        """
        Get detailed information about a loan
        
        Args:
            loan_id: Loan ID
            
        Returns:
            Loan details dictionary or None
        """
        try:
            loan_index = self.data.find_loan_index(loan_id)
            if loan_index is None:
                return None
            
            customer_id = self.data.loan_customer_ids[loan_index]
            customer_data = self.data.get_customer_data(customer_id)
            
            return {
                'loan_id': self.data.loan_ids[loan_index],
                'customer_id': customer_id,
                'customer_name': customer_data['name'] if customer_data else 'Unknown',
                'customer_email': customer_data['email'] if customer_data else 'Unknown',
                'loan_type': self.data.loan_types[loan_index],
                'amount': float(self.data.loan_amounts[loan_index]),
                'interest_rate': float(self.data.loan_interest_rates[loan_index]),
                'term_months': int(self.data.loan_terms[loan_index]),
                'emi': float(self.data.loan_emis[loan_index]),
                'paid_amount': float(self.data.loan_paid_amounts[loan_index]),
                'remaining_balance': float(self.data.loan_remaining_balances[loan_index]),
                'status': self.data.loan_statuses[loan_index],
                'total_interest': float(self.data.loan_emis[loan_index] * self.data.loan_terms[loan_index] - self.data.loan_amounts[loan_index])
            }
            
        except Exception as e:
            print(f"Error getting loan details: {str(e)}")
            return None


# Global loan manager instance
loan_manager = LoanManager()
