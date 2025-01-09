from sqlalchemy import create_engine
import logging 
import sqlalchemy.engine 
from sqlalchemy import text
import pandas as pd 
from shapely import wkt
import os 

# Set the logging level to WARNING 
logging.getLogger('sqlalchemy.engine').setLevel(logging.ERROR)
logging.getLogger('sqlalchemy').setLevel(logging.ERROR)

def get_engine():
    engine = create_engine('sqlite:///database/app.db', echo=False)
    with engine.begin() as conn:
        conn.execute(text("""
    CREATE TABLE IF NOT EXISTS scan_tracker (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
    	geometry TEXT, 
    	city TEXT, 
    	state TEXT, 
    	results FLOAT, 
    	last_scan DATETIME
    )
    """))
    return engine

def get_grid(city,state):
    # Reading the scan tracker from the database
    with get_engine().begin() as conn:
        scan_tracker = pd.read_sql(f"""
    select
        *
    from scan_tracker 
    where city = '{city}' and state = '{state}'
    """, conn)

    scan_tracker['geometry'] = scan_tracker['geometry'].apply(wkt.loads)

    return scan_tracker

def update_grid(id, num_results):
    with get_engine().begin() as conn:
        conn.execute(text(f"""
    update scan_tracker
    set results = {num_results}, last_scan = datetime('now')
    where id = {id}
    """))
        
def dedupe_restaurants():
    with get_engine().begin() as conn:
        conn.execute(text("""
    CREATE TABLE restaurants_temp AS 
    SELECT place_id, name, vicinity, geometry, rating, price_level, types, city, state, insert_date
    FROM (SELECT place_id, name, vicinity, geometry, rating, price_level, types, city, state, insert_date, rank() over (partition by place_id, city, state order by insert_date desc) as rnk
    FROM restaurants)
    where rnk = 1
        """))

        conn.execute(text('DELETE FROM restaurants'))
        conn.execute(text('INSERT INTO restaurants SELECT * FROM restaurants_temp'))
        conn.execute(text('DROP TABLE restaurants_temp'))

def dedupe_restaurant_details():
    with get_engine().begin() as conn:
        conn.execute(text("""
    CREATE TABLE restaurant_details_temp AS
    SELECT address_components, business_status, formatted_address, formatted_phone_number, geometry, icon, name, opening_hours, photos, place_id, price_level, rating, types, url, user_ratings_total, website, insert_date, city, state
    FROM (SELECT address_components, business_status, formatted_address, formatted_phone_number, geometry, icon, name, opening_hours, photos, place_id, price_level, rating, types, url, user_ratings_total, website, insert_date, city, state, rank() over (partition by place_id, city, state order by insert_date desc) as rnk
    FROM restaurant_details)
    where rnk = 1
    """))
        
        conn.execute(text('DELETE FROM restaurant_details'))
        conn.execute(text('INSERT INTO restaurant_details SELECT * FROM restaurant_details_temp'))
        conn.execute(text('DROP TABLE restaurant_details_temp'))

def export(output='xlsx',output_dir='.',city=None,state=None):
    """
    Generate a report of the scan results

    Parameters
    ----------
    output : str
        The output format of the report. Either 'xlsx' or 'csv'
    city : str (Optional)
        The city to filter the report on
    state : str (Optional)
        The state to filter the report on
    """
    # Ensure the output is either 'xlsx' or 'csv'
    if output not in ['xlsx','csv']:
        raise ValueError("Output must be 'xlsx' or 'csv'")
    
    filename = os.path.join(output_dir,'restaurants')
    if city:
        filename += f'_{city}'
    if state:
        filename += f'_{state}'
    filename += f'.{output}'

    with get_engine().begin() as conn:
        nearby_scan_query = """
        SELECT place_id, name, vicinity, geometry, rating, price_level, types, city, state, insert_date
        FROM restaurants
        where 1 = 1 
    """
        if city:
            nearby_scan_query += f" and city = '{city}'"
        if state:
            nearby_scan_query += f" and state = '{state}'"
        nearby_scan_results = pd.read_sql(nearby_scan_query,con = conn)

        restaurant_details_query = """
        SELECT 
            place_id, 
            name, 
            price_level,
            rating,
            user_ratings_total,
            website,
            city, 
            state,
            formatted_address, 
            formatted_phone_number, 
            opening_hours, 
            types,
            business_status, 
            geometry, 
            icon, 
            photos,  
            url,
            insert_date, 
            address_components
            FROM restaurant_details
            where 1 = 1
            """
        if city:
            restaurant_details_query += f" and city = '{city}'"
        if state:
            restaurant_details_query += f" and state = '{state}'"
        restaurant_details = pd.read_sql(restaurant_details_query,con=conn)

        if output == 'xlsx':
            with pd.ExcelWriter(filename) as writer:
                nearby_scan_results.to_excel(writer, sheet_name='Nearby Scan Results', index=False)
                restaurant_details.to_excel(writer, sheet_name='Restaurant Details', index=False)
        else:
            nearby_scan_results.to_csv(filename, index=False)
            restaurant_details.to_csv(filename, index=False)