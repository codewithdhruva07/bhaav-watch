from backend.report_engine import (
    calculate_total_expenditure,
    calculate_monthly_expenditure,
    calculate_supplier_expenditure,
    calculate_product_expenditure
)

print("FINANCIAL REPORTS")

print("\n1. Total Expenditure:")
print(calculate_total_expenditure())

print("\n2. Monthly Expenditure:")
print(calculate_monthly_expenditure())

print("\n3. Supplier-wise Expenditure:")
print(calculate_supplier_expenditure())

print("\n4. Product-wise Expenditure:")
print(calculate_product_expenditure())
print("\nAll financial report tests completed successfully!")