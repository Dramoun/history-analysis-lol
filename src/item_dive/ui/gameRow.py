from customtkinter import CTk, CTkFrame, CTkEntry, CTkLabel
from item_dive.models import AppFonts, MatchDto

class GameRow(CTkFrame):
  def __init__(self, master: CTk, fonts: AppFonts, rowData: MatchDto, **kwargs) -> None:
    super().__init__(master, **kwargs)
    self.__appFonts = fonts

    self.userName = CTkEntry(
      self,
      placeholder_text="Enter user name",
      font=self.__appFonts.text
    )

    self.userTag = CTkEntry(
      self,
      placeholder_text="Enter user tag",
      font=self.__appFonts.text
    )

    self.tagDevider = CTkLabel(
      self,
      text="#",
      font=self.__appFonts.text
    )

    self.userName.pack(side="left", fill="x", expand=True)
    self.tagDevider.pack(side="left", padx=10)
    self.userTag.pack(side="left", fill="x", expand=True)

  def set(self, username: str, tag: str) -> None:
    self.userName.delete(0, "end")
    self.userName.insert(0, username)

    self.userTag.delete(0, "end")
    self.userTag.insert(0, tag)
  
  def get(self) -> tuple[str, str]:
    return (
      self.userName.get(),
      self.userTag.get()
    )


