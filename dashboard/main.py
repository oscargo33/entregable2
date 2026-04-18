from fastapi import FastAPI, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import json
import os
import random
import math
from collections import defaultdict
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta
from typing import Optional

app = FastAPI()

def get_allowed_origins():
    raw = os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://127.0.0.1:8080,http://localhost:8080,http://127.0.0.1:5173,http://localhost:5173"
    )
    origins = [o.strip() for o in raw.split(",") if o.strip()]
    return origins or ["http://127.0.0.1:8080", "http://localhost:8080"]

ALLOWED_ORIGINS = get_allowed_origins()
HAS_WILDCARD_ORIGIN = "*" in ALLOWED_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=not HAS_WILDCARD_ORIGIN,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'gyrkin_dynamics.db')}"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Machine(Base):
    __tablename__ = "machines"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    type = Column(String)
    oee = Column(Float)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)

class Material(Base):
    __tablename__ = "materials"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    type = Column(String)
    unit = Column(String, default="kg")
    cost_per_unit = Column(Float, default=0)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True)
    customer = Column(String)
    machine_id = Column(Integer, ForeignKey("machines.id"))
    material_id = Column(Integer, ForeignKey("materials.id"))
    quantity = Column(Float)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class ProductionRecord(Base):
    __tablename__ = "production_records"
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id"))
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    date = Column(DateTime, default=datetime.utcnow)
    oee = Column(Float)
    pieces_produced = Column(Integer)
    pieces_rejected = Column(Integer)
    waste_kg = Column(Float)
    operating_hours = Column(Float)

class Piece(Base):
    __tablename__ = "pieces"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String)
    material_needed_kg = Column(Float)
    complexity = Column(String, default="media")
    created_at = Column(DateTime, default=datetime.utcnow)

class OrderPiece(Base):
    __tablename__ = "order_pieces"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    piece_id = Column(Integer, ForeignKey("pieces.id"))
    quantity = Column(Integer, default=1)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

class MockupTest(Base):
    __tablename__ = "mockup_tests"
    id = Column(Integer, primary_key=True, index=True)
    order_piece_id = Column(Integer, ForeignKey("order_pieces.id"))
    mockup_number = Column(Integer)
    mockup_type = Column(String)
    test_result = Column(String, default="pending")
    observations = Column(String, nullable=True)
    tested_at = Column(DateTime, nullable=True)
    tester_name = Column(String, nullable=True)

class ProductionAllocation(Base):
    __tablename__ = "production_allocations"
    id = Column(Integer, primary_key=True, index=True)
    order_piece_id = Column(Integer, ForeignKey("order_pieces.id"))
    machine_id = Column(Integer, ForeignKey("machines.id"))
    material_id = Column(Integer, ForeignKey("materials.id"))
    material_allocated_kg = Column(Float)
    waste_kg = Column(Float)
    status = Column(String, default="asignado")
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

Base.metadata.create_all(bind=engine)

MATERIALS_DATA = {
    "CNC": [
        {"name": "Aluminio 6061", "type": "CNC", "unit": "kg", "cost_per_unit": 220.0},
        {"name": "Madera MDF", "type": "CNC", "unit": "kg", "cost_per_unit": 25.0},
        {"name": "Madera Solida", "type": "CNC", "unit": "kg", "cost_per_unit": 45.0},
        {"name": "Acrilico", "type": "CNC", "unit": "kg", "cost_per_unit": 180.0},
    ],
    "3D": [
        {"name": "PLA", "type": "3D", "unit": "kg", "cost_per_unit": 400.0},
        {"name": "PETG", "type": "3D", "unit": "kg", "cost_per_unit": 500.0},
        {"name": "ABS", "type": "3D", "unit": "kg", "cost_per_unit": 420.0},
        {"name": "TPU", "type": "3D", "unit": "kg", "cost_per_unit": 600.0},
    ]
}

MACHINES_DATA = {
    "CNC": [
        {"name": "CNC-01", "oee": 88},
        {"name": "CNC-02", "oee": 72},
        {"name": "CNC-03", "oee": 85},
        {"name": "CNC-04", "oee": 90},
    ],
    "3D": [
        {"name": "3D-01", "oee": 95},
        {"name": "3D-02", "oee": 91},
        {"name": "3D-03", "oee": 88},
        {"name": "3D-04", "oee": 93},
        {"name": "3D-05", "oee": 89},
        {"name": "3D-06", "oee": 94},
        {"name": "3D-07", "oee": 87},
        {"name": "3D-08", "oee": 92},
    ]
}

def generate_realistic_oee(base_oee, day_of_week, month_trend, maintenance_flag=False):
    week_factor = math.sin(day_of_week * 0.9) * 2
    monthly_factor = month_trend * 1.5
    noise = random.gauss(0, 3)
    if maintenance_flag:
        return max(60, min(95, base_oee - 15 + noise))
    return max(65, min(98, base_oee + week_factor + monthly_factor + noise))

def get_workdays_in_range(start_date: datetime, end_date: datetime):
    total_days = (end_date - start_date).days + 1
    return [
        start_date + timedelta(days=offset)
        for offset in range(total_days)
        if (start_date + timedelta(days=offset)).weekday() != 6
    ]

def ensure_completed_orders_have_completion_date(session):
    completed_orders = session.query(Order).filter(
        Order.status == "completed",
        Order.completed_at.is_(None)
    ).all()

    for order in completed_orders:
        base_date = order.created_at or datetime.utcnow()
        order.completed_at = base_date + timedelta(days=1)

    if completed_orders:
        session.commit()

