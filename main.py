import asyncio
from flask import Flask, render_template, request
from sqlalchemy.ext.asyncio import create_async_engine
from dotenv import load_dotenv
import os

from models.Base import Base
from models.Device import Device

load_dotenv()

engine = create_async_engine(os.environ["connection_string"], echo=True)

app = Flask(__name__)

async def init_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(init_tables())

@app.route("/")
def main_page():
    return render_template("index.html")

@app.route("/device", methods=["POST"])
def add_device():
    device_name = request.form["device_name"]
    pulse_length = request.form["pulse_length"]
    short_length = request.form["short_length"]
    long_length = request.form["long_length"]
    command = request.form["command"]

    pulse_length_int = int(pulse_length)
    short_length_int = int(short_length)
    long_length_int = int(long_length)
    command_arr = [a == "t" for a in command]

    new_device = Device(device_name, pulse_length_int, short_length_int, long_length_int, command_arr)

    
    pass

@app.route("/device", methods=["PUT"])
def edit_device():
    device_id = request.form["id"]
    pulse_length = request.form["pulse_length"]
    short_length = request.form["short_length"]
    long_length = request.form["long_length"]
    command = request.form["command"]
    pass

@app.route("/send_command/<int:device_id>")
def send_command(device_id: int):
    pass