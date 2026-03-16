"""
Streamlit UI for Banking Management Application
Complete banking system with NumPy-powered backend
"""

import streamlit as st
import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data import bank_data
from src.accounts import account_manager
from src.verification import verification_manager
from src.loans import loan_manager
from src.savings import savings_manager
from src.analytics import bank_analytics

# Page configuration
st.set_page_config(
    page_title="NumPy Banking System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
    .warning-message {
        color: #ffc107;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    st.title("🏦 NumPy Banking Management System")
    st.markdown("---")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        [
            "Dashboard",
            "User Management",
            "Account Management",
            "Money Transactions",
            "Loan Management",
            "Savings (FD/RD)",
            "Gold Loan",
            "Analytics",
            "Document Verification"
        ]
    )
    
    # Display selected page
    if page == "Dashboard":
        dashboard_page()
    elif page == "User Management":
        user_management_page()
    elif page == "Account Management":
        account_management_page()
    elif page == "Money Transactions":
        money_transactions_page()
    elif page == "Loan Management":
        loan_management_page()
    elif page == "Savings (FD/RD)":
        savings_page()
    elif page == "Gold Loan":
        gold_loan_page()
    elif page == "Analytics":
        analytics_page()
    elif page == "Document Verification":
        verification_page()

def dashboard_page():
    """Main dashboard page"""
    st.header("📊 Bank Dashboard")
    
    # Get bank summary
    bank_summary = bank_data.get_bank_summary()
    dashboard_data = bank_analytics.comprehensive_dashboard()
    
    # Key metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Customers", bank_summary['total_customers'])
        st.metric("Total Accounts", bank_summary['total_accounts'])
    
    with col2:
        st.metric("Total Balance", f"${bank_summary['total_balance']:,.2f}")
        st.metric("Average Balance", f"${dashboard_data['average_balance']:,.2f}")
    
    with col3:
        st.metric("Total Loans", bank_summary['total_loans'])
        st.metric("Loan Portfolio", f"${bank_summary['total_loan_amount']:,.2f}")
    
    with col4:
        st.metric("Total FDs", bank_summary['total_fds'])
        st.metric("Total RDs", bank_summary['total_rds'])
    
    st.markdown("---")
    
    # Recent activities and statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Bank Health Indicators")
        health = dashboard_data['bank_health']
        
        col_health1, col_health2 = st.columns(2)
        with col_health1:
            st.metric("Total Assets", f"${health['total_assets']:,.2f}")
            st.metric("Net Worth", f"${health['net_worth']:,.2f}")
        
        with col_health2:
            st.metric("Capital Ratio", f"{health['capital_ratio']:.2f}%")
            st.metric("Loan-to-Deposit", f"{health['loan_to_deposit_ratio']:.2f}%")
    
    with col2:
        st.subheader("💰 Customer Segments")
        segments = dashboard_data['customer_segments']
        
        for segment_name, segment_data in segments.items():
            st.write(f"**{segment_name.title()}**: {segment_data['count']} customers, "
                    f"${segment_data['total_balance']:,.2f}")
    
    st.markdown("---")
    
    # Top customers
    st.subheader("🏆 Top Customers")
    top_customers = bank_analytics.get_top_customers(5)
    
    if top_customers:
        customer_data = []
        for customer in top_customers:
            customer_data.append({
                "Name": customer['customer_name'],
                "Account": customer['account_number'],
                "Balance": f"${customer['balance']:,.2f}",
                "Type": customer['account_type']
            })
        
        st.dataframe(customer_data, use_container_width=True)
    else:
        st.info("No customers found")

def user_management_page():
    """User management page"""
    st.header("👥 User Management")
    
    tab1, tab2 = st.tabs(["Create User", "Delete User"])
    
    with tab1:
        st.subheader("Create New User")
        
        with st.form("create_user_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number")
            
            submitted = st.form_submit_button("Create User")
            
            if submitted:
                if name and email and phone:
                    success, result = account_manager.create_user(name, email, phone)
                    if success:
                        st.success(f"✅ User created successfully! Customer ID: {result}")
                    else:
                        st.error(f"❌ Error: {result}")
                else:
                    st.warning("⚠️ Please fill all fields")
    
    with tab2:
        st.subheader("Delete User")
        
        # Get all customers
        customers = bank_data.get_all_customers()
        
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            selected_customer = st.selectbox("Select Customer to Delete", 
                                             list(customer_options.keys()))
            
            if selected_customer:
                customer_id = customer_options[selected_customer]
                
                if st.button("Delete User", type="secondary"):
                    success, message = account_manager.delete_user(customer_id)
                    if success:
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")
        else:
            st.info("No customers found")
    
    st.markdown("---")
    
    # Display all customers
    st.subheader("📋 All Customers")
    
    customers = bank_data.get_all_customers()
    if customers:
        customer_data = []
        for cust in customers:
            customer_data.append({
                "Customer ID": cust['customer_id'],
                "Name": cust['name'],
                "Email": cust['email'],
                "Phone": cust['phone']
            })
        
        st.dataframe(customer_data, use_container_width=True)
    else:
        st.info("No customers found")

def account_management_page():
    """Account management page"""
    st.header("🏦 Account Management")
    
    tab1, tab2, tab3 = st.tabs(["Create Account", "Manage Accounts", "View Accounts"])
    
    with tab1:
        st.subheader("Create New Account")
        
        # Get customers for selection
        customers = bank_data.get_all_customers()
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            with st.form("create_account_form"):
                selected_customer = st.selectbox("Select Customer", 
                                                list(customer_options.keys()))
                account_type = st.selectbox("Account Type", ["savings", "current"])
                initial_balance = st.number_input("Initial Balance", min_value=0.0, value=0.0, step=100.0)
                
                submitted = st.form_submit_button("Create Account")
                
                if submitted:
                    customer_id = customer_options[selected_customer]
                    success, result = account_manager.create_account(customer_id, account_type, initial_balance)
                    if success:
                        st.success(f"✅ Account created successfully! Account Number: {result}")
                    else:
                        st.error(f"❌ Error: {result}")
        else:
            st.info("No customers found. Please create a customer first.")
    
    with tab2:
        st.subheader("Manage Account")
        
        # Get all accounts
        accounts = account_manager.get_all_accounts()
        if accounts:
            account_options = {f"{acc['account_number']} - {acc['customer_name']}": acc['account_number'] 
                            for acc in accounts}
            
            selected_account = st.selectbox("Select Account to Manage", 
                                           list(account_options.keys()))
            
            if selected_account:
                account_number = account_options[selected_account]
                account_details = account_manager.get_account_details(account_number)
                
                if account_details:
                    st.write("### Account Details")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Account Number:** {account_details['account_number']}")
                        st.write(f"**Customer Name:** {account_details['customer_name']}")
                        st.write(f"**Account Type:** {account_details['account_type']}")
                    
                    with col2:
                        st.write(f"**Balance:** ${account_details['balance']:,.2f}")
                        st.write(f"**Status:** {account_details['status']}")
                        st.write(f"**Customer Email:** {account_details['customer_email']}")
                    
                    # Account actions
                    st.write("### Account Actions")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("Activate Account", type="primary"):
                            success, message = account_manager.activate_account(account_number)
                            if success:
                                st.success(f"✅ {message}")
                            else:
                                st.error(f"❌ {message}")
                    
                    with col2:
                        if st.button("Deactivate Account", type="secondary"):
                            success, message = account_manager.deactivate_account(account_number)
                            if success:
                                st.success(f"✅ {message}")
                            else:
                                st.error(f"❌ {message}")
                else:
                    st.error("Account details not found")
        else:
            st.info("No accounts found")
    
    with tab3:
        st.subheader("All Accounts")
        
        accounts = account_manager.get_all_accounts()
        if accounts:
            account_data = []
            for acc in accounts:
                account_data.append({
                    "Account Number": acc['account_number'],
                    "Customer Name": acc['customer_name'],
                    "Type": acc['account_type'],
                    "Balance": f"${acc['balance']:,.2f}",
                    "Status": acc['status']
                })
            
            st.dataframe(account_data, use_container_width=True)
        else:
            st.info("No accounts found")

def money_transactions_page():
    """Money transactions page"""
    st.header("💰 Money Transactions")
    
    tab1, tab2, tab3 = st.tabs(["Deposit/Withdraw", "Transfer", "Transaction History"])
    
    with tab1:
        st.subheader("Deposit or Withdraw Money")
        
        # Get all accounts
        accounts = account_manager.get_all_accounts()
        if accounts:
            account_options = {f"{acc['account_number']} - {acc['customer_name']}": acc['account_number'] 
                            for acc in accounts}
            
            selected_account = st.selectbox("Select Account", list(account_options.keys()))
            transaction_type = st.radio("Transaction Type", ["Deposit", "Withdraw"])
            amount = st.number_input("Amount", min_value=0.0, value=100.0, step=10.0)
            description = st.text_input("Description (optional)", key="deposit_description")
            
            if st.button(f"{transaction_type} Money", type="primary"):
                account_number = account_options[selected_account]
                
                if transaction_type == "Deposit":
                    desc = description or "Cash deposit"
                    success, message = account_manager.credit_money(account_number, amount, desc)
                else:
                    desc = description or "Cash withdrawal"
                    success, message = account_manager.debit_money(account_number, amount, desc)
                
                if success:
                    st.success(f"✅ {message}")
                else:
                    st.error(f"❌ {message}")
        else:
            st.info("No accounts found")
    
    with tab2:
        st.subheader("Transfer Money")
        
        accounts = account_manager.get_all_accounts()
        if accounts and len(accounts) >= 2:
            account_options = {f"{acc['account_number']} - {acc['customer_name']}": acc['account_number'] 
                            for acc in accounts}
            
            col1, col2 = st.columns(2)
            
            with col1:
                from_account = st.selectbox("From Account", list(account_options.keys()))
            
            with col2:
                # Remove from_account from to_account options
                to_options = {k: v for k, v in account_options.items() 
                            if v != account_options[from_account]}
                to_account = st.selectbox("To Account", list(to_options.keys()))
            
            amount = st.number_input("Transfer Amount", min_value=0.0, value=100.0, step=10.0)
            description = st.text_input("Description (optional)", key="transfer_description")
            
            if st.button("Transfer Money", type="primary"):
                from_acc_num = account_options[from_account]
                to_acc_num = to_options[to_account]
                desc = description or "Account transfer"
                
                success, message = account_manager.transfer_money(from_acc_num, to_acc_num, amount, desc)
                if success:
                    st.success(f"✅ {message}")
                else:
                    st.error(f"❌ {message}")
        else:
            st.info("Need at least 2 accounts for transfer")
    
    with tab3:
        st.subheader("Recent Transactions")
        
        # Display recent transactions (simplified - would need transaction history in data.py)
        st.info("Transaction history feature would require extending the data model")
        
        # Show current account balances as a reference
        accounts = account_manager.get_all_accounts()
        if accounts:
            st.write("### Current Account Balances")
            balance_data = []
            for acc in accounts:
                balance_data.append({
                    "Account Number": acc['account_number'],
                    "Customer Name": acc['customer_name'],
                    "Balance": f"${acc['balance']:,.2f}"
                })
            
            st.dataframe(balance_data, use_container_width=True)

def loan_management_page():
    """Loan management page"""
    st.header("🏠 Loan Management")
    
    tab1, tab2, tab3 = st.tabs(["Apply Loan", "Manage Loans", "Loan Statistics"])
    
    with tab1:
        st.subheader("Apply for New Loan")
        
        # Get customers
        customers = bank_data.get_all_customers()
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            with st.form("apply_loan_form"):
                selected_customer = st.selectbox("Select Customer", list(customer_options.keys()))
                loan_type = st.selectbox("Loan Type", ["personal", "home", "gold"])
                amount = st.number_input("Loan Amount", min_value=1000.0, value=10000.0, step=1000.0)
                term_months = st.number_input("Term (Months)", min_value=6, max_value=360, value=12)
                
                submitted = st.form_submit_button("Apply Loan")
                
                if submitted:
                    customer_id = customer_options[selected_customer]
                    success, result = loan_manager.apply_loan(customer_id, loan_type, amount, term_months)
                    if success:
                        st.success(f"✅ Loan application submitted! Loan ID: {result}")
                    else:
                        st.error(f"❌ Error: {result}")
        else:
            st.info("No customers found")
    
    with tab2:
        st.subheader("Manage Loans")
        
        # Get pending loans
        pending_loans = loan_manager.get_pending_loans()
        
        if pending_loans:
            st.write("### Pending Loan Applications")
            
            for loan in pending_loans:
                with st.expander(f"Loan {loan['loan_id']} - {loan['customer_name']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Customer:** {loan['customer_name']}")
                        st.write(f"**Loan Type:** {loan['loan_type']}")
                        st.write(f"**Amount:** ${loan['amount']:,.2f}")
                    
                    with col2:
                        st.write(f"**Interest Rate:** {loan['interest_rate']:.2f}%")
                        st.write(f"**Term:** {loan['term_months']} months")
                        st.write(f"**EMI:** ${loan['emi']:,.2f}")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button(f"Approve {loan['loan_id']}", type="primary"):
                            success, message = loan_manager.approve_loan(loan['loan_id'])
                            if success:
                                st.success(f"✅ {message}")
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                    
                    with col2:
                        if st.button(f"Reject {loan['loan_id']}", type="secondary"):
                            success, message = loan_manager.reject_loan(loan['loan_id'])
                            if success:
                                st.success(f"✅ {message}")
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                    
                    with col3:
                        if st.button(f"Calculate EMI {loan['loan_id']}"):
                            success, emi, message = loan_manager.calculate_emi(loan['loan_id'])
                            if success:
                                st.info(f"💡 EMI: ${emi:.2f}")
                            else:
                                st.error(f"❌ {message}")
        else:
            st.info("No pending loan applications")
        
        st.markdown("---")
        
        # Show all loans
        st.write("### All Loans")
        all_loans = loan_manager.get_all_loans()
        
        if all_loans:
            loan_data = []
            for loan in all_loans:
                loan_data.append({
                    "Loan ID": loan['loan_id'],
                    "Customer": loan['customer_name'],
                    "Type": loan['loan_type'],
                    "Amount": f"${loan['amount']:,.2f}",
                    "Status": loan['status'],
                    "EMI": f"${loan['emi']:,.2f}",
                    "Remaining": f"${loan['remaining_balance']:,.2f}"
                })
            
            st.dataframe(loan_data, use_container_width=True)
        else:
            st.info("No loans found")
    
    with tab3:
        st.subheader("Loan Statistics")
        
        loan_stats = loan_manager.get_loan_statistics()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Loans", loan_stats['total_loans'])
            st.metric("Active Loans", loan_stats['active_loans'])
        
        with col2:
            st.metric("Total Portfolio", f"${loan_stats['total_loan_amount']:,.2f}")
            st.metric("Outstanding", f"${loan_stats['total_outstanding']:,.2f}")
        
        with col3:
            st.metric("Average Size", f"${loan_stats['average_loan_size']:,.2f}")
            st.metric("Avg Interest Rate", f"{loan_stats['weighted_average_rate']:.2f}%")
        
        # Loan distribution
        st.write("### Loan Distribution by Type")
        loan_dist = bank_analytics.loan_distribution()
        
        if loan_dist:
            for loan_type, count in loan_dist.items():
                st.write(f"**{loan_type.title()}**: {count} loans")

def savings_page():
    """Savings products page (FD/RD)"""
    st.header("💎 Savings Products")
    
    tab1, tab2, tab3 = st.tabs(["Fixed Deposit", "Recurring Deposit", "Savings Summary"])
    
    with tab1:
        st.subheader("Create Fixed Deposit")
        
        customers = bank_data.get_all_customers()
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            with st.form("create_fd_form"):
                selected_customer = st.selectbox("Select Customer", list(customer_options.keys()))
                amount = st.number_input("FD Amount", min_value=1000.0, value=10000.0, step=1000.0)
                term_months = st.selectbox("Term (Months)", [6, 12, 24, 36, 60])
                
                submitted = st.form_submit_button("Create FD")
                
                if submitted:
                    customer_id = customer_options[selected_customer]
                    success, result = savings_manager.create_fd(customer_id, amount, term_months)
                    if success:
                        st.success(f"✅ Fixed Deposit created! FD ID: {result}")
                        
                        # Show interest calculation
                        success, interest, maturity, message = savings_manager.calculate_fd_interest(result)
                        if success:
                            st.info(f"💡 Interest: ${interest:.2f}, Maturity: ${maturity:.2f}")
                    else:
                        st.error(f"❌ Error: {result}")
        else:
            st.info("No customers found")
        
        st.markdown("---")
        
        # Show existing FDs
        st.write("### Existing Fixed Deposits")
        all_fds = savings_manager.get_all_fds()
        
        if all_fds:
            fd_data = []
            for fd in all_fds:
                fd_data.append({
                    "FD ID": fd['fd_id'],
                    "Customer": fd['customer_name'],
                    "Amount": f"${fd['amount']:,.2f}",
                    "Rate": f"{fd['interest_rate']:.1f}%",
                    "Term": f"{fd['term_months']} months",
                    "Maturity": f"${fd['maturity_amount']:,.2f}",
                    "Status": fd['status']
                })
            
            st.dataframe(fd_data, use_container_width=True)
        else:
            st.info("No Fixed Deposits found")
    
    with tab2:
        st.subheader("Create Recurring Deposit")
        
        customers = bank_data.get_all_customers()
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            with st.form("create_rd_form"):
                selected_customer = st.selectbox("Select Customer", list(customer_options.keys()), key="rd_customer")
                monthly_amount = st.number_input("Monthly Amount", min_value=100.0, value=1000.0, step=100.0)
                term_months = st.number_input("Term (Months)", min_value=6, max_value=60, value=12)
                
                submitted = st.form_submit_button("Create RD")
                
                if submitted:
                    customer_id = customer_options[selected_customer]
                    success, result = savings_manager.create_rd(customer_id, monthly_amount, term_months)
                    if success:
                        st.success(f"✅ Recurring Deposit created! RD ID: {result}")
                        
                        # Show interest calculation
                        success, interest, maturity, message = savings_manager.calculate_rd_interest(result)
                        if success:
                            st.info(f"💡 Interest: ${interest:.2f}, Maturity: ${maturity:.2f}")
                    else:
                        st.error(f"❌ Error: {result}")
        else:
            st.info("No customers found")
        
        st.markdown("---")
        
        # RD installment payment
        st.write("### Pay RD Installment")
        
        customer_rds = []
        customers = bank_data.get_all_customers()
        for customer in customers:
            rds = savings_manager.get_customer_rds(customer['customer_id'])
            for rd in rds:
                if rd['status'] == 'active':
                    customer_rds.append({
                        'rd_id': rd['rd_id'],
                        'customer_name': customer['name'],
                        'monthly_amount': rd['monthly_amount'],
                        'months_paid': rd['months_paid'],
                        'total_months': rd['term_months']
                    })
        
        if customer_rds:
            rd_options = {f"{rd['rd_id']} - {rd['customer_name']} (${rd['monthly_amount']:.0f}/month)": rd['rd_id'] 
                         for rd in customer_rds}
            
            selected_rd = st.selectbox("Select RD for Payment", list(rd_options.keys()))
            
            if selected_rd and st.button("Pay Installment", type="primary"):
                rd_id = rd_options[selected_rd]
                success, message = savings_manager.pay_rd_installment(rd_id)
                if success:
                    st.success(f"✅ {message}")
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
        else:
            st.info("No active RDs found")
        
        st.markdown("---")
        
        # Show existing RDs
        st.write("### Existing Recurring Deposits")
        all_rds = savings_manager.get_all_rds()
        
        if all_rds:
            rd_data = []
            for rd in all_rds:
                rd_data.append({
                    "RD ID": rd['rd_id'],
                    "Customer": rd['customer_name'],
                    "Monthly": f"${rd['monthly_amount']:,.2f}",
                    "Rate": f"{rd['interest_rate']:.1f}%",
                    "Paid": f"{rd['months_paid']}/{rd['term_months']}",
                    "Maturity": f"${rd['maturity_amount']:,.2f}",
                    "Status": rd['status']
                })
            
            st.dataframe(rd_data, use_container_width=True)
        else:
            st.info("No Recurring Deposits found")
    
    with tab3:
        st.subheader("Savings Summary")
        
        savings_stats = savings_manager.get_savings_statistics()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total FDs", savings_stats['total_fds'])
            st.metric("FD Amount", f"${savings_stats['total_fd_amount']:,.2f}")
        
        with col2:
            st.metric("Total RDs", savings_stats['total_rds'])
            st.metric("RD Contributions", f"${savings_stats['total_rd_contributions']:,.2f}")
        
        with col3:
            st.metric("Total Interest", f"${savings_stats['total_fd_interest'] + (savings_stats['total_rd_maturity'] - savings_stats['total_rd_contributions']):,.2f}")
            st.metric("Total Value", f"${savings_stats['total_maturity_value']:,.2f}")

def gold_loan_page():
    """Gold loan page"""
    st.header("🏆 Gold Loan Management")
    
    st.subheader("Apply for Gold Loan")
    
    customers = bank_data.get_all_customers()
    if customers:
        customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                          for cust in customers}
        
        with st.form("gold_loan_form"):
            selected_customer = st.selectbox("Select Customer", list(customer_options.keys()))
            gold_weight = st.number_input("Gold Weight (grams)", min_value=1.0, value=10.0, step=1.0)
            loan_amount = st.number_input("Loan Amount", min_value=5000.0, value=50000.0, step=1000.0)
            term_months = st.number_input("Term (Months)", min_value=3, max_value=36, value=12)
            
            submitted = st.form_submit_button("Apply Gold Loan")
            
            if submitted:
                customer_id = customer_options[selected_customer]
                success, result = loan_manager.apply_loan(customer_id, 'gold', loan_amount, term_months)
                if success:
                    st.success(f"✅ Gold Loan application submitted! Loan ID: {result}")
                    st.info(f"🏆 Gold Weight: {gold_weight}g, Loan Amount: ${loan_amount:,.2f}")
                else:
                    st.error(f"❌ Error: {result}")
    else:
        st.info("No customers found")
    
    st.markdown("---")
    
    # Show existing gold loans
    st.write("### Existing Gold Loans")
    
    all_loans = loan_manager.get_all_loans()
    gold_loans = [loan for loan in all_loans if loan['loan_type'] == 'gold']
    
    if gold_loans:
        gold_loan_data = []
        for loan in gold_loans:
            gold_loan_data.append({
                "Loan ID": loan['loan_id'],
                "Customer": loan['customer_name'],
                "Amount": f"${loan['amount']:,.2f}",
                "Interest": f"{loan['interest_rate']:.2f}%",
                "Term": f"{loan['term_months']} months",
                "Status": loan['status'],
                "Remaining": f"${loan['remaining_balance']:,.2f}"
            })
        
        st.dataframe(gold_loan_data, use_container_width=True)
    else:
        st.info("No gold loans found")

