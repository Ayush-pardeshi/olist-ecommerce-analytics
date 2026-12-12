
import mysql.connector
from getpass import getpass

try:
    password = getpass("Enter your MySQL root password: ")

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password=password,
        database="olist_ecommerce"
    )

    print("MySQL connection successful!")
    print("Connected database: olist_ecommerce")

    connection.close()

except mysql.connector.Error as error:
    print("MySQL connection failed!")
    print("Error:", error)
