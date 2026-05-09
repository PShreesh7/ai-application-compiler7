from app.schemas.database import DatabaseSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)

def validate_database_schema(schema: DatabaseSchema) -> bool:
    """
    Validates database schema for structural integrity, duplicate tables, and orphan relations.
    Raises ValueError on validation failure.
    """
    table_names = [t.name.lower() for t in schema.tables]
    
    # 1. Check for Duplicate Tables
    if len(table_names) != len(set(table_names)):
        duplicates = list(set([x for x in table_names if table_names.count(x) > 1]))
        raise ValueError(f"Duplicate tables found: {duplicates}")
        
    # 2. Check for Orphan Relations & Primary Keys
    for table in schema.tables:
        for relation in table.relationships:
            target = relation.target_table.lower()
            if target not in table_names:
                raise ValueError(f"Orphan relation in table '{table.name}': Target table '{relation.target_table}' does not exist in schema.")
            
        # 3. Check for Primary Keys
        has_pk = any(f.is_primary_key for f in table.fields)
        if not has_pk:
            raise ValueError(f"Table '{table.name}' must have at least one primary key field.")

    return True