def analytics_page():
    """Analytics page"""
    st.header("📊 Bank Analytics")
    
    # Get comprehensive dashboard data
    dashboard_data = bank_analytics.comprehensive_dashboard()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Balance", f"${dashboard_data['bank_balance']:,.2f}")
        st.metric("Richest Customer", dashboard_data['richest_customer']['customer_name'] or 'N/A')
    
    with col2:
        st.metric("Average Balance", f"${dashboard_data['average_balance']:,.2f}")
        st.metric("Total Loans", dashboard_data['loan_performance']['total_loans'])
    
    with col3:
        st.metric("FD Total", f"${dashboard_data['fd_totals']['total_amount']:,.2f}")
        st.metric("RD Total", f"${dashboard_data['rd_totals']['total_monthly']:,.2f}")
    
    with col4:
        st.metric("Total Transactions", dashboard_data['transaction_analytics']['total_transactions'])
        st.metric("Transaction Volume", f"${dashboard_data['transaction_analytics']['total_transaction_volume']:,.2f}")
    
    st.markdown("---")
    
    # Charts and detailed analytics
    tab1, tab2, tab3 = st.tabs(["Balance Distribution", "Loan Analytics", "Customer Insights"])
    
    with tab1:
        st.subheader("Balance Distribution")
        
        balance_dist = bank_analytics.get_balance_distribution()
        
        if balance_dist:
            for range_name, count in balance_dist.items():
                st.write(f"**{range_name}**: {count} accounts")
        else:
            st.info("No balance data available")
    
    with tab2:
        st.subheader("Loan Analytics")
        
        loan_perf = dashboard_data['loan_performance']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Active Loans", loan_perf['active_loans'])
            st.metric("Closed Loans", loan_perf['closed_loans'])
        
        with col2:
            st.metric("Average Loan Size", f"${loan_perf['average_loan_size']:,.2f}")
            st.metric("Total Outstanding", f"${loan_perf['total_outstanding']:,.2f}")
        
        # Loan distribution
        loan_dist = dashboard_data['loan_distribution']
        if loan_dist:
            st.write("### Loan Types")
            for loan_type, count in loan_dist.items():
                st.write(f"**{loan_type.title()}**: {count} loans")
    
    with tab3:
        st.subheader("Customer Insights")
        
        segments = dashboard_data['customer_segments']
        
        for segment_name, segment_data in segments.items():
            st.write(f"**{segment_name.title()}**: {segment_data['count']} customers, "
                    f"${segment_data['total_balance']:,.2f}")
        
        st.markdown("---")
        
        # Top customers
        st.write("### Top 10 Customers")
        top_customers = bank_analytics.get_top_customers(10)
        
        if top_customers:
            customer_data = []
            for customer in top_customers:
                customer_data.append({
                    "Name": customer['customer_name'],
                    "Account": customer['account_number'],
                    "Balance": f"${customer['balance']:,.2f}",
                    "Type": customer['account_type']
                })
            
            st.dataframe(customer_data, use_container_width=True)