def seed_data():
    session = SessionLocal()
    
    if session.query(Machine).count() == 0:
        all_machines = []
        for m_list in [MACHINES_DATA["CNC"], MACHINES_DATA["3D"]]:
            for m in m_list:
                machine = Machine(name=m["name"], type="CNC" if m["name"].startswith("CNC") else "3D", oee=m["oee"])
                all_machines.append(machine)
        session.add_all(all_machines)
    
    if session.query(Material).count() == 0:
        all_materials = []
        for mtype, mats in MATERIALS_DATA.items():
            for mat in mats:
                material = Material(name=mat["name"], type=mtype, unit=mat["unit"], cost_per_unit=mat["cost_per_unit"])
                all_materials.append(material)
        session.add_all(all_materials)
    
    session.commit()
    
    machines = {m.name: m for m in session.query(Machine).all()}
    materials = {m.name: m for m in session.query(Material).all()}
    cnc_machines = [m for m in machines.values() if m.type == "CNC"]
    printer_machines = [m for m in machines.values() if m.type == "3D"]
    workdays_q1_2026 = get_workdays_in_range(datetime(2026, 1, 1), datetime(2026, 3, 31))
    
    if session.query(Order).count() == 0:
        customers = ["AutoParts SA", "TechForge Inc", "DesignLab MX", "Industrial Pro", "CraftWorks", "ProtoMax", "MetalArt", "BuildTech", "InnovateQro", "FabricaDigital"]
        
        for i in range(200):
            machine_type = random.choice(["CNC", "3D"])
            machine = random.choice(cnc_machines) if machine_type == "CNC" else random.choice(printer_machines)
            
            if machine_type == "CNC":
                mat = random.choice([materials["Aluminio 6061"], materials["Madera MDF"], materials["Madera Solida"], materials["Acrilico"]])
            else:
                mat = random.choice([materials["PLA"], materials["PETG"], materials["ABS"], materials["TPU"]])
            
            order_status = random.choice(["completed", "in_progress", "pending"])
            order_created_at = random.choice(workdays_q1_2026)
            order_completed_at = order_created_at + timedelta(days=random.randint(1, 7)) if order_status == "completed" else None

            order = Order(
                order_number=f"ORD-2026-{i+1:04d}",
                customer=random.choice(customers),
                machine_id=machine.id,
                material_id=mat.id,
                quantity=random.uniform(1, 50),
                status=order_status,
                created_at=order_created_at,
                completed_at=order_completed_at
            )
            session.add(order)
        
        session.commit()
    
    if session.query(ProductionRecord).count() == 0:
        cnc_base_oee = {m.name: m.oee for m in machines.values() if m.type == "CNC"}
        printer_base_oee = {m.name: m.oee for m in machines.values() if m.type == "3D"}
        
        workdays_q1_2026 = get_workdays_in_range(datetime(2026, 1, 1), datetime(2026, 3, 31))
        
        waste_rates = {
            "Aluminio 6061": 0.025, "Madera MDF": 0.08, "Madera Solida": 0.06, "Acrilico": 0.04,
            "PLA": 0.015, "PETG": 0.02, "ABS": 0.03, "TPU": 0.025
        }
        
        for current_date in workdays_q1_2026:
            day_of_week = current_date.weekday()
            month = current_date.month
            month_trend = (month - 1) * 0.3
            
            maintenance_day_cnc = random.random() < 0.05
            maintenance_day_3d = random.random() < 0.03
            
            for machine in machines.values():
                if machine.type == "CNC":
                    base_oee = cnc_base_oee[machine.name]
                    oee = generate_realistic_oee(base_oee, day_of_week, month_trend, maintenance_day_cnc)
                else:
                    base_oee = printer_base_oee[machine.name]
                    oee = generate_realistic_oee(base_oee, day_of_week, month_trend, maintenance_day_3d)
                
                base_capacity = 50 if machine.type == "3D" else 30
                pieces = int(base_capacity * (oee / 100) * random.uniform(0.85, 1.15))
                pieces = max(5, pieces)
                
                rejected = int(pieces * random.uniform(0.01, 0.08))
                waste_rate = random.uniform(0.015, 0.05)
                waste = round(pieces * waste_rate, 2)
                
                orders_today = session.query(Order).filter(
                    Order.machine_id == machine.id,
                    Order.created_at <= current_date,
                    Order.created_at >= current_date - timedelta(days=7)
                ).first()
                
                session.add(ProductionRecord(
                    machine_id=machine.id,
                    order_id=orders_today.id if orders_today else None,
                    date=current_date,
                    oee=round(oee, 1),
                    pieces_produced=pieces,
                    pieces_rejected=rejected,
                    waste_kg=waste,
                    operating_hours=round(random.uniform(6, 16), 1)
                ))
        
        session.commit()

    ensure_completed_orders_have_completion_date(session)
    
    session.close()

def should_auto_seed_data():
    return os.getenv("AUTO_SEED", "0").strip().lower() in {"1", "true", "yes", "on"}

def maybe_seed_database():
    if should_auto_seed_data():
        seed_data()
        seed_production_data()

def enforce_data_consistency():
    session = SessionLocal()
    ensure_completed_orders_have_completion_date(session)
    session.close()

def seed_production_data():
    session = SessionLocal()
    
    if session.query(Piece).count() == 0:
        pieces_data = [
            {"name": "Soporte Motor", "description": "Soporte para motor eléctrico", "material_needed_kg": 2.5, "complexity": "alta"},
            {"name": "Bracket PCB", "description": "Bracket para tarjetaPCB", "material_needed_kg": 0.3, "complexity": "baja"},
            {"name": "Carcasa Protectora", "description": "Carcasa de protección", "material_needed_kg": 4.0, "complexity": "alta"},
            {"name": "Engranaje Small", "description": "Engranaje pequeño", "material_needed_kg": 0.8, "complexity": "media"},
            {"name": "Engranaje Large", "description": "Engranaje grande", "material_needed_kg": 3.2, "complexity": "media"},
            {"name": "Placa Base", "description": "Placa base estructural", "material_needed_kg": 5.5, "complexity": "baja"},
            {"name": "Tornillo Especial", "description": "Tornillo de precisión", "material_needed_kg": 0.1, "complexity": "alta"},
            {"name": "Eje Rotativo", "description": "Eje para rotación", "material_needed_kg": 1.8, "complexity": "media"},
            {"name": "Conector parts", "description": "Conector para cables", "material_needed_kg": 0.4, "complexity": "baja"},
            {"name": "Cubierta Final", "description": "Cubierta de terminado", "material_needed_kg": 2.0, "complexity": "media"},
            {"name": "Base Montaje", "description": "Base paramontaje", "material_needed_kg": 3.0, "complexity": "baja"},
            {"name": "Pin Locator", "description": "Pin localizador", "material_needed_kg": 0.2, "complexity": "alta"},
            {"name": "Rodamiento Case", "description": "Caja para rodamiento", "material_needed_kg": 1.5, "complexity": "media"},
            {"name": "Switch Mount", "description": "Montaje para switch", "material_needed_kg": 0.5, "complexity": "baja"},
            {"name": "Heat Sink", "description": "Disipador de calor", "material_needed_kg": 2.8, "complexity": "alta"},
        ]
        for p in pieces_data:
            session.add(Piece(**p))
        session.commit()
    
    pieces = session.query(Piece).all()
    materials = {m.name: m for m in session.query(Material).all()}
    machines = {m.name: m for m in session.query(Machine).all()}
    orders = session.query(Order).filter(Order.created_at >= datetime(2026, 1, 1), Order.created_at <= datetime(2026, 3, 31)).all()
    
    if session.query(OrderPiece).count() == 0 and orders:
        for order in orders:
            num_pieces = random.randint(1, 4)
            selected_pieces = random.sample(pieces, min(num_pieces, len(pieces)))
            
            for piece in selected_pieces:
                qty = random.randint(1, 5)
                order_piece = OrderPiece(
                    order_id=order.id,
                    piece_id=piece.id,
                    quantity=qty,
                    status=random.choice(["completed", "in_progress", "pending"]),
                    created_at=order.created_at + timedelta(hours=random.randint(1, 48))
                )
                session.add(order_piece)
        
        session.commit()
    
    order_pieces = session.query(OrderPiece).all()
    
    if session.query(MockupTest).count() == 0 and order_pieces:
        for op in order_pieces:
            for mockup_num in [1, 2]:
                mockup_type = "materiales" if mockup_num == 1 else "tolerancias"
                test_result = random.choice(["aprobado", "aprobado", "aprobado", "rechazado", "pendiente"])
                
                session.add(MockupTest(
                    order_piece_id=op.id,
                    mockup_number=mockup_num,
                    mockup_type=mockup_type,
                    test_result=test_result,
                    observations="Prueba de " + mockup_type + " completada" if test_result != "pendiente" else None,
                    tested_at=op.created_at + timedelta(days=random.randint(1, 5)) if test_result != "pendiente" else None,
                    tester_name=random.choice(["Juan Pérez", "María López", "Carlos García", "Ana Rodríguez", "Pedro Martínez"])
                ))
        session.commit()
    
    if session.query(ProductionAllocation).count() == 0 and order_pieces:
        for op in order_pieces:
            order = session.query(Order).filter(Order.id == op.order_id).first()
            piece = session.query(Piece).filter(Piece.id == op.piece_id).first()
            
            if order and piece:
                machine = session.query(Machine).filter(Machine.id == order.machine_id).first()
                material = session.query(Material).filter(Material.id == order.material_id).first()
                
                if machine and material:
                    material_needed = piece.material_needed_kg * op.quantity
                    waste_rate = random.uniform(0.02, 0.08) if piece.complexity == "alta" else random.uniform(0.01, 0.05)
                    waste = round(material_needed * waste_rate, 2)
                    
                    session.add(ProductionAllocation(
                        order_piece_id=op.id,
                        machine_id=machine.id,
                        material_id=material.id,
                        material_allocated_kg=round(material_needed, 2),
                        waste_kg=waste,
                        status="completado" if op.status == "completed" else random.choice(["asignado", "en_proceso", "completado"]),
                        started_at=op.created_at + timedelta(hours=random.randint(2, 24)),
                        completed_at=op.created_at + timedelta(days=random.randint(1, 7)) if op.status == "completed" else None
                    ))
        session.commit()
    
    session.close()

