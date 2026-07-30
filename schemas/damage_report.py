from pydantic import BaseModel, Field
from typing import List, Optional

class DamageReport(BaseModel):
    """
    User damage report containing problem description and images.
    """
    problem_description: str = Field(
        ...,
        description="Natural language description of the problem or damage."
    )
    image_paths: Optional[List[str]] = Field(
        default=None,
        description="Optional list of image file paths or base64 strings showing the damage."
    )
