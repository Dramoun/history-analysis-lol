from urllib.parse import quote
from httpx import Response, Client
from datetime import datetime, timezone, timedelta

import httpx
from item_dive.logger import getLogger
from item_dive.models import ServerUserData, UserIdData
from item_dive.models.riotApi import MatchDto


class RiotDataDragonApiClient(Client):
  __logger = getLogger(__name__)
  
  def __init__(self) -> None:
    super().__init__(
      timeout=20.0,
      headers={
        "User-Agent": "ItemDive/1.0",
      }
    )
    
    self.__versionPath = "api/versions.json"
    # cdn/{version}/data/en_US/ + below
    self.__champPath = "champion.json"
    self.__itemsPath = "item.json"
    self.__runesPath = "runesReforged.json"
    self.__summonerSpellsPath = "summoner.json"
    
  def myRequest(self, method: str, path: str, params: dict | None = None) -> Response:
    url = f"https://ddragon.leagueoflegends.com/{path}"

    self.__logger.info(f"{method}: {url}")
    response = self.request(
      method=method,
      url=url,
      params=params
    )
    
    try:
      self.__logger.info(f"{method}: {response.url} -> {response.status_code}")
      self.__logger.info(response.json())
      response.raise_for_status()
    
    except httpx.HTTPStatusError as e:
      if e.response.status_code == 403:
        self.__logger.warning("Forbidden: insufficient permissions")

      else:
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