def verification_page():
    """Document verification page"""
    st.header("📋 Document Verification")
    
    tab1, tab2, tab3 = st.tabs(["Submit Documents", "Verify Documents", "Verification Status"])
    
    with tab1:
        st.subheader("Submit Documents")
        
        customers = bank_data.get_all_customers()
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            with st.form("submit_document_form"):
                selected_customer = st.selectbox("Select Customer", list(customer_options.keys()))
                doc_type = st.selectbox("Document Type", 
                                       ["aadhaar", "pan", "passport", "driving_license", "voter_id"])
                doc_number = st.text_input("Document Number")
                
                submitted = st.form_submit_button("Submit Document")
                
                if submitted:
                    customer_id = customer_options[selected_customer]
                    success, result = verification_manager.submit_documents(customer_id, doc_type, doc_number)
                    if success:
                        st.success(f"✅ {result}")
                    else:
                        st.error(f"❌ {result}")
        else:
            st.info("No customers found")
    
    with tab2:
        st.subheader("Verify Documents")
        
        pending_docs = verification_manager.get_pending_verifications()
        
        if pending_docs:
            for doc in pending_docs:
                with st.expander(f"{doc['document_type'].title()} - {doc['customer_name']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Customer:** {doc['customer_name']}")
                        st.write(f"**Document Type:** {doc['document_type']}")
                        st.write(f"**Document Number:** {doc['document_number']}")
                    
                    with col2:
                        st.write(f"**Submission Date:** {doc['submission_date']}")
                        st.write(f"**Customer ID:** {doc['customer_id']}")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button(f"Verify {doc['document_id']}", type="primary"):
                            success, message = verification_manager.verify_documents(
                                doc['customer_id'], doc['document_type'], 'verified')
                            if success:
                                st.success(f"✅ {message}")
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                    
                    with col2:
                        if st.button(f"Reject {doc['document_id']}", type="secondary"):
                            success, message = verification_manager.verify_documents(
                                doc['customer_id'], doc['document_type'], 'rejected')
                            if success:
                                st.success(f"✅ {message}")
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
        else:
            st.info("No pending documents")
    
    with tab3:
        st.subheader("Verification Status")
        
        customers = bank_data.get_all_customers()
        if customers:
            customer_options = {f"{cust['customer_id']} - {cust['name']}": cust['customer_id'] 
                              for cust in customers}
            
            selected_customer = st.selectbox("Select Customer", list(customer_options.keys()))
            
            if selected_customer:
                customer_id = customer_options[selected_customer]
                
                # Get verification summary
                summary = verification_manager.get_verification_summary(customer_id)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Documents", summary['total_documents'])
                    st.metric("Verified", summary['verified_count'])
                
                with col2:
                    st.metric("Pending", summary['pending_count'])
                    st.metric("Rejected", summary['rejected_count'])
                
                with col3:
                    st.metric("Verification %", f"{summary['verification_percentage']:.1f}%")
                    st.metric("Fully Verified", "Yes" if summary['is_fully_verified'] else "No")
                
                # Show customer documents
                st.write("### Customer Documents")
                customer_docs = verification_manager.get_customer_documents(customer_id)
                
                if customer_docs:
                    doc_data = []
                    for doc in customer_docs:
                        doc_data.append({
                            "Document Type": doc['document_type'],
                            "Document Number": doc['document_number'],
                            "Status": doc['status'],
                            "Submission Date": doc['submission_date']
                        })
                    
                    st.dataframe(doc_data, use_container_width=True)
                else:
                    st.info("No documents found for this customer")
                
                if summary['missing_documents']:
                    st.warning(f"Missing required documents: {', '.join(summary['missing_documents'])}")
        else:
            st.info("No customers found")

if __name__ == "__main__":
    main()
