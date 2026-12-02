from flask import Flask, render_template, request, redirect
from sqlalchemy import create_engine, select, update, delete
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os
import serial

from models.Base import Base
from models.Command import Command
from models.Device import Device

load_dotenv()

engine = create_engine(os.environ["connection_string"], echo=True)

arduino_serial = serial.Serial(os.environ["port"])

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


@app.route("/device/add", methods=["GET"])
def show_device_form():
    return render_template("add_device.html")


@app.route("/device/add", methods=["POST"])
def add_device():
    device_name = request.form["device_name"]

    with Session(engine) as session:
        new_device = Device(
            name=device_name
        )
        session.add(new_device)
        session.commit()

    return redirect("/device")


@app.route("/device/<int:device_id>", methods=["GET"])
def device_details(device_id: int):

    with Session(engine) as session:
        statement = select(Device).where(Device.id == device_id)

        device = session.scalars(statement).one()

    return render_template("device_detail.html", device=device)


@app.route("/device/<int:device_id>/edit", methods=["GET"])
def edit_device_form(device_id: int):
    with Session(engine) as session:
        statement = select(Device).where(Device.id == device_id)

        device = session.scalars(statement).one()

    return render_template("edit_device.html", device=device)


@app.route("/device/<int:device_id>/edit", methods=["POST"])
def edit_device(device_id: int):
    device_name = request.form["device_name"]
    with Session(engine) as session:
        statement = (
            update(Device)
            .where(Device.id == device_id)
            .values(name=device_name))
        session.execute(statement)
        session.commit()
    return redirect(f"/device/{device_id}")


@app.route("/device/<int:device_id>/delete", methods=["GET"])
def delete_device_form(device_id: int):
    with Session(engine) as session:
        statement = select(Device).where(Device.id == device_id)

        device = session.scalars(statement).one()
    return render_template("delete_device.html", device=device)


@app.route("/device/<int:device_id>/delete", methods=["POST"])
def delete_device(device_id: int):
    with Session(engine) as session:
        statement = delete(Device).where(Device.id == device_id)
        session.execute(statement)
        session.commit()
    return redirect("/device")


@app.route("/device/<int:device_id>/command/add", methods=["GET"])
def show_command_form(device_id: int):
    return render_template("add_command.html", device_id=device_id)


@app.route("/device/<int:device_id>/command/add", methods=["POST"])
def add_command(device_id: int):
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

    return redirect(f"/device/{device_id}")


@app.route("/device/<int:device_id>/command/<int:command_id>", methods=["GET"])
def edit_command_form(device_id: int, command_id: int):
    with Session(engine) as session:
        statement = (
            select(Command)
            .where(
                Command.id == command_id
                and Command.device_id == device_id))

        command = session.scalars(statement).one()
    return render_template(
        "edit_command.html",
        device_id=device_id, command=command)


@app.route(
    "/device/<int:device_id>/command/<int:command_id>/update",
    methods=["POST"])
def edit_command(device_id: int, command_id: int):
    command_name = request.form["command_name"]
    pulse_length = request.form["pulse_length"]
    short_length = request.form["short_length"]
    long_length = request.form["long_length"]
    command_string = request.form["command"]

    with Session(engine) as session:
        statement = (
            update(Command)
            .where(
                Command.id == command_id
                and Command.device_id == device_id)
            .values(
                name=command_name,
                pulse_length=int(pulse_length),
                short_length=int(short_length),
                long_length=int(long_length),
                command=command_string))

        session.execute(statement)
        session.commit()

    return redirect(f"/device/{device_id}")


@app.route(
    "/device/<int:device_id>/command/<int:command_id>/delete",
    methods=["GET"])
def delete_command_form(device_id: int, command_id: int):
    with Session(engine) as session:
        statement = (
            select(Command)
            .join(Command.device)
            .where(
                Command.id == command_id
                and Command.device_id == device_id))

        command = session.scalars(statement).one()

    return render_template("delete_command.html", command=command)


@app.route(
    "/device/<int:device_id>/command/<int:command_id>/delete",
    methods=["POST"])
def delete_command(device_id: int, command_id: int):
    with Session(engine) as session:
        statement = (
            delete(Command)
            .where(
                Command.id == command_id
                and Command.device_id == device_id))
        session.execute(statement)
        session.commit()

    return redirect(f"/device/{device_id}")


@app.route("/device/<int:device_id>/command/<int:command_id>/send")
def send_command(device_id: int, command_id: int):
    with Session(engine) as session:
        statement = (
            select(Command)
            .where(
                Command.id == command_id
                and Command.device_id == device_id))

        command = session.scalars(statement).one()

    cmd = (f"P{command.pulse_length}"
           "S{command.short_length}"
           "L{command.long_length}"
           "C{len(command.command)}"
           "{command.command}\n")

    print("sending command")
    print(cmd)

    arduino_serial.write(cmd.encode("utf-8"))

    return "command sent"
