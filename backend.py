import datetime as dt
import uuid
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import Appointment, get_db
from fastapi.responses import HTMLResponse
from fastapi import Query
app = FastAPI()

# =========================
# Pydantic Models
# =========================

class ScheduleAppointmentRequest(BaseModel):
    
    patient_name: str
    patient_phone: str
    appointment_time: dt.datetime
    reason: str


class AppointmentResponse(BaseModel):
    id: str
    clinic_id: str
    patient_name: str
    patient_phone: str
    appointment_time: dt.datetime
    reason: str
    status: str
    created_at: dt.datetime


class CancelAppointmentRequest(BaseModel):
    patient_phone: str
    appointment_time: dt.datetime


class ListAppointmentRequest(BaseModel):
    date: dt.date


# =========================
# Schedule Appointment
# =========================

@app.post("/schedule_appointment/")
def schedule_appointment(request: ScheduleAppointmentRequest, db: Session = Depends(get_db)):

    CLINIC_ID = "9260048d-a073-48d3-bff1-2e50ba3b4056"

    # 🔥 SLOT AVAILABILITY CHECK (NEW CODE ADDED)
    existing = db.query(Appointment).filter(
        Appointment.appointment_time == request.appointment_time,
        Appointment.status == "booked"
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="This slot is already booked. Please choose another time."
        )
    # 🔥 END SLOT CHECK


    new_appointment = Appointment(
        id=str(uuid.uuid4()),
        clinic_id=CLINIC_ID,
        patient_name=request.patient_name,
        patient_phone=request.patient_phone,
        appointment_time=request.appointment_time,
        reason=request.reason,
        status="booked"
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return new_appointment


# =========================
# Cancel Appointment
# =========================

@app.post("/cancel_appointment/")
def cancel_appointment(request: CancelAppointmentRequest, db: Session = Depends(get_db)):

    appointment = db.query(Appointment).filter(
        Appointment.patient_phone == request.patient_phone,
        Appointment.appointment_time == request.appointment_time,
        Appointment.status == "booked"
    ).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="No matching appointment found")

    appointment.status = "cancelled"
    db.commit()

    return {"message": "Appointment cancelled successfully"}


# =========================
# List Appointments by Date
# =========================

@app.post("/list_appointments/")
def list_appointments(request: ListAppointmentRequest, db: Session = Depends(get_db)):

    start_dt = dt.datetime.combine(request.date, dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)

    appointments = db.query(Appointment).filter(
        Appointment.appointment_time >= start_dt,
        Appointment.appointment_time < end_dt,
        Appointment.status == "booked"
    ).all()

    return appointments
# =========================
# Doctor Dashboard
# =========================

@app.get("/dashboard", response_class=HTMLResponse)
def doctor_dashboard(date: dt.date = Query(default=None), db: Session = Depends(get_db)):

    if date is None:
        date = dt.date.today()

    start_dt = dt.datetime.combine(date, dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)

    appointments = db.query(Appointment).filter(
        Appointment.appointment_time >= start_dt,
        Appointment.appointment_time < end_dt,
        Appointment.status == "booked"
    ).order_by(Appointment.appointment_time.asc()).all()

    rows = ""
    for appt in appointments:
        rows += f"""
        <tr>
            <td>{appt.appointment_time.strftime("%H:%M")}</td>
            <td>{appt.patient_name}</td>
            <td>{appt.patient_phone}</td>
            <td>{appt.reason}</td>
        </tr>
        """

    html_content = f"""
    <html>
        <head>
            <title>SmileCare Dashboard</title>
            <style>
                body {{ font-family: Arial; padding: 40px; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                h1 {{ margin-bottom: 20px; }}
            </style>
        </head>
        <body>
            <h1>Appointments for {date}</h1>
            <form method="get">
                <input type="date" name="date" />
                <button type="submit">View</button>
            </form>
            <br/>
            <table>
                <tr>
                    <th>Time</th>
                    <th>Patient</th>
                    <th>Phone</th>
                    <th>Reason</th>
                </tr>
                {rows}
            </table>
        </body>
    </html>
    """

    return HTMLResponse(content=html_content)

# =========================
# Run Local Server
# =========================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend:app", host="127.0.0.1", port=8001, reload=True)