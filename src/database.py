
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
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

def initialize_database():

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection()
    cursor = connection.cursor()

    # Products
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

    product_columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(products)"
        ).fetchall()
    ]

    if "preorder_available" not in product_columns:
        cursor.execute("""
            ALTER TABLE products
            ADD COLUMN preorder_available INTEGER NOT NULL DEFAULT 0
        """)

    if "counter_available" not in product_columns:
        cursor.execute("""
            ALTER TABLE products
            ADD COLUMN counter_available INTEGER NOT NULL DEFAULT 1
        """)

    # Cake size options
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_size_options (
            option_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            servings INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (product_id)
                REFERENCES products(product_id),
            UNIQUE(product_id, servings)
        )
    """)

    # Product sales options
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_variants (
            variant_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            sales_channel TEXT NOT NULL,
            option_name TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            unit_label TEXT NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (product_id)
                REFERENCES products(product_id),
            UNIQUE(product_id, sales_channel, option_name)
        )
    """)

    # Migrate existing cake sizes to product variants
    cursor.execute("""
        INSERT OR IGNORE INTO product_variants (
            product_id,
            sales_channel,
            option_name,
            quantity,
            unit_label,
            price
        )
        SELECT
            product_id,
            'preorder',
            CAST(servings AS TEXT) || ' henkilöä',
            servings,
            'henkilöä',
            price
        FROM product_size_options
    """)

    # Customers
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

    # Old cake orders table is retained for migration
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

    # New order header
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            pickup_date TEXT NOT NULL,
            pickup_time TEXT NOT NULL,
            special_requests TEXT,
            status TEXT NOT NULL DEFAULT 'Odottaa vahvistusta',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    # Products belonging to an order
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            servings INTEGER,
            quantity INTEGER NOT NULL DEFAULT 1,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES customer_orders(order_id),
            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    # Add product option column if it does not exist
    order_item_columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(order_items)"
        ).fetchall()
    ]

    if "product_option" not in order_item_columns:
        cursor.execute("""
            ALTER TABLE order_items
            ADD COLUMN product_option TEXT
        """)

    # Migration tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            migration_name TEXT PRIMARY KEY
        )
    """)

    # Migrate existing cake orders only once
    migration = cursor.execute(
        """
        SELECT migration_name
        FROM schema_migrations
        WHERE migration_name = 'multi_product_orders'
        """
    ).fetchone()

    if not migration:

        old_orders = cursor.execute(
            "SELECT * FROM cake_orders ORDER BY order_id"
        ).fetchall()

        for order in old_orders:

            (
                order_id,
                customer_id,
                product_id,
                product_name,
                servings,
                pickup_date,
                pickup_time,
                special_requests,
                total_price,
                status,
                created_at
            ) = order

            cursor.execute("""
                INSERT OR IGNORE INTO customer_orders (
                    order_id,
                    customer_id,
                    pickup_date,
                    pickup_time,
                    special_requests,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                customer_id,
                pickup_date,
                pickup_time,
                special_requests,
                status,
                created_at
            ))

            cursor.execute("""
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    product_name,
                    servings,
                    quantity,
                    unit_price,
                    line_total
                )
                VALUES (?, ?, ?, ?, 1, ?, ?)
            """, (
                order_id,
                product_id,
                product_name,
                servings,
                total_price,
                total_price
            ))

        cursor.execute("""
            INSERT INTO schema_migrations (migration_name)
            VALUES ('multi_product_orders')
        """)

    # Enable preorder for food products, not drinks
    cursor.execute("""
        UPDATE products
        SET preorder_available = 1
        WHERE category IN (
            'Kakut',
            'Suolaiset',
            'Makeat leivonnaiset',
            'Pienet leivonnaiset'
        )
    """)

    connection.commit()
    connection.close()


# --------------------------------------------------
# DEMO DATA
# --------------------------------------------------

