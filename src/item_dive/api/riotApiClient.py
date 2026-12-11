import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import quote

from httpx import Client, Response

from item_dive.logger import getLogger
from item_dive.models import ServerUserData, UserIdData
from item_dive.models.riotApi import MatchDto


class TokenError(ValueError):
  """API key is missing or was rejected by Riot."""


class RiotApiClient(Client):
  __logger = getLogger(__name__)

  __REGION_HOST = "europe.api.riotgames.com"
  __PLATFORM_HOST = "eun1.api.riotgames.com"
  __MAX_RETRIES = 3

  def __init__(self, tokenFile: Path | None = None) -> None:
    super().__init__(timeout=20.0, headers={"User-Agent": "ItemDive/1.0"})

    self.__tokenFile = tokenFile or Path.home() / ".item_dive" / "token"
    self.__token = ""
    self.__puuidCache: dict[tuple[str, str], UserIdData] = {}
    self.__matchCache: dict[str, MatchDto] = {}

  # ---------- token ----------

  def setToken(self, token: str) -> None:
    token = token.strip()
    if not token:
      raise TokenError("Token is empty")

    self.__tokenFile.parent.mkdir(parents=True, exist_ok=True)
    self.__tokenFile.touch(mode=0o600, exist_ok=True)
    self.__tokenFile.chmod(0o600)
    self.__tokenFile.write_text(token, encoding="utf-8")

    self.__useToken(token)
    self.__logger.info("Token saved")

  def tokenPresentCheck(self) -> bool:
    if self.__token:
      return True

    try:
      token = self.__tokenFile.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
      token = ""

    if not token:
      self.__logger.warning("Token not found")
      return False

    self.__useToken(token)
    self.__logger.info("Token loaded from file")
    return True

  def __useToken(self, token: str) -> None:
    self.__token = token
    self.headers["X-Riot-Token"] = token

  def __clearToken(self) -> None:
    self.__token = ""
    self.headers.pop("X-Riot-Token", None)
    self.__tokenFile.unlink(missing_ok=True)

  # ---------- requests ----------

  def myRequest(self, method: str, path: str, params: dict | None = None) -> Response:
    if not self.tokenPresentCheck():
      raise TokenError("Token is missing")

    url = f"https://{path}"

    for attempt in range(self.__MAX_RETRIES + 1):
      self.__logger.info(f"{method}: {url}")
      response = self.request(method, url, params=params)
      self.__logger.info(f"{method}: {response.url} -> {response.status_code}")

      if response.status_code != 429 or attempt == self.__MAX_RETRIES:
        break

      wait = self.__retryAfter(response)
      self.__logger.warning(f"Rate limited, waiting {wait}s")
      time.sleep(wait)

    if response.status_code in (401, 403):
      self.__logger.warning(f"Token rejected ({response.status_code}), removing it")
      self.__clearToken()
      raise TokenError(f"Riot rejected the API key ({response.status_code})")

    if response.is_error:
      self.__logger.error(f"HTTP {response.status_code} on {path}: {response.text[:300]}")

    response.raise_for_status()
    return response

  @staticmethod
  def __retryAfter(response: Response) -> int:
    try:
      return max(1, int(response.headers.get("Retry-After", 5)))
    except ValueError:
      return 5

  # ---------- API ----------

  def getPUUID(self, gameName: str, tagLine: str) -> UserIdData:
    key = (gameName.lower(), tagLine.lower())

    if key not in self.__puuidCache:
      response = self.myRequest(
        method="get",
        path=f"{self.__REGION_HOST}/riot/account/v1/accounts/by-riot-id/{self.__qArg(gameName)}/{self.__qArg(tagLine)}"
      )
      self.__puuidCache[key] = UserIdData.model_validate_json(response.text)

    return self.__puuidCache[key]

  def getUser(self, gameName: str, tagLine: str) -> ServerUserData:
    puuid = self.getPUUID(gameName, tagLine).puuid
    response = self.myRequest(
      method="get",
      path=f"{self.__PLATFORM_HOST}/lol/summoner/v4/summoners/by-puuid/{self.__qArg(puuid)}"
    )

    return ServerUserData.model_validate_json(response.text)

  def getMatchIds(self, gameName: str, tagLine: str, count: int = 40) -> list[str]:
    puuid = self.getPUUID(gameName, tagLine).puuid
    thirtyDaysAgo = int((datetime.now(timezone.utc) - timedelta(days=30)).timestamp())

    response = self.myRequest(
      method="get",
      path=f"{self.__REGION_HOST}/lol/match/v5/matches/by-puuid/{self.__qArg(puuid)}/ids",
      params={"count": min(count, 100), "startTime": thirtyDaysAgo}
    )

    return response.json()

  def getMatchInfo(self, matchId: str) -> MatchDto:
    if matchId not in self.__matchCache:
      response = self.myRequest(
        method="get",
        path=f"{self.__REGION_HOST}/lol/match/v5/matches/{self.__qArg(matchId)}"
      )
      self.__matchCache[matchId] = MatchDto.model_validate_json(response.text)

    return self.__matchCache[matchId]

  @staticmethod
  def __qArg(arg: str) -> str:
    return quote(arg, safe="")
