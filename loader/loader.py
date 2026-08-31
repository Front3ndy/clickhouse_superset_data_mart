import csv
import clickhouse_connect

from loader_config import TABLES_CONFIG


cfg = TABLES_CONFIG
BATCH_SIZE = 5000

client = clickhouse_connect.get_client(
        host='clickhouse',
        port=8123,
        username='dwh_user',
        password='password'
        )


for table_name, conf in cfg.items():
    staging_table_name = f'dwh.{table_name}_staging'
    print(f'\n prepare entity: {table_name}')

    try:
        client.command(f'drop table if exists {staging_table_name}')

        staging_cols = ', '.join([f'{col} String' for col in conf['columns']])
        client.command(f'create table {staging_table_name} ({staging_cols}) engine = Memory')
        print(f'\n created - {staging_table_name}')

        batch = []
        print(f"\n reading {conf['file']}")

        with open(conf['file'], mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row_values = [row.get(col, '') for col in conf['columns']]
                batch.append(row_values)
                
                if len(batch) >= BATCH_SIZE:
                    client.insert(staging_table_name, batch, column_names=conf['columns'])
                    batch = []        
        
        if batch:
            client.insert(staging_table_name, batch, column_names=conf['columns'])

        print(f"raw data load in {staging_table_name}. mv to main table...")

        client.command(conf['transform_sql'])

        client.command(f"drop table {staging_table_name}")
        print(f"Table {table_name} imported succesfully!")
    except Exception as e:
        print(f"Error {table_name}: {e}")
        try:
            client.command(f"drop table if exists {staging_table_name}")
        except:
            pass