maybe_seed_database()
enforce_data_consistency()

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/machines")
async def machines_page(request: Request):
    return templates.TemplateResponse("machines.html", {"request": request})

@app.get("/api/metrics")
async def get_metrics():
    session = SessionLocal()
    
    cnc_machines = session.query(Machine).filter(Machine.type == "CNC").all()
    printer_machines = session.query(Machine).filter(Machine.type == "3D").all()
    
    cnc_oee = sum(m.oee for m in cnc_machines) / len(cnc_machines) if cnc_machines else 0
    printer_oee = sum(m.oee for m in printer_machines) / len(printer_machines) if printer_machines else 0
    global_oee = (cnc_oee + printer_oee) / 2
    
    last_production = session.query(ProductionRecord).order_by(ProductionRecord.date.desc()).first()
    if last_production:
        cnc_waste_today = session.query(ProductionRecord).join(Machine).filter(
            Machine.type == "CNC",
            ProductionRecord.date == last_production.date
        ).all()
        printer_waste_today = session.query(ProductionRecord).join(Machine).filter(
            Machine.type == "3D",
            ProductionRecord.date == last_production.date
        ).all()
        
        waste_cnc = [{"material": "Aluminio", "kg": round(sum(r.waste_kg for r in cnc_waste_today) * 0.6, 2)},
                     {"material": "Madera", "kg": round(sum(r.waste_kg for r in cnc_waste_today) * 0.4, 2)}]
        waste_3d = [{"material": "PLA", "kg": round(sum(r.waste_kg for r in printer_waste_today) * 0.35, 2)},
                   {"material": "PETG", "kg": round(sum(r.waste_kg for r in printer_waste_today) * 0.25, 2)},
                   {"material": "ABS", "kg": round(sum(r.waste_kg for r in printer_waste_today) * 0.22, 2)},
                   {"material": "TPU", "kg": round(sum(r.waste_kg for r in printer_waste_today) * 0.18, 2)}]
    else:
        waste_cnc = [{"material": "Aluminio", "kg": 3.2}, {"material": "Madera", "kg": 2.8}]
        waste_3d = [{"material": "PLA", "kg": 4.5}, {"material": "PETG", "kg": 2.1}, {"material": "ABS", "kg": 1.8}, {"material": "TPU", "kg": 1.2}]
    
    status_counts = dict(
        session.query(Order.status, func.count(Order.id)).group_by(Order.status).all()
    )
    total_orders = sum(status_counts.values())
    completed_orders = status_counts.get("completed", 0)
    in_progress_orders = status_counts.get("in_progress", 0)
    pending_orders = status_counts.get("pending", 0)

    production_totals = session.query(
        func.sum(ProductionRecord.pieces_produced),
        func.sum(ProductionRecord.pieces_rejected),
        func.sum(ProductionRecord.waste_kg),
        func.sum(ProductionRecord.operating_hours)
    ).one()
    total_pieces = int(production_totals[0] or 0)
    total_rejected = int(production_totals[1] or 0)
    total_waste_kg = float(production_totals[2] or 0)
    total_hours = float(production_totals[3] or 0)
    
    avg_availability = 92.5
    avg_performance = 88.3
    avg_quality = 96.2
    
    session.close()
    
    return JSONResponse({
        "oee_global": round(global_oee, 1),
        "oee_cnc": round(cnc_oee, 1),
        "oee_3d": round(printer_oee, 1),
        "machines": {
            "cnc": [{"name": m.name, "oee": m.oee} for m in cnc_machines],
            "3d": [{"name": m.name, "oee": m.oee} for m in printer_machines]
        },
        "waste": {
            "cnc": waste_cnc,
            "3d": waste_3d
        },
        "orders": {
            "total": total_orders,
            "completed": completed_orders,
            "in_progress": in_progress_orders,
            "pending": pending_orders
        },
        "production": {
            "total_pieces": total_pieces,
            "rejected_pieces": total_rejected,
            "rejection_rate": round((total_rejected / total_pieces * 100) if total_pieces > 0 else 0, 2),
            "total_waste_kg": round(total_waste_kg, 2),
            "total_hours": round(total_hours, 1)
        },
        "oee_components": {
            "availability": avg_availability,
            "performance": avg_performance,
            "quality": avg_quality
        },
        "trends": {
            "weekly_growth": round(random.uniform(-2, 5), 1),
            "monthly_target": 90,
            "days_above_target": random.randint(60, 90)
        }
    })

