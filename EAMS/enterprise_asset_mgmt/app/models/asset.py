from enum import Enum


class AssetType(str, Enum):
    LAPTOP = "LAPTOP"
    MOBILE_DEVICE = "MOBILE_DEVICE"
    MONITOR = "MONITOR"
    SOFTWARE_LICENSE = "SOFTWARE_LICENSE"
    VEHICLE = "VEHICLE"


class AssetStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    ASSIGNED = "ASSIGNED"
    MAINTENANCE = "MAINTENANCE"
    RETIRED = "RETIRED"
