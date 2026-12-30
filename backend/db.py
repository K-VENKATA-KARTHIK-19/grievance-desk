import pyodbc

# If your ODBC driver is version 18, change "17" to "18".
# If you use a SQL login instead of Windows login, replace
# Trusted_Connection=yes with: UID=your_user;PWD=your_password
CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=LAPTOP-xxxx67R;"
    "DATABASE=DocQA;"
   # "UID=sa;"
    #"PWD=xxxx;"
    "TrustServerCertificate=yes;"
)
#SQLSERVER_CONN=DRIVER={ODBC Driver 17 for SQL Server};SERVER=LAPTOP-QF2LU67R;DATABASE=LibraryDB;UID=sa;PWD=karthik;Trusted_Connection=yes;
def get_conn():
    return pyodbc.connect(CONN_STR)