@app.get("/api/orders")
async def get_orders(status: str = None, limit: int = 50):
    session = SessionLocal()
    query = session.query(Order).order_by(Order.created_at.desc())
    if status:
        query = query.filter(Order.status == status)
    orders = query.limit(limit).all()
    
    machines = {m.id: m for m in session.query(Machine).all()}
    materials = {m.id: m for m in session.query(Material).all()}
    
    result = []
    for o in orders:
        machine = machines.get(o.machine_id)
        material = materials.get(o.material_id)
        result.append({
            "id": o.id,
            "order_number": o.order_number,
            "customer": o.customer,
            "machine_id": o.machine_id,
            "machine_name": machine.name if machine else None,
            "machine_type": machine.type if machine else None,
            "material_id": o.material_id,
            "material_name": material.name if material else None,
            "quantity": round(o.quantity, 2),
            "status": o.status,
            "created_at": o.created_at.strftime("%Y-%m-%d"),
            "oee": machine.oee if machine else None
        })
    
    session.close()
    return JSONResponse(result)

@app.get("/api/production")
async def get_production(machine_type: str = None, days: int = 30):
    session = SessionLocal()
    base_date = datetime.now() - timedelta(days=days)
    
    query = session.query(ProductionRecord).filter(ProductionRecord.date >= base_date)
    if machine_type:
        query = query.join(Machine).filter(Machine.type == machine_type)
    
    records = query.order_by(ProductionRecord.date).all()
    session.close()
    
    return JSONResponse([{
        "id": r.id,
        "machine_id": r.machine_id,
        "order_id": r.order_id,
        "date": r.date.strftime("%Y-%m-%d"),
        "oee": r.oee,
        "pieces_produced": r.pieces_produced,
        "pieces_rejected": r.pieces_rejected,
        "waste_kg": r.waste_kg,
        "operating_hours": r.operating_hours
    } for r in records])

@app.get("/api/materials")
async def get_materials():
    session = SessionLocal()
    materials = session.query(Material).all()
    session.close()
    return JSONResponse([{"id": m.id, "name": m.name, "type": m.type, "unit": m.unit, "cost_per_unit": m.cost_per_unit} for m in materials])

@app.get("/api/machines")
async def get_machines():
    session = SessionLocal()
    machines = session.query(Machine).all()
    materials_by_id = {m.id: m for m in session.query(Material).all()}
    material_cost_by_name = {m.name: m.cost_per_unit for m in materials_by_id.values()}
    all_orders = session.query(Order.id, Order.machine_id, Order.material_id).all()
    all_production = session.query(ProductionRecord.machine_id, ProductionRecord.order_id, ProductionRecord.waste_kg).all()

    orders_by_id = {o.id: o for o in all_orders}
    orders_count_by_machine = defaultdict(int)
    for o in all_orders:
        orders_count_by_machine[o.machine_id] += 1

    waste_records_by_machine = defaultdict(list)
    for record in all_production:
        waste_records_by_machine[record.machine_id].append(record)
    
    result = []
    for machine in machines:
        waste_records = waste_records_by_machine.get(machine.id, [])
        total_waste = sum(r.waste_kg for r in waste_records)
        
        waste_by_material = {}
        for r in waste_records:
            order = orders_by_id.get(r.order_id) if r.order_id else None
            if order:
                mat = materials_by_id.get(order.material_id)
                if mat:
                    if mat.name not in waste_by_material:
                        waste_by_material[mat.name] = 0
                    waste_by_material[mat.name] += r.waste_kg
        
        waste_with_costs = []
        total_cost = 0
        for mat_name, kg in waste_by_material.items():
            cost = kg * material_cost_by_name.get(mat_name, 100)
            total_cost += cost
            waste_with_costs.append({
                "material": mat_name,
                "kg": round(kg, 2),
                "cost": round(cost, 2)
            })
        
        result.append({
            "id": machine.id,
            "name": machine.name,
            "type": machine.type,
            "oee": machine.oee,
            "status": machine.status,
            "total_waste_kg": round(total_waste, 2),
            "waste_by_material": waste_with_costs,
            "total_waste_cost": round(total_cost, 2),
            "orders_count": orders_count_by_machine.get(machine.id, 0)
        })
    
    session.close()
    return JSONResponse(result)

@app.get("/api/machines/{machine_id}")
async def get_machine_detail(machine_id: int):
    session = SessionLocal()
    machine = session.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        session.close()
        raise HTTPException(status_code=404, detail="Machine not found")
    
    materials_by_id = {m.id: m for m in session.query(Material).all()}
    material_cost_by_name = {m.name: m.cost_per_unit for m in materials_by_id.values()}
    
    waste_records = session.query(ProductionRecord).filter(ProductionRecord.machine_id == machine.id).order_by(ProductionRecord.date.desc()).limit(30).all()
    total_waste = sum(r.waste_kg for r in waste_records)
    
    orders = session.query(Order).filter(Order.machine_id == machine.id).order_by(Order.created_at.desc()).limit(20).all()

    waste_order_ids = {r.order_id for r in waste_records if r.order_id}
    related_orders = session.query(Order).filter(Order.id.in_(waste_order_ids)).all() if waste_order_ids else []
    orders_by_id = {o.id: o for o in related_orders}

    waste_per_order = defaultdict(float)
    for r in waste_records:
        if r.order_id:
            waste_per_order[r.order_id] += r.waste_kg
    
    waste_by_material = {}
    for r in waste_records:
        order = orders_by_id.get(r.order_id) if r.order_id else None
        if order:
            mat = materials_by_id.get(order.material_id)
            if mat:
                if mat.name not in waste_by_material:
                    waste_by_material[mat.name] = 0
                waste_by_material[mat.name] += r.waste_kg
    
    waste_with_costs = []
    total_cost = 0
    for mat_name, kg in waste_by_material.items():
        cost = kg * material_cost_by_name.get(mat_name, 100)
        total_cost += cost
        waste_with_costs.append({
            "material": mat_name,
            "kg": round(kg, 2),
            "cost": round(cost, 2)
        })
    
    order_details = []
    for o in orders:
        mat = materials_by_id.get(o.material_id)
        order_waste = waste_per_order.get(o.id, 0)
        order_cost = order_waste * (mat.cost_per_unit if mat else 100)
        order_details.append({
            "id": o.id,
            "order_number": o.order_number,
            "customer": o.customer,
            "material": mat.name if mat else "Unknown",
            "quantity": o.quantity,
            "waste_kg": round(order_waste, 2),
            "waste_cost": round(order_cost, 2),
            "status": o.status,
            "created_at": o.created_at.strftime("%Y-%m-%d")
        })
    
    session.close()
    
    return JSONResponse({
        "id": machine.id,
        "name": machine.name,
        "type": machine.type,
        "oee": machine.oee,
        "status": machine.status,
        "total_waste_kg": round(total_waste, 2),
        "waste_by_material": waste_with_costs,
        "total_waste_cost": round(total_cost, 2),
        "orders_count": len(orders),
        "orders": order_details,
        "recent_waste_trend": [{"date": r.date.strftime("%Y-%m-%d"), "kg": r.waste_kg} for r in waste_records[:14]]
    })

