import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("agriculture.db")

def connect():
    con=sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS crops (id INTEGER PRIMARY KEY, name TEXT NOT NULL, planted TEXT, notes TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS detections (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, crop TEXT, prediction TEXT, confidence REAL)")
    return con

def init_db():
    with connect() as con: pass

def add_crop(name, planted, notes):
    with connect() as con: con.execute("INSERT INTO crops(name,planted,notes) VALUES(?,?,?)",(name,planted,notes))

def list_crops():
    with connect() as con: return con.execute("SELECT id,name,planted,notes FROM crops ORDER BY id DESC").fetchall()

def save_detection(crop, prediction, confidence):
    with connect() as con: con.execute("INSERT INTO detections(crop,prediction,confidence) VALUES(?,?,?)",(crop,prediction,confidence))

def delete_detection(record_id):
    with connect() as con: con.execute("DELETE FROM detections WHERE id=?",(record_id,))

def delete_crop(record_id):
    with connect() as con: con.execute("DELETE FROM crops WHERE id=?",(record_id,))

def detections():
    with connect() as con: return con.execute("SELECT id,created,crop,prediction,confidence FROM detections ORDER BY id DESC").fetchall()
