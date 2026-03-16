"""
Analytics module for bank statistics and reporting
All operations use NumPy arrays for data manipulation and calculations
"""

import numpy as np
from .data import bank_data
from typing import List, Dict, Tuple
import datetime


class BankAnalytics:
    """Handle bank analytics using NumPy arrays and vectorized operations"""
    
    def __init__(self):
        self.data = bank_data
    
    def total_bank_balance(self) -> float:
        """
        Calculate total bank balance (sum of all account balances)
        
        Returns:
            Total bank balance
        """
        try:
            if len(self.data.balances) == 0:
                return 0.0
            
            # Use NumPy sum for efficient calculation
            total_balance = np.sum(self.data.balances)
            return float(total_balance)
            
        except Exception as e:
            print(f"Error calculating total bank balance: {str(e)}")
            return 0.0
    
    def richest_customer(self) -> Dict:
        """
        Find the richest customer (highest account balance)
        
        Returns:
            Dictionary containing richest customer information
        """
        try:
            if len(self.data.balances) == 0:
                return {
                    'customer_id': None,
                    'customer_name': None,
                    'balance': 0.0,
                    'message': 'No customers found'
                }
            
            # Use NumPy argmax to find index of maximum balance
            max_balance_index = np.argmax(self.data.balances)
            max_balance = self.data.balances[max_balance_index]
            
            # Get customer information
            customer_id = self.data.customer_ids[max_balance_index] if max_balance_index < len(self.data.customer_ids) else "UNKNOWN"
            customer_data = self.data.get_customer_data(customer_id)
            
            return {
                'customer_id': customer_id,
                'customer_name': customer_data['name'] if customer_data else 'Unknown',
                'balance': float(max_balance),
                'account_number': self.data.account_numbers[max_balance_index] if max_balance_index < len(self.data.account_numbers) else "UNKNOWN"
            }
            
        except Exception as e:
            print(f"Error finding richest customer: {str(e)}")
            return {
                'customer_id': None,
                'customer_name': None,
                'balance': 0.0,
                'message': f'Error: {str(e)}'
            }
    
    def average_balance(self) -> float:
        """
        Calculate average account balance
        
        Returns:
            Average balance across all accounts
        """
        try:
            if len(self.data.balances) == 0:
                return 0.0
            
            # Use NumPy mean for efficient calculation
            avg_balance = np.mean(self.data.balances)
            return float(avg_balance)
            
        except Exception as e:
            print(f"Error calculating average balance: {str(e)}")
            return 0.0
    
    def loan_distribution(self) -> Dict[str, int]:
        """
        Calculate loan distribution by type
        
        Returns:
            Dictionary with loan counts by type
        """
        try:
            if len(self.data.loan_types) == 0:
                return {}
            
            # Use NumPy unique to get loan type counts
            loan_types, counts = np.unique(self.data.loan_types, return_counts=True)
            
            distribution = {}
            for i in range(len(loan_types)):
                distribution[str(loan_types[i])] = int(counts[i])
            
            return distribution
            
        except Exception as e:
            print(f"Error calculating loan distribution: {str(e)}")
            return {}
    
    def fd_total(self) -> Dict[str, float]:
        """
        Calculate total Fixed Deposits statistics
        
        Returns:
            Dictionary with FD statistics
        """
        try:
            if len(self.data.fd_amounts) == 0:
                return {
                    'total_amount': 0.0,
                    'total_maturity': 0.0,
                    'total_interest': 0.0,
                    'count': 0
                }
            
            # Use NumPy operations for efficient calculations
            total_amount = np.sum(self.data.fd_amounts)
            total_maturity = np.sum(self.data.fd_maturity_amounts)
            total_interest = total_maturity - total_amount
            count = len(self.data.fd_amounts)
            
            return {
                'total_amount': float(total_amount),
                'total_maturity': float(total_maturity),
                'total_interest': float(total_interest),
                'count': int(count)
            }
            
        except Exception as e:
            print(f"Error calculating FD totals: {str(e)}")
            return {
                'total_amount': 0.0,
                'total_maturity': 0.0,
                'total_interest': 0.0,
                'count': 0
            }
    
    def rd_total(self) -> Dict[str, float]:
        """
        Calculate total Recurring Deposits statistics
        
        Returns:
            Dictionary with RD statistics
        """
        try:
            if len(self.data.rd_ids) == 0:
                return {
                    'total_monthly': 0.0,
                    'total_contributions': 0.0,
                    'total_maturity': 0.0,
                    'count': 0
                }
            
            # Use NumPy operations for efficient calculations
            total_monthly = np.sum(self.data.rd_monthly_amounts)
            total_contributions = np.sum(self.data.rd_monthly_amounts * self.data.rd_months_paid)
            total_maturity = np.sum(self.data.rd_maturity_amounts)
            count = len(self.data.rd_ids)
            
            return {
                'total_monthly': float(total_monthly),
                'total_contributions': float(total_contributions),
                'total_maturity': float(total_maturity),
                'count': int(count)
            }
            
        except Exception as e:
            print(f"Error calculating RD totals: {str(e)}")
            return {
                'total_monthly': 0.0,
                'total_contributions': 0.0,
                'total_maturity': 0.0,
                'count': 0
            }
    
    def customer_growth_trend(self) -> Dict[str, List]:
        """
        Analyze customer growth trend (simplified - returns current stats)
        
        Returns:
            Dictionary with growth trend data
        """
        try:
            # In a real system, this would analyze historical data
            # For now, we'll return current statistics
            total_customers = len(self.data.customer_ids)
            
            # Count customers by account type
            savings_accounts = len(np.where(self.data.account_types == 'savings')[0])
            current_accounts = len(np.where(self.data.account_types == 'current')[0])
            
            return {
                'total_customers': total_customers,
                'savings_accounts': savings_accounts,
                'current_accounts': current_accounts,
                'growth_rate': 0.0  # Placeholder
            }
            
        except Exception as e:
            print(f"Error analyzing customer growth: {str(e)}")
            return {
                'total_customers': 0,
                'savings_accounts': 0,
                'current_accounts': 0,
                'growth_rate': 0.0
            }
    
    def loan_performance_metrics(self) -> Dict[str, float]:
        """
        Calculate loan performance metrics
        
        Returns:
            Dictionary with loan performance metrics
        """
        try:
            if len(self.data.loan_ids) == 0:
                return {
                    'total_loans': 0,
                    'active_loans': 0,
                    'closed_loans': 0,
                    'default_rate': 0.0,
                    'average_loan_size': 0.0,
                    'total_outstanding': 0.0
                }
            
            # Use NumPy operations for efficient calculations
            total_loans = len(self.data.loan_ids)
            active_loans = len(np.where(self.data.loan_statuses == 'active')[0])
            closed_loans = len(np.where(self.data.loan_statuses == 'closed')[0])
            
            # Calculate average loan size
            average_loan_size = np.mean(self.data.loan_amounts)
            
            # Calculate total outstanding
            total_outstanding = np.sum(self.data.loan_remaining_balances)
            
            # Simple default rate calculation (placeholder)
            default_rate = 0.0  # Would be calculated from actual defaults
            
            return {
                'total_loans': int(total_loans),
                'active_loans': int(active_loans),
                'closed_loans': int(closed_loans),
                'default_rate': float(default_rate),
                'average_loan_size': float(average_loan_size),
                'total_outstanding': float(total_outstanding)
            }
            
        except Exception as e:
            print(f"Error calculating loan performance: {str(e)}")
            return {
                'total_loans': 0,
                'active_loans': 0,
                'closed_loans': 0,
                'default_rate': 0.0,
                'average_loan_size': 0.0,
                'total_outstanding': 0.0
            }
    
    def savings_performance_metrics(self) -> Dict[str, float]:
        """
        Calculate savings products performance metrics
        
        Returns:
            Dictionary with savings performance metrics
        """
        try:
            fd_stats = self.fd_total()
            rd_stats = self.rd_total()
            
            total_savings_value = fd_stats['total_amount'] + rd_stats['total_contributions']
            total_maturity_value = fd_stats['total_maturity'] + rd_stats['total_maturity']
            total_interest_earned = total_maturity_value - total_savings_value
            
            return {
                'total_fd_amount': fd_stats['total_amount'],
                'total_rd_contributions': rd_stats['total_contributions'],
                'total_savings_value': total_savings_value,
                'total_interest_earned': total_interest_earned,
                'fd_count': fd_stats['count'],
                'rd_count': rd_stats['count']
            }
            
        except Exception as e:
            print(f"Error calculating savings performance: {str(e)}")
            return {
                'total_fd_amount': 0.0,
                'total_rd_contributions': 0.0,
                'total_savings_value': 0.0,
                'total_interest_earned': 0.0,
                'fd_count': 0,
                'rd_count': 0
            }
    
    def bank_health_indicators(self) -> Dict[str, float]:
        """
        Calculate overall bank health indicators
        
        Returns:
            Dictionary with bank health metrics
        """
        try:
            total_balance = self.total_bank_balance()
            loan_metrics = self.loan_performance_metrics()
            savings_metrics = self.savings_performance_metrics()
            
            # Calculate key ratios
            total_assets = total_balance + loan_metrics['total_outstanding']
            total_liabilities = savings_metrics['total_savings_value']
            
            # Capital adequacy ratio (simplified)
            capital_ratio = (total_balance / total_assets) * 100 if total_assets > 0 else 0
            
            # Loan to deposit ratio
            loan_to_deposit_ratio = (loan_metrics['total_outstanding'] / total_balance) * 100 if total_balance > 0 else 0
            
            return {
                'total_assets': total_assets,
                'total_liabilities': total_liabilities,
                'net_worth': total_assets - total_liabilities,
                'capital_ratio': capital_ratio,
                'loan_to_deposit_ratio': loan_to_deposit_ratio,
                'total_customers': len(self.data.customer_ids),
                'total_accounts': len(self.data.account_numbers)
            }
            
        except Exception as e:
            print(f"Error calculating bank health indicators: {str(e)}")
            return {
                'total_assets': 0.0,
                'total_liabilities': 0.0,
                'net_worth': 0.0,
                'capital_ratio': 0.0,
                'loan_to_deposit_ratio': 0.0,
                'total_customers': 0,
                'total_accounts': 0
            }
    
    def transaction_analytics(self) -> Dict[str, float]:
        """
        Analyze transaction patterns
        
        Returns:
            Dictionary with transaction analytics
        """
        try:
            if len(self.data.transaction_ids) == 0:
                return {
                    'total_transactions': 0,
                    'credit_transactions': 0,
                    'debit_transactions': 0,
                    'total_transaction_volume': 0.0,
                    'average_transaction_amount': 0.0
                }
            
            # Use NumPy operations for efficient calculations
            total_transactions = len(self.data.transaction_ids)
            credit_transactions = len(np.where(self.data.transaction_types == 'credit')[0])
            debit_transactions = len(np.where(self.data.transaction_types == 'debit')[0])
            
            total_transaction_volume = np.sum(self.data.transaction_amounts)
            average_transaction_amount = np.mean(self.data.transaction_amounts)
            
            return {
                'total_transactions': int(total_transactions),
                'credit_transactions': int(credit_transactions),
                'debit_transactions': int(debit_transactions),
                'total_transaction_volume': float(total_transaction_volume),
                'average_transaction_amount': float(average_transaction_amount)
            }
            
        except Exception as e:
            print(f"Error analyzing transactions: {str(e)}")
            return {
                'total_transactions': 0,
                'credit_transactions': 0,
                'debit_transactions': 0,
                'total_transaction_volume': 0.0,
                'average_transaction_amount': 0.0
            }
    
    def customer_segmentation(self) -> Dict[str, Dict]:
        """
        Simple customer segmentation based on balance
        
        Returns:
            Dictionary with customer segments
        """
        try:
            if len(self.data.balances) == 0:
                return {
                    'premium': {'count': 0, 'total_balance': 0.0},
                    'standard': {'count': 0, 'total_balance': 0.0},
                    'basic': {'count': 0, 'total_balance': 0.0}
                }
            
            # Define segments based on balance
            premium_threshold = 50000
            standard_threshold = 10000
            
            # Use NumPy boolean indexing for segmentation
            premium_mask = self.data.balances >= premium_threshold
            standard_mask = (self.data.balances >= standard_threshold) & (self.data.balances < premium_threshold)
            basic_mask = self.data.balances < standard_threshold
            
            premium_count = np.sum(premium_mask)
            standard_count = np.sum(standard_mask)
            basic_count = np.sum(basic_mask)
            
            premium_balance = np.sum(self.data.balances[premium_mask])
            standard_balance = np.sum(self.data.balances[standard_mask])
            basic_balance = np.sum(self.data.balances[basic_mask])
            
            return {
                'premium': {
                    'count': int(premium_count),
                    'total_balance': float(premium_balance)
                },
                'standard': {
                    'count': int(standard_count),
                    'total_balance': float(standard_balance)
                },
                'basic': {
                    'count': int(basic_count),
                    'total_balance': float(basic_balance)
                }
            }
            
        except Exception as e:
            print(f"Error in customer segmentation: {str(e)}")
            return {
                'premium': {'count': 0, 'total_balance': 0.0},
                'standard': {'count': 0, 'total_balance': 0.0},
                'basic': {'count': 0, 'total_balance': 0.0}
            }
    
    def comprehensive_dashboard(self) -> Dict:
        """
        Generate comprehensive dashboard data
        
        Returns:
            Dictionary with all key metrics
        """
        try:
            return {
                'bank_balance': self.total_bank_balance(),
                'richest_customer': self.richest_customer(),
                'average_balance': self.average_balance(),
                'loan_distribution': self.loan_distribution(),
                'fd_totals': self.fd_total(),
                'rd_totals': self.rd_total(),
                'customer_growth': self.customer_growth_trend(),
                'loan_performance': self.loan_performance_metrics(),
                'savings_performance': self.savings_performance_metrics(),
                'bank_health': self.bank_health_indicators(),
                'transaction_analytics': self.transaction_analytics(),
                'customer_segments': self.customer_segmentation()
            }
            
        except Exception as e:
            print(f"Error generating dashboard: {str(e)}")
            return {}
    
    def get_top_customers(self, limit: int = 10) -> List[Dict]:
        """
        Get top customers by balance
        
        Args:
            limit: Number of top customers to return
            
        Returns:
            List of top customer dictionaries
        """
        try:
            if len(self.data.balances) == 0:
                return []
            
            # Use NumPy argsort to get indices of sorted balances (descending)
            sorted_indices = np.argsort(self.data.balances)[::-1]
            
            top_customers = []
            for i in range(min(limit, len(sorted_indices))):
                idx = sorted_indices[i]
                customer_id = self.data.customer_ids[idx] if idx < len(self.data.customer_ids) else "UNKNOWN"
                customer_data = self.data.get_customer_data(customer_id)
                
                top_customers.append({
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'balance': float(self.data.balances[idx]),
                    'account_number': self.data.account_numbers[idx] if idx < len(self.data.account_numbers) else "UNKNOWN",
                    'account_type': self.data.account_types[idx] if idx < len(self.data.account_types) else "Unknown"
                })
            
            return top_customers
            
        except Exception as e:
            print(f"Error getting top customers: {str(e)}")
            return []
    
    def get_balance_distribution(self) -> Dict[str, int]:
        """
        Get distribution of account balances by ranges
        
        Returns:
            Dictionary with balance distribution
        """
        try:
            if len(self.data.balances) == 0:
                return {}
            
            # Define balance ranges
            ranges = {
                '0-1K': (0, 1000),
                '1K-10K': (1000, 10000),
                '10K-50K': (10000, 50000),
                '50K-100K': (50000, 100000),
                '100K+': (100000, float('inf'))
            }
            
            distribution = {}
            
            for range_name, (min_val, max_val) in ranges.items():
                # Use NumPy boolean indexing to count accounts in range
                if max_val == float('inf'):
                    mask = self.data.balances >= min_val
                else:
                    mask = (self.data.balances >= min_val) & (self.data.balances < max_val)
                
                count = np.sum(mask)
                distribution[range_name] = int(count)
            
            return distribution
            
        except Exception as e:
            print(f"Error calculating balance distribution: {str(e)}")
            return {}


# Global analytics instance
bank_analytics = BankAnalytics()