@app.get("/api/machines/{machine_id}/orders")
async def get_machine_orders(machine_id: int):
    session = SessionLocal()
    orders = session.query(Order).filter(Order.machine_id == machine_id).order_by(Order.created_at.desc()).all()
    
    materials = {m.id: m for m in session.query(Material).all()}
    waste_records = {r.order_id: r.waste_kg for r in session.query(ProductionRecord).filter(ProductionRecord.machine_id == machine_id).all()}
    
    result = []
    for o in orders:
        mat = materials.get(o.material_id)
        waste = waste_records.get(o.id, 0)
        cost = waste * (mat.cost_per_unit if mat else 100) if mat else 0
        result.append({
            "id": o.id,
            "order_number": o.order_number,
            "customer": o.customer,
            "material": mat.name if mat else "Unknown",
            "material_cost": mat.cost_per_unit if mat else 100,
            "quantity": o.quantity,
            "waste_kg": round(waste, 2),
            "waste_cost": round(cost, 2),
            "status": o.status,
            "created_at": o.created_at.strftime("%Y-%m-%d")
        })
    
    session.close()
    return JSONResponse(result)

@app.get("/api/materials/costs")
async def get_material_costs():
    session = SessionLocal()
    materials = session.query(Material).all()
    session.close()
    return JSONResponse([{"name": m.name, "type": m.type, "cost_per_unit": m.cost_per_unit, "unit": m.unit} for m in materials])

@app.get("/api/analytics/trends")
async def get_trends(machine_type: str = None, days: int = 30):
    session = SessionLocal()
    
    base_date = datetime.now() - timedelta(days=days)
    query = session.query(ProductionRecord).filter(ProductionRecord.date >= base_date)
    
    if machine_type:
        query = query.join(Machine).filter(Machine.type == machine_type)
    
    records = query.order_by(ProductionRecord.date).all()

    machine_ids = {r.machine_id for r in records}
    machine_map = {m.id: m for m in session.query(Machine).filter(Machine.id.in_(machine_ids)).all()} if machine_ids else {}
    
    daily_data = {}
    for r in records:
        day = r.date.strftime("%Y-%m-%d")
        if day not in daily_data:
            daily_data[day] = {"total_oee": 0, "count": 0, "pieces": 0, "waste": 0}
        daily_data[day]["total_oee"] += r.oee
        daily_data[day]["count"] += 1
        daily_data[day]["pieces"] += r.pieces_produced
        daily_data[day]["waste"] += r.waste_kg
    
    trend_data = []
    for day, data in sorted(daily_data.items()):
        trend_data.append({
            "date": day,
            "avg_oee": round(data["total_oee"] / data["count"], 1),
            "pieces_produced": data["pieces"],
            "waste_kg": round(data["waste"], 2)
        })
    
    machine_trends = {}
    for r in records:
        machine = machine_map.get(r.machine_id)
        if not machine:
            continue
        if machine.name not in machine_trends:
            machine_trends[machine.name] = []
        machine_trends[machine.name].append({
            "date": r.date.strftime("%Y-%m-%d"),
            "oee": r.oee
        })
    
    for name in machine_trends:
        machine_trends[name] = machine_trends[name][-14:]
    
    session.close()
    
    return JSONResponse({
        "overall_trend": trend_data,
        "by_machine": machine_trends,
        "forecast": {
            "next_week_oee": round(random.uniform(85, 92), 1),
            "confidence": round(random.uniform(75, 90), 1)
        }
    })

@app.get("/api/analytics/overview")
async def get_analytics_overview():
    session = SessionLocal()
    
    total_machines = session.query(Machine).count()
    cnc_count = session.query(Machine).filter(Machine.type == "CNC").count()
    printer_count = session.query(Machine).filter(Machine.type == "3D").count()
    
    last_30_days = datetime.now() - timedelta(days=30)
    recent_records = session.query(ProductionRecord).filter(ProductionRecord.date >= last_30_days).all()
    
    daily_stats = {}
    for r in recent_records:
        day = r.date.strftime("%Y-%m-%d")
        if day not in daily_stats:
            daily_stats[day] = {"oee_sum": 0, "count": 0, "pieces": 0, "rejected": 0}
        daily_stats[day]["oee_sum"] += r.oee
        daily_stats[day]["count"] += 1
        daily_stats[day]["pieces"] += r.pieces_produced
        daily_stats[day]["rejected"] += r.pieces_rejected
    
    daily_oee = [(day, data["oee_sum"] / data["count"]) for day, data in sorted(daily_stats.items())]
    
    machines = session.query(Machine).all()
    machine_map = {m.id: m for m in machines}

    machine_aggregates = session.query(
        ProductionRecord.machine_id,
        func.avg(ProductionRecord.oee).label("avg_oee"),
        func.sum(ProductionRecord.pieces_produced).label("total_produced"),
        func.sum(ProductionRecord.pieces_rejected).label("total_rejected")
    ).group_by(ProductionRecord.machine_id).all()

    machine_performance = []
    for row in machine_aggregates:
        machine = machine_map.get(row.machine_id)
        if not machine:
            continue

        total_prod = int(row.total_produced or 0)
        total_rej = int(row.total_rejected or 0)
        machine_performance.append({
            "name": machine.name,
            "type": machine.type,
            "avg_oee": round(float(row.avg_oee or 0), 1),
            "total_produced": total_prod,
            "total_rejected": total_rej,
            "rejection_rate": round((total_rej / total_prod * 100) if total_prod > 0 else 0, 2)
        })
    
    customers = session.query(Order.customer, func.count(Order.id).label("count")).group_by(Order.customer).all()
    top_customers = [{"name": c[0], "orders": c[1]} for c in sorted(customers, key=lambda x: x[1], reverse=True)[:5]]
    
    material_usage_rows = session.query(
        Material.name,
        func.sum(Order.quantity).label("quantity"),
        func.count(Order.id).label("orders")
    ).join(
        Order, Order.material_id == Material.id
    ).group_by(
        Material.id, Material.name
    ).all()

    material_usage = [{
        "name": row.name,
        "quantity": round(float(row.quantity or 0), 2),
        "orders": int(row.orders or 0)
    } for row in material_usage_rows]
    
    session.close()
    
    return JSONResponse({
        "summary": {
            "total_machines": total_machines,
            "cnc_count": cnc_count,
            "printer_count": printer_count,
            "active_machines": total_machines,
            "utilization_rate": round(random.uniform(75, 90), 1)
        },
        "daily_trend": [{"date": d[0], "oee": round(d[1], 1)} for d in daily_oee[-14:]],
        "machine_performance": machine_performance,
        "top_customers": top_customers,
        "material_usage": material_usage,
        "efficiency_score": round(random.uniform(82, 95), 1),
        "uptime_percentage": round(random.uniform(94, 99), 1),
        "maintenance_due": random.randint(0, 3)
    })

