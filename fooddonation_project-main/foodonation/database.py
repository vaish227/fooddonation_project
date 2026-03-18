import mysql.connector

def get_db():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="mysql@2006",
        database="fooddonation"
    )
    return conn


def create_tables():
    conn = get_db()
    cursor = conn.cursor()

    with open("schema.sql", "r") as f:
        sql_commands = f.read().split(";")

    for command in sql_commands:
        if command.strip():
            cursor.execute(command)

    conn.commit()
    cursor.close()
    conn.close()