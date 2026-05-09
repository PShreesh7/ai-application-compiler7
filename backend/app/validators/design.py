from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)

def validate_design_against_intent(intent: IntentSchema, design: SystemDesignSchema):
    """
    Validates that the design schema does not hallucinate entities or roles
    that are completely un-aligned with the intent schema.
    """
    # 1. Check Entities
    intent_entities = set(e.lower() for e in intent.entities)
    design_entities = set(e.lower() for e in design.entities)
    
    # We enforce that design entities shouldn't invent wildly new business entities 
    hallucinated_entities = design_entities - intent_entities
    if hallucinated_entities:
        logger.warning(f"Design contains potentially hallucinated entities: {hallucinated_entities}")
        # Enforcing strict subset rule as requested
        raise ValueError(f"Hallucinated entities found: {hallucinated_entities}. Entities must be from: {intent_entities}")
        
    # 2. Check Roles in Permissions
    intent_roles = set(r.lower() for r in intent.roles)
    design_roles = set(r.lower() for r in design.permissions.keys())
    
    hallucinated_roles = design_roles - intent_roles
    if hallucinated_roles:
        raise ValueError(f"Hallucinated roles found in permissions: {hallucinated_roles}. Must be subset of {intent_roles}")

    return True
