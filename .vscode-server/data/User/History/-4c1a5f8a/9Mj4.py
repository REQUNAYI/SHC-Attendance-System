# import logging
# import time
# from smartcard.Exceptions import NoCardException
# from smartcard.System import readers
# from smartcard.util import toHexString
# from dotenv import load_dotenv
# import os
# import threading
# from queue import Queue
# from mysql.connector import pooling  # Uncomment if database functionality is required

# # Load environment variables
# dotenv_path = '/etc/pi/conf/pablo.env'
# load_dotenv(dotenv_path)

#  Set up database connection pool (Commented out)
#  db_config = {
#      "password": os.getenv('DB_PASSWORD'),
#      "user": os.getenv('DB_USER'),
#      "host": os.getenv('DB_HOST'),
#      "database": os.getenv('DB_NAME')
#  }
#  db_pool = pooling.MySQLConnectionPool(
#      pool_name="attendance_pool",
#      pool_size=5,
#      **db_config
#  )

# # Set up asynchronous logging
# class AsyncLoggingHandler(logging.Handler):
#     def __init__(self, queue):
#         super().__init__()
#         self.queue = queue
#         self.listener_thread = threading.Thread(target=self._listen)
#         self.listener_thread.daemon = True
#         self.listener_thread.start()

#     def _listen(self):
#         while True:
#             log_record = self.queue.get()
#             if log_record is None:  # Sentinel to exit
#                 break
#             self.handle(log_record)

#     def emit(self, record):
#         self.queue.put(record)

# log_queue = Queue()
# attendance_logger = logging.getLogger('attendance')
# attendance_logger.setLevel(logging.INFO)

# # Async logging handler
# attendance_handler = AsyncLoggingHandler(log_queue)
# attendance_formatter = logging.Formatter('%(asctime)s - %(message)s', '%a %B %d %Y %I:%M:%S %p')
# attendance_handler.setFormatter(attendance_formatter)
# attendance_logger.addHandler(attendance_handler)

# # File handler for attendance logs
# attendance_file_handler = logging.FileHandler('attendance.log')
# attendance_file_handler.setFormatter(attendance_formatter)
# attendance_logger.addHandler(attendance_file_handler)

# # Error logger setup
# error_logger = logging.getLogger('error')
# error_logger.setLevel(logging.ERROR)
# error_handler = logging.FileHandler('error.log')
# error_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', '%a %B %d %Y %I:%M:%S %p')
# error_handler.setFormatter(error_formatter)
# error_logger.addHandler(error_handler)

# DEFAULT_KEY = [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]

# # Function to get UID from a card
# def get_uid(reader):
#     connection = None
#     try:
#         connection = reader.createConnection()
#         connection.connect()

#         get_uid_command = [0xFF, 0xCA, 0x00, 0x00, 0x00]
#         data, sw1, sw2 = connection.transmit(get_uid_command)

#         if sw1 == 0x90 and sw2 == 0x00:
#             uid = toHexString(data).replace(" ", "")
#             return uid
#     except NoCardException:
#         return None
#     except Exception as e:
#         error_logger.error(f"Error in get_uid for {reader}: {e}")
#         return None
#     finally:
#         if connection:
#             connection.disconnect()

# # Function to authenticate the card with the reader
# def authenticate(connection, sector):
#     try:
#         key = bytes(DEFAULT_KEY)
#         auth_command = [0xFF, 0x82, 0x00, 0x00, 0x06] + list(key)
#         connection.transmit(auth_command)

#         sector_auth_command = [0xFF, 0x86, 0x00, 0x00, 0x05, 0x01, 0x00, sector * 4, 0x60, 0x00]
#         connection.transmit(sector_auth_command)
#     except Exception as e:
#         error_logger.error(f"Authentication failed for sector {sector}: {e}")

# # Function to read a block from the card
# def read_block(connection, block_num):
#     try:
#         read_command = [0xFF, 0xB0, 0x00, block_num, 16]
#         data, sw1, sw2 = connection.transmit(read_command)
#         if sw1 != 0x90 or sw2 != 0x00:
#             error_logger.warning(f"Failed to read block {block_num}: {sw1} {sw2}")
#             return None
#         return data
#     except Exception as e:
#         error_logger.error(f"Error reading block {block_num}: {e}")
#         return None

