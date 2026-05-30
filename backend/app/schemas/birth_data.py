from pydantic import BaseModel, field_validator


class BirthData(BaseModel):
    name: str
    date: str
    time: str
    place: str

    @field_validator("date")
    @classmethod
    def validate_date(cls,value):
        parts = value.split("-")

        if len(parts) != 3:
            raise ValueError("Date must be in the format YYYY-MM-DD")

        return value
        
    @field_validator("time")
    @classmethod
    def validate_time(cls,value):
        parts = value.split(":")

        if len(parts) != 2:
            raise ValueError("Time must be in the format HH:MM")

        return value




