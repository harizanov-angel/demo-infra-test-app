from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
import logging
import psycopg2
import os

import db_utils

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')

@app.route('/')
def index():
    conn = db_utils.get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("SELECT animal, count FROM votes ORDER BY animal")
            votes = dict(cur.fetchall())
            cur.close()
            conn.close()
            return render_template('index.html', votes=votes)
        except Exception as e:
            logging.error(f"Error fetching votes: {e}")
            return render_template('index.html', votes={'dogs': 0, 'cats': 0})
    return render_template('index.html', votes={'dogs': 0, 'cats': 0})

@app.route('/vote/<animal>')
def vote(animal):
    """Handle voting"""
    if animal not in ['dogs', 'cats']:
        flash('Invalid vote!', 'error')
        return redirect(url_for('index'))
    
    conn = db_utils.get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("UPDATE votes SET count = count + 1 WHERE animal = %s", (animal,))
            conn.commit()
            cur.close()
            conn.close()
            flash(f'Vote for {animal} recorded!', 'success')
        except Exception as e:
            error_msg = str(e)
            print(f"Error recording vote: {error_msg}")
            flash(f'Error recording vote: {error_msg}', 'error')
    else:
        flash('Database connection error!', 'error')
    
    return redirect(url_for('index'))

@app.route('/health')
def health():                                                                                           
    """Health check endpoint"""                                                                                                                                                                                                                                                                
    try:                                                                                                        
        # Test database connection
        conn = db_utils.get_db_connection()
        if conn:
            conn.close()
            return {'status': 'healthy', 'database': 'connected'}, 200
        else:
            return {'status': 'unhealthy', 'database': 'disconnected'}, 503
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}, 503
    
# Don't do this on production kids! This is just for demonstration purposes.
@app.route('/memory-stress')
def memory_stress():
    """Simulate memory usage by allocating a large list."""
    big_list = [0] * 10**7  # Adjust this number to increase memory consumption
    return "Memory stress test started", 200

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('FLASK_DEBUG', '0') == '1'
    app.run(host='0.0.0.0', port=port, debug=debug_mode) 