from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pandas as pd

def run_etl():
    # Load CSV
    df = pd.read_csv('sales.csv')
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df['amount'] = df['quantity'] * df['price']

    # Drop duplicates
    df.drop_duplicates(subset=['order_id'], inplace=True)

    # Connect to PostgreSQL
    engine = create_engine('postgresql://usr:pass@localhost:5432/testdb')
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        #Uncomment this block if you want row-by-row insert
        for _, row in df.iterrows():
            session.execute(
                text("""
                    INSERT INTO sales (order_id, sale_date, quantity, price, amount)
                    VALUES (:order_id, :sale_date, :quantity, :price, :amount)
                """),
                {
                    'order_id': row['order_id'],
                    'sale_date': row['sale_date'],
                    'quantity': row['quantity'],
                    'price': row['price'],
                    'amount': row['amount']
                }
            )
        session.commit()
        print("Row-by-row insert completed successfully!")

        # Bulk insert using Pandas
        df.to_sql(
            'sales',        # table name
            engine,         # SQLAlchemy engine
            if_exists='append',  # append to table
            index=False,    # don’t write DataFrame index
            method='multi'  # use multi-row insert statements
        )
        print("CSV data successfully inserted into the sales table!")

    except Exception as e:
        session.rollback()
        print("Error:", e)
    finally:
        session.close()

if __name__ == "__main__":
    run_etl()
