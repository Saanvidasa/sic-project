from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///expenses.db")

with engine.connect() as connection:

    # Create table
    connection.execute(text("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            amount REAL,
            category TEXT,
            description TEXT
        );
    """))

    # Insert dummy data
    connection.execute(text("""
        INSERT INTO expenses (date, amount, category, description) VALUES
        ('2026-02-10', 450, 'Food', 'Dinner'),
        ('2026-02-11', 1200, 'Travel', 'Cab'),
        ('2026-02-12', 300, 'Utilities', 'Electricity'),
        ('2026-02-13', 800, 'Food', 'Groceries'),
        ('2026-02-14', 1500, 'Shopping', 'Clothes');
    """))

    connection.commit()

    # 🔥 IMPORTANT: Run SELECT INSIDE the block
    result = connection.execute(text("SELECT * FROM expenses"))
    rows = result.fetchall()
    print(rows)

print("Database and table created successfully!")