@app.post("/api/orders")
async def create_order(order_number: str, customer: str, machine_id: int, material_id: int, quantity: float):
    session = SessionLocal()
    order = Order(order_number=order_number, customer=customer, machine_id=machine_id, material_id=material_id, quantity=quantity)
    session.add(order)
    session.commit()
    session.close()
    return {"status": "created"}

@app.post("/api/machines")
async def add_machine(name: str, type: str, oee: float):
    session = SessionLocal()
    machine = Machine(name=name, type=type, oee=oee)
    session.add(machine)
    session.commit()
    session.close()
    return {"status": "created"}

@app.post("/api/waste")
async def add_waste(material: str, machine_type: str, kg: float):
    session = SessionLocal()
    material_obj = session.query(Material).filter(Material.name == material).first()
    if not material_obj:
        material_obj = Material(name=material, type=machine_type, cost_per_unit=100)
        session.add(material_obj)
        session.commit()
    session.close()
    return {"status": "created"}

def resolve_production_range(months: Optional[str] = None, month: Optional[int] = None, date_from: Optional[str] = None, date_to: Optional[str] = None):
    default_start = datetime(2026, 1, 1)
    default_end = datetime(2026, 3, 31, 23, 59, 59)

    if date_from or date_to:
        start = default_start
        end = default_end

        if date_from:
            try:
                start = datetime.strptime(date_from, "%Y-%m-%d")
            except ValueError:
                start = default_start

        if date_to:
            try:
                end_base = datetime.strptime(date_to, "%Y-%m-%d")
                end = end_base + timedelta(hours=23, minutes=59, seconds=59)
            except ValueError:
                end = default_end

        if start > end:
            start, end = end, start

        period_str = f"{start.strftime('%d/%m/%Y')} - {end.strftime('%d/%m/%Y')}"
        return start, end, period_str

    selected_months = [1, 2, 3]
    if months:
        try:
            selected_months = [int(m) for m in months.split(',') if m.strip() and 1 <= int(m) <= 12]
        except Exception:
            selected_months = [1, 2, 3]

    if month:
        selected_months = [month]

    if not selected_months:
        selected_months = [1, 2, 3]

    min_month = min(selected_months)
    max_month = max(selected_months)
    start = datetime(2026, min_month, 1)
    if max_month == 12:
        end = datetime(2026, 12, 31, 23, 59, 59)
    else:
        end = datetime(2026, max_month + 1, 1) - timedelta(seconds=1)

    month_names = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                   7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}
    period_str = f"{month_names[min_month]} - {month_names[max_month]} 2026" if min_month != max_month else f"{month_names[min_month]} 2026"
    return start, end, period_str

@app.get("/api/production/period")
async def get_production_period(months: str = "1,2,3", date_from: str = None, date_to: str = None):
    session = SessionLocal()

    start_date, end_date, period_str = resolve_production_range(months=months, date_from=date_from, date_to=date_to)
    
    total_orders = session.query(Order).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).count()
    
    total_order_pieces = session.query(OrderPiece).filter(
        OrderPiece.order_id.in_(session.query(Order.id).filter(
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ))
    ).count()
    
    mockup_tests = session.query(MockupTest).join(
        OrderPiece, MockupTest.order_piece_id == OrderPiece.id
    ).join(
        Order, OrderPiece.order_id == Order.id
    ).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).all()
    mockup_approved = len([t for t in mockup_tests if t.test_result == "aprobado"])
    mockup_rejected = len([t for t in mockup_tests if t.test_result == "rechazado"])
    mockup_pending = len([t for t in mockup_tests if t.test_result == "pendiente"])
    
    allocations = session.query(ProductionAllocation).join(
        OrderPiece, ProductionAllocation.order_piece_id == OrderPiece.id
    ).join(
        Order, OrderPiece.order_id == Order.id
    ).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).all()
    total_material = sum(a.material_allocated_kg for a in allocations)
    total_waste = sum(a.waste_kg for a in allocations)
    
    orders_by_status = {
        "completed": session.query(Order).filter(
            Order.status == "completed",
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ).count(),
        "in_progress": session.query(Order).filter(
            Order.status == "in_progress",
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ).count(),
        "pending": session.query(Order).filter(
            Order.status == "pending",
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ).count()
    }
    
    session.close()
    
    return {
        "period": period_str,
        "total_orders": total_orders,
        "total_order_pieces": total_order_pieces,
        "mockup_tests": {
            "total": len(mockup_tests),
            "approved": mockup_approved,
            "rejected": mockup_rejected,
            "pending": mockup_pending,
            "approval_rate": round((mockup_approved / len(mockup_tests) * 100) if mockup_tests else 0, 1)
        },
        "material_allocation": {
            "total_allocated_kg": round(total_material, 2),
            "total_waste_kg": round(total_waste, 2),
            "waste_rate": round((total_waste / total_material * 100) if total_material > 0 else 0, 2)
        },
        "orders_by_status": orders_by_status
    }

@app.get("/api/production/overview")
async def get_production_overview(months: str = None, date_from: str = None, date_to: str = None, _t: str = None):
    import logging
    import time
    logging.basicConfig()
    logging.getLogger().setLevel(logging.INFO)
    
    session = SessionLocal()
    
    selected_months = months if months else "1,2,3"
    
    ts = int(time.time() * 1000)
    logging.info(f"[{ts}] PRODUCTION OVERVIEW: months='{months}', date_from='{date_from}', date_to='{date_to}'")

    start_date, end_date, period_str = resolve_production_range(months=months, date_from=date_from, date_to=date_to)

    logging.info(f"PRODUCTION OVERVIEW: date range = {start_date} to {end_date}")
    
    total_orders = session.query(Order).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).count()
    
    total_order_pieces = session.query(OrderPiece).filter(
        OrderPiece.order_id.in_(session.query(Order.id).filter(
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ))
    ).count()
    
    mockup_tests = session.query(MockupTest).join(
        OrderPiece, MockupTest.order_piece_id == OrderPiece.id
    ).join(
        Order, OrderPiece.order_id == Order.id
    ).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).all()
    mockup_approved = len([t for t in mockup_tests if t.test_result == "aprobado"])
    mockup_rejected = len([t for t in mockup_tests if t.test_result == "rechazado"])
    mockup_pending = len([t for t in mockup_tests if t.test_result == "pendiente"])
    
    allocations = session.query(ProductionAllocation).join(
        OrderPiece, ProductionAllocation.order_piece_id == OrderPiece.id
    ).join(
        Order, OrderPiece.order_id == Order.id
    ).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).all()
    total_material = sum(a.material_allocated_kg for a in allocations)
    total_waste = sum(a.waste_kg for a in allocations)
    
    orders_by_status = {
        "completed": session.query(Order).filter(
            Order.status == "completed",
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ).count(),
        "in_progress": session.query(Order).filter(
            Order.status == "in_progress",
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ).count(),
        "pending": session.query(Order).filter(
            Order.status == "pending",
            Order.created_at >= start_date,
            Order.created_at <= end_date
        ).count()
    }
    
    session.close()
    
    return JSONResponse({
        "period": period_str,
        "total_orders": total_orders,
        "total_order_pieces": total_order_pieces,
        "mockup_tests": {
            "total": len(mockup_tests),
            "approved": mockup_approved,
            "rejected": mockup_rejected,
            "pending": mockup_pending,
            "approval_rate": round((mockup_approved / len(mockup_tests) * 100) if mockup_tests else 0, 1)
        },
        "material_allocation": {
            "total_allocated_kg": round(total_material, 2),
            "total_waste_kg": round(total_waste, 2),
            "waste_rate": round((total_waste / total_material * 100) if total_material > 0 else 0, 2)
        },
        "orders_by_status": orders_by_status
    })

