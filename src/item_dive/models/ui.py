from customtkinter import CTkFont
from pydantic import BaseModel, ConfigDict

class AppFonts(BaseModel):
  model_config = ConfigDict(arbitrary_types_allowed=True)

  text: CTkFont
  title: CTkFont