def seed_products():

    demo_products = [
        ("Korvapuusti", "Makeat leivonnaiset",
         "Perinteinen kanelinen korvapuusti", 4.20, 1.10, 1),

        ("Appelsiini-suklaakakku", "Kakut",
         "Suklaakakku appelsiinin vivahteella", 42.00, 16.00, 1),

        ("Porkkanakakku", "Kakut",
         "Mehevä porkkanakakku tuorejuustokuorrutteella", 39.00, 14.00, 1),

        ("Tomaatti-mozzarella bagel", "Suolaiset",
         "Bagel tomaatilla ja mozzarellalla", 7.20, 2.60, 1),

        ("Kinkkupiiras", "Suolaiset",
         "Suolainen kinkku-juustopiiras", 5.80, 1.90, 1),

        ("Kinuski-jäälatte", "Juomat",
         "Kylmä latte kinuskisiirapilla", 5.90, 1.50, 1),

        ("Cappuccino", "Juomat",
         "Klassinen cappuccino maitovaahdolla", 4.50, 0.90, 1),

        ("Vadelma-suklaaleivos", "Pienet leivonnaiset",
         "Suklainen leivos vadelmatäytteellä", 5.20, 1.60, 1)
    ]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")

    if cursor.fetchone()[0] == 0:

        cursor.executemany("""
            INSERT INTO products (
                name, category, description,
                price, production_cost, available
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, demo_products)

    cake_sizes = [
        ("Appelsiini-suklaakakku", 10, 42.00),
        ("Appelsiini-suklaakakku", 15, 58.00),
        ("Appelsiini-suklaakakku", 20, 74.00),
        ("Porkkanakakku", 10, 39.00),
        ("Porkkanakakku", 15, 55.00),
        ("Porkkanakakku", 20, 70.00),
    ]

    for cake_name, servings, price in cake_sizes:

        cursor.execute("""
            INSERT OR IGNORE INTO product_size_options (
                product_id, servings, price
            )
            SELECT product_id, ?, ?
            FROM products
            WHERE name = ?
        """, (servings, price, cake_name))

    connection.commit()
    connection.close()

# --------------------------------------------------
# PRODUCT VARIANT FUNCTIONS
# --------------------------------------------------

def get_product_variants(product_id, sales_channel=None):

    connection = get_connection()

    if sales_channel:
        variants = connection.execute("""
            SELECT
                variant_id,
                option_name,
                quantity,
                unit_label,
                price
            FROM product_variants
            WHERE product_id = ?
            AND sales_channel = ?
            ORDER BY quantity
        """, (product_id, sales_channel)).fetchall()

    else:
        variants = connection.execute("""
            SELECT
                variant_id,
                sales_channel,
                option_name,
                quantity,
                unit_label,
                price
            FROM product_variants
            WHERE product_id = ?
            ORDER BY sales_channel, quantity
        """, (product_id,)).fetchall()

    connection.close()

    return variants


def save_product_variants(product_id, sales_channel, variants):

    connection = get_connection()

    connection.execute("""
        DELETE FROM product_variants
        WHERE product_id = ?
        AND sales_channel = ?
    """, (product_id, sales_channel))

    for variant in variants:

        connection.execute("""
            INSERT INTO product_variants (
                product_id,
                sales_channel,
                option_name,
                quantity,
                unit_label,
                price
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            product_id,
            sales_channel,
            variant["option_name"],
            variant["quantity"],
            variant["unit_label"],
            variant["price"]
        ))

    connection.commit()
    connection.close()

def delete_product_variant(variant_id):

    connection = get_connection()

    connection.execute("""
        DELETE FROM product_variants
        WHERE variant_id = ?
    """, (variant_id,))

    connection.commit()
    connection.close()
    

# --------------------------------------------------
# PRODUCT FUNCTIONS
# --------------------------------------------------

