
import ibm_db
import ibm_db_dbi
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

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

log_file = "db2_transfer_log.txt"
batch_size = 500
max_workers = 4
max_retries = 3

# Logging function
def log_progress(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] {message}\n"
    print(entry.strip())
    with open(log_file, "a") as f:
        f.write(entry)

def create_conn_str(config):
    return f"DATABASE={config['database']};HOSTNAME={config['hostname']};PORT={config['port']};PROTOCOL={config['protocol']};UID={config['uid']};PWD={config['pwd']};"

# Transfer data for a single table
def transfer_table(table_name):
    source_conn = ibm_db.connect(create_conn_str(source_config), "", "")
    target_conn = ibm_db.connect(create_conn_str(target_config), "", "")
    ibm_db.autocommit(source_conn, ibm_db.SQL_AUTOCOMMIT_ON)
    ibm_db.autocommit(target_conn, ibm_db.SQL_AUTOCOMMIT_ON)

    source_dbi = ibm_db_dbi.Connection(source_conn)
    target_dbi = ibm_db_dbi.Connection(target_conn)

    source_table = f"{source_config['schema']}.{table_name}"
    target_table = f"{target_config['schema']}.{table_name}"

    count_cursor = source_dbi.cursor()
    count_cursor.execute(f"SELECT COUNT(*) FROM {source_table}")
    total_rows = count_cursor.fetchone()[0]
    count_cursor.close()

    source_cursor = source_dbi.cursor()
    source_cursor.execute(f"SELECT * FROM {source_table}")
    columns = [desc[0] for desc in source_cursor.description]
    placeholders = ','.join(['?'] * len(columns))
    insert_sql = f"INSERT INTO {target_table} ({','.join(columns)}) VALUES ({placeholders})"

    processed_rows = 0
    failed_batches = 0
    total_retries = 0
    start_time = time.time()

    def process_batch(rows):
        nonlocal processed_rows, failed_batches, total_retries
        retries = 0
        while retries < max_retries:
            try:
                target_cursor = target_dbi.cursor()
                for row in rows:
                    target_cursor.execute(insert_sql, row)
                target_cursor.close()
                processed_rows += len(rows)
                elapsed = time.time() - start_time
                remaining = (elapsed / processed_rows) * (total_rows - processed_rows) if processed_rows else 0
                percent = (processed_rows / total_rows) * 100 if total_rows else 0
                log_progress(f"{table_name} Progress: {processed_rows}/{total_rows} rows ({percent:.2f}%) | ETA: {remaining/60:.2f} min")
                return
            except Exception as e:
                retries += 1
                total_retries += 1
                log_progress(f"{table_name} Error inserting batch (attempt {retries}): {e}")
                time.sleep(2)
        failed_batches += 1
        log_progress(f"{table_name} Failed to insert batch after max retries.")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        while True:
            rows = source_cursor.fetchmany(batch_size)
            if not rows:
                break
            executor.submit(process_batch, rows)

    source_cursor.close()
    source_dbi.close()
    target_dbi.close()

    elapsed = time.time() - start_time
    summary = (
        f"{table_name} Summary:\n"
        f"Total Rows: {total_rows}\n"
        f"Processed Rows: {processed_rows}\n"
        f"Failed Batches: {failed_batches}\n"
        f"Total Retries: {total_retries}\n"
        f"Elapsed Time: {elapsed/60:.2f} minutes\n"
    )
    log_progress(summary)

# Read table names from file
with open("tables.txt") as f:
    tables = [line.strip() for line in f if line.strip()]

global_summary = {
    "total_tables": len(tables),
    "tables_processed": 0,
    "failed_tables": 0
}

start_all = time.time()
for table in tables:
    try:
        log_progress(f"Starting transfer for table: {table}")
        transfer_table(table)
        global_summary["tables_processed"] += 1
    except Exception as e:
        log_progress(f"Failed to transfer table {table}: {e}")
        global_summary["failed_tables"] += 1

elapsed_all = time.time() - start_all
log_progress(
    f"Global Summary:\n"
    f"Total Tables: {global_summary['total_tables']}\n"
    f"Tables Processed: {global_summary['tables_processed']}\n"
    f"Failed Tables: {global_summary['failed_tables']}\n"
    f"Total Elapsed Time: {elapsed_all/60:.2f} minutes\n"
)