from pydantic import BaseModel


# https://developer.riotgames.com/apis#match-v5/GET_getMatch
class ServerUserData(BaseModel):
  puuid: str
  profileIconId: str
  revisionDate: str
  summonerLevel: str

class UserIdData(BaseModel):
  puuid: str
  gameName: str
  tagLine: str

# TODO: chalanges seem interesting, some of them to keep track
class ParticipantDto(BaseModel):
  # Identity and role
  puuid: str
  summonerName: str
  championName: str
  teamPosition: str
  individualPosition: str
  teamId: int
  participantId: int
  win: bool

  # KDA and combat
  kills: int
  deaths: int
  assists: int
  largestMultiKill: int
  killingSprees: int
  totalDamageDealtToChampions: int
  physicalDamageDealtToChampions: int
  magicDamageDealtToChampions: int
  trueDamageDealtToChampions: int
  totalDamageTaken: int
  damageSelfMitigated: int
  timeCCingOthers: int
  totalTimeCCDealt: int

  # Healing and shielding
  totalHeal: int
  totalHealsOnTeammates: int
  totalUnitsHealed: int
  totalDamageShieldedOnTeammates: int

  # Vision
  visionScore: int
  wardsPlaced: int
  wardsKilled: int
  visionWardsBoughtInGame: int
  detectorWardsPlaced: int

  # Economy and items
  goldEarned: int
  goldSpent: int
  champLevel: int
  item0: int
  item1: int
  item2: int
  item3: int
  item4: int
  item5: int
  item6: int
  consumablesPurchased: int

  # Objectives
  damageDealtToObjectives: int
  damageDealtToTurrets: int
  turretKills: int
  turretTakedowns: int
  baronKills: int
  dragonKills: int

  # Time and progression
  champExperience: int
  totalTimeSpentDead: int
  longestTimeSpentLiving: int
  gameEndedInSurrender: bool
  gameEndedInEarlySurrender: bool

  # Pings
  allInPings: int
  assistMePings: int
  commandPings: int
  enemyMissingPings: int
  enemyVisionPings: int
  getBackPings: int
  holdPings: int
  needVisionPings: int
  onMyWayPings: int
  pushPings: int
  visionClearedPings: int

class ObjectiveDto(BaseModel):
  first: bool
  kills: int

class ObjectivesDto(BaseModel):
  baron: ObjectiveDto
  champion: ObjectiveDto
  dragon: ObjectiveDto
  horde: ObjectiveDto
  inhibitor: ObjectiveDto
  riftHerald: ObjectiveDto
  tower: ObjectiveDto

class BanDto(BaseModel):
  championId: int
  pickTurn: int

class TeamDto(BaseModel):
  bans: list[BanDto]
  objectives: ObjectivesDto
  teamId: int
  win: bool

class MatchDataDto(BaseModel):
  dataVersion: str
  matchId: str
  participants: list[str]

class InfoDto(BaseModel):
  endOfGameResult: str
  gameCreation: int
  gameDuration: int
  gameEndTimestamp: int
  gameId: int
  gameMode: str
  gameName: str
  gameStartTimestamp: int
  gameType: str
  gameVersion: str
  mapId: int
  participants: list[ParticipantDto]
  platformId: int
  teams: list[TeamDto]
  tournamentCode: str

class MatchDto(BaseModel):
  metadata: MatchDataDto
  info: InfoDto
