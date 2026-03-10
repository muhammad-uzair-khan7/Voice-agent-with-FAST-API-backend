from database import init_db, Appointment, get_db
import datetime as dt
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from pydantic import BaseModel

init_db()

class AppointmentCreate(BaseModel):
    client_name: str
    reason: str | None = None
    booking_time: dt.datetime

class AppointmentCreateResponse(BaseModel):
    id: int
    client_name: str
    reason: str | None = None
    booking_time: dt.datetime
    cancelled: bool
    created_at : dt.datetime

class AppointmentCancelRequest(BaseModel):
    client_name: str
    booking_date: dt.datetime

class AppointmentCancel(BaseModel):
    cancelled_count : int

class AppointmentUpdate(BaseModel):
    client_name : str | None = None
    reason : str | None = None
    booking_time:dt.datetime

class ListAppointments(BaseModel):
    client_name: str
    reason: str | None = None
    booking_time: dt.datetime
    
app = FastAPI()

#New appointment
@app.post("/create_appointment/")
def create_appointment(appointment: AppointmentCreate, db:Session = Depends(get_db)):
    new_appointment = Appointment(
        client_name = appointment.client_name,
        reason = appointment.reason,
        booking_time = appointment.booking_time
    )
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    new_appointment_response = AppointmentCreateResponse(
        id = new_appointment.id,
        client_name = new_appointment.client_name,
        reason = new_appointment.reason,
        booking_time = new_appointment.booking_time,
        cancelled = new_appointment.cancelled,
        created_at = new_appointment.created_at
    )
    return new_appointment_response

#Cancel appointment
@app.post("/cancel_appointment/")
def cancel_appointment(cancel_request: AppointmentCancelRequest, db:Session = Depends(get_db)):
    startdt = dt.datetime.combine(cancel_request.booking_date, dt.time.min)
    end_dt = startdt + dt.timedelta(days=1)
    result = db.execute(
        select(Appointment)
        .where (Appointment.client_name == cancel_request.client_name)
        .where(Appointment.booking_time >= startdt)
        .where(Appointment.booking_time < end_dt)
        .where(Appointment.cancelled == False)
    )
    appointment_to_cancel = result.scalars().first()
    if not appointment_to_cancel:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    for appointment in appointment_to_cancel:
        appointment.cancelled = True
    
    db.commit()
    return AppointmentCancel(cancel_request = len(appointment_to_cancel))


# List appointments
@app.post("/list_appointments/")
def update_appointment(update_request: AppointmentUpdate, db:Session = Depends(get_db)):
    startdt = dt.datetime.combine(update_request.booking_time, dt.time.min)
    end_dt = startdt + dt.timedelta(days=1)
    result = db.execute(
        select(Appointment)
        .where(Appointment.client_name == update_request.client_name)
        .where(Appointment.booking_time >= startdt)
        .where(Appointment.booking_time < end_dt)
        .where(Appointment.cancelled == False)
    )
    appointment_to_update = result.scalars().first()
    
    if not appointment_to_update:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if update_request.booking_time is not None:
        appointment_to_update.booking_time = update_request.booking_time

    db.commit()
    return {"message" : "Appointment updated successfully", "new_time": appointment_to_update.booking_time}

    
import uvicorn
if __name__ == "__main__":
    uvicorn.run("backend:app", host="127.0.0.1", port=4444, reload=True)