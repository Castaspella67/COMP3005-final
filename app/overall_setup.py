
#This is just a shortcut to creating the tables (DDL) + inserting basic info (admin accounts, room info, etc)
import psycopg2
import os

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Database connection
def get_connection():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="fitness_club",
        user="postgres",
        password="password"
    )




if __name__ == "__main__":

    #Find it
    current_dir = os.getcwd()
    parent_dir = os.path.dirname(current_dir)

    #execute it
    for file_path in ["sql/ddl.sql","sql/dml.sql"]:
        dml = os.path.join(parent_dir,file_path)
        with open(dml, "r") as file:
            sql = file.read()
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(sql)

                
