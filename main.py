from fastapi import FastAPI, HTTPException, Path
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel
from typing import Dict, List
import yaml


app = FastAPI()

with open("main.yaml", "r") as f:
    main_yaml = yaml.safe_load(f)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    app.openapi_schema = main_yaml
    return app.openapi_schema
    
app.openapi = custom_openapi




@app.get("/ping")
def ping():
    return "pong"

class Characteristics(BaseModel):
    max_speed: int
    max_fuel_capacity: int

class Car(BaseModel):
    identifier: str
    brand: str
    model: str
    characteristics: Characteristics


ListOfCars: Dict[str, Car] = {}


@app.post("/cars", status_code=201)
def create_car(car: Car):
    ListOfCars[car.identifier] = car
    if car.identifier in ListOfCars:
        raise HTTPException(status_code=400, detail=f"Car '{car.identifier}' already exists.")
    return car(detail=f"Car created successfully")

@app.get("/cars", response_model=List[Car])
def get_all_cars():
    return list(ListOfCars.values())

@app.get("/cars/{id}", response_model=Car)
def get_car_by_id(id: str):
    car = ListOfCars.get(id)
    if not car:
        raise HTTPException(status_code=404, detail=f"Car '{id}' not found.")
    return car

@app.put("/cars/{id}/characteristics", response_model=Car)
def modifying_characteristics(id: str, new_characteristics: Characteristics):
    car = ListOfCars.get(id)
    if not car:
        raise HTTPException(status_code=404, detail=f"Car '{id}' not found.")
    car.characteristics = new_characteristics
    ListOfCars[id] = car
    return car