
import csv
import os
import mysql.connector
from getpass import getpass

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_FOLDER = os.path.join(PROJECT_FOLDER, "Dataset")

FILES = {
    "olist_customers_dataset.csv": "olist_customers_dataset",
    "olist_geolocation_dataset.csv": "olist_geolocation_dataset",
    "olist_orders_dataset.csv": "olist_orders_dataset",
    "olist_order_items_dataset.csv": "olist_order_items_dataset",
    "olist_order_payments_dataset.csv": "olist_order_payments_dataset",
    "olist_order_reviews_dataset.csv": "olist_order_reviews_dataset",
    "olist_products_dataset.csv": "olist_products_dataset",
    "olist_sellers_dataset.csv": "olist_sellers_dataset",
    "product_category_name_translation.csv": "product_category_name_translation"
}

BATCH_SIZE = 500

def import_csv(cursor, connection, filename, table_name):

    file_path = os.path.join(DATASET_FOLDER, filename)

    print(f"\nImporting: {filename}")

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.reader(file)
        headers = next(reader)

        columns = ", ".join(
            f"`{column}` LONGTEXT"
            for column in headers
        )

        cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`")

        cursor.execute(
            f"CREATE TABLE `{table_name}` ({columns})"
            " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
        )

        placeholders = ", ".join(["%s"] * len(headers))

        insert_query = (
            f"INSERT INTO `{table_name}` "
            f"({', '.join(f'`{column}`' for column in headers)}) "
            f"VALUES ({placeholders})"
        )

        batch = []
        total_rows = 0

        for row in reader:

            if len(row) != len(headers):
                raise ValueError(
                    f"Invalid row in {filename}: "
                    f"expected {len(headers)} columns, "
                    f"found {len(row)}"
                )

            row = tuple(
                None if value == "" else value
                for value in row
            )

            batch.append(row)

            if len(batch) >= BATCH_SIZE:
                cursor.executemany(insert_query, batch)
                total_rows += len(batch)
                connection.commit()
                batch.clear()

        if batch:
            cursor.executemany(insert_query, batch)
            total_rows += len(batch)
            connection.commit()

    print(f"Successfully imported {total_rows:,} rows into {table_name}")

    return total_rows


def main():

    password = getpass("Enter MySQL root password: ")

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password=password,
        database="olist_ecommerce"
    )

    cursor = connection.cursor()

    print("\nConnected to olist_ecommerce!")

    total_imported = 0

    try:

        for filename, table_name in FILES.items():

            total_imported += import_csv(
                cursor,
                connection,
                filename,
                table_name
            )

        print("\n================================")
        print("ALL CSV FILES IMPORTED SUCCESSFULLY")
        print("================================")
        print(f"Total rows imported: {total_imported:,}")

    except Exception as error:

        connection.rollback()
        print("\nIMPORT ERROR:", error)
        print("Check the error before running the script again.")

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
