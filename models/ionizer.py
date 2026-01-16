"""
Ionizer Data Models and Business Logic
WHY: Encapsulates all ionizer-related database operations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from database.db_setup import get_connection
from datetime import datetime
import sqlite3


class Ionizer:
    """Manages ionizer master data (static attributes)"""
    
    @staticmethod
    def create(ionizer_id, location=None, model=None):
        """
        Register a new ionizer
        WHY: Returns success/failure to handle duplicates gracefully
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        
        try:
            cursor.execute('''
                INSERT INTO ionizers (ionizer_id, location, model, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (ionizer_id, location, model, now, now))
            
            conn.commit()
            conn.close()
            return True, "Ionizer registered successfully"
            
        except sqlite3.IntegrityError:
            conn.close()
            return False, f"Ionizer ID '{ionizer_id}' already exists"
    
    @staticmethod
    def get_all():
        """
        Retrieve all registered ionizers
        WHY: Used for dropdown population in UI
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ionizer_id, location, model, created_at
            FROM ionizers
            ORDER BY ionizer_id
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    @staticmethod
    def get_by_id(ionizer_id):
        """Retrieve a single ionizer's details"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ionizer_id, location, model, created_at, updated_at
            FROM ionizers
            WHERE ionizer_id = ?
        ''', (ionizer_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    @staticmethod
    def update(ionizer_id, location=None, model=None):
        """Update ionizer metadata"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE ionizers
            SET location = ?, model = ?, updated_at = ?
            WHERE ionizer_id = ?
        ''', (location, model, datetime.now().isoformat(), ionizer_id))
        
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        
        return affected > 0


class IonizerMeasurement:
    """Manages ionizer time-series measurement data"""
    
    @staticmethod
    def create(ionizer_id, measurement_date, frequency, 
               decay_positive, decay_negative, 
               balance_positive, balance_negative):
        """
        Record a new measurement
        
        WHY composite unique constraint: Prevents accidental duplicate entries
        for the same ionizer and month, maintaining data integrity
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        # Verify ionizer exists
        cursor.execute('SELECT 1 FROM ionizers WHERE ionizer_id = ?', (ionizer_id,))
        if not cursor.fetchone():
            conn.close()
            return False, f"Ionizer '{ionizer_id}' not found. Please register it first."
        
        try:
            cursor.execute('''
                INSERT INTO ionizer_measurements 
                (ionizer_id, measurement_date, frequency, 
                 decay_positive, decay_negative, 
                 balance_positive, balance_negative, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (ionizer_id, measurement_date, frequency,
                  decay_positive, decay_negative,
                  balance_positive, balance_negative,
                  datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            return True, "Measurement saved successfully"
            
        except sqlite3.IntegrityError as e:
            conn.close()
            if 'UNIQUE constraint failed' in str(e):
                return False, f"A {frequency} measurement for {ionizer_id} on {measurement_date} already exists"
            return False, str(e)
    
    @staticmethod
    def get_by_ionizer(ionizer_id, frequency=None, start_date=None, end_date=None):
        """
        Retrieve measurements for a specific ionizer with optional filters
        
        WHY flexible filtering: Supports various report requirements
        (monthly trends, quarterly summaries, annual reports)
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT id, ionizer_id, measurement_date, frequency,
                   decay_positive, decay_negative,
                   balance_positive, balance_negative,
                   created_at
            FROM ionizer_measurements
            WHERE ionizer_id = ?
        '''
        params = [ionizer_id]
        
        if frequency:
            query += ' AND frequency = ?'
            params.append(frequency)
        
        if start_date:
            query += ' AND measurement_date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND measurement_date <= ?'
            params.append(end_date)
        
        query += ' ORDER BY measurement_date DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    @staticmethod
    def get_all(frequency=None, start_date=None, end_date=None):
        """
        Retrieve all measurements with optional filters
        WHY: Used for aggregated reports across all ionizers
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT m.id, m.ionizer_id, m.measurement_date, m.frequency,
                   m.decay_positive, m.decay_negative,
                   m.balance_positive, m.balance_negative,
                   m.created_at,
                   i.location, i.model
            FROM ionizer_measurements m
            JOIN ionizers i ON m.ionizer_id = i.ionizer_id
            WHERE 1=1
        '''
        params = []
        
        if frequency:
            query += ' AND m.frequency = ?'
            params.append(frequency)
        
        if start_date:
            query += ' AND m.measurement_date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND m.measurement_date <= ?'
            params.append(end_date)
        
        query += ' ORDER BY m.measurement_date DESC, m.ionizer_id'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    @staticmethod
    def delete(measurement_id):
        """
        Delete a measurement by ID
        WHY: Allows correction of data entry errors
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM ionizer_measurements WHERE id = ?', (measurement_id,))
        
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        
        return affected > 0