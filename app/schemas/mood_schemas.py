from pydantic import BaseModel, ConfigDict, field_validator

class MoodValidator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mood: str
    slug: str

    @field_validator('mood')
    @classmethod
    def validate_mood(cls, value):
        if not value.strip():
            raise ValueError("Mood cannot be empty")

        return value


