"""
Database Manager
Handles database operations for storing and retrieving detection results
"""

import os
import json
import sqlite3
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid
import urllib.parse

logger = logging.getLogger(__name__)

class DatabaseManager:
    """
    Database manager for certificate detection system
    """
    
    def __init__(self, db_path: str = None):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        # Resolve from env DATABASE_URL if provided; support sqlite:///path.db
        env_url = os.environ.get('DATABASE_URL')
        if db_path:
            self.db_path = db_path
        elif env_url:
            # Only sqlite is supported in this lightweight manager
            if env_url.startswith('sqlite:///'):
                self.db_path = env_url.replace('sqlite:///','',1)
            elif env_url.startswith('sqlite://'):
                # In-memory or relative
                self.db_path = env_url.replace('sqlite://','',1)
                if self.db_path == '':
                    self.db_path = ':memory:'
            else:
                logger.warning('Only sqlite is supported. Falling back to local sqlite file.')
                self.db_path = 'certificate_detection.db'
        else:
            self.db_path = 'certificate_detection.db'
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create detection results table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS detection_results (
                        id TEXT PRIMARY KEY,
                        filename TEXT NOT NULL,
                        detection_results TEXT NOT NULL,
                        analysis TEXT NOT NULL,
                        confidence_score REAL,
                        verdict TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create training sessions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS training_sessions (
                        id TEXT PRIMARY KEY,
                        status TEXT NOT NULL,
                        progress REAL DEFAULT 0.0,
                        current_epoch INTEGER DEFAULT 0,
                        total_epochs INTEGER DEFAULT 0,
                        metrics TEXT,
                        start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        end_time TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create statistics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS statistics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        total_detections INTEGER DEFAULT 0,
                        authentic_count INTEGER DEFAULT 0,
                        fake_count INTEGER DEFAULT 0,
                        suspicious_count INTEGER DEFAULT 0,
                        average_confidence REAL DEFAULT 0.0,
                        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create index for faster queries
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_detection_results_created_at 
                    ON detection_results(created_at)
                ''')
                
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_detection_results_verdict 
                    ON detection_results(verdict)
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
    
    def save_detection_result(self, filename: str, results: Dict, analysis: Dict) -> str:
        """
        Save detection result to database
        
        Args:
            filename: Name of the processed file
            results: Detection results
            analysis: Analysis results
            
        Returns:
            str: Result ID
        """
        try:
            result_id = str(uuid.uuid4())
            confidence_score = analysis.get('confidence_score', 0.0)
            verdict = analysis.get('verdict', 'unknown')
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO detection_results 
                    (id, filename, detection_results, analysis, confidence_score, verdict)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    result_id,
                    filename,
                    json.dumps(results),
                    json.dumps(analysis),
                    confidence_score,
                    verdict
                ))
                
                conn.commit()
                logger.info(f"Detection result saved with ID: {result_id}")
                
                # Update statistics
                self._update_statistics()
                
                return result_id
                
        except Exception as e:
            logger.error(f"Error saving detection result: {str(e)}")
            return None
    
    def get_detection_result(self, result_id: str) -> Optional[Dict]:
        """
        Retrieve detection result by ID
        
        Args:
            result_id: Result ID
            
        Returns:
            Dict: Detection result or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, filename, detection_results, analysis, 
                           confidence_score, verdict, created_at
                    FROM detection_results 
                    WHERE id = ?
                ''', (result_id,))
                
                row = cursor.fetchone()
                
                if row:
                    return {
                        'id': row[0],
                        'filename': row[1],
                        'detection_results': json.loads(row[2]),
                        'analysis': json.loads(row[3]),
                        'confidence_score': row[4],
                        'verdict': row[5],
                        'created_at': row[6]
                    }
                
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving detection result: {str(e)}")
            return None
    
    def get_all_results(self, page: int = 1, per_page: int = 10) -> Dict:
        """
        Get all detection results with pagination
        
        Args:
            page: Page number (1-based)
            per_page: Number of results per page
            
        Returns:
            Dict: Paginated results
        """
        try:
            offset = (page - 1) * per_page
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get total count
                cursor.execute('SELECT COUNT(*) FROM detection_results')
                total = cursor.fetchone()[0]
                
                # Get paginated results
                cursor.execute('''
                    SELECT id, filename, detection_results, analysis, 
                           confidence_score, verdict, created_at
                    FROM detection_results 
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                ''', (per_page, offset))
                
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    results.append({
                        'id': row[0],
                        'filename': row[1],
                        'detection_results': json.loads(row[2]),
                        'analysis': json.loads(row[3]),
                        'confidence_score': row[4],
                        'verdict': row[5],
                        'created_at': row[6]
                    })
                
                total_pages = (total + per_page - 1) // per_page
                
                return {
                    'data': results,
                    'total': total,
                    'page': page,
                    'per_page': per_page,
                    'pages': total_pages
                }
                
        except Exception as e:
            logger.error(f"Error retrieving all results: {str(e)}")
            return {'data': [], 'total': 0, 'page': page, 'per_page': per_page, 'pages': 0}
    
    def get_statistics(self) -> Dict:
        """
        Get detection statistics
        
        Returns:
            Dict: Statistics data
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get basic statistics
                cursor.execute('''
                    SELECT COUNT(*) as total,
                           SUM(CASE WHEN verdict = 'authentic' THEN 1 ELSE 0 END) as authentic,
                           SUM(CASE WHEN verdict = 'likely_authentic' THEN 1 ELSE 0 END) as likely_authentic,
                           SUM(CASE WHEN verdict = 'suspicious' THEN 1 ELSE 0 END) as suspicious,
                           SUM(CASE WHEN verdict = 'likely_fake' THEN 1 ELSE 0 END) as fake,
                           AVG(confidence_score) as avg_confidence
                    FROM detection_results
                ''')
                
                row = cursor.fetchone()
                
                if row:
                    stats = {
                        'total_detections': row[0] or 0,
                        'authentic_count': row[1] or 0,
                        'likely_authentic_count': row[2] or 0,
                        'suspicious_count': row[3] or 0,
                        'fake_count': row[4] or 0,
                        'average_confidence': row[5] or 0.0,
                        'last_updated': datetime.now().isoformat()
                    }
                    
                    # Calculate percentages
                    total = stats['total_detections']
                    if total > 0:
                        stats['authentic_percentage'] = (stats['authentic_count'] / total) * 100
                        stats['likely_authentic_percentage'] = (stats['likely_authentic_count'] / total) * 100
                        stats['suspicious_percentage'] = (stats['suspicious_count'] / total) * 100
                        stats['fake_percentage'] = (stats['fake_count'] / total) * 100
                    else:
                        stats['authentic_percentage'] = 0.0
                        stats['likely_authentic_percentage'] = 0.0
                        stats['suspicious_percentage'] = 0.0
                        stats['fake_percentage'] = 0.0
                    
                    return stats
                
                return {
                    'total_detections': 0,
                    'authentic_count': 0,
                    'likely_authentic_count': 0,
                    'suspicious_count': 0,
                    'fake_count': 0,
                    'average_confidence': 0.0,
                    'authentic_percentage': 0.0,
                    'likely_authentic_percentage': 0.0,
                    'suspicious_percentage': 0.0,
                    'fake_percentage': 0.0,
                    'last_updated': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Error retrieving statistics: {str(e)}")
            return {}
    
    def save_training_session(self, training_id: str, status: str, progress: float = 0.0,
                            current_epoch: int = 0, total_epochs: int = 0, 
                            metrics: Dict = None) -> bool:
        """
        Save or update training session
        
        Args:
            training_id: Training session ID
            status: Current status
            progress: Training progress (0.0 to 1.0)
            current_epoch: Current epoch
            total_epochs: Total epochs
            metrics: Training metrics
            
        Returns:
            bool: True if saved successfully
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if training session exists
                cursor.execute('SELECT id FROM training_sessions WHERE id = ?', (training_id,))
                exists = cursor.fetchone()
                
                if exists:
                    # Update existing session
                    cursor.execute('''
                        UPDATE training_sessions 
                        SET status = ?, progress = ?, current_epoch = ?, 
                            total_epochs = ?, metrics = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (
                        status, progress, current_epoch, total_epochs,
                        json.dumps(metrics) if metrics else None, training_id
                    ))
                else:
                    # Insert new session
                    cursor.execute('''
                        INSERT INTO training_sessions 
                        (id, status, progress, current_epoch, total_epochs, metrics)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        training_id, status, progress, current_epoch, total_epochs,
                        json.dumps(metrics) if metrics else None
                    ))
                
                conn.commit()
                return True
                
        except Exception as e:
            logger.error(f"Error saving training session: {str(e)}")
            return False
    
    def get_training_session(self, training_id: str) -> Optional[Dict]:
        """
        Get training session by ID
        
        Args:
            training_id: Training session ID
            
        Returns:
            Dict: Training session data or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, status, progress, current_epoch, total_epochs,
                           metrics, start_time, end_time, created_at
                    FROM training_sessions 
                    WHERE id = ?
                ''', (training_id,))
                
                row = cursor.fetchone()
                
                if row:
                    return {
                        'id': row[0],
                        'status': row[1],
                        'progress': row[2],
                        'current_epoch': row[3],
                        'total_epochs': row[4],
                        'metrics': json.loads(row[5]) if row[5] else {},
                        'start_time': row[6],
                        'end_time': row[7],
                        'created_at': row[8]
                    }
                
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving training session: {str(e)}")
            return None
    
    def get_all_training_sessions(self, page: int = 1, per_page: int = 10, status_filter: str = None) -> Dict:
        """
        Get all training sessions with pagination and optional status filtering
        
        Args:
            page: Page number (1-based)
            per_page: Number of items per page
            status_filter: Optional status filter (e.g., 'training', 'completed', 'failed')
            
        Returns:
            Dict: Paginated training sessions with metadata
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Build query with optional status filter
                base_query = 'FROM training_sessions'
                count_query = 'SELECT COUNT(*) FROM training_sessions'
                params = []
                
                if status_filter:
                    base_query += ' WHERE status = ?'
                    count_query += ' WHERE status = ?'
                    params.append(status_filter)
                
                # Get total count
                cursor.execute(count_query, params)
                total = cursor.fetchone()[0]
                
                # Calculate pagination
                offset = (page - 1) * per_page
                pages = (total + per_page - 1) // per_page
                
                # Get paginated results
                select_query = f'''
                    SELECT id, status, progress, current_epoch, total_epochs,
                           metrics, start_time, end_time, created_at
                    {base_query}
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                '''
                
                cursor.execute(select_query, params + [per_page, offset])
                rows = cursor.fetchall()
                
                # Format results
                sessions = []
                for row in rows:
                    sessions.append({
                        'id': row[0],
                        'status': row[1],
                        'progress': row[2],
                        'current_epoch': row[3],
                        'total_epochs': row[4],
                        'metrics': json.loads(row[5]) if row[5] else {},
                        'start_time': row[6],
                        'end_time': row[7],
                        'created_at': row[8]
                    })
                
                return {
                    'data': sessions,
                    'total': total,
                    'page': page,
                    'per_page': per_page,
                    'pages': pages
                }
                
        except Exception as e:
            logger.error(f"Error retrieving training sessions: {str(e)}")
            return {'data': [], 'total': 0, 'page': page, 'per_page': per_page, 'pages': 0}
    
    def _update_statistics(self):
        """Update statistics table"""
        try:
            stats = self.get_statistics()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO statistics 
                    (id, total_detections, authentic_count, fake_count, 
                     suspicious_count, average_confidence, last_updated)
                    VALUES (1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    stats.get('total_detections', 0),
                    stats.get('authentic_count', 0) + stats.get('likely_authentic_count', 0),
                    stats.get('fake_count', 0),
                    stats.get('suspicious_count', 0),
                    stats.get('average_confidence', 0.0)
                ))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"Error updating statistics: {str(e)}")
    
    def delete_result(self, result_id: str) -> bool:
        """
        Delete detection result
        
        Args:
            result_id: Result ID to delete
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('DELETE FROM detection_results WHERE id = ?', (result_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    self._update_statistics()
                    return True
                
                return False
                
        except Exception as e:
            logger.error(f"Error deleting result: {str(e)}")
            return False
    
    def cleanup_old_results(self, days: int = 30) -> int:
        """
        Clean up old detection results
        
        Args:
            days: Number of days to keep results
            
        Returns:
            int: Number of deleted records
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    DELETE FROM detection_results 
                    WHERE created_at < datetime('now', '-{} days')
                '''.format(days))
                
                deleted_count = cursor.rowcount
                conn.commit()
                
                if deleted_count > 0:
                    self._update_statistics()
                
                return deleted_count
                
        except Exception as e:
            logger.error(f"Error cleaning up old results: {str(e)}")
            return 0