# # Function to log attendance to the database (Commented out)
#  def log_attendance_to_db(student_id, expiry_date): 
#      connection = None
#      cursor = None
#      try:
#          connection = db_pool.get_connection()
#          cursor = connection.cursor()
#          cursor.callproc('test10', (student_id, expiry_date))
#          connection.commit()
#      except mysql.connector.Error as err:
#          error_logger.error(f"Database error: {err}")
#      finally:
#          if cursor:
#              cursor.close()
#          if connection:
#              connection.close()

# # Function to handle the card after scanning
# def handle_card(connection):
#     authenticate(connection, 0)
#     id_data_block = read_block(connection, 1)
#     if id_data_block and len(id_data_block) == 16:
#         id_data_ascii = ''.join(chr(byte) for byte in id_data_block if 32 <= byte <= 126)
#         expiry_date = id_data_ascii[:8]
#         student_id = id_data_ascii[8:16]
#         attendance_logger.info(f"Student ID: {student_id}, Expiry Date: {expiry_date}")
#          log_attendance_to_db(student_id, expiry_date)  

# # Function to handle the reader in a separate thread
# def reader_thread(reader, event, uid_old):
#     card_present = False
#     while True:
#         try:
#             uid = get_uid(reader)
#             if uid:
#                 if uid_old != uid:
#                     uid_old = uid
#                     connection = connect_reader(reader)
#                     if connection:
#                         handle_card(connection)
#                         event.set()  # Set event when card is scanned
#                     connection.disconnect()  # Disconnect after handling the card
#                 card_present = True
#             else:
#                 if card_present:
#                     uid_old = None
#                     card_present = False
#                     event.clear()  # Clear event if no card present
#         except Exception as e:
#             error_logger.error(f"Error in reader thread for {reader}: {e}")

#         event.wait(0.1)  # Efficient event wait instead of sleep

# # Function to connect to the reader
# def connect_reader(reader):
#     try:
#         connection = reader.createConnection()
#         connection.connect()  # Use the default protocol
#         return connection
#     except Exception as e:
#         error_logger.error(f"Failed to connect to reader {reader}: {e}")
#         return None

# # Main function to initialize readers and threads
# if __name__ == "__main__":
#     card_readers = readers()
#     if len(card_readers) < 2:
#         error_logger.error("Not enough readers found. At least two readers are required.")
#     else:
#         # Start event for each reader thread
#         uid_old_0 = None
#         uid_old_1 = None
#         event_0 = threading.Event()
#         event_1 = threading.Event()

#         thread_0 = threading.Thread(target=reader_thread, args=(card_readers[0], event_0, uid_old_0))
#         thread_1 = threading.Thread(target=reader_thread, args=(card_readers[1], event_1, uid_old_1))

#         thread_0.start()
#         thread_1.start()

#         thread_0.join()
#         thread_1.join()
import logging
import time
from smartcard.Exceptions import NoCardException
from smartcard.System import readers
from smartcard.util import toHexString
from dotenv import load_dotenv
import os
import threading
from queue import Queue
import mysql.connector
from mysql.connector import pooling

# Load environment variables
dotenv_path = '/etc/pi/conf/pablo.env'
load_dotenv(dotenv_path)

# Database configuration
db_config = {
    "password": os.getenv('DB_PASSWORD'),
    "user": os.getenv('DB_USER'),
    "host": os.getenv('DB_HOST'),
    "database": os.getenv('DB_NAME')
}
db_pool = pooling.MySQLConnectionPool(
    pool_name="attendance_pool",
    pool_size=5,
    **db_config
)

# Set up asynchronous logging
class AsyncLoggingHandler(logging.Handler):
    def __init__(self, queue):
        super().__init__()
        self.queue = queue
        self.listener_thread = threading.Thread(target=self._listen)
        self.listener_thread.daemon = True
        self.listener_thread.start()

    def _listen(self):
        while True:
            log_record = self.queue.get()
            if log_record is None:  # Sentinel to exit
                break
            self.handle(log_record)

    def emit(self, record):
        self.queue.put(record)

log_queue = Queue()
attendance_logger = logging.getLogger('attendance')
attendance_logger.setLevel(logging.INFO)

# Async logging handler
attendance_handler = AsyncLoggingHandler(log_queue)
attendance_formatter = logging.Formatter('%(asctime)s - %(message)s', '%a %B %d %Y %I:%M:%S %p')
attendance_handler.setFormatter(attendance_formatter)
attendance_logger.addHandler(attendance_handler)

# File handler for attendance logs
attendance_file_handler = logging.FileHandler('attendance.log')
attendance_file_handler.setFormatter(attendance_formatter)
attendance_logger.addHandler(attendance_file_handler)

