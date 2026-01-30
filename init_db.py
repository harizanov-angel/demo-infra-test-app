import logging
import time
import db_utils

logging.basicConfig(level=logging.INFO, format='[init_db] %(message)s')

def init_db():
    conn = db_utils.get_db_connection()
    if not conn:
        return False
    try:
        cur = conn.cursor()
        
        # Check if table exists
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' AND table_name = 'votes'
            )
        """)
        exists = cur.fetchone()[0]
        
        if not exists:
            logging.info("Table 'votes' does not exist, creating it...")
            cur.execute('''
                CREATE TABLE votes (
                    id SERIAL PRIMARY KEY,
                    animal VARCHAR(10) NOT NULL,
                    count INTEGER DEFAULT 0
                )
            ''')
            # Insert initial data
            cur.execute("INSERT INTO votes (animal, count) VALUES ('dogs', 0), ('cats', 0)")
            logging.info("Inserted initial vote data")
        else:
            logging.info("Table 'votes' already exists")
        
        conn.commit()
        cur.close()
        conn.close()
        logging.info("Database initialization successful")
        return True
    except Exception as e:
        logging.error(f"Database initialization error: {e}")
        return False


def main():
    max_attempts = 5
    delay = 5
    for attempt in range(1, max_attempts + 1):
        logging.info(f"Attempt {attempt}/{max_attempts} to initialize database")
        if init_db():
            logging.info("Database initialization successful!")
            return
        logging.warning(f"Database not ready, retrying in {delay} seconds...")
        time.sleep(delay)
        delay *= 2
    logging.error("Failed to initialize database after multiple attempts")
    exit(1)

if __name__ == '__main__':
    main()
