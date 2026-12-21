
import sqlite3
from pathlib import Path


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "data" / "cafe_helmi.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    """Muodostaa yhteyden Cafe Helmin tietokantaan."""

    connection = sqlite3.connect(DATABASE_PATH)

    # Mahdollistaa vierasavainten käytön
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

def initialize_database():
    """Luo tarvittavat tietokantataulut."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            production_cost REAL NOT NULL,
            available INTEGER NOT NULL DEFAULT 1
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cake_orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            servings INTEGER NOT NULL,
            pickup_date TEXT NOT NULL,
            pickup_time TEXT NOT NULL,
            special_requests TEXT,
            total_price REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Odottaa vahvistusta',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id),

            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)


    connection.commit()
    connection.close()


# --------------------------------------------------
# DEMO DATA
# --------------------------------------------------

def seed_products():
    """Lisää Cafe Helmin demotuotteet tietokantaan kerran."""

    demo_products = [
        (
            "Korvapuusti",
            "Makeat leivonnaiset",
            "Perinteinen kanelinen korvapuusti",
            4.20,
            1.10,
            1
        ),
        (
            "Appelsiini-suklaakakku",
            "Kakut",
            "Suklaakakku appelsiinin vivahteella",
            42.00,
            16.00,
            1
        ),
        (
            "Porkkanakakku",
            "Kakut",
            "Mehevä porkkanakakku tuorejuustokuorrutteella",
            39.00,
            14.00,
            1
        ),
        (
            "Tomaatti-mozzarella bagel",
            "Suolaiset",
            "Bagel tomaatilla ja mozzarellalla",
            7.20,
            2.60,
            1
        ),
        (
            "Kinkkupiiras",
            "Suolaiset",
            "Suolainen kinkku-juustopiiras",
            5.80,
            1.90,
            1
        ),
        (
            "Kinuski-jäälatte",
            "Juomat",
            "Kylmä latte kinuskisiirapilla",
            5.90,
            1.50,
            1
        ),
        (
            "Cappuccino",
            "Juomat",
            "Klassinen cappuccino maitovaahdolla",
            4.50,
            0.90,
            1
        ),
        (
            "Vadelma-suklaaleivos",
            "Pienet leivonnaiset",
            "Suklainen leivos vadelmatäytteellä",
            5.20,
            1.60,
            1
        )
    ]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")
    product_count = cursor.fetchone()[0]

    if product_count == 0:
        cursor.executemany("""
            INSERT INTO products (
                name,
                category,
                description,
                price,
                production_cost,
                available
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, demo_products)

    connection.commit()
    connection.close()


def add_product(name, category, description, price, production_cost):
    connection = get_connection()

    # Tarkistetaan, löytyykö sama tuotenimi jo tietokannasta
    existing_product = connection.execute(
        """
        SELECT product_id
        FROM products
        WHERE LOWER(TRIM(name)) = LOWER(TRIM(?))
        """,
        (name,)
    ).fetchone()

    if existing_product:
        connection.close()
        return False

    connection.execute(
        """
        INSERT INTO products (
            name,
            category,
            description,
            price,
            production_cost,
            available
        )
        VALUES (?, ?, ?, ?, ?, 1)
        """,
        (name.strip(), category, description, price, production_cost)
    )

    connection.commit()
    connection.close()

    return True

    
def update_product(product_id, name, category, description,
                   price, production_cost, available):

    connection = get_connection()

    connection.execute(
        """
        UPDATE products
        SET
            name = ?,
            category = ?,
            description = ?,
            price = ?,
            production_cost = ?,
            available = ?
        WHERE product_id = ?
        """,
        (
            name,
            category,
            description,
            price,
            production_cost,
            available,
            product_id
        )
    )

    connection.commit()
    connection.close()



# --------------------------------------------------
# CUSTOMER FUNCTIONS
# --------------------------------------------------

def add_customer(first_name, last_name, phone, email=""):
    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO customers (
            first_name, last_name, phone, email
        )
        VALUES (?, ?, ?, ?)
        """,
        (first_name.strip(), last_name.strip(), phone.strip(), email.strip())
    )

    connection.commit()
    customer_id = cursor.lastrowid
    connection.close()

    return customer_id


def get_customers():
    connection = get_connection()

    customers = connection.execute(
        """
        SELECT *
        FROM customers
        ORDER BY last_name, first_name
        """
    ).fetchall()

    connection.close()
    return customers


# --------------------------------------------------
# CAKE ORDER FUNCTIONS
# --------------------------------------------------

def add_cake_order(
    customer_id,
    product_id,
    product_name,
    servings,
    pickup_date,
    pickup_time,
    special_requests,
    total_price
):
    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO cake_orders (
            customer_id,
            product_id,
            product_name,
            servings,
            pickup_date,
            pickup_time,
            special_requests,
            total_price
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            customer_id,
            product_id,
            product_name,
            servings,
            pickup_date,
            pickup_time,
            special_requests,
            total_price
        )
    )

    connection.commit()
    order_id = cursor.lastrowid
    connection.close()

    return order_id


def get_cake_orders():
    connection = get_connection()

    orders = connection.execute(
        """
        SELECT
            cake_orders.order_id,
            customers.first_name,
            customers.last_name,
            customers.phone,
            cake_orders.product_name,
            cake_orders.servings,
            cake_orders.pickup_date,
            cake_orders.pickup_time,
            cake_orders.special_requests,
            cake_orders.total_price,
            cake_orders.status
        FROM cake_orders
        JOIN customers
            ON cake_orders.customer_id = customers.customer_id
        ORDER BY cake_orders.pickup_date, cake_orders.pickup_time
        """
    ).fetchall()

    connection.close()
    return orders


def update_order_status(order_id, status):
    connection = get_connection()

    connection.execute(
        """
        UPDATE cake_orders
        SET status = ?
        WHERE order_id = ?
        """,
        (status, order_id)
    )

    connection.commit()
    connection.close()


