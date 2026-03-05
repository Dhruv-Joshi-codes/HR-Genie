import pymysql
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


def create_database():
    try:
        connection = pymysql.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
    )
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS human_resources CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.close()
        connection.close()
        print("Database 'human_resources' created or already exists.")
    except pymysql.Error as e:
        raise Exception(f"Failed to create database: {str(e)}")



engine = create_engine(DATABASE_URL)

try:
    create_database()
except Exception as e:
    print(f"Error during database creation: {str(e)}")
    raise


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
