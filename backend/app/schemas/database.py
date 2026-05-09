from typing import List
from pydantic import Field
from app.schemas.base import StrictBaseModel
from app.schemas.enums import FieldType, RelationshipType

class DbField(StrictBaseModel):
    name: str = Field(..., min_length=1)
    type: FieldType
    is_primary_key: bool = Field(default=False)
    is_nullable: bool = Field(default=False)
    is_unique: bool = Field(default=False)

class DbRelationship(StrictBaseModel):
    type: RelationshipType
    target_table: str = Field(..., min_length=1)
    foreign_key: str = Field(..., min_length=1)

class DbTable(StrictBaseModel):
    name: str = Field(..., min_length=1)
    fields: List[DbField] = Field(..., min_length=1)
    relationships: List[DbRelationship] = Field(default_factory=list)

class DatabaseSchema(StrictBaseModel):
    tables: List[DbTable] = Field(..., min_length=1)
