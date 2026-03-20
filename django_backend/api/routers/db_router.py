import logging
from django.db import connections
from django.db.utils import OperationalError

logger = logging.getLogger('api.failover')

class DatabaseRouter:
    def db_for_read(self, model, **hints):
        import os
        from django.conf import settings
        primary_db_path = settings.DATABASES['default']['NAME']
        
        # Check if file exists to avoid auto-creation of empty DB
        if not os.path.exists(primary_db_path):
            logger.warning(f"Failover: Primary DB file NOT FOUND at {primary_db_path}. Switching to backup.")
            return 'backup'
            
        try:
            connections['default'].ensure_connection()
            return 'default'
        except OperationalError:
            logger.warning("Failover: Primary DB OperationalError. Switching to backup.")
            return 'backup'

    def db_for_write(self, model, **hints):
        # We manually mirror writes in model.save()
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return True
