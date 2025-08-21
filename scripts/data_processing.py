import sqlite3
import pandas as pd
import csv

try:
    # Get list of all tables
    connection = sqlite3.connect('data/Data Engineer - Assignment Database.db')
    query = "SELECT name FROM sqlite_master WHERE type='table';"
    cursor = connection.cursor()
    cursor.execute(query)
    tables = cursor.fetchall()



    # Read each table into a Pandas DataFrame

    dataframes = {}
    for table in tables:
        table_name = table[0]
        df = pd.read_sql_query(f"SELECT * FROM {table_name};", connection)
        dataframes[table_name] = df

    for name, df in dataframes.items():
        print(f"Table: {name}")

    merged = (dataframes['customers']
            .merge(dataframes['sales'], on="customer_id", how="inner")
            .merge(dataframes['orders'], on="sales_id", how="inner")
            .merge(dataframes['items'], on="item_id", how="inner"))

    merged.fillna(0, inplace=True)
    result_df = (merged[(merged['age'].between(18, 35))]
                .groupby(['customer_id','age', 'item_name'])
                .agg(total_quantity=('quantity', 'sum'))
                .reset_index()
                .query('total_quantity > 0')
                .sort_values(by=['customer_id','age', 'item_name'])
                .rename(columns={"customer_id": "Customer","age":"Age","item_name":"Item","total_quantity":"Quantity"}))

    result_df.to_csv('results/result_pandas.csv', sep=';', index=False)

   






    query = """
    SELECT 
        c.customer_id,
        c.age,
        i.item_name,
        SUM(o.quantity) AS total_quantity
    FROM 
        customers c
    INNER JOIN 
        sales s ON c.customer_id = s.customer_id
    INNER JOIN 
        orders o ON s.sales_id = o.sales_id
    INNER JOIN 
        items i ON o.item_id = i.item_id
    WHERE 
        c.age BETWEEN 18 AND 35
    GROUP BY 
        c.customer_id, c.age, i.item_name
    HAVING 
        SUM(o.quantity) > 0
    ORDER BY 
        c.customer_id, c.age, i.item_name;
    """


    # Step 4: Execute the merged query
    try:
        cursor.execute(query)
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
    results = cursor.fetchall()
    with open('results/result_sql.csv', mode='w', newline='') as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerow(['Customer', 'Age', 'Item', 'Quantity'])  # Write header
        writer.writerows(results)
        print(results)
    connection.close()
except sqlite3.OperationalError as e:
    print(f"An error occurred: {e}")