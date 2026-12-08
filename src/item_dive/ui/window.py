import customtkinter as ctk
from contextlib import ExitStack
from httpx import HTTPStatusError
from item_dive.api import RiotApiClient
from item_dive.logger import getLogger
from item_dive.models import AppFonts, MatchDto
from .usernameInput import UsernameInput

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
  __logger = getLogger(__name__)

  def __init__(self):
    super().__init__()
    self.__logger.info("---- Initializing new Window ----")
    self.geometry("1000x800")
    self.title("Item Dive")
    self.grid_columnconfigure((0, 0), weight=1)   

    self.textFont = ctk.CTkFont(size=14)
    self.titleFont = ctk.CTkFont(size=24, weight="bold")
    self.__appFonts = AppFonts(
      text=self.textFont,
      title=self.titleFont
    )
    
    self.appContext = ExitStack()
    self.apiClient = self.appContext.enter_context(RiotApiClient())
    
    self.protocol("WM_DELETE_WINDOW", self.onClose)

    # Widgets
    self.messageText = ctk.CTkLabel(
      self,
      text="Lorem impsum",
      font=self.textFont,
      text_color="black",
      bg_color="white"
    )
    
    self.titleText = ctk.CTkLabel(
      self,
      text="You are SUPER smart",
      font=self.titleFont
    )
    
    self.usernameInput = UsernameInput(self, self.__appFonts)
    self.button = ctk.CTkButton(
      self,
      text="Click me",
      command=self.button_click
    )
    
    self.tokenPresent = ctk.BooleanVar(value=self.apiClient.tokenPresentCheck())
    self.tokenButton = ctk.CTkButton(
      self,
      text="Add token",
      command=self.__openTokenAddWindow,
      font=self.__appFonts.text
    )
    self.tokenPresent.trace_add(
      "write",
      self.__onTokenChange
    )

    self.textbox = ctk.CTkTextbox(self)

    self.messageText.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
    self.titleText.grid(row=2, column=0, padx=50, pady=30)
    self.usernameInput.grid(row=3, column=0)
    self.button.grid(row=4, column=0, padx=20, pady=10)
    self.tokenButton.grid(row=4, column=1)
    self.textbox.grid(row=5, column=0)
  
  def __openTokenAddWindow(self) -> None:
    window = ctk.CTkToplevel(self)
    window.geometry("300x200")

    entry = ctk.CTkEntry(
      window,
      placeholder_text="Token here"
    )
    entry.pack(pady=20)

    def submit():
      text = entry.get()
      self.apiClient.tokenSet(text)

      if text.strip():
        self.tokenPresent.set(True)
        window.destroy()

    ctk.CTkButton(
        window,
        text="Add",
        command=submit
    ).pack()

  def __onTokenChange(self, *args) -> None:
    if self.tokenPresent.get():
      self.tokenButton.grid_forget()
    else:
      self.tokenButton.grid(row=4, column=1)
  
  def onClose(self) -> None:
    try:
      self.appContext.close()
    finally:
      self.destroy()

  def button_click(self):
    fullUsername = self.usernameInput.get()
    self.textbox.delete(0.0, "end")

    try:
      #TODO: getting value error here
      userGameIds = self.apiClient.getMatchIds(
        gameName=fullUsername[0],
        tagLine=fullUsername[1]
      )

      userGames: list[MatchDto] = []

      for id in userGameIds:
        userGames.append(self.apiClient.getMatchInfo(id))
      
      self.textbox.insert("0.0", f"{str(userGames)}")

    except HTTPStatusError as e:
      if e.response.status_code == 403:
        self.messageText.configure(text="Missing token")
        self.tokenPresent.set(False)
      
      else:
        raise
    except ValueError:
      self.messageText.configure(text="Value error")
      self.tokenPresent.set(False)

    except Exception:
      raise