# Error logger setup
error_logger = logging.getLogger('error')
error_logger.setLevel(logging.ERROR)
error_handler = logging.FileHandler('error.log')
error_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', '%a %B %d %Y %I:%M:%S %p')
error_handler.setFormatter(error_formatter)
error_logger.addHandler(error_handler)

DEFAULT_KEY = [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]

# Function to get UID from a card
def get_uid(reader):
    connection = None
    try:
        connection = reader.createConnection()
        connection.connect()

        get_uid_command = [0xFF, 0xCA, 0x00, 0x00, 0x00]
        data, sw1, sw2 = connection.transmit(get_uid_command)

        if sw1 == 0x90 and sw2 == 0x00:
            uid = toHexString(data).replace(" ", "")
            return uid
    except NoCardException:
        return None
    except Exception as e:
        error_logger.error(f"Error in get_uid for {reader}: {e}")
        return None
    finally:
        if connection:
            connection.disconnect()

# Function to authenticate the card with the reader
def authenticate(connection, sector):
    try:
        key = bytes(DEFAULT_KEY)
        auth_command = [0xFF, 0x82, 0x00, 0x00, 0x06] + list(key)
        connection.transmit(auth_command)

        sector_auth_command = [0xFF, 0x86, 0x00, 0x00, 0x05, 0x01, 0x00, sector * 4, 0x60, 0x00]
        connection.transmit(sector_auth_command)
    except Exception as e:
        error_logger.error(f"Authentication failed for sector {sector}: {e}")

# Function to read a block from the card
def read_block(connection, block_num):
    try:
        read_command = [0xFF, 0xB0, 0x00, block_num, 16]
        data, sw1, sw2 = connection.transmit(read_command)
        if sw1 != 0x90 or sw2 != 0x00:
            error_logger.warning(f"Failed to read block {block_num}: {sw1} {sw2}")
            return None
        return data
    except Exception as e:
        error_logger.error(f"Error reading block {block_num}: {e}")
        return None

# Function to log attendance to the database
def log_attendance_to_db(student_id, expiry_date):
    connection = None
    cursor = None
    try:
        connection = db_pool.get_connection()
        cursor = connection.cursor()
        cursor.callproc('bathroom_checkin_out', (student_id, expiry_date)) #original proceedure named test10
        connection.commit()
    except mysql.connector.Error as err:
        error_logger.error(f"Database error: {err}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

# Function to handle the card after scanning
def handle_card(connection):
    authenticate(connection, 0)
    id_data_block = read_block(connection, 1)
    if id_data_block and len(id_data_block) == 16:
        id_data_ascii = ''.join(chr(byte) for byte in id_data_block if 32 <= byte <= 126)
        expiry_date = id_data_ascii[:8]
        student_id = id_data_ascii[8:16]
        attendance_logger.info(f"Student ID: {student_id}, Expiry Date: {expiry_date}")
        log_attendance_to_db(student_id, expiry_date)

# Function to handle the reader in a separate thread
def reader_thread(reader, event, uid_old):
    card_present = False
    while True:
        try:
            uid = get_uid(reader)
            if uid:
                if uid_old != uid:
                    uid_old = uid
                    connection = connect_reader(reader)
                    if connection:
                        handle_card(connection)
                        event.set()  # Set event when card is scanned
                    connection.disconnect()  # Disconnect after handling the card
                card_present = True
            else:
                if card_present:
                    uid_old = None
                    card_present = False
                    event.clear()  # Clear event if no card present
        except Exception as e:
            error_logger.error(f"Error in reader thread for {reader}: {e}")

        event.wait(0.1)  # Efficient event wait instead of sleep

# Function to connect to the reader
def connect_reader(reader):
    try:
        connection = reader.createConnection()
        connection.connect()  # Use the default protocol
        return connection
    except Exception as e:
        error_logger.error(f"Failed to connect to reader {reader}: {e}")
        return None

# Main function to initialize readers and threads
if __name__ == "__main__":
    card_readers = readers()
    if len(card_readers) < 2:
        error_logger.error("Not enough readers found. At least two readers are required.")
    else:
        # Start event for each reader thread
        uid_old_0 = None
        uid_old_1 = None
        event_0 = threading.Event()
        event_1 = threading.Event()

        thread_0 = threading.Thread(target=reader_thread, args=(card_readers[0], event_0, uid_old_0))
        thread_1 = threading.Thread(target=reader_thread, args=(card_readers[1], event_1, uid_old_1))

        thread_0.start()
        thread_1.start()

        thread_0.join()
        thread_1.join()
