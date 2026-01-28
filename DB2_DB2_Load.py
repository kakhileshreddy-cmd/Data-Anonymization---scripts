import ibm_db
import ibm_db_dbi

# Source DB2L configuration
source_config = {
    'database': 'DB2L_SYSTEM',
    'hostname': 'MVSB.GWL.BZ',
    'port': 5010,
    'protocol': 'TCPIP',
    'uid': 'GCMFTDMP',
    'pwd': 'y9NuEpUH',
    'schema': 'GRID'
}

# Target DB2Q configuration
target_config = {
    'database': 'DB2Q',
    'hostname': 'mvsa.gwl.bz',
    'port': 5018,
    'protocol': 'TCPIP',
    'uid': 'GCMFTDMT',
    'pwd': 'IXAB46E5',
    'schema': 'GRID'
}

def create_conn_str(config):
    return f"DATABASE={config['database']};HOSTNAME={config['hostname']};PORT={config['port']};PROTOCOL={config['protocol']};UID={config['uid']};PWD={config['pwd']};"

# Connect to source and target
source_conn = ibm_db.connect(create_conn_str(source_config), "", "")
target_conn = ibm_db.connect(create_conn_str(target_config), "", "")

source_dbi = ibm_db_dbi.Connection(source_conn)
target_dbi = ibm_db_dbi.Connection(target_conn)

table_name = "DGNAMETB"
source_table = f"{source_config['schema']}.{table_name}"
target_table = f"{target_config['schema']}.{table_name}"

# Read from source
source_cursor = source_dbi.cursor()
source_cursor.execute(f"SELECT * FROM {source_table}")
rows = source_cursor.fetchall()
columns = [desc[0] for desc in source_cursor.description]
source_cursor.close()

# Prepare insert for target
placeholders = ','.join(['?'] * len(columns))
insert_sql = f"INSERT INTO {target_table} ({','.join(columns)}) VALUES ({placeholders})"

# Insert into target
target_cursor = target_dbi.cursor()
for row in rows:
    target_cursor.execute(insert_sql, row)
target_cursor.close()

# Close connections
source_dbi.close()
target_dbi.close()

print(f"Data transfer for table {source_table} from DB2L to DB2Q completed successfully.")