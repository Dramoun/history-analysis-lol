import customtkinter as ctk
from contextlib import ExitStack
from item_dive.api import RiotApiClient

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
  def __init__(self):
    super().__init__()

    self.geometry("600x500")
    self.title("Item Dive")
    self.grid_columnconfigure((0, 0), weight=1)   

    self.textFont = ctk.CTkFont(size=14)
    self.titleFont = ctk.CTkFont(size=24, weight="bold")
    self.appContext = ExitStack()
    self.apiClient = self.appContext.enter_context(RiotApiClient())
    
    self.protocol("WM_DELETE_WINDOW", self.onClose)

    # Widgets
    self.titleText = ctk.CTkLabel(
      self,
      text="You are SUPER smart",
      font=self.titleFont
    )
    
    self.text = ctk.CTkLabel(
      self,
      text="Lorem impsum",
      font=self.textFont,
      bg_color="white"
    )

    self.button = ctk.CTkButton(
      self,
      text="Click me",
      command=self.button_click
    )

    self.textbox = ctk.CTkTextbox(self)
    #self.textbox.configure(state="disabled")  # configure textbox to be read-only

    self.text.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
    self.titleText.grid(row=2, column=0, padx=50, pady=30)
    self.button.grid(row=3, column=0, padx=20, pady=10)
    self.textbox.grid(row=4, column=0)

  def onClose(self) -> None:
    try:
      self.appContext.close()
    finally:
      self.destroy()

  def button_click(self):
    self.textbox.insert("0.0", "(button cliked)")  # insert at line 0 character 0