@app.get("/api/production/orders")
async def get_production_orders(status: str = None, month: int = None, months: str = None, date_from: str = None, date_to: str = None):
    session = SessionLocal()

    start_date, end_date, _ = resolve_production_range(months=months, month=month, date_from=date_from, date_to=date_to)

    query = session.query(Order).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    )
    
    if status:
        query = query.filter(Order.status == status)
    orders = query.order_by(Order.created_at.desc()).all()

    if not orders:
        session.close()
        return JSONResponse([])
    
    materials = {m.id: m for m in session.query(Material).all()}
    machines = {m.id: m for m in session.query(Machine).all()}

    order_ids = [o.id for o in orders]
    order_pieces = session.query(OrderPiece).filter(OrderPiece.order_id.in_(order_ids)).all()
    order_pieces_by_order = defaultdict(list)
    for op in order_pieces:
        order_pieces_by_order[op.order_id].append(op)

    op_ids = [op.id for op in order_pieces]
    piece_ids = list({op.piece_id for op in order_pieces})

    pieces = {p.id: p for p in session.query(Piece).filter(Piece.id.in_(piece_ids)).all()} if piece_ids else {}

    mockups_by_op = defaultdict(list)
    if op_ids:
        mockups = session.query(MockupTest).filter(MockupTest.order_piece_id.in_(op_ids)).all()
        for m in mockups:
            mockups_by_op[m.order_piece_id].append(m)

    allocations_by_op = {}
    if op_ids:
        allocations = session.query(ProductionAllocation).filter(
            ProductionAllocation.order_piece_id.in_(op_ids)
        ).order_by(ProductionAllocation.id.asc()).all()
        for alloc in allocations:
            # Preserve previous behavior: first allocation found per order piece.
            allocations_by_op.setdefault(alloc.order_piece_id, alloc)
    
    result = []
    for o in orders:
        order_pieces = order_pieces_by_order.get(o.id, [])
        
        piece_details = []
        for op in order_pieces:
            piece = pieces.get(op.piece_id)
            if piece:
                mockups = mockups_by_op.get(op.id, [])
                allocation = allocations_by_op.get(op.id)
                
                mockup_info = []
                for m in mockups:
                    mockup_info.append({
                        "number": m.mockup_number,
                        "type": m.mockup_type,
                        "result": m.test_result,
                        "tester": m.tester_name,
                        "tested_at": m.tested_at.strftime("%Y-%m-%d %H:%M") if m.tested_at else None
                    })
                
                piece_details.append({
                    "piece_name": piece.name,
                    "quantity": op.quantity,
                    "material_needed_kg": round(piece.material_needed_kg * op.quantity, 2),
                    "status": op.status,
                    "mockups": mockup_info,
                    "allocation": {
                        "machine": machines[allocation.machine_id].name if allocation and allocation.machine_id else None,
                        "material": materials[allocation.material_id].name if allocation and allocation.material_id else None,
                        "material_allocated_kg": allocation.material_allocated_kg if allocation else None,
                        "waste_kg": allocation.waste_kg if allocation else None,
                        "status": allocation.status if allocation else None
                    } if allocation else None
                })
        
        result.append({
            "id": o.id,
            "order_number": o.order_number,
            "customer": o.customer,
            "machine": machines[o.machine_id].name if o.machine_id in machines else None,
            "material": materials[o.material_id].name if o.material_id in materials else None,
            "quantity": o.quantity,
            "status": o.status,
            "created_at": o.created_at.strftime("%Y-%m-%d"),
            "completed_at": o.completed_at.strftime("%Y-%m-%d") if o.completed_at else None,
            "pieces": piece_details
        })
    
    session.close()
    return JSONResponse(result)

@app.get("/api/production/orders/{order_id}")
async def get_production_order_detail(order_id: int):
    session = SessionLocal()

    order = session.query(Order).filter(Order.id == order_id).first()
    if not order:
        session.close()
        raise HTTPException(status_code=404, detail="Order not found")

    materials = {m.id: m for m in session.query(Material).all()}
    machines = {m.id: m for m in session.query(Machine).all()}

    order_pieces = session.query(OrderPiece).filter(OrderPiece.order_id == order.id).all()
    op_ids = [op.id for op in order_pieces]
    piece_ids = list({op.piece_id for op in order_pieces})

    pieces = {p.id: p for p in session.query(Piece).filter(Piece.id.in_(piece_ids)).all()} if piece_ids else {}

    mockups_by_op = defaultdict(list)
    if op_ids:
        mockups = session.query(MockupTest).filter(MockupTest.order_piece_id.in_(op_ids)).all()
        for m in mockups:
            mockups_by_op[m.order_piece_id].append(m)

    allocations_by_op = {}
    if op_ids:
        allocations = session.query(ProductionAllocation).filter(
            ProductionAllocation.order_piece_id.in_(op_ids)
        ).order_by(ProductionAllocation.id.asc()).all()
        for alloc in allocations:
            allocations_by_op.setdefault(alloc.order_piece_id, alloc)

    piece_details = []
    for op in order_pieces:
        piece = pieces.get(op.piece_id)
        if not piece:
            continue

        mockups = mockups_by_op.get(op.id, [])
        allocation = allocations_by_op.get(op.id)

        mockup_info = []
        for m in mockups:
            mockup_info.append({
                "number": m.mockup_number,
                "type": m.mockup_type,
                "result": m.test_result,
                "tester": m.tester_name,
                "tested_at": m.tested_at.strftime("%Y-%m-%d %H:%M") if m.tested_at else None
            })

        piece_details.append({
            "piece_name": piece.name,
            "quantity": op.quantity,
            "material_needed_kg": round(piece.material_needed_kg * op.quantity, 2),
            "status": op.status,
            "mockups": mockup_info,
            "allocation": {
                "machine": machines[allocation.machine_id].name if allocation and allocation.machine_id else None,
                "material": materials[allocation.material_id].name if allocation and allocation.material_id else None,
                "material_allocated_kg": allocation.material_allocated_kg if allocation else None,
                "waste_kg": allocation.waste_kg if allocation else None,
                "status": allocation.status if allocation else None,
                "started_at": allocation.started_at.strftime("%Y-%m-%d %H:%M") if allocation and allocation.started_at else None,
                "completed_at": allocation.completed_at.strftime("%Y-%m-%d %H:%M") if allocation and allocation.completed_at else None
            } if allocation else None
        })

    result = {
        "id": order.id,
        "order_number": order.order_number,
        "customer": order.customer,
        "machine": machines[order.machine_id].name if order.machine_id in machines else None,
        "material": materials[order.material_id].name if order.material_id in materials else None,
        "quantity": round(order.quantity, 2) if order.quantity is not None else None,
        "status": order.status,
        "created_at": order.created_at.strftime("%Y-%m-%d") if order.created_at else None,
        "completed_at": order.completed_at.strftime("%Y-%m-%d") if order.completed_at else None,
        "pieces": piece_details
    }

    session.close()
    return JSONResponse(result)

