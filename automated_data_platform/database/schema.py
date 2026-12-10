from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from database.db import Base, engine

class DimTime(Base):
    __tablename__ = 'dim_time'
    
    time_id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String(50), nullable=False)
    day = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    quarter = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    
    sales = relationship('FactSales', back_populates='time')

class DimProduct(Base):
    __tablename__ = 'dim_product'
    
    product_id = Column(String(100), primary_key=True)
    product_name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    subcategory = Column(String(100), nullable=False)
    
    sales = relationship('FactSales', back_populates='product')

class DimCustomer(Base):
    __tablename__ = 'dim_customer'
    
    customer_id = Column(String(100), primary_key=True)
    customer_name = Column(String(255), nullable=False)
    segment = Column(String(100), nullable=False)
    
    sales = relationship('FactSales', back_populates='customer')

class DimRegion(Base):
    __tablename__ = 'dim_region'
    
    region_id = Column(Integer, primary_key=True, autoincrement=True)
    region_name = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    country = Column(String(100), default='United States')
    
    sales = relationship('FactSales', back_populates='region')

class FactSales(Base):
    __tablename__ = 'fact_sales'
    
    sales_id = Column(Integer, primary_key=True, autoincrement=True)
    time_id = Column(Integer, ForeignKey('dim_time.time_id'), nullable=False)
    product_id = Column(String(100), ForeignKey('dim_product.product_id'), nullable=False)
    customer_id = Column(String(100), ForeignKey('dim_customer.customer_id'), nullable=False)
    region_id = Column(Integer, ForeignKey('dim_region.region_id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    sales_amount = Column(Float, nullable=False)
    profit = Column(Float, nullable=False)
    
    time = relationship('DimTime', back_populates='sales')
    product = relationship('DimProduct', back_populates='sales')
    customer = relationship('DimCustomer', back_populates='sales')
    region = relationship('DimRegion', back_populates='sales')

def init_db():
    """Creates all star-schema warehouse tables if they don't exist."""
    Base.metadata.create_all(bind=engine)

def reset_db():
    """Drops and re-creates warehouse tables."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
