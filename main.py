import asyncio
from flask import Flask, render_template, request, redirect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os

from models.Base import Base
from models.Command import Command
from models.Device import Device

load_dotenv()

engine = create_engine(os.environ["connection_string"], echo=True)

app = Flask(__name__)

Base.metadata.create_all(engine)

@app.route("/")
def main_page():
    return render_template("index.html")

@app.route("/device", methods=["GET"])
def list_devices():
    all_devices = []
    with Session(engine) as session:
        statement = select(Device)

        for device in session.scalars(statement):
            all_devices.append(device)

    return render_template("devices.html", devices=all_devices)

@app.route("/device/<int:device_id>", methods=["GET"])
def device_details(device_id):

    print(type(device_id))

    with Session(engine) as session:
        statement = select(Device).where(Device.id == device_id)

        device = session.scalars(statement).one()

    return render_template("device_detail.html", device=device)

@app.route("/device/<int:device_id>/command/add", methods=["GET"])
def show_command_form(device_id):
    return render_template("add_command.html", device_id=device_id)

@app.route("/device/<int:device_id>/command/add", methods=["POST"])
def add_command(device_id):
    command_name = request.form["command_name"]
    pulse_length = request.form["pulse_length"]
    short_length = request.form["short_length"]
    long_length = request.form["long_length"]
    command = request.form["command"]

    pulse_length_int = int(pulse_length)
    short_length_int = int(short_length)
    long_length_int = int(long_length)

    with Session(engine) as session:
        new_command = Command(
            name=command_name,
            pulse_length=pulse_length_int,
            short_length=short_length_int,
            long_length=long_length_int,
            command=command,
            device_id=device_id)
        session.add(new_command)
        session.commit()

    return redirect("/")


@app.route("/device/<int:device_id>/command/<int:command_id>", methods=["GET"])
def edit_command_form(device_id, command_id):
    pass

@app.route("/device/<int:device_id>/command/<int:command_id>", methods=["PUT"])
def edit_command(device_id, command_id):
    command_id = request.form["id"]
    pulse_length = request.form["pulse_length"]
    short_length = request.form["short_length"]
    long_length = request.form["long_length"]
    command = request.form["command"]
    pass

@app.route("/device/<int:device_id>/command/<int:command_id>/send")
def send_command(device_id, command_id):
    pass