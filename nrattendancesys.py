# @Nayib Requena
# Front gate attendance system
# Date August 15 2025

import logging
import time
from mysql.connector import pooling, Error
from smartcard.Exceptions import NoCardException, CardConnectionException
from smartcard.System import readers
from smartcard.util import toHexString
from dotenv import load_dotenv
import os
import threading
from queue import Queue


dotenv_path = '/etc/pi/conf/pablo.env'
load_dotenv(dotenv_path)

DEFAULT_KEY_A = [0xFF] * 6
DEFAULT_KEY_B = [0xFF] * 6

if os.getenv('KEY_A'):
    DEFAULT_KEY_A = [int(os.getenv('KEY_A')[i:i+2], 16) for i in range(0, 12, 2)]
if os.getenv('KEY_B'):
    DEFAULT_KEY_B = [int(os.getenv('KEY_B')[i:i+2], 16) for i in range(0, 12, 2)]

# LOGGING
log_queue = Queue()
attendance_file_handler = logging.FileHandler('attendance.log')
attendance_file_handler.setFormatter(
    logging.Formatter('%(asctime)s - %(message)s', '%a %B %d %Y %I:%M:%S %p')
)

error_logger = logging.getLogger('error')
error_logger.setLevel(logging.ERROR)
error_handler = logging.FileHandler('error.log')
error_handler.setFormatter(
    logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', '%a %B %d %Y %I:%M:%S %p')
)
error_logger.addHandler(error_handler)

class QueueHandler(logging.Handler):
    def __init__(self, queue):
        super().__init__()
        self.queue = queue
    def emit(self, record):
        self.queue.put(record)

attendance_logger = logging.getLogger('attendance')
attendance_logger.setLevel(logging.INFO)
attendance_logger.addHandler(QueueHandler(log_queue))

def log_listener():
    while True:
        record = log_queue.get()
        if record is None:
            break
        attendance_file_handler.emit(record)

threading.Thread(target=log_listener, daemon=True).start()

# DB connection if db goes offline 
db_pool = None  

def get_db_connection(retries=5, delay=5):
    """
    Get a connection from the pool, retrying if necessary.
    Recreates the pool if it's None or broken.
    """
    global db_pool
    for attempt in range(1, retries + 1):
        try:
            if db_pool is None:
                db_pool = pooling.MySQLConnectionPool(
                    pool_name="attendance_pool",
                    pool_size=10,
                    user=os.getenv('DB_USER'),
                    password=os.getenv('DB_PASSWORD'),
                    host=os.getenv('DB_HOST'),
                    database=os.getenv('DB_NAME')
                )
                attendance_logger.info(f"? MySQL connection pool created (attempt {attempt})")
            conn = db_pool.get_connection()
            return conn
        except Error as e:
            error_logger.error(f"DB connection attempt {attempt} failed: {e}")
            db_pool = None
            time.sleep(delay)
    return None


def log_attendance_to_db(student_id, expiry_date):

   # Call the stored function 'checkInOut' and ensure it executes.
    #Retries DB connection if needed.

    conn = get_db_connection()
    if conn is None:
        error_logger.error("Failed to get DB connection after retries")
        return

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT shci.checkInOut(%s, %s)", (student_id, expiry_date))
        result = cursor.fetchone()
        if result:
            attendance_logger.info(f"DB Response: {result[0]}")
        conn.commit()
    except Error as err:
        error_logger.error(f"Database error: {err}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# NFC FUNCTIONS
def get_uid(reader):
    try:
        conn = reader.createConnection()
        conn.connect()
        data, sw1, sw2 = conn.transmit([0xFF, 0xCA, 0x00, 0x00, 0x00])
        if sw1 == 0x90 and sw2 == 0x00:
            return toHexString(data).replace(" ", "")
    except (NoCardException, CardConnectionException):
        return None
    except Exception as e:
        error_logger.error(f"Error in get_uid for {reader}: {e}")
    return None

def authenticate(connection, block, key_type='A'):
    try:
        key = DEFAULT_KEY_A if key_type.upper() == 'A' else DEFAULT_KEY_B
        connection.transmit([0xFF, 0x82, 0x00, 0x00, 0x06] + key)
        auth_cmd = [0xFF, 0x86, 0x00, 0x00, 0x05,
                    0x01, 0x00, block, 0x60 if key_type.upper()=='A' else 0x61, 0x00]
        data, sw1, sw2 = connection.transmit(auth_cmd)
        return sw1 == 0x90 and sw2 == 0x00
    except Exception as e:
        error_logger.error(f"Authentication failed for block {block} with Key {key_type}: {e}")
        return False

def read_block(connection, block):
    try:
        data, sw1, sw2 = connection.transmit([0xFF, 0xB0, 0x00, block, 16])
        if sw1 == 0x90 and sw2 == 0x00:
            return data
        return None
    except Exception as e:
        error_logger.error(f"Error reading block {block}: {e}")
        return None

# CARD HANDLING 
def handle_card(connection):
    for block_num in range(4):
        if authenticate(connection, block_num, 'A') or authenticate(connection, block_num, 'B'):
            data_bytes = read_block(connection, block_num)
            if data_bytes:
                ascii_data = ''.join(chr(b) for b in data_bytes if 32 <= b <= 126)
                if len(ascii_data) >= 16:
                    expiry_date = ascii_data[:8]
                    student_id = ascii_data[8:16]
                    attendance_logger.info(f"Student ID: {student_id}, Expiry Date: {expiry_date}")
                    log_attendance_to_db(student_id, expiry_date)
                    break

# MULTI-READER THREADS handles more than one reader.
def reader_thread(reader):
    while True:
        try:
            uid = get_uid(reader)
            if uid:
                conn = reader.createConnection()
                conn.connect()
                handle_card(conn)
                conn.disconnect()
        except (NoCardException, CardConnectionException):
            pass
        except Exception as e:
            error_logger.error(f"Error in reader thread for {reader}: {e}")
        time.sleep(0.05)


if __name__ == "__main__":
    card_readers = readers()
    if not card_readers:
        error_logger.error("No readers found.")
    else:
        for rdr in card_readers:
            threading.Thread(target=reader_thread, args=(rdr,), daemon=True).start()
        while True:
            time.sleep(1)
