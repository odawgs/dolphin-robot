from enum import StrEnum


class CalculatedState(StrEnum):
    OFF = "off"
    PROGRAMMING = "programming"
    ERROR = "error"
    CLEANING = "cleaning"
    INIT = "init"
    WAITING = "waiting"
    NOT_RESPONDING = "notresponding"
    HOLD_DELAY = "holddelay"
    HOLD_WEEKLY = "holdweekly"