def add_product(
    name,
    category,
    description,
    price,
    production_cost,
    counter_available,
    preorder_available
):
    connection = get_connection()

    existing = connection.execute("""
        SELECT product_id FROM products
        WHERE LOWER(TRIM(name)) = LOWER(TRIM(?))
    """, (name,)).fetchone()

    if existing:
        connection.close()
        return False

    cursor = connection.execute("""
        INSERT INTO products (
            name,
            category,
            description,
            price,
            production_cost,
            available,
            counter_available,
            preorder_available
        )
        VALUES (?, ?, ?, ?, ?, 1, ?, ?)
    """, (
        name.strip(),
        category,
        description,
        price,
        production_cost,
        counter_available,
        preorder_available
    ))

    connection.commit()
    connection.close()

    return True


def update_product(
    product_id,
    name,
    category,
    description,
    price,
    production_cost,
    available,
    counter_available,
    preorder_available
):
    connection = get_connection()

    connection.execute("""
        UPDATE products
        SET
            name = ?,
            category = ?,
            description = ?,
            price = ?,
            production_cost = ?,
            available = ?,
            counter_available = ?,
            preorder_available = ?
        WHERE product_id = ?
    """, (
        name,
        category,
        description,
        price,
        production_cost,
        available,
        counter_available,
        preorder_available,
        product_id
    ))

    connection.commit()
    connection.close()


# --------------------------------------------------
# CUSTOMER FUNCTIONS
# --------------------------------------------------

def add_customer(first_name, last_name, phone, email=""):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO customers (
            first_name, last_name, phone, email
        )
        VALUES (?, ?, ?, ?)
    """, (
        first_name.strip(),
        last_name.strip(),
        phone.strip(),
        email.strip()
    ))

    connection.commit()
    customer_id = cursor.lastrowid
    connection.close()

    return customer_id


def get_customers():

    connection = get_connection()

    customers = connection.execute("""
        SELECT *
        FROM customers
        ORDER BY last_name, first_name
    """).fetchall()

    connection.close()

    return customers


# --------------------------------------------------
# MULTI-PRODUCT ORDER FUNCTIONS
# --------------------------------------------------

def add_customer_order(
    customer_id,
    items,
    pickup_date,
    pickup_time,
    special_requests=""
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO customer_orders (
            customer_id,
            pickup_date,
            pickup_time,
            special_requests
        )
        VALUES (?, ?, ?, ?)
    """, (
        customer_id,
        pickup_date,
        pickup_time,
        special_requests
    ))

    order_id = cursor.lastrowid

    for item in items:

        cursor.execute("""
            INSERT INTO order_items (
                order_id,
                product_id,
                product_name,
                product_option,
                servings,
                quantity,
                unit_price,
                line_total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            item["product_id"],
            item["product_name"],
            item.get("product_option"),
            item.get("servings"),
            item["quantity"],
            item["unit_price"],
            item["line_total"]
        ))

    connection.commit()
    connection.close()

    return order_id



def get_cake_orders():

    connection = get_connection()

    orders = connection.execute("""
        SELECT
            customer_orders.order_id,
            customers.first_name,
            customers.last_name,
            customers.phone,
            GROUP_CONCAT(
                order_items.product_name ||
                CASE
                    WHEN order_items.quantity > 1
                    THEN ' × ' || order_items.quantity
                    ELSE ''
                END,
                ', '
            ),
            MAX(order_items.servings),
            customer_orders.pickup_date,
            customer_orders.pickup_time,
            customer_orders.special_requests,
            SUM(order_items.line_total),
            customer_orders.status
        FROM customer_orders
        JOIN customers
            ON customer_orders.customer_id = customers.customer_id
        JOIN order_items
            ON customer_orders.order_id = order_items.order_id
        GROUP BY customer_orders.order_id
        ORDER BY
            customer_orders.pickup_date,
            customer_orders.pickup_time
    """).fetchall()

    connection.close()

    return orders



def update_order_status(order_id, status):

    connection = get_connection()

    connection.execute("""
        UPDATE customer_orders
        SET status = ?
        WHERE order_id = ?
    """, (status, order_id))

    connection.commit()
    connection.close()
