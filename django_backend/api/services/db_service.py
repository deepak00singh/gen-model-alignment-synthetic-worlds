from django.db import connections
from django.db.utils import OperationalError

class DBService:
    @staticmethod
    def get_health():
        status = {"primary_db": "down", "backup_db": "down"}
        try:
            connections['default'].ensure_connection()
            status["primary_db"] = "working"
        except OperationalError:
            pass
            
        try:
            connections['backup'].ensure_connection()
            status["backup_db"] = "active" if status["primary_db"] == "down" else "working"
        except OperationalError:
            pass
            
        return status