@app.get("/api/production/allocations")
async def get_production_allocations(machine_id: int = None, months: str = None, date_from: str = None, date_to: str = None):
    session = SessionLocal()

    start_date, end_date, _ = resolve_production_range(months=months, date_from=date_from, date_to=date_to)

    query = session.query(ProductionAllocation).join(
        OrderPiece, ProductionAllocation.order_piece_id == OrderPiece.id
    ).join(
        Order, OrderPiece.order_id == Order.id
    ).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    )
    if machine_id:
        query = query.filter(ProductionAllocation.machine_id == machine_id)
    
    allocations = query.all()

    if not allocations:
        session.close()
        return JSONResponse([])
    
    machine_ids = list({a.machine_id for a in allocations if a.machine_id is not None})
    material_ids = list({a.material_id for a in allocations if a.material_id is not None})
    op_ids = list({a.order_piece_id for a in allocations if a.order_piece_id is not None})

    machines = {m.id: m for m in session.query(Machine).filter(Machine.id.in_(machine_ids)).all()} if machine_ids else {}
    materials = {m.id: m for m in session.query(Material).filter(Material.id.in_(material_ids)).all()} if material_ids else {}
    order_pieces = {op.id: op for op in session.query(OrderPiece).filter(OrderPiece.id.in_(op_ids)).all()} if op_ids else {}

    order_ids = list({op.order_id for op in order_pieces.values() if op.order_id is not None})
    piece_ids = list({op.piece_id for op in order_pieces.values() if op.piece_id is not None})

    orders = {o.id: o for o in session.query(Order).filter(Order.id.in_(order_ids)).all()} if order_ids else {}
    pieces = {p.id: p for p in session.query(Piece).filter(Piece.id.in_(piece_ids)).all()} if piece_ids else {}
    
    result = []
    for a in allocations:
        op = order_pieces.get(a.order_piece_id)
        if op:
            order = orders.get(op.order_id)
            piece = pieces.get(op.piece_id)
            
            result.append({
                "id": a.id,
                "order_number": order.order_number if order else None,
                "piece_name": piece.name if piece else None,
                "quantity": op.quantity if op else None,
                "machine": machines[a.machine_id].name if a.machine_id in machines else None,
                "material": materials[a.material_id].name if a.material_id in materials else None,
                "material_allocated_kg": a.material_allocated_kg,
                "waste_kg": a.waste_kg,
                "waste_cost": round(a.waste_kg * (materials[a.material_id].cost_per_unit if a.material_id in materials else 100), 2),
                "status": a.status,
                "started_at": a.started_at.strftime("%Y-%m-%d %H:%M") if a.started_at else None,
                "completed_at": a.completed_at.strftime("%Y-%m-%d %H:%M") if a.completed_at else None
            })
    
    session.close()
    return JSONResponse(result)

@app.get("/api/production/mockups")
async def get_mockup_tests(status: str = None, months: str = None, date_from: str = None, date_to: str = None):
    session = SessionLocal()

    start_date, end_date, _ = resolve_production_range(months=months, date_from=date_from, date_to=date_to)

    query = session.query(MockupTest).join(
        OrderPiece, MockupTest.order_piece_id == OrderPiece.id
    ).join(
        Order, OrderPiece.order_id == Order.id
    ).filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    )
    if status:
        if status == "approved":
            query = query.filter(MockupTest.test_result == "aprobado")
        elif status == "rejected":
            query = query.filter(MockupTest.test_result == "rechazado")
        elif status == "pending":
            query = query.filter(MockupTest.test_result == "pendiente")
    
    tests = query.all()

    if not tests:
        session.close()
        return JSONResponse([])
    
    op_ids = list({t.order_piece_id for t in tests if t.order_piece_id is not None})
    order_pieces = {op.id: op for op in session.query(OrderPiece).filter(OrderPiece.id.in_(op_ids)).all()} if op_ids else {}

    order_ids = list({op.order_id for op in order_pieces.values() if op.order_id is not None})
    piece_ids = list({op.piece_id for op in order_pieces.values() if op.piece_id is not None})

    orders = {o.id: o for o in session.query(Order).filter(Order.id.in_(order_ids)).all()} if order_ids else {}
    pieces = {p.id: p for p in session.query(Piece).filter(Piece.id.in_(piece_ids)).all()} if piece_ids else {}
    
    result = []
    for t in tests:
        op = order_pieces.get(t.order_piece_id)
        if op:
            order = orders.get(op.order_id)
            piece = pieces.get(op.piece_id)
            
            result.append({
                "id": t.id,
                "order_number": order.order_number if order else None,
                "piece_name": piece.name if piece else None,
                "order_piece_quantity": op.quantity if op else None,
                "mockup_number": t.mockup_number,
                "mockup_type": t.mockup_type,
                "test_result": t.test_result,
                "observations": t.observations,
                "tester_name": t.tester_name,
                "tested_at": t.tested_at.strftime("%Y-%m-%d %H:%M") if t.tested_at else None
            })
    
    session.close()
    return JSONResponse(result)

@app.get("/pieces")
async def pieces_page(request: Request):
    return templates.TemplateResponse("production.html", {"request": request})

@app.get("/production")
async def production_page(request: Request):
    return templates.TemplateResponse("production.html", {"request": request})

@app.get("/orders/{order_id}")
async def order_detail_page(order_id: int, request: Request):
    return templates.TemplateResponse("order-detail.html", {"request": request})

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    maybe_seed_database()
    enforce_data_consistency()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)