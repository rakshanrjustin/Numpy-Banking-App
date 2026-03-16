# NumPy Banking Management Application

A comprehensive banking management system built with **Python, NumPy, and Streamlit**. This educational project demonstrates how NumPy arrays can power a complete banking system without using any databases or pandas.

## 🏦 Features

### Core Banking Operations
- **User Management**: Create and delete customers
- **Account Management**: Create savings/current accounts with balance tracking
- **Money Transactions**: Deposit, withdraw, and transfer money between accounts
- **Document Verification**: Submit and verify customer documents

### Loan System
- **Multiple Loan Types**: Personal loans, home loans, gold loans
- **EMI Calculations**: Automatic EMI calculation using NumPy formulas
- **Loan Management**: Apply, approve, reject, and track loan payments
- **Interest Calculations**: Compound interest with vectorized operations

### Savings Products
- **Fixed Deposits (FD)**: Create FDs with different terms and interest rates
- **Recurring Deposits (RD)**: Monthly installment plans with compound growth
- **Maturity Calculations**: Accurate interest and maturity amount calculations

### Analytics & Reporting
- **Bank Dashboard**: Comprehensive overview of bank operations
- **Customer Analytics**: Customer segmentation and insights
- **Loan Analytics**: Portfolio performance and distribution
- **Financial Metrics**: Balance distribution and health indicators

## 📁 Project Structure

```
banking_numpy_app/
├── src/
│   ├── data.py              # NumPy array data storage
│   ├── accounts.py          # Core banking operations
│   ├── verification.py      # Document verification
│   ├── loans.py             # Loan management
│   ├── savings.py           # FD/RD products
│   └── analytics.py         # Bank analytics
├── app.py                   # Streamlit UI application
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Quick Start

### Installation

1. **Clone or download the project**
2. **Navigate to the project directory**
   ```bash
   cd banking_numpy_app
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Run the Application

```bash
streamlit run app.py
```

The application will open in your web browser at `http://localhost:8501`

## 🔧 Technical Implementation

### NumPy-Only Data Storage

**NO dictionaries, NO pandas, NO databases** - everything uses NumPy arrays:

```python
# Customer data stored in NumPy arrays
self.customer_ids = np.array([], dtype='U10')
self.customer_names = np.array([], dtype='U50')
self.customer_emails = np.array([], dtype='U50')
self.customer_phones = np.array([], dtype='U15')

# Account balances as NumPy float64
self.balances = np.array([], dtype=np.float64)

# Vectorized operations for efficiency
total_balance = np.sum(self.balances)
average_balance = np.mean(self.balances)
richest_index = np.argmax(self.balances)
```

### Key NumPy Operations Used

- **Data Storage**: NumPy arrays for all data types
- **Searching**: `np.where()`, `np.argwhere()` for finding records
- **Aggregations**: `np.sum()`, `np.mean()`, `np.max()`, `np.min()`
- **Array Manipulation**: `np.append()`, `np.delete()`, `np.concatenate()`
- **Financial Calculations**: Vectorized compound interest formulas
- **Boolean Indexing**: Efficient filtering and selection

### Financial Calculations

**EMI Calculation (Vectorized):**
```python
# EMI = P * r * (1 + r)^n / ((1 + r)^n - 1)
emi = principal * monthly_rate * np.power(1 + monthly_rate, term_months) / \
      (np.power(1 + monthly_rate, term_months) - 1)
```

**Fixed Deposit Interest:**
```python
# Compound interest: A = P * (1 + r)^n
maturity_amount = principal * np.power(1 + monthly_rate, term_months)
```

**Recurring Deposit (Vectorized):**
```python
months_array = np.arange(1, term_months + 1)
remaining_months = term_months - months_array + 1
amounts_with_interest = monthly_amount * np.power(1 + monthly_rate, remaining_months)
total_amount = np.sum(amounts_with_interest)
```

## 📊 Application Features

### Dashboard
- Real-time bank overview
- Key metrics and KPIs
- Customer segmentation
- Health indicators

### User Management
- Create new customers
- Delete customers (with validation)
- View all customers

### Account Management
- Create savings/current accounts
- Activate/deactivate accounts
- View account details

### Money Transactions
- Deposit and withdraw money
- Transfer between accounts
- Transaction history

### Loan Management
- Apply for loans (personal, home, gold)
- Approve/reject pending loans
- Calculate EMIs
- Track loan payments

### Savings Products
- Create Fixed Deposits
- Create Recurring Deposits
- Pay RD installments
- Calculate maturity amounts

### Document Verification
- Submit customer documents
- Verify pending documents
- Check verification status

### Analytics
- Balance distribution
- Loan portfolio analysis
- Customer insights
- Transaction analytics

## 🎯 Educational Value

This project demonstrates:

1. **NumPy Power**: How NumPy can replace traditional databases
2. **Vectorized Operations**: Efficient array-based calculations
3. **Financial Mathematics**: Real banking formulas and calculations
4. **System Architecture**: Modular design with separation of concerns
5. **UI Integration**: Streamlit for user interface
6. **Data Management**: Array-based CRUD operations

## 🔍 Code Examples

### Finding a Customer (NumPy-based)
```python
def find_customer_index(self, customer_id: str) -> Optional[int]:
    indices = np.where(self.customer_ids == customer_id)[0]
    return int(indices[0]) if len(indices) > 0 else None
```

### Adding a New Customer
```python
def add_customer(self, name: str, email: str, phone: str) -> str:
    customer_id = self.generate_id('CUST')
    self.customer_ids = np.append(self.customer_ids, customer_id)
    self.customer_names = np.append(self.customer_names, name)
    self.customer_emails = np.append(self.customer_emails, email)
    self.customer_phones = np.append(self.customer_phones, phone)
    return customer_id
```

### Bank Analytics (Vectorized)
```python
def richest_customer(self) -> Dict:
    max_balance_index = np.argmax(self.data.balances)
    max_balance = self.data.balances[max_balance_index]
    customer_id = self.data.customer_ids[max_balance_index]
    # ... return customer details
```

## 📈 Performance Benefits

Using NumPy arrays provides:

- **Memory Efficiency**: Compact storage compared to Python lists
- **Computational Speed**: Vectorized operations are much faster
- **Convenience**: Built-in mathematical functions
- **Scalability**: Handles large datasets efficiently

## 🛠️ Extending the System

The modular design makes it easy to add:

1. **New Banking Products**: Credit cards, insurance, investments
2. **Advanced Analytics**: Risk assessment, fraud detection
3. **Multi-branch Support**: Branch management and inter-branch transfers
4. **Reporting Engine**: PDF reports, Excel exports
5. **API Integration**: REST APIs for external systems

## 📝 Requirements

- Python 3.7+
- NumPy 1.21.0+
- Streamlit 1.28.0+

## 🚨 Important Notes

- This is an **educational project** for demonstrating NumPy capabilities
- **No persistence**: Data is lost when the application restarts
- **No security**: No authentication or authorization implemented
- **Simplified logic**: Real banking systems have much more complex rules

## 🤝 Contributing

Feel free to:
- Add new features
- Improve existing functionality
- Add more analytics
- Enhance the UI
- Add unit tests

## 📄 License

This project is provided for educational purposes. Feel free to use and modify as needed.

---

**Built with ❤️ using NumPy and Streamlit**
