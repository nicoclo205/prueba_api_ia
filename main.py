from fastapi import FastAPI
from openai import OpenAI
from dotenv import load_dotenv
import mysql.connector
import os

load_dotenv()

app = FastAPI()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_db():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )

@app.on_event("startup")
def create_tabel():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversaciones (
            id INT AUTO_INCREMENT PRIMARY KEY,
            pregunta TEXT,
            respuesta TEXT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.commit()
    db.close()

@app.get("/ask")
def ask(text:str):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user", "content":text}]
    )
    result = response.choices[0].message.content

    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO conversaciones (pregunta, respuesta) VALUES (%s, %s)", (text, result))
    db.commit()
    db.close()

    return {"respuesta": result}    


@app.get("/historial")
def historial():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM conversaciones ORDER BY fecha DESC")
    resultado = cursor.fetchall()
    db.close()
    return resultado