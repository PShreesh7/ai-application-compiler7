from pydantic import BaseModel, ConfigDict

class StrictBaseModel(BaseModel):
    """
    Base model ensuring strict Pydantic rules across the pipeline.
    - extra="forbid": Prevents passing fields not defined in the schema.
    - strict=True: Enforces strict type checking (e.g., no string-to-int coercion).
    - validate_assignment=True: Validates data upon assignment, not just initialization.
    """
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True
    )
