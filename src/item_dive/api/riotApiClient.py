from pathlib import Path
import tempfile
from urllib.parse import quote
from httpx import Response, Client
from datetime import datetime, timezone, timedelta

import httpx
from item_dive.logger import getLogger
from item_dive.models import ServerUserData, UserIdData
from item_dive.models.riotApi import MatchDto


class RiotApiClient(Client):
  __logger = getLogger(__name__)
  
  def __init__(self):
    self.__tokenLocation = Path(tempfile.gettempdir()) / "py-i-d"
    self.__token = ""
       
    super().__init__(
      base_url="https://",
      timeout=20.0,
      headers={
        "User-Agent": "ItemDive/1.0",
        "X-Riot-Token": self.__token
      }
    )

  def __tokenPresentCheck(self) -> bool:
    if self.__token != "":
      self.__logger.info("Token present")
      return True

    tokenRead = self.__tokenRead()

    if tokenRead == "":
      self.__logger.warning("Token not found")
      return False

    self.__token = tokenRead
    self.__logger.info("Token file found with token")
    
    return True
    
  def __tokenRead(self) -> str:
    try:
      with open(self.__tokenLocation, "r", encoding="utf-8") as file:
        return file.readline().strip()
    except FileNotFoundError:
      self.__logger.warning("Token file missing")
      return ""

  def tokenAdd(self, token: str) -> None:
    self.__token = token

    with open(self.__tokenLocation, "w", encoding="utf-8") as file:
      file.write(token)

    self.__logger.info("Token saved")

  def myRequest(self, method: str, path: str, params: dict | None = None) -> Response:
    if not self.__tokenPresentCheck():
      raise ValueError("Error: token is missing")

    response = self.request(
      method=method,
      url=path,
      params=params
    )
    
    try:
      response.raise_for_status()
    except httpx.HTTPStatusError:
      self.__logger.exception(f"HTTP error on path: {path}")
      raise

    return response
  
  def getPUUID(self, gameName: str, tagLine: str) -> UserIdData:
    response = self.myRequest(
      method="get",
      path=f"europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{self.__qArg(gameName)}/{self.__qArg(tagLine)}"
    )
    return UserIdData.model_validate_json(response.text)


  def getUser(self, gameName: str, tagLine: str) -> ServerUserData:
    puuid = self.getPUUID(gameName, tagLine).puuid
    response = self.myRequest(
      method="get",
      path=f"eun1.api.riotgames.com/lol/summoner/v4/summoners/by-puuid/{self.__qArg(puuid)}"
    )

    return ServerUserData.model_validate_json(response.text)

  def getMatchIds(self, gameName: str, tagLine: str, count: int = 40) -> list[str]:
    userPUUID = self.getPUUID(gameName, tagLine).puuid

    today = datetime.now(timezone.utc)
    one_month_ago = int((today - timedelta(days=30)).timestamp())

    response = self.myRequest(
      method="get",
      path=f"europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{self.__qArg(userPUUID)}/ids",
      params={
        "count": count,
        "startTime": one_month_ago
      }
    )

    return response.json()

  def getMatchInfo(self, matchId: str) -> MatchDto:
    response = self.myRequest(
      method="get",
      path=f"europe.api.riotgames.com/lol/match/v5/matches/{self.__qArg(matchId)}"
    )
    
    return MatchDto.model_validate_json(response.text)
  
  @staticmethod
  def __qArg(arg: str) -> str:
    return quote(arg, safe="")

