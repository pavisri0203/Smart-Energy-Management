
import os
import mysql.connector


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv("MYSQL_PASSWORD"),
            database="polar_energy_db"
        )
        return connection

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        return None


def save_energy_reading(data):
    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO energy_readings (
                temperature,
                energy_consumption,
                solar_generation,
                wind_generation,
                battery_level,
                fuel_level
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            data["temperature"],
            data["energy_consumption"],
            data["solar_generation"],
            data["wind_generation"],
            data["battery_level"],
            data["fuel_level"]
        )

        cursor.execute(query, values)
        connection.commit()

        return True

    except (mysql.connector.Error, KeyError, TypeError) as error:
        print("Saving energy reading failed:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_latest_energy_reading():
    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM energy_readings
            ORDER BY recorded_at DESC, id DESC
            LIMIT 1
        """)

        return cursor.fetchone()

    except mysql.connector.Error as error:
        print("Fetching energy reading failed:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_historical_energy_readings(limit=1000):

    try:
        limit = int(limit)

        if limit < 1:
            limit = 1

        limit = min(limit, 5000)

    except (TypeError, ValueError):
        limit = 1000

    connection = get_db_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                temperature,
                energy_consumption,
                solar_generation,
                wind_generation,
                battery_level,
                fuel_level,
                recorded_at
            FROM energy_readings
            ORDER BY recorded_at ASC, id ASC
            LIMIT %s
        """, (limit,))

        return cursor.fetchall()

    except mysql.connector.Error as error:
        print("Fetching historical readings failed:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()
