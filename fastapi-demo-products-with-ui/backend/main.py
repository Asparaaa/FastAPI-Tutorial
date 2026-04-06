from fastapi import  Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session, engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
)

database_models.Base.metadata.create_all(bind=engine)

products =[
    Product(id=1, name="TV", description="A smart TV", price=499.99, quantity=10),
    Product(id=2, name="Laptop", description="A powerful laptop", price=999.99, quantity=5),
    Product(id=3, name="Phone", description="A powerful phone", price=99.99, quantity=3),
    Product(id=4, name="Fridge", description="A powerful fridge", price=899.99, quantity=4),
]

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
     db = session()
     count = db.query(database_models.Product).count()

     if count == 0:
         for product in products:
             db.add(database_models.Product(**product.model_dump()))
         db.commit()

# init_db()

@app.get("/")
def greet():
    return "Welcome!"

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
    
      db_products = db.query(database_models.Product).all()

      return db_products

@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_products:
        return db_products
    return "Product not found"

@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/products/{id}")
def update_product(id: int, product: Product, db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_products:
        db_products.name = product.name
        db_products.description = product.description
        db_products.price = product.price
        db_products.quantity = product.quantity
        db.commit()
        return "Product updated successfully"
    else:
        return "Product not found"

@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_products:
        db.delete(db_products)
        db.commit()
        return "Product deleted successfully"
    else:
        return "Product not found"
