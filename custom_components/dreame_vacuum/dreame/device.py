from __future__ import annotations
import logging
import time
import json
import re
import copy
import zlib
import base64
from datetime import datetime
from random import randrange
from typing import Any, Optional

from .types import (
    NamedAttribute,
    PIID,
    DIID,
    DID,
    ACTION_AVAILABILITY,
    PROPERTY_AVAILABILITY,
    CONSUMABLE_PROPERTIES,
    DISCARDED_PROPERTIES,
    UNUSED_PROPERTIES,
    BULK_PROPERTIES,
    INVALID_COMMANDS,
    READ_ONLY_PROPERTIES,
    READ_WRITE_PROPERTIES,
    WARNING_ERROR_CODE,
    DreameVacuumProperty,
    DreameVacuumAutoSwitchProperty,
    DreameVacuumStrAIProperty,
    DreameVacuumAIProperty,
    DreameVacuumPropertyMapping,
    DreameVacuumAction,
    DreameVacuumActionMapping,
    DreameVacuumChargingStatus,
    DreameVacuumTaskStatus,
    DreameVacuumState,
    DreameVacuumStateOld,
    DreameVacuumWaterTank,
    DreameVacuumCarpetSensitivity,
    DreameVacuumCarpetCleaning,
    DreameVacuumStatus,
    DreameVacuumErrorCode,
    DreameVacuumRelocationStatus,
    DreameVacuumDustCollection,
    DreameVacuumAutoEmptyStatus,
    DreameVacuumSelfWashBaseStatus,
    DreameVacuumSuctionLevel,
    DreameVacuumWaterVolume,
    DreameVacuumMopPadHumidity,
    DreameVacuumCleaningMode,
    DreameVacuumMopWashLevel,
    DreameVacuumMopCleanFrequency,
    DreameVacuumMoppingType,
    DreameVacuumStreamStatus,
    DreameVacuumVoiceAssistantLanguage,
    DreameVacuumMopPressure,
    DreameVacuumMopTemperature,
    DreameVacuumLowLyingAreaFrequency,
    DreameVacuumScraperFrequency,
    DreameVacuumWiderCornerCoverage,
    DreameVacuumMopPadSwing,
    DreameVacuumMopExtendFrequency,
    DreameVacuumSecondCleaning,
    DreameVacuumCleaningRoute,
    DreameVacuumCustomMoppingRoute,
    DreameVacuumSelfCleanFrequency,
    DreameVacuumAutoEmptyMode,
    DreameVacuumAutoEmptyModeV2,
    DreameVacuumCleanGenius,
    DreameVacuumCleanGeniusMode,
    DreameVacuumWashingMode,
    DreameVacuumWaterTemperature,
    DreameVacuumAutoLDSCoverage,
    DreameVacuumObstacleCrossing,
    DreameVacuumStreamingVoicePrompt,
    DreameVacuumStainRecognition,
    DreameVacuumDrainageStatus,
    DreameVacuumLowWaterWarning,
    DreameVacuumTaskType,
    DreameVacuumMapRecoveryStatus,
    DreameVacuumMapBackupStatus,
    DreameVacuumCleanWaterTankStatus,
    DreameVacuumDirtyWaterTankStatus,
    DreameVacuumDustBagStatus,
    DreameVacuumDetergentStatus,
    DreameVacuumHotWaterStatus,
    DreameVacuumStationDrainageStatus,
    DreameVacuumDustBagDryingStatus,
    DreameVacuumShortcutTaskType,
    DreameVacuumDeviceCapability,
    CleaningHistory,
    CleaningProgressInfo,
    DirtyData,
    RobotType,
    MapData,
    Segment,
    Shortcut,
    ShortcutTask,
    ObstacleType,
    CleanupMethod,
    StartupMethod,
    ATTR_STARTUP_METHOD,
    GoToZoneSettings,
    Path,
    PathType,
    Coordinate,
    ScheduledTask,
    DNDTask,
    ATTR_ACTIVE_AREAS,
    ATTR_ACTIVE_POINTS,
    ATTR_ACTIVE_SEGMENTS,
    ATTR_SKIPPED_SEGMENTS,
    ATTR_COMPLETED_SEGMENTS,
    ATTR_SKIP_AREA_AVAILABLE,
    ATTR_PREDEFINED_POINTS,
    ATTR_ACTIVE_CRUISE_POINTS,
    RestartableTimer,
)
from .const import (
    DEVICE_INFO,
    MAP_PARAMETER_NAME,
    MAP_REQUEST_PARAMETER_TYPE,
    STATE_UNKNOWN,
    SUCTION_LEVEL_CODE_TO_NAME,
    WATER_VOLUME_CODE_TO_NAME,
    MOP_PAD_HUMIDITY_CODE_TO_NAME,
    CLEANING_MODE_CODE_TO_NAME,
    CARPET_SENSITIVITY_CODE_TO_NAME,
    CARPET_CLEANING_CODE_TO_NAME,
    CHARGING_STATUS_CODE_TO_NAME,
    RELOCATION_STATUS_CODE_TO_NAME,
    SELF_WASH_BASE_STATUS_TO_NAME,
    AUTO_EMPTY_STATUS_TO_NAME,
    MAP_RECOVERY_STATUS_TO_NAME,
    MAP_BACKUP_STATUS_TO_NAME,
    TASK_STATUS_CODE_TO_NAME,
    STATE_CODE_TO_STATE,
    ERROR_CODE_TO_ERROR_NAME,
    STATUS_CODE_TO_NAME,
    WATER_TANK_CODE_TO_NAME,
    DUST_COLLECTION_TO_NAME,
    MOP_WASH_LEVEL_TO_NAME,
    MOP_CLEAN_FREQUENCY_TO_NAME,
    MOPPING_TYPE_TO_NAME,
    STREAM_STATUS_TO_NAME,
    WIDER_CORNER_COVERAGE_TO_NAME,
    MOP_PAD_SWING_TO_NAME,
    MOP_EXTEND_FREQUENCY_TO_NAME,
    SECOND_CLEANING_TO_NAME,
    CLEANING_ROUTE_TO_NAME,
    CUSTOM_MOPPING_ROUTE_TO_NAME,
    CLEANGENIUS_TO_NAME,
    CLEANGENIUS_MODE_TO_NAME,
    WASHING_MODE_TO_NAME,
    WASHING_MODE_ULTRA_WASHING,
    WATER_TEMPERATURE_TO_NAME,
    SELF_CLEAN_FREQUENCY_TO_NAME,
    AUTO_EMPTY_MODE_TO_NAME,
    AUTO_EMPTY_MODE_V2_TO_NAME,
    FLOOR_MATERIAL_CODE_TO_NAME,
    FLOOR_MATERIAL_DIRECTION_CODE_TO_NAME,
    SEGMENT_VISIBILITY_CODE_TO_NAME,
    LOW_WATER_WARNING_TO_NAME,
    PROBLEM_TYPE_ERROR,
    PROBLEM_TYPE_WARNING,
    PROBLEM_TYPE_LOW_WATER,
    PROBLEM_TYPE_DOCK,
    DRAINAGE_STATUS_TO_NAME,
    VOICE_ASSISTANT_LANGUAGE_TO_NAME,
    MOP_PRESSURE_TO_NAME,
    MOP_TEMPERATURE_TO_NAME,
    LOW_LYING_AREA_FREQUENCY_TO_NAME,
    SCRAPER_FREQUENCY_TO_NAME,
    TASK_TYPE_TO_NAME,
    CLEAN_WATER_TANK_STATUS_TO_NAME,
    DIRTY_WATER_TANK_STATUS_TO_NAME,
    DUST_BAG_STATUS_TO_NAME,
    DETERGENT_STATUS_TO_NAME,
    HOT_WATER_STATUS_TO_NAME,
    STATION_DRAINAGE_STATUS_TO_NAME,
    DUST_BAG_DRYING_STATUS_TO_NAME,
    AUTO_LDS_COVERAGE_TO_NAME,
    OBSTACLE_CROSSING_TO_NAME,
    STREAMING_VOICE_PROMPT_TO_NAME,
    STAIN_RECOGNITION_TO_NAME,
    ERROR_CODE_TO_IMAGE_INDEX,
    ERROR_CODE_GEN5_TO_IMAGE_INDEX,
    CLEANING_MODE_MOPPING_AFTER_SWEEPING,
    MOP_WASH_LEVEL_WATER_SAVING,
    MOP_CLEAN_FREQUENCY_BY_ROOM,
    MOP_CLEAN_FREQUENCY_FIVE_SQUARE_METERS,
    MOP_CLEAN_FREQUENCY_EIGHT_SQUARE_METERS,
    MOP_CLEAN_FREQUENCY_FIFTEEN_SQUARE_METERS,
    MOP_CLEAN_FREQUENCY_TWENTY_SQUARE_METERS,
    MOP_CLEAN_FREQUENCY_TWENTYFIVE_SQUARE_METERS,
    CARPET_CLEANING_ADAPTATION_WITHOUT_ROUTE,
    CARPET_CLEANING_CROSS,
    CARPET_CLEANING_VACUUM_AND_MOP,
    CARPET_CLEANING_REMOVE_MOP,
    CARPET_CLEANING_IGNORE,
    FLOOR_MATERIAL_MEDIUM_PILE_CARPET,
    FLOOR_MATERIAL_LOW_PILE_CARPET,
    FLOOR_MATERIAL_CARPET,
    WATER_TEMPERATURE_MAX,
    SELF_CLEAN_FREQUENCY_INTELLIGENT,
    AUTO_EMPTY_MODE_HIGH_FREQUENCY,
    AUTO_EMPTY_MODE_CUSTOM_FREQUENCY,
    ATTR_CHARGING,
    ATTR_DOCKED,
    ATTR_LOCATED,
    ATTR_FAULTS,
    ATTR_HAS_ERROR,
    ATTR_VACUUM_STATE,
    ATTR_DND,
    ATTR_SHORTCUTS,
    ATTR_BATTERY,
    ATTR_CLEANING_SEQUENCE,
    ATTR_STARTED,
    ATTR_PAUSED,
    ATTR_RUNNING,
    ATTR_RETURNING_PAUSED,
    ATTR_RETURNING,
    ATTR_MAPPING,
    ATTR_MAPPING_AVAILABLE,
    ATTR_WASHING_AVAILABLE,
    ATTR_RETURNING_TO_WASH,
    ATTR_RETURNING_TO_WASH_PAUSED,
    ATTR_DRYING_AVAILABLE,
    ATTR_DUST_BAG_DRYING_AVAILABLE,
    ATTR_DRAINING_AVAILABLE,
    ATTR_DRYING_LEFT,
    ATTR_DUST_COLLECTION_AVAILABLE,
    ATTR_RETURNING_TO_EMPTY,
    ATTR_RETURNING_TO_EMPTY_PAUSED,
    ATTR_ROOMS,
    ATTR_MAPS,
    ATTR_MAP_COUNT,
    ATTR_CURRENT_SEGMENT,
    ATTR_SELECTED_MAP,
    ATTR_SELECTED_MAP_ID,
    ATTR_SELECTED_MAP_INDEX,
    ATTR_ID,
    ATTR_DATE,
    ATTR_INDEX,
    ATTR_NAME,
    ATTR_CUSTOM_NAME,
    ATTR_RECOVERY_MAP,
    ATTR_ICON,
    ATTR_TYPE,
    ATTR_STATUS,
    ATTR_DID,
    ATTR_CLEANING_MODE,
    ATTR_SUCTION_LEVEL,
    ATTR_WATER_TANK,
    ATTR_TIMING_CLEAN,
    ATTR_CURRENT_MOP_TYPE,
    ATTR_COMPLETED,
    ATTR_CLEANING_TIME,
    ATTR_TIMESTAMP,
    ATTR_CLEANED_AREA,
    ATTR_MOP_PAD_HUMIDITY,
    ATTR_WASHING_MODE,
    ATTR_SELF_CLEAN_AREA,
    ATTR_PREVIOUS_SELF_CLEAN_AREA,
    ATTR_SELF_CLEAN_AREA_MIN,
    ATTR_SELF_CLEAN_AREA_MAX,
    ATTR_SELF_CLEAN_AREA_DEFAULT,
    ATTR_SELF_CLEAN_TIME,
    ATTR_PREVIOUS_SELF_CLEAN_TIME,
    ATTR_SELF_CLEAN_TIME_MIN,
    ATTR_SELF_CLEAN_TIME_MAX,
    ATTR_SELF_CLEAN_TIME_DEFAULT,
    ATTR_MOP_CLEAN_FREQUENCY,
    ATTR_MOP_PAD,
    ATTR_WASHING,
    ATTR_WASHING_PAUSED,
    ATTR_DRYING,
    ATTR_DRAINING,
    ATTR_OFF_PEAK_CHARGING,
    ATTR_OFF_PEAK_CHARGING_START,
    ATTR_OFF_PEAK_CHARGING_END,
    ATTR_CLEANGENIUS,
    ATTR_WETNESS_LEVEL,
    ATTR_LOW_WATER,
    ATTR_CRUISING_TIME,
    ATTR_CRUISING_TYPE,
    ATTR_MAP_INDEX,
    ATTR_MAP_NAME,
    ATTR_BLOCKED_SEGMENTS,
    ATTR_INTERRUPT_REASON,
    ATTR_MULTIPLE_CLEANING_TIME,
    ATTR_PET,
    ATTR_CLEANUP_METHOD,
    ATTR_SEGMENT_CLEANING,
    ATTR_ZONE_CLEANING,
    ATTR_SPOT_CLEANING,
    ATTR_CRUSING,
    ATTR_HAS_SAVED_MAP,
    ATTR_HAS_TEMPORARY_MAP,
    ATTR_AUTO_EMPTY_MODE,
    ATTR_CARPET_AVOIDANCE,
    ATTR_FLOOR_DIRECTION_CLEANING_AVAILABLE,
    ATTR_SHORTCUT_TASK,
    ATTR_FIRMWARE_VERSION,
    ATTR_AP,
    ATTR_LAST_UPDATED_TIME,
    ATTR_CAPABILITIES,
)
from .resources import ERROR_IMAGE, ERROR_IMAGE_GEN5, DRAINAGE_STATUS_SUCCESS, DRAINAGE_STATUS_FAIL, CONSUMABLE_IMAGE
from .exceptions import (
    CommandFailedException,
    DeviceUnavailableException,
    DeviceException,
    InvalidActionException,
    MapSelectFailedException,
    MissingParameterException,
    NotFoundException,
    NotSupportedException,
    UnavailableException,
)
from .protocol import DreameVacuumProtocol
from .map import DreameMapVacuumMapManager, DreameVacuumMapDecoder

_LOGGER = logging.getLogger(__name__)


class DreameVacuumDevice:
    """Support for Dreame Vacuum"""

    property_mapping: dict[DreameVacuumProperty, dict[str, int]] = DreameVacuumPropertyMapping
    action_mapping: dict[DreameVacuumAction, dict[str, int]] = DreameVacuumActionMapping

    def __init__(
        self,
        name: str,
        host: str,
        token: str,
        mac: str = None,
        username: str = None,
        password: str = None,
        country: str = None,
        prefer_cloud: bool = False,
        account_type: str = "mi",
        device_id: str = None,
        auth_key: str = None,
    ) -> None:
        # Used for easy filtering the device from cloud device list and generating unique ids
        self.info = None
        self.mac: str = None
        self.token: str = None  # Local api token
        self.host: str = None  # IP address or host name of the device
        # Dictionary for storing the current property values
        self.data: dict[DreameVacuumProperty, Any] = {}
        self.auto_switch_data: dict[DreameVacuumAutoSwitchProperty, Any] = None
        self.ai_data: dict[DreameVacuumStrAIProperty | DreameVacuumAIProperty, Any] = None
        self.available: bool = False  # Last update is successful or not
        self.disconnected: bool = False
        # Previous cleaning mode for restoring it after water tank is installed or removed
        self._previous_cleaning_mode: DreameVacuumCleaningMode = None
        self._previous_cleangenius: int = None
        # Device do not request properties that returned -1 as result. This property used for overriding that behavior at first connection
        self._ready: bool = False
        # Last settings properties requested time
        self._last_settings_request: float = 0
        self._last_map_list_request: float = 0  # Last map list property requested time
        self._last_map_request: float = 0  # Last map request trigger time
        self._last_change: float = 0  # Last property change time
        self._last_active: float = 0  # Last active state change time
        self._last_update_failed: float = None  # Last update failed time
        self._cleaning_history_update: float = 0  # Cleaning history update time
        self._update_fail_count: int = 0  # Update failed counter
        self._draining_complete_time: int = None
        self._map_select_time: float = None
        self._last_map_change_time: float = None
        # Map Manager object. Only available when cloud connection is present
        self._map_manager: DreameMapVacuumMapManager = None
        self._update_callback = None  # External update callback for device
        self._error_callback = None  # External update failed callback
        # External update callbacks for specific device property
        self._property_update_callback = {}
        self._update_timer: RestartableTimer = None  # Update schedule timer
        self._keep_alive_timer: RestartableTimer = None  # Keep alive request timer
        self._water_tank: bool = False
        self._callback_timer: RestartableTimer = None  # Update listener debouncing timer
        # Used for requesting consumable properties after reset action otherwise they will only requested when cleaning completed
        self._consumable_change: bool = False
        self._remote_control: bool = False
        self._dirty_data: dict[DreameVacuumProperty, DirtyData] = {}
        self._dirty_auto_switch_data: dict[DreameVacuumAutoSwitchProperty, DirtyData] = {}
        self._dirty_ai_data: dict[DreameVacuumStrAIProperty | DreameVacuumAIProperty, DirtyData] = {}
        self._push_time: dict[int, float] = {}
        self._discard_timeout = 5
        self._restore_timeout = 15

        self._name = name
        self.mac = mac
        self.token = token
        self.host = host
        self.auth_failed = False
        self.account_type = account_type
        self.status = DreameVacuumDeviceStatus(self)
        self.capability = DreameVacuumDeviceCapability(self)

        # Remove write only and response only properties from default list
        self._default_properties = list(
            set([prop for prop in DreameVacuumProperty])
            - set(
                [
                    DreameVacuumProperty.SCHEDULE_ID,
                    DreameVacuumProperty.REMOTE_CONTROL,
                    DreameVacuumProperty.VOICE_CHANGE,
                    DreameVacuumProperty.VOICE_CHANGE_STATUS,
                    DreameVacuumProperty.MAP_RECOVERY,
                    DreameVacuumProperty.CLEANING_START_TIME,
                    DreameVacuumProperty.CLEAN_LOG_FILE_NAME,
                    DreameVacuumProperty.CLEANING_PROPERTIES,
                    DreameVacuumProperty.CLEAN_LOG_STATUS,
                    DreameVacuumProperty.MAP_INDEX,
                    DreameVacuumProperty.MAP_NAME,
                    DreameVacuumProperty.CRUISE_TYPE,
                    DreameVacuumProperty.MAP_DATA,
                    DreameVacuumProperty.FRAME_INFO,
                    DreameVacuumProperty.OBJECT_NAME,
                    DreameVacuumProperty.MAP_EXTEND_DATA,
                    DreameVacuumProperty.ROBOT_TIME,
                    DreameVacuumProperty.RESULT_CODE,
                    DreameVacuumProperty.OLD_MAP_DATA,
                    DreameVacuumProperty.FACTORY_TEST_STATUS,
                    DreameVacuumProperty.FACTORY_TEST_RESULT,
                    DreameVacuumProperty.SELF_TEST_STATUS,
                    DreameVacuumProperty.LSD_TEST_STATUS,
                    DreameVacuumProperty.DEBUG_SWITCH,
                    DreameVacuumProperty.SERIAL,
                    DreameVacuumProperty.CALIBRATION_STATUS,
                    DreameVacuumProperty.VERSION,
                    DreameVacuumProperty.PERFORMANCE_SWITCH,
                    DreameVacuumProperty.AI_TEST_STATUS,
                    DreameVacuumProperty.PUBLIC_KEY,
                    DreameVacuumProperty.AUTO_PAIR,
                    DreameVacuumProperty.MCU_VERSION,
                    DreameVacuumProperty.MOP_TEST_STATUS,
                    DreameVacuumProperty.PLATFORM_NETWORK,
                    DreameVacuumProperty.TAKE_PHOTO,
                    DreameVacuumProperty.STEAM_HUMAN_FOLLOW,
                    DreameVacuumProperty.STREAM_KEEP_ALIVE,
                    DreameVacuumProperty.STREAM_UPLOAD,
                    DreameVacuumProperty.STREAM_AUDIO,
                    DreameVacuumProperty.STREAM_RECORD,
                    DreameVacuumProperty.STREAM_CODE,
                    DreameVacuumProperty.STREAM_SET_CODE,
                    DreameVacuumProperty.STREAM_VERIFY_CODE,
                    DreameVacuumProperty.STREAM_RESET_CODE,
                    DreameVacuumProperty.STREAM_CRUISE_POINT,
                    DreameVacuumProperty.STREAM_FAULT,
                    DreameVacuumProperty.STREAM_TASK,
                ]
            )
        )

        self.listen(self._task_status_changed, DreameVacuumProperty.TASK_STATUS)
        self.listen(self._status_changed, DreameVacuumProperty.STATUS)
        self.listen(self._faults_changed, DreameVacuumProperty.FAULTS)
        self.listen(self._charging_status_changed, DreameVacuumProperty.CHARGING_STATUS)
        self.listen(self._cleaning_mode_changed, DreameVacuumProperty.CLEANING_MODE)
        self.listen(self._water_tank_changed, DreameVacuumProperty.WATER_TANK)
        self.listen(self._water_tank_changed, DreameVacuumProperty.WATER_TANK_STATUS)
        self.listen(self._water_tank_changed, DreameVacuumProperty.MOP_PAD_INSTALLED)
        self.listen(self._water_tank_changed, DreameVacuumProperty.MOP_IN_STATION)
        self.listen(self._auto_mount_mop_changed, DreameVacuumProperty.AUTO_MOUNT_MOP)
        self.listen(self._ai_obstacle_detection_changed, DreameVacuumProperty.AI_OBSTACLE_DETECTION)
        self.listen(
            self._auto_switch_settings_changed,
            DreameVacuumProperty.AUTO_SWITCH_SETTINGS,
        )
        self.listen(self._dnd_task_changed, DreameVacuumProperty.DND_TASK)
        self.listen(self._schedule_changed, DreameVacuumProperty.SCHEDULE)
        self.listen(self._stream_status_changed, DreameVacuumProperty.STREAM_STATUS)
        self.listen(self._shortcuts_changed, DreameVacuumProperty.SHORTCUTS)
        self.listen(
            self._voice_assistant_language_changed,
            DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE,
        )
        self.listen(self._drainage_status_changed, DreameVacuumProperty.DRAINAGE_STATUS)
        self.listen(self._auto_water_refilling_changed, DreameVacuumProperty.AUTO_WATER_REFILLING)
        self.listen(
            self._self_wash_base_status_changed,
            DreameVacuumProperty.SELF_WASH_BASE_STATUS,
        )
        self.listen(self._off_peak_charging_changed, DreameVacuumProperty.OFF_PEAK_CHARGING)
        self.listen(self._suction_level_changed, DreameVacuumProperty.SUCTION_LEVEL)
        self.listen(self._water_volume_changed, DreameVacuumProperty.WATER_VOLUME)
        self.listen(self._wetness_level_changed, DreameVacuumProperty.WETNESS_LEVEL)
        self.listen(self._wetness_level_changed, DreameVacuumProperty.ONBOARD_WETNESS_LEVEL)
        self.listen(self._low_water_warning_changed, DreameVacuumProperty.LOW_WATER_WARNING)
        self.listen(self._auto_empty_status_changed, DreameVacuumProperty.AUTO_EMPTY_STATUS)
        self.listen(self._cleaning_paused_changed, DreameVacuumProperty.CLEANING_PAUSED)
        self.listen(self._error_changed, DreameVacuumProperty.ERROR)
        self.listen(
            self._map_recovery_status_changed,
            DreameVacuumProperty.MAP_RECOVERY_STATUS,
        )
        self.listen(
            self._drying_progress_changed,
            DreameVacuumProperty.DRYING_PROGRESS,
        )
        self.listen(
            self._keep_alive_changed,
            DreameVacuumProperty.KEEP_ALIVE,
        )
        self.listen(
            self._cleaning_progress_info_changed,
            DreameVacuumProperty.CLEANING_PROGRESS_INFO,
        )

        self._protocol = DreameVacuumProtocol(
            self.host,
            self.token,
            username,
            password,
            country,
            prefer_cloud,
            account_type,
            device_id,
            auth_key,
        )
        if self._protocol.cloud:
            self._map_manager = DreameMapVacuumMapManager(self._protocol)
            self._map_manager.set_capability(self.capability)

            self.listen(self._map_list_changed, DreameVacuumProperty.MAP_LIST)
            self.listen(self._recovery_map_list_changed, DreameVacuumProperty.RECOVERY_MAP_LIST)
            self.listen(self._battery_level_changed, DreameVacuumProperty.BATTERY_LEVEL)
            self.listen(self._map_property_changed, DreameVacuumProperty.CUSTOMIZED_CLEANING)
            self.listen(self._map_property_changed, DreameVacuumProperty.STATE)
            self.listen(self._map_property_changed, DreameVacuumProperty.AUTO_EMPTY_STATUS)
            self.listen(self._map_property_changed, DreameVacuumProperty.AUTO_CHANGE_MOP)
            self.listen(
                self._map_backup_status_changed,
                DreameVacuumProperty.MAP_BACKUP_STATUS,
            )
            self._map_manager.listen(self._map_changed, self._map_updated)
            self._map_manager.listen_error(self._update_failed)

    def _connected_callback(self):
        if not self._ready or self._last_update_failed is not None:
            return
        _LOGGER.info("Requesting properties after connect")
        self.available = True
        self.schedule_update(2, True)
        self._property_changed()

    def _message_callback(self, message):
        if not self._ready:
            return

        _LOGGER.debug("Message Callback: %s", message)

        if "method" in message and "params" in message:
            if self._last_update_failed is None:
                self.available = True
            method = message["method"]
            params = message["params"]
            if method == "properties_changed":
                properties = []
                map_properties = []
                now = time.monotonic()
                for param in params:
                    prop = DID(param["siid"], param["piid"])
                    if prop is not None:
                        if prop in self._default_properties:
                            param["did"] = str(prop.value)
                            param["code"] = 0
                            properties.append(param)
                            self._push_time[prop.value] = now
                            continue

                        if (
                            prop is DreameVacuumProperty.OBJECT_NAME
                            or prop is DreameVacuumProperty.MAP_DATA
                            or prop is DreameVacuumProperty.ROBOT_TIME
                            or prop is DreameVacuumProperty.OLD_MAP_DATA
                        ):
                            map_properties.append(param)

                if len(map_properties) and self._map_manager:
                    self._map_manager.handle_properties(map_properties)

                self._handle_properties(properties)
            elif method == "_otc.info":
                info = DreameVacuumDeviceInfo(params)
                if info != self.info:
                    self.info = info
                    self._last_change = time.time()
                    if self._ready:
                        self._property_changed()

    def _handle_properties(self, properties) -> bool:
        changed = False
        callbacks = []
        for prop in properties:
            if not isinstance(prop, dict):
                continue
            did = int(prop["did"])
            if did not in DreameVacuumProperty._value2member_map_:
                did = DID(prop["siid"], prop["piid"])
                if did is None:
                    continue
                did = int(did.value)
            if did in UNUSED_PROPERTIES:
                continue
            if prop["code"] == 0 and "value" in prop:
                value = prop["value"]
                dirty = self._dirty_data.get(did)
                if dirty is not None:
                    if dirty.value != value and time.time() - dirty.update_time < self._discard_timeout:
                        _LOGGER.info(
                            "Property %s Value Discarded: %s <- %s",
                            DreameVacuumProperty(did).name,
                            dirty.value,
                            value,
                        )
                        dirty.previous_value = value
                        continue
                    if self._dirty_data.get(did) is dirty:
                        del self._dirty_data[did]

                current_value = self.data.get(did)
                if current_value != value:
                    # Do not call external listener when map and json properties changed
                    if not (
                        did == DreameVacuumProperty.MAP_LIST.value
                        or did == DreameVacuumProperty.RECOVERY_MAP_LIST.value
                        or did == DreameVacuumProperty.MAP_DATA.value
                        or did == DreameVacuumProperty.OBJECT_NAME.value
                        or did == DreameVacuumProperty.AUTO_SWITCH_SETTINGS.value
                        or did == DreameVacuumProperty.AI_OBSTACLE_DETECTION.value
                        # or did == DreameVacuumProperty.SELF_TEST_STATUS.value
                    ):
                        changed = True
                    custom_property = (
                        did == DreameVacuumProperty.AUTO_SWITCH_SETTINGS.value
                        or did == DreameVacuumProperty.AI_OBSTACLE_DETECTION.value
                        or did == DreameVacuumProperty.MAP_LIST.value
                        or did == DreameVacuumProperty.RECOVERY_MAP_LIST.value
                        or did == DreameVacuumProperty.SERIAL_NUMBER.value
                        or did == DreameVacuumProperty.MATTER_QR_CODE.value
                        or did == DreameVacuumProperty.CLEANING_PROGRESS_INFO.value
                    )
                    if not custom_property:
                        if current_value is not None:
                            _LOGGER.info(
                                "Property %s Changed: %s -> %s",
                                DreameVacuumProperty(did).name,
                                current_value,
                                value,
                            )
                        else:
                            _LOGGER.info(
                                "Property %s Added: %s",
                                DreameVacuumProperty(did).name,
                                value,
                            )
                    self.data[did] = value
                    if did in self._property_update_callback:
                        for callback in self._property_update_callback[did]:
                            if not self._ready and custom_property:
                                callback(current_value)
                            else:
                                callbacks.append([callback, current_value])
                elif (
                    (did == DreameVacuumProperty.AUTO_SWITCH_SETTINGS.value and self._dirty_auto_switch_data)
                    or (did == DreameVacuumProperty.AI_OBSTACLE_DETECTION.value and self._dirty_ai_data)
                ) and did in self._property_update_callback:
                    for callback in self._property_update_callback[did]:
                        callbacks.append([callback, current_value])
            else:
                _LOGGER.debug("Property %s Not Available", DreameVacuumProperty(did).name)

        if not self.capability.loaded:
            self.capability.load(json.loads(zlib.decompress(base64.b64decode(DEVICE_INFO), zlib.MAX_WBITS | 32)))
            if self._map_manager:
                self._map_manager.set_capability(self.capability)

        for callback in callbacks:
            callback[0](callback[1])

        if changed:
            self._last_change = time.time()
            if self._ready:
                self._property_changed()

        if not self._ready:
            if self._protocol.dreame_cloud:
                self._discard_timeout = 5

            self._calculate_self_clean_area_limits()

            if not self.status.previous_self_clean_area:
                self.status.previous_self_clean_area = (
                    self.status.self_clean_value
                    if self.status.self_clean_value
                    else self.status.self_clean_area_default
                )

            if not self.status.previous_self_clean_time:
                self.status.previous_self_clean_time = (
                    self.status.self_clean_value
                    if self.status.self_clean_value and self.status.self_clean_by_time
                    else self.status.self_clean_time_default
                )

            if self.capability.mop_clean_frequency:
                if MOP_WASH_LEVEL_WATER_SAVING in self.status.mop_wash_level_list:
                    self.status.mop_wash_level_list.pop(MOP_WASH_LEVEL_WATER_SAVING)

                if self.capability.mop_pad_swing:
                    if MOP_CLEAN_FREQUENCY_EIGHT_SQUARE_METERS in self.status.mop_clean_frequency_list:
                        self.status.mop_clean_frequency_list.pop(MOP_CLEAN_FREQUENCY_EIGHT_SQUARE_METERS)
                    if MOP_CLEAN_FREQUENCY_FIVE_SQUARE_METERS in self.status.mop_clean_frequency_list:
                        self.status.mop_clean_frequency_list.pop(MOP_CLEAN_FREQUENCY_FIVE_SQUARE_METERS)
                else:
                    if MOP_CLEAN_FREQUENCY_BY_ROOM in self.status.mop_clean_frequency_list:
                        self.status.mop_clean_frequency_list.pop(MOP_CLEAN_FREQUENCY_BY_ROOM)
                    if MOP_CLEAN_FREQUENCY_FIFTEEN_SQUARE_METERS in self.status.mop_clean_frequency_list:
                        self.status.mop_clean_frequency_list.pop(MOP_CLEAN_FREQUENCY_FIFTEEN_SQUARE_METERS)
                    if MOP_CLEAN_FREQUENCY_TWENTY_SQUARE_METERS in self.status.mop_clean_frequency_list:
                        self.status.mop_clean_frequency_list.pop(MOP_CLEAN_FREQUENCY_TWENTY_SQUARE_METERS)
                    if MOP_CLEAN_FREQUENCY_TWENTYFIVE_SQUARE_METERS in self.status.mop_clean_frequency_list:
                        self.status.mop_clean_frequency_list.pop(MOP_CLEAN_FREQUENCY_TWENTYFIVE_SQUARE_METERS)

            if (
                self.capability.smart_mop_washing
                and not self.capability.ultra_clean_mode
                and WASHING_MODE_ULTRA_WASHING in self.status.washing_mode_list
            ):
                self.status.washing_mode_list.pop(WASHING_MODE_ULTRA_WASHING)

            if (
                not self.capability.mopping_after_sweeping
                and CLEANING_MODE_MOPPING_AFTER_SWEEPING in self.status.cleaning_mode_list
                and self.status.cleaning_mode is not DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
            ):
                self.status.cleaning_mode_list.pop(CLEANING_MODE_MOPPING_AFTER_SWEEPING)

            if (
                not self.capability.mop_pad_lifting_plus
                or self.capability.auto_carpet_cleaning
                or self.capability.carpet_crossing
            ) and CARPET_CLEANING_ADAPTATION_WITHOUT_ROUTE in self.status.carpet_cleaning_list:
                self.status.carpet_cleaning_list.pop(CARPET_CLEANING_ADAPTATION_WITHOUT_ROUTE)

            if (
                not self.capability.auto_carpet_cleaning or self.capability.carpet_crossing
            ) and CARPET_CLEANING_VACUUM_AND_MOP in self.status.carpet_cleaning_list:
                self.status.carpet_cleaning_list.pop(CARPET_CLEANING_VACUUM_AND_MOP)

            if (
                not self.capability.mop_pad_unmounting
            ) and CARPET_CLEANING_REMOVE_MOP in self.status.carpet_cleaning_list:
                self.status.carpet_cleaning_list.pop(CARPET_CLEANING_REMOVE_MOP)

            if (
                not self.capability.mop_pad_lifting_plus and not self.capability.auto_carpet_cleaning
            ) and CARPET_CLEANING_IGNORE in self.status.carpet_cleaning_list:
                self.status.carpet_cleaning_list.pop(CARPET_CLEANING_IGNORE)

            if not self.capability.carpet_crossing and CARPET_CLEANING_CROSS in self.status.carpet_cleaning_list:
                self.status.carpet_cleaning_list.pop(CARPET_CLEANING_CROSS)

            if (
                not (self.capability.carpet_material and self.capability.carpet_type)
                and FLOOR_MATERIAL_CARPET in self.status.floor_material_list
            ):
                self.status.floor_material_list.pop(FLOOR_MATERIAL_MEDIUM_PILE_CARPET)
                self.status.floor_material_list.pop(FLOOR_MATERIAL_LOW_PILE_CARPET)
                self.status.floor_material_list.pop(FLOOR_MATERIAL_CARPET)

            if not self.capability.hot_water_washing and WATER_TEMPERATURE_MAX in self.status.water_temperature_list:
                self.status.water_temperature_list.pop(WATER_TEMPERATURE_MAX)

            if (
                not self.capability.intelligent_self_clean_frequency
                and SELF_CLEAN_FREQUENCY_INTELLIGENT in self.status.self_clean_frequency_list
            ):
                self.status.self_clean_frequency_list.pop(SELF_CLEAN_FREQUENCY_INTELLIGENT)

            if not self.capability.wider_corner_coverage_frequency:
                self.status.wider_corner_coverage_list = {}

            if not self.capability.intelligent_obstacle_crossing:
                self.status.obstacle_crossing_list = {}

            if not self.capability.quiet_streaming_voice_prompt:
                self.status.streaming_voice_prompt_list = {}

            if not self.capability.stain_recognition:
                self.status.stain_recognition_list = {}

            self.status.segment_cleaning_mode_list = {v: k for k, v in CLEANING_MODE_CODE_TO_NAME.items()}
            if CLEANING_MODE_MOPPING_AFTER_SWEEPING in self.status.segment_cleaning_mode_list:
                self.status.segment_cleaning_mode_list.pop(CLEANING_MODE_MOPPING_AFTER_SWEEPING)

            if self.capability.cleaning_route:
                if not self.capability.cleaning_route_v2:
                    new_list = CLEANING_ROUTE_TO_NAME.copy()
                    if (
                        self.status.cleaning_mode == DreameVacuumCleaningMode.SWEEPING
                        or self.status.cleaning_mode == DreameVacuumCleaningMode.SWEEPING_AND_MOPPING
                    ):
                        new_list.pop(DreameVacuumCleaningRoute.DEEP)
                        new_list.pop(DreameVacuumCleaningRoute.INTENSIVE)
                    self.status.cleaning_route_list = {v: k for k, v in new_list.items()}

                new_list = CLEANING_ROUTE_TO_NAME.copy()
                if self.capability.segment_slow_clean_route:
                    new_list.pop(DreameVacuumCleaningRoute.QUICK)
                self.status.segment_cleaning_route_list = {v: k for k, v in new_list.items()}

            if not self.capability.mop_clean_frequency and not self.capability.long_drying_time:
                if (
                    self.capability.custom_drying_time
                    and self.capability.drying_time_list
                    and "," in self.capability.drying_time_list
                ):
                    self.status.drying_time_list = {
                        f"{i}h": int(i) for i in self.capability.drying_time_list.split(",")
                    }
                else:
                    if self.capability.quick_dry:
                        self.status.drying_time_list = {f"{i}h": i for i in range(1, 4)}
                    elif self.capability.drying_time_v2:
                        self.status.drying_time_list = {f"{i}h": i for i in range(3, 6)}

            if self.capability.intelligent_auto_empty:
                self.status.auto_empty_mode_list = {v: k for k, v in AUTO_EMPTY_MODE_V2_TO_NAME.items()}
                if self.capability.auto_empty_area:
                    self.status.auto_empty_mode_list.pop(AUTO_EMPTY_MODE_HIGH_FREQUENCY)
                else:
                    self.status.auto_empty_mode_list.pop(AUTO_EMPTY_MODE_CUSTOM_FREQUENCY)
            else:
                self.status.auto_empty_mode_list = {v: k for k, v in AUTO_EMPTY_MODE_TO_NAME.items()}

            capabilities = []
            for p in dir(self.capability):
                if not p.startswith("_") and not callable(getattr(self.capability, p)):
                    val = getattr(self.capability, p)
                    if isinstance(val, bool) and val:
                        capabilities.append(p.upper())
            _LOGGER.info("Capabilities: %s", ", ".join(capabilities))

            self.reload_shortcuts(True)

        return changed

    def _request_properties(self, properties: list[DreameVacuumProperty] = None) -> bool:
        """Request properties from the device."""
        if not properties:
            properties = self._default_properties
            if not self._ready or (self.capability.loaded and not self.capability.dock_status):
                properties = [prop for prop in properties if prop is not DreameVacuumProperty.KEEP_ALIVE]

        property_list = []
        bulk_list = []

        if not properties:
            return False

        for prop in properties:
            if (
                prop in self.property_mapping
                and prop not in UNUSED_PROPERTIES
                and prop
                is not DreameVacuumProperty.CLEANING_PROGRESS_INFO  # CLEANING_PROGRESS_INFO is too large to request in a bulk
            ):
                mapping = self.property_mapping[prop]
                # Do not include properties that are not exists on the device
                if "aiid" not in mapping and (
                    not self._ready or prop.value in self.data or prop is DreameVacuumProperty.KEEP_ALIVE
                ):
                    item = {"did": str(prop.value), **mapping}
                    if prop in BULK_PROPERTIES:
                        bulk_list.append(item)
                    else:
                        property_list.append(item)

        if not property_list and not bulk_list and DreameVacuumProperty.CLEANING_PROGRESS_INFO not in properties:
            return False

        local = self._protocol.device is not None and not (self._protocol.prefer_cloud and self._protocol.device_cloud)
        max_properties = 15
        max_bulk_properties = 10

        batches = []
        standard = property_list.copy()
        for bulk in bulk_list:
            batch = [bulk]
            if not local:
                batch.extend(standard[: max_bulk_properties - 1])
                standard = standard[max_bulk_properties - 1 :]
            batches.append(batch)
        while standard:
            batches.append(standard[:max_properties])
            standard = standard[max_properties:]

        request_time = time.monotonic()
        results = []
        for batch in batches:
            result = self._protocol.get_properties(batch, timeout=(10 if len(batches) > 1 else None))
            if result is None:
                raise DeviceException(key="device_unavailable") from None
            results.extend(result)

        if DreameVacuumProperty.CLEANING_PROGRESS_INFO in properties and (
            not self._ready or DreameVacuumProperty.CLEANING_PROGRESS_INFO.value in self.data
        ):
            result = self._protocol.get_properties(
                [
                    {
                        "did": str(DreameVacuumProperty.CLEANING_PROGRESS_INFO.value),
                        **self.property_mapping[DreameVacuumProperty.CLEANING_PROGRESS_INFO],
                    }
                ],
                timeout=10,
            )
            if result is not None:
                results.extend(result)

        if self._push_time:
            results = [
                prop
                for prop in results
                if not isinstance(prop, dict)
                or "did" not in prop
                or self._push_time.get(int(prop["did"]), 0) <= request_time
                or self.data.get(int(prop["did"])) == prop.get("value")
            ]

        return self._handle_properties(results)

    def _update_status(self, task_status: DreameVacuumTaskStatus, status: DreameVacuumStatus) -> None:
        """Update status properties on memory for map renderer to update the image before action is sent to the device."""
        if task_status is not DreameVacuumTaskStatus.COMPLETED:
            new_state = DreameVacuumState.SWEEPING
            if self.status.cleaning_mode is DreameVacuumCleaningMode.MOPPING:
                new_state = DreameVacuumState.MOPPING
            elif self.status.cleaning_mode is DreameVacuumCleaningMode.SWEEPING_AND_MOPPING:
                new_state = DreameVacuumState.SWEEPING_AND_MOPPING
            self._update_property(DreameVacuumProperty.STATE, new_state.value)

        self._update_property(DreameVacuumProperty.STATUS, status.value)
        self._update_property(DreameVacuumProperty.TASK_STATUS, task_status.value)

    def _update_properties(self, props):
        changed = False
        if self._callback_timer is not None:
            self._callback_timer.cancel()
            changed = True

        for prop, value in props.items():
            changed = self._update_property(prop, value) or changed
        if changed:
            self._update_callback()

    def _update_property(self, prop: DreameVacuumProperty, value: Any, delay=True) -> Any:
        """Update device property on memory and notify listeners."""
        if prop in self.property_mapping:
            if (
                not self.capability.new_state
                and prop == DreameVacuumProperty.STATE
                and int(value) > 18
                and value in DreameVacuumStateOld._value2member_map_
            ):
                old_state = DreameVacuumStateOld[DreameVacuumState(value).name]
                if old_state:
                    value = int(old_state)

            current_value = self.get_property(prop)
            if current_value != value:
                did = prop.value
                self.data[did] = value
                if did in self._property_update_callback:
                    for callback in self._property_update_callback[did]:
                        callback(current_value)

                if (
                    prop != DreameVacuumProperty.CUSTOMIZED_CLEANING
                    and prop != DreameVacuumProperty.STATE
                    and prop != DreameVacuumProperty.AUTO_EMPTY_STATUS
                    and prop != DreameVacuumProperty.KEEP_ALIVE
                ):
                    self._property_changed(delay)
                return current_value if current_value is not None else value
        return None

    def _map_property_changed(self, previous_property: Any = None) -> None:
        """Update last update time of the map when a property associated with rendering map changed."""
        if self._map_manager and previous_property is not None:
            self._map_manager.editor.refresh_map()

    def _map_list_changed(self, previous_map_list: Any = None) -> None:
        """Update map list object name on map manager map list property when changed"""
        if self._map_manager:
            map_list = self.get_property(DreameVacuumProperty.MAP_LIST)
            if map_list and map_list != "":
                try:
                    map_list = json.loads(map_list)
                    object_name = map_list.get("object_name")
                    if object_name is None:
                        object_name = map_list.get("obj_name")
                    if object_name and object_name != "":
                        _LOGGER.info("Property MAP_LIST Changed: %s", object_name)
                        self._map_manager.set_map_list_object_name(object_name, map_list.get("md5"))
                    else:
                        self._last_map_list_request = 0
                except:
                    pass

    def _recovery_map_list_changed(self, previous_recovery_map_list: Any = None) -> None:
        """Update recovery list object name on map manager recovery list property when changed"""
        if self._map_manager:
            map_list = self.get_property(DreameVacuumProperty.RECOVERY_MAP_LIST)
            if map_list and map_list != "":
                try:
                    map_list = json.loads(map_list)
                    object_name = map_list.get("object_name")
                    if object_name is None:
                        object_name = map_list.get("obj_name")
                except:
                    object_name = map_list

                if object_name and object_name != "":
                    _LOGGER.info("Property RECOVERY_MAP_LIST Changed: %s", object_name)
                    self._map_manager.set_recovery_map_list_object_name(object_name)
                else:
                    self._last_map_list_request = 0

    def _map_recovery_status_changed(self, previous_map_recovery_status: Any = None) -> None:
        if previous_map_recovery_status and self.status.map_recovery_status:
            if self.status.map_recovery_status == DreameVacuumMapRecoveryStatus.SUCCESS.value:
                if not self._protocol.dreame_cloud:
                    self._last_map_list_request = 0
                self._last_map_change_time = time.time()
                self._map_manager.request_next_map()
                self._map_manager.request_next_recovery_map_list()
            if self.status.map_recovery_status != DreameVacuumMapRecoveryStatus.RUNNING.value:
                self._update_callback()
                try:
                    self._request_properties([DreameVacuumProperty.MAP_RECOVERY_STATUS])
                except:
                    pass

    def _map_backup_status_changed(self, previous_map_backup_status: Any = None) -> None:
        if previous_map_backup_status and self.status.map_backup_status:
            if self.status.map_backup_status == DreameVacuumMapBackupStatus.SUCCESS.value:
                if not self._protocol.dreame_cloud:
                    self._last_map_list_request = 0
                self._last_map_change_time = time.time()
                self._map_manager.request_next_recovery_map_list()
            if self.status.map_backup_status != DreameVacuumMapBackupStatus.RUNNING.value:
                self._update_callback()
                try:
                    self._request_properties([DreameVacuumProperty.MAP_BACKUP_STATUS])
                except:
                    pass

    def _drying_progress_changed(self, previous_drying_progress: Any = None) -> None:
        self.status._drying_time = self.get_property(DreameVacuumProperty.DRYING_TIME)

    def _keep_alive_changed(self, previous_keep_alive: Any = None) -> None:
        ## Latest generation vacuum app plugin uses this property to inform the device about app is visibile or not
        ## so that the device keeps its dock sensor values up to date, otherwise all dock sensors always report OK over the vacuum
        if self.capability.dock_status and self.get_property(DreameVacuumProperty.KEEP_ALIVE) is not None:
            if (
                self.get_property(DreameVacuumProperty.KEEP_ALIVE) == 0
                and self.status.state != DreameVacuumState.UPGRADING
            ):
                try:
                    ## App always sends 1 but the device returns total client count
                    self.set_property(DreameVacuumProperty.KEEP_ALIVE, 1)
                except:
                    pass

            ## Keep alive property needs to be requested periodically otherwise it will reset
            if self._keep_alive_timer:
                self._keep_alive_timer.cancel()
            else:
                self._keep_alive_timer = RestartableTimer()
            self._keep_alive_timer.start(25, self._keep_alive_task)

    def _cleaning_progress_info_changed(self, previous_cleaning_progress_info: Any = None) -> None:
        value = self.get_property(DreameVacuumProperty.CLEANING_PROGRESS_INFO)
        if value is not None:
            try:
                self.status.cleaning_progress_info = CleaningProgressInfo(value)
                _LOGGER.info(
                    "Property CLEANING_PROGRESS_INFO %s: %s",
                    "Changed" if previous_cleaning_progress_info is not None else "Added",
                    self.status.cleaning_progress_info.as_dict() if self.status.cleaning_progress_info else "",
                )
            except Exception as ex:
                _LOGGER.warning("Failed to parse CLEANING_PROGRESS_INFO: %s", ex)
                self.status.cleaning_progress_info = None
        else:
            self.status.cleaning_progress_info = None

    def _cleaning_mode_changed(self, previous_cleaning_mode: Any = None) -> None:
        value = self.get_property(DreameVacuumProperty.CLEANING_MODE)
        new_cleaning_mode = None
        if self.capability.self_wash_base or self.capability.wetness or self.capability.custom_mopping_route:
            values = DreameVacuumDevice.split_group_value(value, self.capability.mop_pad_lifting)
            if values and len(values) == 3:
                if (
                    self.status.self_clean_value != values[1]
                    and values[1] > 0
                    and (self.status.wetness_level is None or self.status.wetness_level < 27)
                ):
                    if self.status.self_clean_by_time:
                        self.status.previous_self_clean_time = values[1]
                    else:
                        self.status.previous_self_clean_area = values[1]
                self.status.self_clean_value = values[1]
                if not self.capability.wetness or values[2] != 0:
                    if values[2] <= 0:
                        if self.capability.custom_mopping_route:
                            if not self.status.custom_mopping_mode:
                                values[2] = self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOPPING_MODE)
                        elif self.status.water_volume:
                            values[2] = self.status.water_volume.value

                    if (
                        values[2] > 0
                        and values[2] is not None
                        and values[2] in DreameVacuumMopPadHumidity._value2member_map_
                    ):
                        self.status.mop_pad_humidity = values[2]
                if values[0] == 3:
                    new_cleaning_mode = DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
                elif not self.capability.mop_pad_lifting:
                    if not self.status.water_tank_or_mop_installed:
                        new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING
                    elif values[0] == 1:
                        new_cleaning_mode = DreameVacuumCleaningMode.MOPPING
                    else:
                        new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING_AND_MOPPING
                else:
                    if (not self.status.water_tank_or_mop_installed and not self.status.auto_mount_mop) or values[
                        0
                    ] == 2:
                        new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING
                    elif values[0] == 0:
                        new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING_AND_MOPPING
                    elif values[0] in DreameVacuumCleaningMode._value2member_map_:
                        new_cleaning_mode = DreameVacuumCleaningMode(values[0])
        elif self.capability.mop_pad_lifting:
            if value == 3:
                new_cleaning_mode = DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
            elif value == 2 or (not self.status.water_tank_or_mop_installed and not self.status.auto_mount_mop):
                new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING
            elif value == 0:
                new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING_AND_MOPPING

        if new_cleaning_mode is None:
            if value in DreameVacuumCleaningMode._value2member_map_:
                new_cleaning_mode = DreameVacuumCleaningMode(value)
            else:
                new_cleaning_mode = DreameVacuumCleaningMode.UNKNOWN

        if previous_cleaning_mode is not None:
            if self.status.go_to_zone:
                self.status.go_to_zone.cleaning_mode = None
                self.status.go_to_zone.water_level = None

            self._calculate_self_clean_area_limits()

        if self.status.cleaning_mode != new_cleaning_mode:
            current_cleaning_mode = self.status.cleaning_mode
            self.status.cleaning_mode = new_cleaning_mode

            if self._ready and self.capability.cleaning_route and not self.capability.cleaning_route_v2:
                new_list = CLEANING_ROUTE_TO_NAME.copy()
                if (
                    self.status.cleaning_mode == DreameVacuumCleaningMode.SWEEPING
                    or self.status.cleaning_mode == DreameVacuumCleaningMode.SWEEPING_AND_MOPPING
                ):
                    new_list.pop(DreameVacuumCleaningRoute.DEEP)
                    new_list.pop(DreameVacuumCleaningRoute.INTENSIVE)
                self.status.cleaning_route_list = {v: k for k, v in new_list.items()}

                if (
                    not self.status.started
                    and self.status.cleaning_route
                    and self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.CLEANING_ROUTE)
                    not in self.status.cleaning_route_list.values()
                ):
                    self.set_auto_switch_property(
                        DreameVacuumAutoSwitchProperty.CLEANING_ROUTE,
                        DreameVacuumCleaningRoute.STANDARD.value,
                    )

            if self.capability.auto_change_mop and (
                new_cleaning_mode is DreameVacuumCleaningMode.SWEEPING
                or current_cleaning_mode is DreameVacuumCleaningMode.SWEEPING
            ):
                self._map_property_changed(0)

    def _water_tank_changed(self, previous_water_tank: Any = None) -> None:
        """Update cleaning mode on device when water tank status is changed."""
        # App does not allow you to update cleaning mode when water tank or mop pad is not installed.
        if self.get_property(DreameVacuumProperty.CLEANING_MODE) is not None:
            new_list = CLEANING_MODE_CODE_TO_NAME.copy()
            if not self.capability.mopping_after_sweeping or (
                self.status.started
                and self.status.cleaning_mode is not DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
            ):
                new_list.pop(DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING)

            if not self.capability.embedded_tank and (
                not self.status.auto_mount_mop or not self.status.mop_in_station
            ):
                virtual_sweeping = (
                    self.capability.gen5 or self.capability.mop_pad_lifting or self.capability.mop_pad_unmounting
                )
                try:
                    if not self.status.water_tank_or_mop_installed:
                        new_list.pop(DreameVacuumCleaningMode.MOPPING)
                        new_list.pop(DreameVacuumCleaningMode.SWEEPING_AND_MOPPING)
                        if DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING in new_list:
                            new_list.pop(DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING)
                        if not virtual_sweeping and self.status.cleaning_mode is not DreameVacuumCleaningMode.SWEEPING:
                            # Store current cleaning mode for future use when water tank is reinstalled
                            self._previous_cleaning_mode = self.status.cleaning_mode
                            if (
                                self._ready
                                and not self.status.scheduled_clean
                                and not self.status.shortcut_task
                                and not self.status.cleangenius_cleaning
                            ):
                                try:
                                    self._update_cleaning_mode(DreameVacuumCleaningMode.SWEEPING.value)
                                except:
                                    pass
                    elif not self.capability.mop_pad_lifting:
                        ## Older Mijia devices allows setting cleaning mode to Sweeping while water tank is installed
                        if not self.capability.sweep_with_mop:
                            new_list.pop(DreameVacuumCleaningMode.SWEEPING)
                            if DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING in new_list:
                                new_list.pop(DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING)
                            if not virtual_sweeping and self.status.sweeping:
                                if (
                                    self._ready
                                    and not self.status.scheduled_clean
                                    and not self.status.shortcut_task
                                    and not self.status.cleangenius_cleaning
                                ):
                                    if (
                                        self._previous_cleaning_mode is not None
                                        and self._previous_cleaning_mode is not DreameVacuumCleaningMode.SWEEPING
                                    ):
                                        self._update_cleaning_mode(self._previous_cleaning_mode.value)
                                    else:
                                        self._update_cleaning_mode(DreameVacuumCleaningMode.SWEEPING_AND_MOPPING.value)
                                # Store current cleaning mode for future use when water tank is removed
                                self._previous_cleaning_mode = self.status.cleaning_mode
                        else:
                            self._previous_cleaning_mode = None

                    if virtual_sweeping:
                        self._cleaning_mode_changed()
                except:
                    pass

            current_cleaning_mode = self.status.cleaning_mode
            if (
                current_cleaning_mode is not None
                and current_cleaning_mode not in new_list
                and current_cleaning_mode in CLEANING_MODE_CODE_TO_NAME
            ):
                new_list[current_cleaning_mode] = CLEANING_MODE_CODE_TO_NAME[current_cleaning_mode]

            self.status.cleaning_mode_list = {v: k for k, v in new_list.items()}

    def _auto_mount_mop_changed(self, previous_auto_mount_mop: Any = None) -> None:
        if previous_auto_mount_mop is not None:
            carpet_cleaning_list = CARPET_CLEANING_CODE_TO_NAME.copy()
            if not self.status.auto_mount_mop:
                carpet_cleaning_list.pop(DreameVacuumCarpetCleaning.REMOVE_MOP)
            self.status.carpet_cleaning_list = {v: k for k, v in carpet_cleaning_list.items()}

    def _task_status_changed(self, previous_task_status: Any = None) -> None:
        """Task status is a very important property and must be listened to trigger necessary actions when a task started or ended"""
        if previous_task_status is not None:
            if previous_task_status in DreameVacuumTaskStatus._value2member_map_:
                previous_task_status = DreameVacuumTaskStatus(previous_task_status)

            task_status = self.get_property(DreameVacuumProperty.TASK_STATUS)
            if task_status in DreameVacuumTaskStatus._value2member_map_:
                task_status = DreameVacuumTaskStatus(task_status)

            current_map = self.status.current_map
            if current_map is not None and not current_map.dirty:
                # Update map data for renderer to update the map image according to the new task status
                if previous_task_status is DreameVacuumTaskStatus.COMPLETED:
                    if (
                        task_status is DreameVacuumTaskStatus.AUTO_CLEANING
                        or task_status is DreameVacuumTaskStatus.ZONE_CLEANING
                        or task_status is DreameVacuumTaskStatus.SEGMENT_CLEANING
                        or task_status is DreameVacuumTaskStatus.SPOT_CLEANING
                        or task_status is DreameVacuumTaskStatus.CRUISING_PATH
                        or task_status is DreameVacuumTaskStatus.CRUISING_POINT
                    ):
                        # Clear path on current map on cleaning start as implemented on the app
                        self._map_manager.editor.clear_path()
                    elif task_status is DreameVacuumTaskStatus.FAST_MAPPING:
                        # Clear current map on mapping start as implemented on the app
                        self._map_manager.editor.reset_map()
                    else:
                        self._map_manager.editor.refresh_map()
                else:
                    self._map_manager.editor.refresh_map()

            if task_status is DreameVacuumTaskStatus.COMPLETED:
                if (
                    previous_task_status is DreameVacuumTaskStatus.CRUISING_PATH
                    or previous_task_status is DreameVacuumTaskStatus.CRUISING_POINT
                    or self.status.go_to_zone
                ):
                    if current_map:
                        self._map_manager.editor.set_cruise_points([])
                        self._map_manager.request_next_map(True)
                    self._cleaning_history_update = time.time()
                elif previous_task_status is DreameVacuumTaskStatus.FAST_MAPPING:
                    # as implemented on the app
                    self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
                    if self._map_manager is not None:
                        # Mapping is completed, get the new map list from cloud
                        self._map_manager.request_next_map_list()
                elif (
                    self.status.cleanup_started
                    and not self.status.cleanup_completed
                    and (self.status.status is DreameVacuumStatus.BACK_HOME or not self.status.running)
                ):
                    self.status.cleanup_started = False
                    self.status.cleanup_completed = True
                    self._cleaning_history_update = time.time()

                    if self._previous_cleangenius is not None:
                        self.set_auto_switch_property(
                            DreameVacuumAutoSwitchProperty.CLEANGENIUS, self._previous_cleangenius, False
                        )
                        self._previous_cleangenius = None

                    if (
                        self.capability.cleaning_route
                        and not self.capability.cleaning_route_v2
                        and self.status.cleaning_route
                        and self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.CLEANING_ROUTE)
                        not in self.status.cleaning_route_list.values()
                    ):
                        self.set_auto_switch_property(
                            DreameVacuumAutoSwitchProperty.CLEANING_ROUTE,
                            DreameVacuumCleaningRoute.STANDARD.value,
                        )
            else:
                self.status.cleanup_started = not (
                    self.status.fast_mapping
                    or self.status.cruising
                    or (
                        task_status is DreameVacuumTaskStatus.DOCKING_PAUSED
                        and previous_task_status is DreameVacuumTaskStatus.COMPLETED
                    )
                )
                self.status.cleanup_completed = False
                if self.status.cleanup_started:
                    if previous_task_status is DreameVacuumTaskStatus.COMPLETED:
                        # as implemented on the app
                        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
                        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)

                    if (
                        task_status is not DreameVacuumTaskStatus.ZONE_CLEANING
                        and self._previous_cleangenius is not None
                    ):
                        self._previous_cleangenius = None

            if self.status.go_to_zone:
                cruising = bool(
                    task_status is DreameVacuumTaskStatus.ZONE_CLEANING
                    or task_status is DreameVacuumTaskStatus.ZONE_CLEANING_PAUSED
                    or task_status is DreameVacuumTaskStatus.ZONE_MOPPING_PAUSED
                    or task_status is DreameVacuumTaskStatus.ZONE_DOCKING_PAUSED
                    or task_status is DreameVacuumTaskStatus.CRUISING_POINT
                    or task_status is DreameVacuumTaskStatus.CRUISING_POINT_PAUSED
                )

                if self.status.go_to_zone.start and not cruising:
                    self._restore_go_to_zone()
                elif not self.status.go_to_zone.start and cruising:
                    self.status.go_to_zone.start = True

            if self._map_manager:
                self._map_manager.editor.refresh_map()

            if (
                task_status is DreameVacuumTaskStatus.COMPLETED
                or previous_task_status is DreameVacuumTaskStatus.COMPLETED
            ):
                # Get properties that only changes when task status is changed
                properties = [
                    DreameVacuumProperty.TOTAL_CLEANING_TIME,
                    DreameVacuumProperty.CLEANING_COUNT,
                    DreameVacuumProperty.TOTAL_CLEANED_AREA,
                    DreameVacuumProperty.TOTAL_RUNTIME,
                    DreameVacuumProperty.TOTAL_CRUISE_TIME,
                    DreameVacuumProperty.FIRST_CLEANING_DATE,
                    DreameVacuumProperty.SCHEDULE,
                    DreameVacuumProperty.SCHEDULE_CANCEL_REASON,
                    DreameVacuumProperty.CRUISE_SCHEDULE,
                ]

                properties.extend(self._get_consumable_properties())

                if self._map_manager is not None:
                    properties.extend(
                        [
                            DreameVacuumProperty.MAP_LIST,
                            DreameVacuumProperty.RECOVERY_MAP_LIST,
                        ]
                    )
                    self._last_map_list_request = time.time()

                try:
                    self._request_properties(properties)
                except Exception as ex:
                    pass

                if self._protocol.prefer_cloud and self._protocol.dreame_cloud:
                    self.schedule_update(1, True)

        self.status._last_updated_time["task_status"] = int(time.time())
        if self.capability.mopping_after_sweeping:
            if self.status.started:
                if (
                    self.status.cleaning_mode is not DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
                    and CLEANING_MODE_MOPPING_AFTER_SWEEPING in self.status.cleaning_mode_list
                ):
                    self.status.cleaning_mode_list.pop(CLEANING_MODE_MOPPING_AFTER_SWEEPING)
                    self._property_changed(False)
            elif CLEANING_MODE_MOPPING_AFTER_SWEEPING not in self.status.cleaning_mode_list and (
                self.status.water_tank_or_mop_installed
            ):
                self.status.cleaning_mode_list[CLEANING_MODE_MOPPING_AFTER_SWEEPING] = (
                    DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
                )
                self._property_changed(False)

    def _status_changed(self, previous_status: Any = None) -> None:
        if previous_status is not None:
            if previous_status in DreameVacuumStatus._value2member_map_:
                previous_status = DreameVacuumStatus(previous_status)

            status = self.get_property(DreameVacuumProperty.STATUS)
            if (
                self._remote_control
                and status != DreameVacuumStatus.REMOTE_CONTROL.value
                and previous_status != DreameVacuumStatus.REMOTE_CONTROL.value
            ):
                self._remote_control = False

            if (
                not self.capability.cruising
                and status == DreameVacuumStatus.BACK_HOME
                and previous_status == DreameVacuumStatus.ZONE_CLEANING
                and self.status.started
            ):
                self.status.cleanup_started = False
                self.status.cleanup_completed = False
                if self.status.go_to_zone:
                    self.status.go_to_zone.stop = True
                    self._restore_go_to_zone(True)
            elif (
                not self.status.started
                and self.status.cleanup_started
                and not self.status.cleanup_completed
                and (self.status.status is DreameVacuumStatus.BACK_HOME or not self.status.running)
            ):
                self.status.cleanup_started = False
                self.status.cleanup_completed = True
                self._cleaning_history_update = time.time()

                if self._previous_cleangenius is not None:
                    self.set_auto_switch_property(
                        DreameVacuumAutoSwitchProperty.CLEANGENIUS, self._previous_cleangenius, False
                    )
                    self._previous_cleangenius = None

                if (
                    self.capability.cleaning_route
                    and not self.capability.cleaning_route_v2
                    and self.status.cleaning_route
                    and self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.CLEANING_ROUTE)
                    not in self.status.cleaning_route_list.values()
                ):
                    self.set_auto_switch_property(
                        DreameVacuumAutoSwitchProperty.CLEANING_ROUTE,
                        DreameVacuumCleaningRoute.STANDARD.value,
                    )

                did = DreameVacuumProperty.TASK_STATUS.value
                if did in self._property_update_callback:
                    for callback in self._property_update_callback[did]:
                        callback(self.status.task_status.value)
                self._property_changed(False)
            elif status == DreameVacuumStatus.CHARGING.value and previous_status == DreameVacuumStatus.BACK_HOME.value:
                self._cleaning_history_update = time.time()

            if previous_status == DreameVacuumStatus.OTA.value:
                self._ready = False
                self.connect_device()

            if self._map_manager:
                self._map_manager.editor.refresh_map()

    def _faults_changed(self, previous_faults: Any = None) -> None:
        current_faults = self.status.faults.copy()
        faults = self.get_property(DreameVacuumProperty.FAULTS)
        if faults and faults != "" and faults != " " and faults != 0 and faults != "0":
            try:
                faults = [
                    int(fault)
                    for fault in str(faults).split(",")
                    if int(fault) not in self.capability.ignored_warnings
                ]
                if self.capability.legacy_warnings:
                    for index, fault in enumerate(faults):
                        if fault == DreameVacuumErrorCode.UNKNOWN_ERROR.value:
                            faults[index] = DreameVacuumErrorCode.CHECK_MOP_INSTALL.value
                        elif fault == DreameVacuumErrorCode.CHECK_MOP_INSTALL.value:
                            faults[index] = DreameVacuumErrorCode.DIRTY_WATER_TANK_FULL.value
                self.status.faults = [
                    fault
                    for fault in faults
                    if fault in DreameVacuumErrorCode._value2member_map_
                    and fault != DreameVacuumErrorCode.NO_ERROR.value
                    and fault != DreameVacuumErrorCode.UNKNOWN_ERROR.value
                    and fault != DreameVacuumErrorCode.UNKNOWN_WARNING.value
                    and (fault != DreameVacuumErrorCode.BATTERY_LOW.value or not self.status.charging)
                    and (fault != DreameVacuumErrorCode.REMOVE_MOP.value or not self.capability.self_wash_base)
                ]
            except Exception as ex:
                self.status.faults = []
                _LOGGER.warning("Failed to parse faults: %s", ex)
        else:
            self.status.faults = []

        for fault in self.status.faults:
            if fault not in current_faults:
                self.status._last_updated_time[f"fault_{fault}"] = int(time.time())

        for fault in current_faults:
            if fault not in self.status.faults:
                self.status._last_updated_time.pop(f"fault_{fault}", None)

        if previous_faults is None or sorted(current_faults) != sorted(self.status.faults):
            self.status._last_updated_time["faults"] = int(time.time())
        self._property_changed()

    def _charging_status_changed(self, previous_charging_status: Any = None) -> None:
        self._remote_control = False
        if previous_charging_status is not None:
            if self._map_manager:
                self._map_manager.editor.refresh_map()

            if self._ready and self.capability.mop_pad_lifting:
                self._water_tank_changed()

            if (
                self._protocol.dreame_cloud
                and self.status.charging_status != DreameVacuumChargingStatus.CHARGING_COMPLETED
            ):
                self.schedule_update(2, True)

    def _ai_obstacle_detection_changed(self, previous_ai_obstacle_detection: Any = None) -> None:
        """AI Detection property returns multiple values as json or int this function parses and sets the sub properties to memory"""
        ai_value = self.get_property(DreameVacuumProperty.AI_OBSTACLE_DETECTION)
        changed = False
        if isinstance(ai_value, str):
            settings = json.loads(ai_value)
            if settings and self.ai_data is None:
                self.ai_data = {}

            for prop in DreameVacuumStrAIProperty:
                if prop.value in settings:
                    value = settings[prop.value]
                    dirty = self._dirty_ai_data.get(prop.name)
                    if dirty is not None:
                        if dirty.value != value and time.time() - dirty.update_time < self._discard_timeout:
                            _LOGGER.info(
                                "AI Property %s Value Discarded: %s <- %s",
                                prop.name,
                                dirty.value,
                                value,
                            )
                            dirty.previous_value = value
                            continue
                        if self._dirty_ai_data.get(prop.name) is dirty:
                            del self._dirty_ai_data[prop.name]

                    current_value = self.ai_data.get(prop.name)
                    if current_value != value:
                        if current_value is not None:
                            _LOGGER.info(
                                "AI Property %s Changed: %s -> %s",
                                prop.name,
                                current_value,
                                value,
                            )
                            if (
                                prop == DreameVacuumStrAIProperty.AI_PET_DETECTION
                                or prop == DreameVacuumStrAIProperty.AI_FLUID_DETECTION
                            ):
                                self._map_property_changed(current_value)
                        else:
                            _LOGGER.info("AI Property %s Added: %s", prop.name, value)
                        changed = True
                        self.ai_data[prop.name] = value
        elif isinstance(ai_value, int):
            if self.ai_data is None:
                self.ai_data = {}

            for prop in DreameVacuumAIProperty:
                bit = int(prop.value)
                value = (ai_value & bit) == bit
                dirty = self._dirty_ai_data.get(prop.name)
                if dirty is not None:
                    if dirty.value != value and time.time() - dirty.update_time < self._discard_timeout:
                        _LOGGER.info(
                            "AI Property %s Value Discarded: %s <- %s",
                            prop.name,
                            dirty.value,
                            value,
                        )
                        dirty.previous_value = value
                        continue
                    if self._dirty_ai_data.get(prop.name) is dirty:
                        del self._dirty_ai_data[prop.name]

                current_value = self.ai_data.get(prop.name)
                if current_value != value:
                    if current_value is not None:
                        _LOGGER.info(
                            "AI Property %s Changed: %s -> %s",
                            prop.name,
                            current_value,
                            value,
                        )
                        if (
                            prop == DreameVacuumAIProperty.AI_PET_DETECTION
                            or prop == DreameVacuumAIProperty.AI_FLUID_DETECTION
                        ):
                            self._map_property_changed(current_value)
                    else:
                        _LOGGER.info("AI Property %s Added: %s", prop.name, value)
                    changed = True
                    self.ai_data[prop.name] = value

        if changed:
            self._last_change = time.time()
            if self._ready:
                self._property_changed()

        self.status.ai_policy_accepted = bool(
            self.status.ai_policy_accepted or self.status.ai_obstacle_detection or self.status.ai_obstacle_picture
        )

    def _auto_switch_settings_changed(self, previous_auto_switch_settings: Any = None) -> None:
        value = self.get_property(DreameVacuumProperty.AUTO_SWITCH_SETTINGS)
        if isinstance(value, str) and len(value) > 2:
            mopping_setting_changed = False
            cleangenius_changed = False
            try:
                settings = json.loads(value)
                settings_dict = {}

                if isinstance(settings, list):
                    for setting in settings:
                        settings_dict[setting["k"]] = setting["v"]
                elif "k" in settings:
                    settings_dict[settings["k"]] = settings["v"]

                if settings_dict and self.auto_switch_data is None:
                    self.auto_switch_data = {}

                changed = False
                for prop in DreameVacuumAutoSwitchProperty:
                    if prop.value in settings_dict:
                        value = settings_dict[prop.value]

                        dirty = self._dirty_auto_switch_data.get(prop.name)
                        if dirty is not None:
                            if dirty.value != value and time.time() - dirty.update_time < self._discard_timeout:
                                _LOGGER.info(
                                    "Property %s Value Discarded: %s <- %s",
                                    prop.name,
                                    dirty.value,
                                    value,
                                )
                                dirty.previous_value = value
                                continue
                            if self._dirty_auto_switch_data.get(prop.name) is dirty:
                                del self._dirty_auto_switch_data[prop.name]

                        current_value = self.auto_switch_data.get(prop.name)
                        if current_value != value:
                            if (
                                prop == DreameVacuumAutoSwitchProperty.MOPPING_MODE
                                or prop == DreameVacuumAutoSwitchProperty.CUSTOM_MOPPING_MODE
                            ):
                                mopping_setting_changed = True
                            if prop == DreameVacuumAutoSwitchProperty.CLEANGENIUS:
                                cleangenius_changed = True
                                if self._previous_cleangenius is not None:
                                    self._previous_cleangenius = value

                            if current_value is not None:
                                _LOGGER.info(
                                    "Property %s Changed: %s -> %s",
                                    prop.name,
                                    current_value,
                                    value,
                                )
                            else:
                                _LOGGER.info("Property %s Added: %s", prop.name, value)
                            changed = True
                            self.auto_switch_data[prop.name] = value

                if changed:
                    self._last_change = time.time()
                    if self._ready and previous_auto_switch_settings is not None:
                        self._property_changed()
            except Exception as ex:
                _LOGGER.error("Failed to parse auto switch settings: %s", ex)

            if previous_auto_switch_settings is not None and mopping_setting_changed:
                self._calculate_self_clean_area_limits()

            if cleangenius_changed and self._map_manager and self._ready and previous_auto_switch_settings is not None:
                self._map_manager.editor.refresh_map()

    def _dnd_task_changed(self, previous_dnd_task: Any = None) -> None:
        dnd_tasks = self.get_property(DreameVacuumProperty.DND_TASK)
        dnd_list = []
        if dnd_tasks and dnd_tasks != "":
            dnd_list = [
                DNDTask(task.get("id"), task.get("en"), task.get("st"), task.get("et"), task.get("wk"), task.get("ss"))
                for task in json.loads(dnd_tasks)
            ]
        if dnd_list and len(dnd_list) > 1:
            dnd_list.sort(
                key=lambda x: (
                    int(x.start.replace(":", "")) if x.start else 0,
                    -x.id if x.id is not None else 0,
                )
            )
        self.status.dnd_tasks = dnd_list

    def _schedule_changed(self, previous_schedule: Any = None) -> None:
        schedule = self.get_property(DreameVacuumProperty.SCHEDULE)
        schedule_list = []

        if schedule and schedule != "":
            tasks = schedule.split(";")
            for task in tasks:
                if "-" in task:
                    props = task.split("-")
                    if len(props) >= 9:
                        schedule_list.append(
                            ScheduledTask(
                                id=int(props[0]),
                                enabled=bool(props[1] in ["1", "2"]),
                                invalid=bool(props[1] == "3"),
                                time=props[2],
                                repeats=props[3].zfill(7),
                                once=bool(props[4] == "0"),
                                map_id=props[5],
                                suction_level=int(props[6]),
                                water_volume=int(props[7]),
                                options=props[8].split(",") if props[8] != "0" else None,
                            )
                        )

        if schedule_list and len(schedule_list) > 1:
            schedule_list.sort(
                key=lambda x: (
                    int(x.time.replace(":", "")) if x.time else 0,
                    -x.id if x.id is not None else 0,
                )
            )

        self.status.schedule = schedule_list

    def _stream_status_changed(self, previous_stream_status: Any = None) -> None:
        stream_status = self.get_property(DreameVacuumProperty.STREAM_STATUS)
        if stream_status and stream_status != "" and stream_status != "null":
            stream_status = json.loads(stream_status)
            if stream_status and stream_status.get("result") == 0:
                self.status.stream_session = stream_status.get("session")
                operation_type = stream_status.get("operType")
                operation = stream_status.get("operation")
                if operation_type:
                    if operation_type == "end" or operation == "end":
                        self.status.stream_status = DreameVacuumStreamStatus.IDLE
                    elif operation_type == "start" or operation == "start":
                        if operation:
                            if operation == "monitor" or operation_type == "monitor":
                                self.status.stream_status = DreameVacuumStreamStatus.VIDEO
                            elif operation == "intercom" or operation_type == "intercom":
                                self.status.stream_status = DreameVacuumStreamStatus.AUDIO
                            elif operation == "recordVideo" or operation_type == "recordVideo":
                                self.status.stream_status = DreameVacuumStreamStatus.RECORDING

    def _shortcuts_changed(self, previous_shortcuts: Any = None) -> None:
        if previous_shortcuts is not None:
            self.reload_shortcuts()

    def _voice_assistant_language_changed(self, previous_voice_assistant_language: Any = None) -> None:
        value = self.get_property(DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE)
        language_list = self.status.voice_assistant_language_list
        if value and len(value):
            language_list = VOICE_ASSISTANT_LANGUAGE_TO_NAME.copy()
            language_list.pop(DreameVacuumVoiceAssistantLanguage.DEFAULT)
            language_list = {v: k for k, v in language_list.items()}
        elif DreameVacuumVoiceAssistantLanguage.DEFAULT.value not in language_list:
            language_list = {v: k for k, v in VOICE_ASSISTANT_LANGUAGE_TO_NAME.items()}
        self.status.voice_assistant_language_list = language_list

    def _drainage_status_changed(self, previous_drainage_status: Any = None) -> None:
        if self.status.draining_complete:
            self._draining_complete_time = time.time()
        else:
            self._draining_complete_time = None

    def _auto_water_refilling_changed(self, previous_auto_water_refilling: Any = None) -> None:
        if self.capability.smart_mop_washing and self.capability.ultra_clean_mode:
            if self.status.auto_water_refilling_enabled:
                if WASHING_MODE_ULTRA_WASHING not in self.status.washing_mode_list:
                    self.status.washing_mode_list[WASHING_MODE_ULTRA_WASHING] = DreameVacuumWashingMode.ULTRA_WASHING
            else:
                if WASHING_MODE_ULTRA_WASHING in self.status.washing_mode_list:
                    self.status.washing_mode_list.pop(WASHING_MODE_ULTRA_WASHING)

    def _self_wash_base_status_changed(self, previous_self_wash_base_status: Any = None) -> None:
        if previous_self_wash_base_status is not None:
            if (
                bool(
                    self.status.started
                    and previous_self_wash_base_status == DreameVacuumSelfWashBaseStatus.WASHING.value
                    or previous_self_wash_base_status == DreameVacuumSelfWashBaseStatus.CLEAN_ADD_WATER.value
                )
                != self.status.washing
            ):
                self._consumable_change = True

            if self._map_manager:
                self._map_manager.editor.refresh_map()

    def _off_peak_charging_changed(self, previous_off_peak_charging: Any = None) -> None:
        off_peak_charging = self.get_property(DreameVacuumProperty.OFF_PEAK_CHARGING)
        if off_peak_charging and off_peak_charging != "":
            self.status.off_peak_charging_config = json.loads(off_peak_charging)

    def _suction_level_changed(self, previous_suction_level: Any = None) -> None:
        if previous_suction_level is not None and self.status.go_to_zone:
            self.status.go_to_zone.suction_level = None

    def _water_volume_changed(self, previous_water_volume: Any = None) -> None:
        if self.capability.wetness and not self.capability.wetness_level:
            self.status.mop_pad_humidity = self.status.water_volume.value
        if previous_water_volume is not None and self.status.go_to_zone:
            self.status.go_to_zone.water_volume = None

    def _wetness_level_changed(self, previous_wetness_level: Any = None) -> None:
        wetness_level = self.status.wetness_level
        if wetness_level:
            water_level = 2
            if wetness_level > 32:
                if wetness_level > 200:
                    water_level = 3
                elif wetness_level < 200:
                    water_level = 1
            else:
                if wetness_level > (14 if self.capability.mop_clean_frequency else 26):
                    water_level = 3
                elif wetness_level < 6:
                    water_level = 1

            self.status.mop_pad_humidity = water_level

        if previous_wetness_level is not None:
            self._calculate_self_clean_area_limits()

    def _low_water_warning_changed(self, previous_low_water_warning: Any = None) -> None:
        self.status._last_updated_time["low_water_warning"] = int(time.time())

    def _auto_empty_status_changed(self, previous_auto_empty_status: Any = None) -> None:
        if self.capability.auto_empty_base:
            self.status._last_updated_time["auto_empty_status"] = int(time.time())

    def _cleaning_paused_changed(self, previous_cleaning_paused: Any = None) -> None:
        self.status._last_updated_time["cleaning_paused"] = int(time.time())

    def _error_changed(self, previous_error: Any = None) -> None:
        if previous_error is not None and self.status.go_to_zone and self.status.has_error:
            self._restore_go_to_zone(True)

        if self._map_manager and previous_error is not None:
            self._map_manager.editor.refresh_map()

    def _battery_level_changed(self, previous_battery_level: Any = None) -> None:
        if (
            self._map_manager
            and previous_battery_level is not None
            and self.status.battery_level == self.status.battery_charge_level
        ):
            self._map_manager.editor.refresh_map()

    def _request_cleaning_history(self) -> None:
        """Get and parse the cleaning history from cloud event data and set it to memory"""
        if (
            self.cloud_connected
            and self._cleaning_history_update != 0
            and (
                self._cleaning_history_update == -1
                or self.status._cleaning_history is None
                or (
                    time.time() - self._cleaning_history_update >= 5
                    and self.status.task_status is DreameVacuumTaskStatus.COMPLETED
                )
            )
        ):
            self._cleaning_history_update = 0

            _LOGGER.info("Get Cleaning History")
            try:
                # Limit the results
                start = None
                max = 30
                total = self.get_property(DreameVacuumProperty.CLEANING_COUNT)
                if total > 0:
                    start = self.get_property(DreameVacuumProperty.FIRST_CLEANING_DATE)

                if start is None:
                    start = int(time.time())
                if total is None:
                    total = 5
                limit = 50
                if total < max:
                    limit = total + max

                changed = False
                # Cleaning history is generated from events of status property that has been sent to cloud by the device when it changed
                result = self._protocol.cloud.get_device_event(
                    DIID(DreameVacuumProperty.STATUS, self.property_mapping),
                    limit,
                    start,
                )
                if result:
                    cleaning_history = []
                    history_size = 0
                    for data in result:
                        history = CleaningHistory(
                            json.loads(data["history"] if "history" in data else data["value"]),
                            self.property_mapping,
                        )
                        if history_size > 0 and cleaning_history[-1].date == history.date:
                            continue

                        if history.cleanup_method == CleanupMethod.CUSTOMIZED_CLEANING and self.capability.cleangenius:
                            history.cleanup_method = CleanupMethod.DEFAULT_MODE

                        cleaning_history.append(history)
                        history_size = history_size + 1
                        if history_size >= max or history_size >= total:
                            break

                    if self.status._cleaning_history != cleaning_history:
                        _LOGGER.info("Cleaning History Changed")
                        self.status._cleaning_history = cleaning_history
                        self.status._cleaning_history_attrs = None
                        if cleaning_history:
                            self.status._last_cleaning_time = cleaning_history[0].date.replace(
                                tzinfo=datetime.now().astimezone().tzinfo
                            )
                        changed = True

                if self.capability.cruising:
                    # Cruising history is generated from events of water volume property that has been sent to cloud by the device when it changed
                    result = self._protocol.cloud.get_device_event(
                        DIID(DreameVacuumProperty.WATER_VOLUME, self.property_mapping),
                        limit,
                        start,
                    )
                    if result:
                        cruising_history = []
                        history_size = 0
                        for data in result:
                            history = CleaningHistory(
                                json.loads(data["history"] if "history" in data else data["value"]),
                                self.property_mapping,
                            )
                            if history_size > 0 and cruising_history[-1].date == history.date:
                                continue
                            cruising_history.append(history)
                            history_size = history_size + 1
                            if history_size >= max or history_size >= total:
                                break

                        if self.status._cruising_history != cruising_history:
                            _LOGGER.debug("Cruising History Changed")
                            self.status._cruising_history = cruising_history
                            self.status._cruising_history_attrs = None
                            if cruising_history:
                                self.status._last_cruising_time = cruising_history[0].date.replace(
                                    tzinfo=datetime.now().astimezone().tzinfo
                                )
                            changed = True

                if changed:
                    try:
                        self.history_map(1)
                    except:
                        pass

                    if self._ready:
                        for k, v in copy.deepcopy(self.status._history_map_data).items():
                            found = False
                            if self.status._cleaning_history:
                                for item in self.status._cleaning_history:
                                    if k in item.file_name:
                                        found = True
                                        break

                            if found:
                                continue

                            if self.status._cruising_history:
                                for item in self.status._cruising_history:
                                    if k in item.file_name:
                                        found = True
                                        break

                            if found:
                                continue

                            del self.status._history_map_data[k]

                        if self._map_manager:
                            self._map_manager.editor.refresh_map()
                        self._property_changed()

            except Exception as ex:
                _LOGGER.warning("Get Cleaning History failed!: %s", ex)

    def _property_changed(self, delay=True) -> None:
        """Call external listener when a property changed"""
        if self._update_callback:
            if self._callback_timer is not None:
                self._callback_timer.cancel()

            if delay:
                if self._callback_timer is None:
                    self._callback_timer = RestartableTimer()
                self._callback_timer.start(0.2, self._update_callback)
            else:
                self._update_callback()

    def _map_updated(self) -> None:
        """Call external listener when a map updated from local"""
        self._last_map_change_time = time.time()
        self._property_changed()

    def _map_changed(self, saved_map) -> None:
        """Call external listener when a map changed"""
        map_data = self.status.current_map
        if self._map_select_time:
            self._map_select_time = None
        if not saved_map:
            self._last_map_change_time = time.time()
        if map_data and self.status.started:
            if self.status.go_to_zone is None and not self.status._capability.cruising and self.status.zone_cleaning:
                if map_data.active_areas and len(map_data.active_areas) == 1:
                    area = map_data.active_areas[0]
                    size = map_data.dimensions.grid_size * 2
                    if area.check_size(size):
                        new_cleaning_mode = None
                        if not (self.capability.self_wash_base or self.capability.mop_pad_lifting):
                            if (
                                self.status.cleaning_mode == DreameVacuumCleaningMode.MOPPING
                                and not self.status.water_tank_or_mop_installed
                            ):
                                new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING.value
                            elif (
                                self.status.cleaning_mode == DreameVacuumCleaningMode.SWEEPING
                                and self.status.water_tank_or_mop_installed
                                and not self.capability.sweep_with_mop
                            ):
                                new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING_AND_MOPPING.value

                        self.status.go_to_zone = GoToZoneSettings(
                            x=area.x0 + map_data.dimensions.grid_size,
                            y=area.y0 + map_data.dimensions.grid_size,
                            stop=bool(not self._map_manager.ready),
                            size=size,
                            cleaning_mode=new_cleaning_mode,
                        )
                        self._map_manager.editor.set_active_areas([])
                    else:
                        self.status.go_to_zone = False
                else:
                    self.status.go_to_zone = False

            if (
                self.status.go_to_zone
                and self.status.status != DreameVacuumStatus.REMOTE_CONTROL
                and self.status.state != DreameVacuumState.REMOTE_CONTROL
            ):
                position = map_data.robot_position
                if position:
                    size = self.status.go_to_zone.size
                    x = self.status.go_to_zone.x
                    y = self.status.go_to_zone.y
                    if (
                        position.x >= x - size
                        and position.x <= x + size
                        and position.y >= y - size
                        and position.y <= y + size
                    ):
                        self._restore_go_to_zone(True)

            if self.status.docked != map_data.docked and self._protocol.prefer_cloud:
                self.schedule_update(self._update_interval, True)

        if self._map_manager.ready:
            self._property_changed()

    def _update_failed(self, ex) -> None:
        """Call external listener when update failed"""
        if self._error_callback:
            self._error_callback(ex)

    def _action_update_task(self) -> None:
        self._update_task(True)

    def _update_task(self, force_request_properties=False) -> None:
        """Timer task for updating properties periodically"""
        try:
            self.update(force_request_properties)
            if self._ready:
                self.available = True
            self._update_fail_count = 0
            self._last_update_failed = None
        except Exception as ex:
            self._update_fail_count = self._update_fail_count + 1
            if self.available:
                self._last_update_failed = time.time()
                if self._update_fail_count <= 3:
                    _LOGGER.debug(
                        "Update failed, retrying %s: %s",
                        self._update_fail_count,
                        str(ex),
                    )
                elif self._ready:
                    self.available = False
                    self._update_failed(ex)

        if not self.disconnected:
            self.schedule_update(self._update_interval)

    def _keep_alive_task(self):
        if (
            self.device_connected
            and not self.disconnected
            and self.capability.dock_status
            and self.get_property(DreameVacuumProperty.KEEP_ALIVE) is not None
            and (not self._protocol.dreame_cloud or self.get_property(DreameVacuumProperty.KEEP_ALIVE) >= 1)
        ):
            try:
                self._request_properties([DreameVacuumProperty.KEEP_ALIVE])
            except:
                pass
            if self._keep_alive_timer is None:
                self._keep_alive_timer = RestartableTimer()
            self._keep_alive_timer.start(25, self._keep_alive_task)

    def _update_cleaning_mode(self, cleaning_mode) -> int:
        if self.capability.self_wash_base:
            values = DreameVacuumDevice.split_group_value(
                self.get_property(DreameVacuumProperty.CLEANING_MODE),
                self.capability.mop_pad_lifting,
            )
            if not (values and len(values) == 3):
                return False

            if self.capability.mop_pad_lifting:
                if cleaning_mode == 2:
                    values[0] = 0
                elif cleaning_mode == 0:
                    values[0] = 2
                else:
                    values[0] = cleaning_mode
            elif cleaning_mode == 2:
                values[0] = 0
            cleaning_mode = DreameVacuumDevice.combine_group_value(values)
        elif self.capability.mop_pad_lifting:
            if cleaning_mode == 2:
                cleaning_mode = 0
            elif cleaning_mode == 0:
                cleaning_mode = 2
        return self.set_property(DreameVacuumProperty.CLEANING_MODE, cleaning_mode)

    def _update_self_clean_value(self, self_clean_value) -> int:
        if self.capability.self_wash_base:
            values = DreameVacuumDevice.split_group_value(
                self.get_property(DreameVacuumProperty.CLEANING_MODE),
                self.capability.mop_pad_lifting,
            )
            if values and len(values) == 3:
                values[1] = self_clean_value
                return self.set_property(
                    DreameVacuumProperty.CLEANING_MODE,
                    DreameVacuumDevice.combine_group_value(values),
                )
        return False

    def _update_self_clean_time(self, self_clean_time) -> int:
        if self.capability.self_wash_base:
            values = DreameVacuumDevice.split_group_value(
                self.get_property(DreameVacuumProperty.CLEANING_MODE),
                self.capability.mop_pad_lifting,
            )
            if values and len(values) == 3:
                values[1] = self_clean_time
                return self.set_property(
                    DreameVacuumProperty.CLEANING_MODE,
                    DreameVacuumDevice.combine_group_value(values),
                )
        return False

    def _update_water_level(self, water_level) -> int:
        if (
            self.capability.mopping_settings
            and self.capability.self_wash_base
            and not self.capability.wetness_level
            and water_level == 3
            and self.status.self_clean_value > 15
            and not self.status.self_clean_by_time
        ):
            self.set_self_clean_value(15)

        if self.capability.custom_mopping_route and not self.status.custom_mopping_mode:
            self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.MOPPING_MODE, water_level, False)

        if self.capability.wetness:
            wetness_level = 0
            if self.capability.custom_mopping_route and not self.status.custom_mopping_mode:
                if water_level == 1:
                    wetness_level = 100
                elif water_level == 3:
                    wetness_level = 400
                else:
                    wetness_level = 200
            elif self.capability.mop_clean_frequency:
                if water_level == 1:
                    wetness_level = 2
                elif water_level == 3:
                    wetness_level = 14
                else:
                    wetness_level = 8
            else:
                if water_level == 1:
                    wetness_level = 5
                elif water_level == 3:
                    wetness_level = 27
                else:
                    wetness_level = 16
            result = self.set_wetness_level(wetness_level)
            if self.capability.wetness_level:
                return result

        if not self.capability.self_wash_base:
            result = self.set_property(DreameVacuumProperty.WATER_VOLUME, int(water_level))
        else:
            values = DreameVacuumDevice.split_group_value(
                self.get_property(DreameVacuumProperty.CLEANING_MODE),
                self.capability.mop_pad_lifting,
            )
            if values and len(values) == 3:
                if self.capability.wetness and not self.capability.wetness_level and values[2] == 0:
                    return result
                values[2] = water_level
                return self.set_property(
                    DreameVacuumProperty.CLEANING_MODE,
                    DreameVacuumDevice.combine_group_value(values),
                )
            return False
        return result

    def _update_suction_level(self, suction_level) -> int:
        if self.status.max_suction_power:
            self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.MAX_SUCTION_POWER, 0, False)
        return self.set_property(DreameVacuumProperty.SUCTION_LEVEL, int(suction_level))

    def _set_go_to_zone(self, x, y, size):
        current_cleaning_mode = int(self.status.cleaning_mode.value)
        current_suction_level = int(self.status.suction_level.value)
        current_water_level = int(
            self.status.mop_pad_humidity if self.capability.self_wash_base else self.status.water_volume.value
        )

        new_cleaning_mode = None
        new_suction_level = None
        new_water_level = None

        if self.capability.self_wash_base or self.capability.mop_pad_lifting or self.capability.wetness_level:
            if current_cleaning_mode != DreameVacuumCleaningMode.SWEEPING.value:
                new_cleaning_mode = DreameVacuumCleaningMode.SWEEPING.value
            else:
                current_cleaning_mode = None

            if current_suction_level != DreameVacuumSuctionLevel.QUIET.value:
                new_suction_level = DreameVacuumSuctionLevel.QUIET.value
            else:
                current_suction_level = None

            current_water_level = None
        else:
            cleaning_mode = DreameVacuumCleaningMode.MOPPING.value
            if self.status.water_tank_or_mop_installed or self.capability.sweep_with_mop:
                if self.status.current_map and self.status.current_map.no_mopping_areas:
                    for area in self.status.current_map.no_mopping_areas:
                        if area.check_point(x, y, size):
                            cleaning_mode = DreameVacuumCleaningMode.SWEEPING.value
                            break

            if current_cleaning_mode != cleaning_mode:
                new_cleaning_mode = cleaning_mode
            else:
                if (
                    current_cleaning_mode == DreameVacuumCleaningMode.MOPPING.value
                    and not self.status.water_tank_or_mop_installed
                ):
                    current_cleaning_mode = DreameVacuumCleaningMode.SWEEPING.value
                elif (
                    current_cleaning_mode == DreameVacuumCleaningMode.SWEEPING.value
                    and self.status.water_tank_or_mop_installed
                ):
                    current_cleaning_mode = DreameVacuumCleaningMode.SWEEPING_AND_MOPPING.value
                else:
                    current_cleaning_mode = None

            if current_water_level != DreameVacuumWaterVolume.LOW.value:
                new_water_level = DreameVacuumWaterVolume.LOW.value
            else:
                current_water_level = None

            current_suction_level = None

        try:
            if new_suction_level is not None:
                self._update_suction_level(new_suction_level)

            if new_water_level is not None:
                self._update_water_level(new_water_level)

            if new_cleaning_mode is not None:
                self._update_cleaning_mode(new_cleaning_mode)
        except:
            pass

        self.status.go_to_zone = GoToZoneSettings(
            x=x,
            y=y,
            stop=True,
            start=False,
            suction_level=current_suction_level,
            water_level=current_water_level,
            cleaning_mode=current_cleaning_mode,
            size=size,
        )

    def _restore_go_to_zone(self, stop=False):
        if self.status.go_to_zone is not None:
            if self.status.go_to_zone:
                stop = stop and self.status.go_to_zone.stop
                suction_level = self.status.go_to_zone.suction_level
                water_level = self.status.go_to_zone.water_level
                cleaning_mode = self.status.go_to_zone.cleaning_mode
                self.status.go_to_zone = None
                if stop:
                    self.schedule_update(10, True)
                    try:
                        mapping = self.action_mapping[DreameVacuumAction.STOP]
                        self._protocol.action(mapping["siid"], mapping["aiid"])
                    except:
                        pass

                try:
                    self._cleaning_history_update = time.time()
                    if cleaning_mode is not None and self.status.cleaning_mode.value != cleaning_mode:
                        self._update_cleaning_mode(cleaning_mode)
                    if suction_level is not None and self.status.suction_level.value != suction_level:
                        self._update_suction_level(suction_level)
                    if water_level is not None and self.status.water_volume.value != water_level:
                        self._update_water_level(water_level)

                    if stop and self.status.started:
                        self._update_status(DreameVacuumTaskStatus.COMPLETED, DreameVacuumStatus.STANDBY)
                except:
                    pass

                if self._protocol.dreame_cloud:
                    self.schedule_update(3, True)
            else:
                self.status.go_to_zone = None

    def _calculate_self_clean_area_limits(self):
        if self.capability.self_wash_base:
            if self.capability.mop_clean_frequency:
                self.status.self_clean_area_min = 5
                self.status.self_clean_area_max = 10
                self.status.self_clean_area_default = 8
            else:
                default_self_clean_area = self.capability.self_clean_area_min == 10

                if not default_self_clean_area:
                    self.status.self_clean_area_min = self.capability.self_clean_area_min
                    self.status.self_clean_area_max = self.capability.self_clean_area_max
                    self.status.self_clean_area_default = self.capability.self_clean_area_default
                else:
                    if not self.capability.cleaning_route:
                        self.status.self_clean_area_max = 30

                    if self.capability.small_water_tank:
                        self.status.self_clean_area_min = 8

                if self.capability.self_clean_frequency:
                    self.status.self_clean_time_min = self.capability.self_clean_time_min
                    self.status.self_clean_time_max = self.capability.self_clean_time_max
                    self.status.self_clean_time_default = (
                        self.capability.self_clean_time_fixed_default
                        if self.capability.self_clean_time_fixed_default > 0
                        else self.capability.self_clean_time_default
                    )

                if self.capability.hidden_wetness_level:
                    self.status.self_clean_area_max = 15
                    self.status.self_clean_area_min = 5
                    self.status.self_clean_area_default = 10

                    self.status.self_clean_time_min = 10
                    self.status.self_clean_time_max = 25
                    self.status.self_clean_time_default = 15
                elif self.capability.wetness_level:
                    if self.capability.small_water_tank:
                        if self.status.wetness_level > 22:
                            self.status.self_clean_area_max = 15
                            self.status.self_clean_area_default = 12

                            if self.capability.self_clean_frequency:
                                self.status.self_clean_time_min = 10
                                self.status.self_clean_time_max = 20
                                self.status.self_clean_time_default = 15
                        else:
                            self.status.self_clean_area_max = 25
                            self.status.self_clean_area_default = 15

                            if self.capability.self_clean_frequency:
                                self.status.self_clean_time_min = 10
                                self.status.self_clean_time_max = 40
                                self.status.self_clean_time_default = 20
                    else:
                        if self.status.wetness_level > 26:
                            if self.capability.self_clean_frequency:
                                self.status.self_clean_time_min = 10
                                self.status.self_clean_time_max = (
                                    self.capability.self_clean_time_fixed_default
                                    if self.capability.self_clean_time_fixed_default > 20
                                    else 20
                                )
                                self.status.self_clean_time_default = (
                                    self.capability.self_clean_time_fixed_default
                                    if self.capability.self_clean_time_fixed_default > 0
                                    else 20
                                )

                            if default_self_clean_area or self.capability.self_clean_frequency:
                                self.status.self_clean_area_max = (
                                    self.capability.self_clean_area_fixed_default
                                    if self.capability.self_clean_area_fixed_default > 20
                                    else 20
                                )
                                if self.capability.self_clean_area_fixed_default > 0:
                                    self.status.self_clean_area_default = self.capability.self_clean_area_fixed_default
                        elif default_self_clean_area or self.capability.self_clean_frequency:
                            self.status.self_clean_area_max = 35
                            if self.capability.self_clean_area_fixed_default > 0:
                                self.status.self_clean_area_default = self.capability.self_clean_area_fixed_default
                elif self.capability.mopping_settings:
                    if self.status.mop_pad_humidity == 3:
                        self.status.self_clean_time_max = 20
                        self.status.self_clean_time_default = 20

                        if default_self_clean_area:
                            self.status.self_clean_area_max = 15
                            self.status.self_clean_area_default = 15
                    elif self.status.mop_pad_humidity:
                        self.status.self_clean_time_max = 50
                        self.status.self_clean_time_default = 25

                        if default_self_clean_area:
                            self.status.self_clean_area_max = 35 if self.capability.cleaning_route else 30
                            self.status.self_clean_area_default = 20

    @staticmethod
    def split_group_value(value: int, mop_pad_lifting: bool = False) -> list[int]:
        if value is not None:
            value_list = []
            value_list.append((value & 0x03) if mop_pad_lifting else (value & 1))
            byte1 = value >> 8
            byte1 = byte1 & -769
            value_list.append(byte1)
            value_list.append(value >> 16)
            return value_list

    @staticmethod
    def combine_group_value(values: list[int]) -> int:
        if values and len(values) == 3:
            return ((((0 ^ values[2]) << 8) ^ values[1]) << 8) ^ values[0]

    def connect_device(self) -> None:
        """Connect to the device api."""
        _LOGGER.info("Connecting to device")
        info = self._protocol.connect(self._message_callback, self._connected_callback)
        if info:
            self.info = DreameVacuumDeviceInfo(info)
            if self.mac is None:
                self.mac = self.info.mac_address
            _LOGGER.info(
                "Connected to device: %s %s",
                self.info.model,
                self.info.firmware_version,
            )

            self._last_settings_request = time.time()
            self._last_map_list_request = self._last_settings_request
            self._dirty_data = {}
            self._dirty_auto_switch_data = {}
            self._dirty_ai_data = {}
            self._request_properties()

            self._last_update_failed = None

            if self.device_connected and self._protocol.cloud is not None and (not self._ready or not self.available):
                if self._map_manager:
                    self._map_manager.set_update_interval(self._map_update_interval)
                    self._map_manager.set_device_running(
                        self.status.running,
                        self.status.docked and not self.status.started,
                    )

                    if self.status.current_map is None:
                        self._map_manager.schedule_update(15)
                        try:
                            self._map_manager.update()
                            self._last_map_request = self._last_settings_request
                        except Exception as ex:
                            _LOGGER.error("Initial map update failed! %s", str(ex))
                        self._map_manager.schedule_update()
                    else:
                        self.update_map()

                if self.cloud_connected:
                    self._cleaning_history_update = -1
                    self._request_cleaning_history()
                    if self.capability.ai_detection and not self.status.ai_policy_accepted:
                        try:
                            prop = "prop.s_ai_config"
                            response = self._protocol.cloud.get_batch_device_datas([prop])
                            if response and prop in response and response[prop]:
                                value = json.loads(response[prop])
                                self.status.ai_policy_accepted = (
                                    value.get("privacyAuthed")
                                    if "privacyAuthed" in value
                                    else value.get("aiPrivacyAuthed")
                                )
                        except:
                            pass

            if not self.available:
                self.available = True

            if not self._ready:
                self._ready = True
                if (
                    self.device_connected
                    and self.capability.dock_status
                    and DreameVacuumProperty.KEEP_ALIVE.value not in self.data
                ):
                    self._request_properties([DreameVacuumProperty.KEEP_ALIVE])
            else:
                self._property_changed(False)

    def connect_cloud(self) -> None:
        """Connect to the cloud api."""
        if self._protocol.cloud and not self._protocol.cloud.logged_in:
            self._protocol.cloud.login()
            self.auth_failed = False
            if self._protocol.cloud.logged_in is False:
                if self._protocol.cloud.auth_failed:
                    self.auth_failed = True
                    self._property_changed(False)
                self._map_manager.schedule_update(-1)
            elif self._protocol.cloud.logged_in:
                if self._protocol.connected:
                    self._map_manager.schedule_update(5)

                self.token, self.host = self._protocol.cloud.get_info(self.mac)
                if not self._protocol.dreame_cloud:
                    self._protocol.set_credentials(self.host, self.token, self.mac, self.account_type)

    def disconnect(self) -> None:
        """Disconnect from device and cancel timers"""
        _LOGGER.info("Disconnect")
        self.disconnected = True
        self.schedule_update(-1)
        if self._update_timer is not None:
            self._update_timer.stop()
        self._water_tank = False
        if self._keep_alive_timer is not None:
            self._keep_alive_timer.stop()
        if self._callback_timer is not None:
            self._callback_timer.stop()
        self._protocol.disconnect()
        if self._map_manager:
            self._map_manager.disconnect()
        self._property_changed(False)

    def listen(self, callback, property: DreameVacuumProperty = None) -> None:
        """Set callback functions for external listeners"""
        if callback is None:
            self._update_callback = None
            self._property_update_callback = {}
            return

        if property is None:
            self._update_callback = callback
        else:
            if property.value not in self._property_update_callback:
                self._property_update_callback[property.value] = []
            self._property_update_callback[property.value].append(callback)

    def listen_error(self, callback) -> None:
        """Set error callback function for external listeners"""
        self._error_callback = callback

    def consumable_image(self, consumable: str) -> str:
        """Return consumable image as base64 string."""
        return CONSUMABLE_IMAGE.get(consumable)

    def schedule_update(self, wait: float = None, force_request_properties=False) -> None:
        """Schedule a device update for future"""
        if wait == None:
            wait = self._update_interval

        if self._update_timer is not None:
            self._update_timer.cancel()

        if wait >= 0:
            if self._update_timer is None:
                self._update_timer = RestartableTimer()
            self._update_timer.start(wait, self._action_update_task if force_request_properties else self._update_task)

    def get_status_properties(self):
        return self.get_properties(
            [
                DreameVacuumProperty.STATUS,
                DreameVacuumProperty.STATE,
                DreameVacuumProperty.TASK_STATUS,
                DreameVacuumProperty.TASK_TYPE,
                DreameVacuumProperty.SCHEDULED_CLEAN,
                DreameVacuumProperty.CLEANING_TIME,
                DreameVacuumProperty.CLEANED_AREA,
                DreameVacuumProperty.CLEANING_PROGRESS,
            ]
        )

    def get_properties(self, props):
        return {prop: self.get_property(prop) for prop in props}

    def get_property(
        self,
        prop: (
            DreameVacuumProperty | DreameVacuumAutoSwitchProperty | DreameVacuumStrAIProperty | DreameVacuumAIProperty
        ),
    ) -> Any:
        """Get a device property from memory"""
        if isinstance(prop, DreameVacuumAutoSwitchProperty):
            return self.get_auto_switch_property(prop)
        if isinstance(prop, DreameVacuumStrAIProperty) or isinstance(prop, DreameVacuumAIProperty):
            return self.get_ai_property(prop)
        if prop is not None and prop.value in self.data:
            return self.data[prop.value]
        return None

    def get_auto_switch_property(self, prop: DreameVacuumAutoSwitchProperty) -> int:
        """Get a device auto switch property from memory"""
        if self.capability.auto_switch_settings and self.auto_switch_data:
            if prop is not None and prop.name in self.auto_switch_data:
                return int(self.auto_switch_data[prop.name])
        return None

    def get_ai_property(self, prop: DreameVacuumStrAIProperty | DreameVacuumAIProperty) -> bool:
        """Get a device AI property from memory"""
        if self.capability.ai_detection and self.ai_data:
            if prop is not None and prop.name in self.ai_data:
                return bool(self.ai_data[prop.name])
        return None

    def set_property_value(self, prop: str, value: Any = None, params: Any = None):
        if prop is not None and value is not None:
            set_fn = "set_" + prop.lower()
            if hasattr(self, set_fn):
                set_fn = getattr(self, set_fn)
            else:
                set_fn = None

            prop = prop.upper()
            if prop in DreameVacuumProperty.__members__:
                prop = DreameVacuumProperty(DreameVacuumProperty[prop])
                if prop not in READ_WRITE_PROPERTIES:
                    raise InvalidActionException(key="invalid_value", parameter="property", value=prop)
            elif prop in DreameVacuumAutoSwitchProperty.__members__:
                prop = DreameVacuumAutoSwitchProperty(DreameVacuumAutoSwitchProperty[prop])
            elif prop in DreameVacuumAIProperty.__members__:
                prop = DreameVacuumAIProperty(DreameVacuumAIProperty[prop])
            elif prop in DreameVacuumStrAIProperty.__members__:
                prop = DreameVacuumStrAIProperty(DreameVacuumStrAIProperty[prop])
            elif set_fn is None:
                raise InvalidActionException(key="invalid_value", parameter="property", value=prop)

            if set_fn is None and self.get_property(prop) is None:
                raise InvalidActionException(key="invalid_value", parameter="property", value=prop)

            prop_name = prop.lower() if isinstance(prop, str) else prop.name

            if (
                (
                    self.status.started
                    or not (
                        prop is DreameVacuumProperty.SUCTION_LEVEL
                        or prop is DreameVacuumProperty.WATER_VOLUME
                        or prop is DreameVacuumProperty.CLEANING_MODE
                        or prop is DreameVacuumProperty.WETNESS_LEVEL
                        or prop is DreameVacuumProperty.MOP_TEMPERATURE
                        or prop is DreameVacuumProperty.MOP_PRESSURE
                        or prop is DreameVacuumAutoSwitchProperty.CLEANING_ROUTE
                        or prop == "CUSTOM_MOPPING_ROUTE"
                        or prop == "MOP_PAD_HUMIDITY"
                    )
                )
                and prop_name in PROPERTY_AVAILABILITY
                and not PROPERTY_AVAILABILITY[prop_name](self)
            ):
                raise UnavailableException(action=prop_name)

            def get_int_value(enum, value, enum_list=None):
                if isinstance(value, str):
                    value = value.upper().replace(" ", "_")
                    if value.isnumeric():
                        value = int(value)
                    elif value in enum.__members__:
                        value = enum[value].value
                        if enum_list is None:
                            return value

                if isinstance(value, int):
                    if enum_list is None:
                        if value in enum._value2member_map_:
                            return value
                    elif value in enum_list.values():
                        return value

            val = value
            string_value = False
            if prop is DreameVacuumProperty.SUCTION_LEVEL:
                val = get_int_value(DreameVacuumSuctionLevel, val)
            elif prop is DreameVacuumProperty.WATER_VOLUME:
                val = get_int_value(DreameVacuumWaterVolume, val)
            elif prop is DreameVacuumProperty.CLEANING_MODE:
                val = get_int_value(DreameVacuumCleaningMode, val)
            elif prop is DreameVacuumProperty.CARPET_SENSITIVITY:
                val = get_int_value(DreameVacuumCarpetSensitivity, val)
            elif prop is DreameVacuumProperty.CARPET_CLEANING:
                val = get_int_value(DreameVacuumCarpetCleaning, val)
            elif prop is DreameVacuumProperty.MOP_WASH_LEVEL:
                val = get_int_value(DreameVacuumMopWashLevel, val)
            elif prop is DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE:
                val = get_int_value(DreameVacuumVoiceAssistantLanguage, val, self.status.voice_assistant_language_list)
            elif prop is DreameVacuumProperty.MOP_PRESSURE:
                val = get_int_value(DreameVacuumMopPressure, val, self.status.mop_pressure_list)
            elif prop is DreameVacuumProperty.MOP_TEMPERATURE:
                val = get_int_value(DreameVacuumMopTemperature, val, self.status.mop_temperature_list)
            elif prop is DreameVacuumProperty.LOW_LYING_AREA_FREQUENCY:
                val = get_int_value(DreameVacuumLowLyingAreaFrequency, val, self.status.low_lying_area_frequency_list)
            elif prop is DreameVacuumProperty.SCRAPER_FREQUENCY:
                val = get_int_value(DreameVacuumScraperFrequency, val, self.status.scraper_frequency_list)
            elif prop is DreameVacuumProperty.SCHEDULE:  ## TODO: Convert this to service
                valid = True
                if val and val != "":
                    tasks = val.split(";")
                    for task in tasks:
                        props = task.split("-")
                        if len(props) < 9:
                            valid = False
                            break
                        id = int(props[0])
                        if not id:
                            valid = False
                            break
                        time = props[2]
                        if ":" not in time:
                            valid = False
                            break
                if valid:
                    string_value = val
            elif prop is DreameVacuumProperty.DND_TASK:  ## TODO: Convert this to service
                if not self.capability.dnd_task:
                    raise InvalidActionException(key="invalid_value", parameter="property", value=prop)
                else:
                    valid = True
                    if val and val != "":
                        try:
                            data = json.loads(val)
                            if not isinstance(data, list):
                                valid = False
                            else:
                                required_keys = ["id", "st", "et", "en", "wk", "ss"]
                                for item in data:
                                    if not all(key in item for key in required_keys):
                                        valid = False
                                        break
                                    item_id = item[required_keys[0]]
                                    if not isinstance(item_id, (int, float)) or item_id < 0:
                                        valid = False
                                        break
                                    en = item[required_keys[3]]
                                    if en not in [0, 1]:
                                        valid = False
                                        break
                                    ss = item[required_keys[5]]
                                    if not isinstance(ss, (int, float)) or ss < -1:
                                        valid = False
                                        break
                                    times_valid = True
                                    for key in [required_keys[1], required_keys[2]]:
                                        t = item[key]
                                        if not isinstance(t, str) or len(t) != 5 or t[2] != ":":
                                            times_valid = False
                                            break
                                        h_m = t.split(":")
                                        if not (h_m[0].isdigit() and h_m[1].isdigit()):
                                            times_valid = False
                                            break
                                        if not (0 <= int(h_m[0]) <= 23 and 0 <= int(h_m[1]) <= 59):
                                            times_valid = False
                                            break
                                    if not times_valid:
                                        valid = False
                                        break
                                    wk = item[required_keys[4]]
                                    if not isinstance(wk, int) or not (0 < wk <= 127):
                                        valid = False
                                        break

                        except:
                            valid = False

                    if valid:
                        string_value = val
            elif prop is DreameVacuumProperty.CLEANGENIUS_MODE:
                val = get_int_value(DreameVacuumCleanGeniusMode, val, self.status.cleangenius_mode_list)
            elif prop is DreameVacuumProperty.WATER_TEMPERATURE:
                val = get_int_value(DreameVacuumWaterTemperature, val, self.status.water_temperature_list)
            elif prop is DreameVacuumAutoSwitchProperty.MOPPING_TYPE:
                val = get_int_value(DreameVacuumMoppingType, val, self.status.mopping_type_list)
            elif prop is DreameVacuumAutoSwitchProperty.WIDER_CORNER_COVERAGE:
                val = (
                    get_int_value(DreameVacuumWiderCornerCoverage, val, self.status.wider_corner_coverage_list)
                    if self.capability.wider_corner_coverage_frequency
                    else int(int(val) == 1)
                )
            elif prop is DreameVacuumAutoSwitchProperty.MOP_PAD_SWING:
                val = get_int_value(DreameVacuumMopPadSwing, val, self.status.mop_pad_swing_list)
            elif prop is DreameVacuumAutoSwitchProperty.MOP_EXTEND_FREQUENCY:
                val = get_int_value(DreameVacuumMopExtendFrequency, val, self.status.mop_extend_frequency_list)
            elif prop is DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY:
                val = get_int_value(DreameVacuumSelfCleanFrequency, val)
            elif (
                prop is DreameVacuumAutoSwitchProperty.AUTO_RECLEANING
                or prop is DreameVacuumAutoSwitchProperty.AUTO_REWASHING
            ):
                val = get_int_value(DreameVacuumSecondCleaning, val, self.status.second_cleaning_list)
            elif prop is DreameVacuumAutoSwitchProperty.CLEANING_ROUTE:
                val = get_int_value(DreameVacuumCleaningRoute, val, self.status.cleaning_route_list)
            elif prop is DreameVacuumAutoSwitchProperty.CLEANGENIUS:
                val = get_int_value(DreameVacuumCleanGenius, val, self.status.cleangenius_list)
            elif prop is DreameVacuumProperty.AUTO_LDS_COVERAGE:
                val = get_int_value(DreameVacuumAutoLDSCoverage, val, self.status.auto_lds_coverage_list)
            elif prop is DreameVacuumProperty.OBSTACLE_CROSSING and self.capability.intelligent_obstacle_crossing:
                val = get_int_value(DreameVacuumObstacleCrossing, val, self.status.obstacle_crossing_list)
            elif (
                prop is DreameVacuumAutoSwitchProperty.STREAMING_VOICE_PROMPT
                and self.capability.quiet_streaming_voice_prompt
            ):
                val = get_int_value(DreameVacuumStreamingVoicePrompt, val, self.status.streaming_voice_prompt_list)
            elif prop is DreameVacuumProperty.STAIN_RECOGNITION and self.capability.stain_recognition:
                val = get_int_value(DreameVacuumStainRecognition, val, self.status.stain_recognition_list)
            elif prop == DreameVacuumProperty.BATTERY_CHARGE_LEVEL:
                if val in ["80%", "90%", "100%"]:
                    val = int(val[:-1])
                if val not in [80, 90, 100]:
                    val = None
            elif prop == "MOP_PAD_HUMIDITY":
                val = get_int_value(DreameVacuumMopPadHumidity, val)
            elif prop == "CUSTOM_MOPPING_ROUTE":
                val = get_int_value(DreameVacuumCustomMoppingRoute, val, self.status.custom_mopping_route_list)
            elif prop == "AUTO_EMPTY_MODE":
                val = (
                    get_int_value(DreameVacuumAutoEmptyModeV2, val, self.status.auto_empty_mode_list)
                    if self.capability.intelligent_auto_empty
                    else get_int_value(DreameVacuumAutoEmptyMode, val, self.status.auto_empty_mode_list)
                )
            elif prop == "WASHING_MODE":
                val = get_int_value(DreameVacuumWashingMode, val, self.status.washing_mode_list)
            elif (
                prop == DreameVacuumProperty.DND_START
                or prop == DreameVacuumProperty.DND_END
                or prop == "OFF_PEAK_CHARGING_START"
                or prop == "OFF_PEAK_CHARGING_END"
            ):
                string_value = re.match(r"([0-1][0-9]|2[0-3]):[0-5][0-9]$", val)
            elif prop is DreameVacuumProperty.DRYING_TIME:
                if self.capability.mop_clean_frequency or self.capability.long_drying_time:
                    if val < 2 or val > 12:
                        val = None
                elif int(val) not in self.status.drying_time_list.values():
                    val = None
            elif prop == "SELECTED_MAP" and (not self.status.map_data_list or val not in self.status.map_data_list):
                val = None
            elif isinstance(val, bool):
                val = int(val)
            elif isinstance(val, str):
                val = val.upper()
                if val == "TRUE" or val == "1":
                    val = 1
                elif val == "FALSE" or val == "0":
                    val = 0
                elif val.isnumeric():
                    val = int(val)
                else:
                    val = None

            if val is None or not (isinstance(val, int) or string_value):
                raise InvalidActionException(key="invalid_value", parameter=prop_name, value=value)

            if prop == DreameVacuumProperty.VOLUME:
                if val < 0 or val > 100:
                    val = None
            elif prop == DreameVacuumProperty.MOP_CLEANING_REMAINDER:
                if val < 0 or val > 180:
                    val = None
            elif prop == DreameVacuumProperty.CAMERA_LIGHT_BRIGHTNESS:
                if val < 40 or val > 100:
                    val = None
            elif prop == DreameVacuumProperty.WETNESS_LEVEL:
                if val < 1 or val > 32:
                    val = None
            elif prop == DreameVacuumProperty.AUTO_EMPTY_AREA:
                if val < 5 or val > 15:
                    val = None
            elif prop == "SELF_CLEAN_AREA" or prop == "SELF_CLEAN_VALUE":
                if val != 0 and (val < self.status.self_clean_area_min or val > self.status.self_clean_area_max):
                    val = None
            elif prop == "SELF_CLEAN_TIME":
                if val < self.status.self_clean_time_min or val > self.status.self_clean_time_max:
                    val = None

            if val is None:
                raise InvalidActionException(key="invalid_value", parameter=prop_name, value=value)

            if not self.device_connected:
                raise DeviceUnavailableException()

            if set_fn:
                if params:
                    return set_fn(*params)
                return set_fn(val)

            if self.get_property(prop) == val or self.set_property(prop, val):
                return
            raise InvalidActionException(key="property_not_updated", parameter=prop_name, value=val)
        raise InvalidActionException(key="invalid_value", parameter="property", value=prop)

    def call_action_value(self, action: str, params: None):
        if action is not None:
            if hasattr(self, action) and not action.startswith("_"):
                action_fn = getattr(self, action)
            else:
                action_fn = None

            action = action.upper()
            if action in DreameVacuumAction.__members__:
                action = DreameVacuumAction(DreameVacuumAction[action])
            elif action_fn is None:
                raise InvalidActionException(key="invalid_action", action=action)

            if not self.device_connected:
                raise DeviceUnavailableException()

            action_name = action.lower() if isinstance(action, str) else action.name

            if action_name in ACTION_AVAILABILITY and not ACTION_AVAILABILITY[action_name](self):
                raise UnavailableException(action=action_name)

            if action_fn:
                if params is not None:
                    return action_fn(params)
                return action_fn()

            result = self.call_action(action, params)
            if result and result.get("code") == 0:
                return
            raise InvalidActionException(key="action_call_failed", action=action)
        raise InvalidActionException(key="invalid_action", action=action)

    def set_property(
        self,
        prop: (
            DreameVacuumProperty | DreameVacuumAutoSwitchProperty | DreameVacuumStrAIProperty | DreameVacuumAIProperty
        ),
        value: Any,
    ) -> bool:
        """Sets property value using the existing property mapping and notify listeners
        Property must be set on memory first and notify its listeners because device does not return new value immediately.
        """
        if value is None:
            return False

        if isinstance(prop, DreameVacuumAutoSwitchProperty):
            return self.set_auto_switch_property(prop, value)
        if isinstance(prop, DreameVacuumStrAIProperty) or isinstance(prop, DreameVacuumAIProperty):
            return self.set_ai_property(prop, value)

        self.schedule_update(10)
        current_value = self._update_property(prop, value, False)
        if current_value is not None:
            previous_dirty = None
            dirty = None
            if prop not in DISCARDED_PROPERTIES:
                previous_dirty = self._dirty_data.get(prop.value)
                previous_value = previous_dirty.previous_value if previous_dirty is not None else current_value
                dirty = DirtyData(value, previous_value, time.time())
                self._dirty_data[prop.value] = dirty

            self._last_change = time.time()
            self._last_settings_request = 0

            try:
                mapping = self.property_mapping[prop]
                result = self._protocol.set_property(mapping["siid"], mapping["piid"], value)
                if result is None or result[0]["code"] != 0:
                    if prop != DreameVacuumProperty.KEEP_ALIVE:
                        _LOGGER.error(
                            "Property not updated: %s: %s -> %s",
                            prop.name,
                            current_value,
                            value,
                        )
                    if dirty is None or self._dirty_data.get(prop.value) is dirty:
                        if prop != DreameVacuumProperty.KEEP_ALIVE:
                            self._update_property(prop, current_value)
                        if dirty is not None:
                            if previous_dirty is not None:
                                previous_dirty.previous_value = dirty.previous_value
                                self._dirty_data[prop.value] = previous_dirty
                            else:
                                del self._dirty_data[prop.value]

                    self.schedule_update(2)
                    return False
                else:
                    _LOGGER.info("Update Property: %s: %s -> %s", prop.name, current_value, value)
                    if dirty is not None and self._dirty_data.get(prop.value) is dirty:
                        dirty.update_time = time.time()

                    self.schedule_update(3)
                    return True
            except Exception as ex:
                if dirty is None or self._dirty_data.get(prop.value) is dirty:
                    self._update_property(prop, current_value)
                    if dirty is not None:
                        if previous_dirty is not None:
                            previous_dirty.previous_value = dirty.previous_value
                            self._dirty_data[prop.value] = previous_dirty
                        else:
                            del self._dirty_data[prop.value]
                self.schedule_update(1)
                raise DeviceException(key="property_not_updated", parameter=prop.name, value=ex) from None

        self.schedule_update(1)
        return False

    def set_properties(self, properties: dict) -> bool:
        """Sets multiple properties at once using the existing property mapping and notify listeners"""
        if not properties:
            return True

        self.schedule_update(10)
        values = []
        current_value = {}
        changed_props = []
        previous_dirty = {}
        dirty_entries = {}
        for prop, value in properties.items():
            # if isinstance(prop, DreameVacuumAutoSwitchProperty):
            #    return self.set_auto_switch_property(prop, value)
            # if isinstance(prop, DreameVacuumStrAIProperty) or isinstance(prop, DreameVacuumAIProperty):
            #    return self.set_ai_property(prop, value)

            if prop in self.property_mapping:
                current_value[prop] = self.get_property(prop)
                if current_value[prop] != value:
                    changed_props.append(prop)
                    self.data[prop.value] = value
                    if prop.value in self._property_update_callback:
                        for callback in self._property_update_callback[prop.value]:
                            callback(current_value[prop])

                    if current_value[prop] is None:
                        current_value[prop] = value

                    if prop not in DISCARDED_PROPERTIES:
                        prev_dirty = self._dirty_data.get(prop.value)
                        previous_dirty[prop] = prev_dirty
                        prev_value = prev_dirty.previous_value if prev_dirty is not None else current_value[prop]
                        dirty = DirtyData(value, prev_value, time.time())
                        dirty_entries[prop] = dirty
                        self._dirty_data[prop.value] = dirty

                    self._last_change = time.time()
                    self._last_settings_request = 0

                    mapping = self.property_mapping[prop]
                    values.append((mapping["siid"], mapping["piid"], value))

        if values:
            self._property_changed(False)

            try:
                result = self._protocol.set_properties(values)

                if result is None or result[0]["code"] != 0:
                    for prop in changed_props:
                        value = properties[prop]
                        _LOGGER.error(
                            "Property not updated: %s: %s -> %s",
                            prop.name,
                            current_value[prop],
                            value,
                        )
                        dirty = dirty_entries.get(prop)
                        if dirty is None or self._dirty_data.get(prop.value) is dirty:
                            self._update_property(prop, current_value[prop])
                            if dirty is not None:
                                prev_dirty = previous_dirty.get(prop)
                                if prev_dirty is not None:
                                    prev_dirty.previous_value = dirty.previous_value
                                    self._dirty_data[prop.value] = prev_dirty
                                else:
                                    del self._dirty_data[prop.value]

                    self._property_changed(False)
                    self.schedule_update(2)
                    return False
                else:
                    for prop in changed_props:
                        value = properties[prop]
                        _LOGGER.info("Update Property: %s: %s -> %s", prop.name, current_value[prop], value)
                        dirty = dirty_entries.get(prop)
                        if dirty is not None and self._dirty_data.get(prop.value) is dirty:
                            dirty.update_time = time.time()

                    self.schedule_update(3)
                    return True
            except Exception as ex:
                for prop in changed_props:
                    dirty = dirty_entries.get(prop)
                    if dirty is None or self._dirty_data.get(prop.value) is dirty:
                        self._update_property(prop, current_value[prop])
                        if dirty is not None:
                            prev_dirty = previous_dirty.get(prop)
                            if prev_dirty is not None:
                                prev_dirty.previous_value = dirty.previous_value
                                self._dirty_data[prop.value] = prev_dirty
                            else:
                                del self._dirty_data[prop.value]

                self.schedule_update(1)
                raise DeviceException(key="property_not_updated", parameter=properties, value=ex) from None

        self.schedule_update(1)
        return False

    @staticmethod
    def _copy_map_data(map_data: MapData, attempts: int = 5) -> MapData:
        for attempt in range(attempts):
            try:
                return copy.deepcopy(map_data)
            except RuntimeError:
                if attempt == attempts - 1:
                    raise
                time.sleep(0.02)

    def get_map_for_render(self, map_data: MapData) -> MapData | None:
        """Makes changes on map data for device related properties for renderer.
        Map manager does not need any device property for parsing and storing map data but map renderer does.
        For example if device is running but not mopping renderer does not show no mopping areas and this function handles that so renderer does not need device data too.
        """
        if map_data:
            map_data = self._map_manager.optimizer.optimize(
                map_data,
                self._map_manager.selected_map if map_data.saved_map_status == 2 else None,
            )

            render_map_data = self._copy_map_data(map_data)
            if (
                self.status.fast_mapping
                and self.get_property(DreameVacuumProperty.CLEANING_TIME) <= 0
                and render_map_data.saved_map_status == 2
                and not render_map_data.empty_map
                and not map_data.new_map
                and not map_data.temporary_map
            ):
                render_map_data.saved_map_status = 0
                render_map_data.empty_map = True
                return render_map_data

            if (
                not self.capability.lidar_navigation
                and self.status.docked
                and not self.status.started
                and map_data.saved_map_status == 1
            ):
                saved_map_data = self._map_manager.selected_map
                render_map_data.segments = copy.deepcopy(saved_map_data.segments)
                render_map_data.data = copy.deepcopy(saved_map_data.data)
                render_map_data.pixel_type = copy.deepcopy(saved_map_data.pixel_type)
                render_map_data.dimensions = copy.deepcopy(saved_map_data.dimensions)
                render_map_data.charger_position = copy.deepcopy(saved_map_data.charger_position)
                render_map_data.no_go_areas = saved_map_data.no_go_areas
                render_map_data.no_mopping_areas = saved_map_data.no_mopping_areas
                render_map_data.virtual_walls = saved_map_data.virtual_walls
                render_map_data.robot_position = render_map_data.charger_position
                render_map_data.docked = True
                render_map_data.path = None
                render_map_data.need_optimization = False
                render_map_data.saved_map_status = 2
                render_map_data.optimized_pixel_type = None
                render_map_data.optimized_charger_position = None

            if render_map_data.optimized_pixel_type is not None:
                render_map_data.pixel_type = render_map_data.optimized_pixel_type
                render_map_data.dimensions = render_map_data.optimized_dimensions
                if render_map_data.optimized_charger_position is not None:
                    render_map_data.charger_position = render_map_data.optimized_charger_position
                # if not self.status.started and render_map_data.docked and render_map_data.robot_position and render_map_data.charger_position:
                #    render_map_data.charger_position = copy.deepcopy(render_map_data.robot_position)
                render_map_data.optimized_pixel_type = None

            if render_map_data.combined_pixel_type is not None:
                render_map_data.pixel_type = render_map_data.combined_pixel_type
                render_map_data.dimensions = render_map_data.combined_dimensions

            if self.capability.lidar_navigation:
                ## Second generation vacuum plugins calculates offsets wrong due to a bug which causes objects to be rendered shifted according to map rotation
                if self.capability.object_shift:
                    offset = render_map_data.dimensions.grid_size
                    if render_map_data.rotation == 0 or render_map_data.rotation == 90:
                        render_map_data.dimensions.left = render_map_data.dimensions.original_left - offset
                    if render_map_data.rotation == 0 or render_map_data.rotation == 270:
                        render_map_data.dimensions.top = render_map_data.dimensions.original_top - offset
                else:
                    render_map_data.dimensions.left = (
                        render_map_data.dimensions.original_left - render_map_data.dimensions.offset
                    )
                    render_map_data.dimensions.top = (
                        render_map_data.dimensions.original_top - render_map_data.dimensions.offset
                    )

            if render_map_data.wifi_map:
                return render_map_data

            if self.capability.cleangenius_auto:
                data = None
                if render_map_data.cleaning_map_data:
                    data = render_map_data.cleaning_map_data
                elif render_map_data.cleaning_map:
                    data = render_map_data

                if data is not None:
                    data.has_dirty_area = False
                    for y in range(data.dimensions.height):
                        for x in range(data.dimensions.width):
                            if int(data.pixel_type[x, y]) == 250:
                                data.pixel_type[x, y] = 249

            if (
                not (render_map_data.wifi_map or render_map_data.cleaning_map or render_map_data.history_map)
                and not self.status.segment_cleaning
            ):
                # Map data always contains last active segments
                render_map_data.active_segments = None

            if (
                not self.status.customized_cleaning
                or self.status.cruising
                or self.status.cleangenius_cleaning
                or self.status.scheduled_clean
                or self.status.shortcut_task
            ):
                # App does not render customized cleaning settings on saved map list
                render_map_data.cleanset = None
            elif (
                not render_map_data.saved_map
                and not render_map_data.recovery_map
                and render_map_data.cleanset is None
                and self.status.customized_cleaning
                and not self.status.cleangenius_cleaning
            ):
                DreameVacuumMapDecoder.set_segment_cleanset(render_map_data, {}, self.capability)
                render_map_data.cleanset = True

            render_map_data.cleaning_sequence = {}
            if render_map_data.segments:
                if render_map_data.active_segments:
                    if render_map_data.version > 1 or not render_map_data.sequence:
                        if len(render_map_data.active_segments) > 1:
                            render_map_data.cleaning_sequence.update(
                                {seg: i for i, seg in enumerate(render_map_data.active_segments, 1)}
                            )
                    else:

                        def get_sort_key(k):
                            order = render_map_data.segments[k].order
                            if not order:
                                if k in render_map_data.active_segments:
                                    order = 100 + render_map_data.active_segments.index(k)
                                else:
                                    order = 1000

                            return order

                        list_keys = list(render_map_data.segments.keys())
                        list_keys.sort(key=get_sort_key)

                        index = 0
                        for k in list_keys:
                            segment_id = int(k)
                            if segment_id in render_map_data.active_segments:
                                render_map_data.cleaning_sequence[segment_id] = index + 1
                                index += 1
                else:
                    render_map_data.cleaning_sequence = {k: v.order for k, v in render_map_data.segments.items()}

            if (
                render_map_data.history_map
                and render_map_data.segments
                and not render_map_data.zone_cleaning
                and (
                    render_map_data.task_cruise_points
                    or (
                        render_map_data.cleanup_method is not None
                        and (
                            render_map_data.cleanup_method == CleanupMethod.CLEANGENIUS
                            and not self.capability.cleangenius_mode
                            and render_map_data.version < 2
                        )
                    )
                )
            ):
                render_map_data.sequence = False

            if render_map_data.history_map:
                if not self.capability.cruising:
                    if render_map_data.active_areas and len(render_map_data.active_areas) == 1:
                        area = render_map_data.active_areas[0]
                        size = render_map_data.dimensions.grid_size * 2
                        if area.check_size(size):
                            x = area.x0 + render_map_data.dimensions.grid_size
                            y = area.y0 + render_map_data.dimensions.grid_size
                            render_map_data.task_cruise_points = {
                                1: Coordinate(
                                    x,
                                    y,
                                    False,
                                    0,
                                )
                            }

                            if render_map_data.completed == False:
                                if render_map_data.robot_position:
                                    render_map_data.completed = bool(
                                        render_map_data.robot_position.x >= x - size
                                        and render_map_data.robot_position.x <= x + size
                                        and render_map_data.robot_position.y >= y - size
                                        and render_map_data.robot_position.y <= y + size
                                    )
                                else:
                                    render_map_data.completed = True

                            render_map_data.active_areas = None

                if render_map_data.active_areas or render_map_data.active_points:
                    render_map_data.zone_cleaning = True

                if (
                    render_map_data.customized_cleaning != 1
                    or render_map_data.cleanup_method is None
                    or render_map_data.cleanup_method != CleanupMethod.CUSTOMIZED_CLEANING
                ):
                    render_map_data.cleanset = None

                if render_map_data.task_cruise_points:
                    render_map_data.active_cruise_points = render_map_data.task_cruise_points.copy()
                    render_map_data.task_cruise_points = True
                    render_map_data.active_areas = None
                    render_map_data.path = None
                    render_map_data.no_mopping_areas = None
                    render_map_data.cleanset = None
                    if render_map_data.furnitures is not None:
                        render_map_data.furnitures = {}

                if render_map_data.segments and not render_map_data.zone_cleaning:
                    for segment in render_map_data.segments.values():
                        segment.calculate_coords(render_map_data.dimensions)

                    if self.capability.cleaning_route:
                        for k, v in render_map_data.segments.items():
                            render_map_data.segments[k].custom_mopping_route = None

            if render_map_data.history_map:
                return render_map_data

            if self.status.started and not (
                self.status.zone_cleaning
                or self.status.go_to_zone
                or (render_map_data.active_areas and self.status.task_status is DreameVacuumTaskStatus.DOCKING_PAUSED)
            ):
                # Map data always contains last active areas
                render_map_data.active_areas = None

            if self.status.started and not self.status.spot_cleaning:
                # Map data always contains last active points
                render_map_data.active_points = None

            if not self.status.cruising:
                # Map data always contains last active path points
                render_map_data.active_cruise_points = None

            if not render_map_data.saved_map and not render_map_data.recovery_map:
                if (
                    render_map_data.no_mopping_areas
                    and self.status.started
                    and (self.status.sweeping or self.status.cruising)
                ):
                    for area in render_map_data.no_mopping_areas:
                        area.hidden = True

                if not self.status._capability.cruising:
                    if self.status.go_to_zone:
                        render_map_data.active_cruise_points = {
                            1: Coordinate(
                                self.status.go_to_zone.x,
                                self.status.go_to_zone.y,
                                False,
                                0,
                            )
                        }
                        render_map_data.active_areas = None
                        render_map_data.path = None

                    if render_map_data.active_areas and len(render_map_data.active_areas) == 1:
                        area = render_map_data.active_areas[0]
                        size = render_map_data.dimensions.grid_size * 2
                        if area.check_size(size):
                            if self.status.started and not self.status.go_to_zone and self.status.zone_cleaning:
                                render_map_data.active_cruise_points = {
                                    1: Coordinate(
                                        area.x0 + render_map_data.dimensions.grid_size,
                                        area.y0 + render_map_data.dimensions.grid_size,
                                        False,
                                        0,
                                    )
                                }
                            render_map_data.active_areas = None
                            render_map_data.path = None

                if not self.status.go_to_zone and (
                    (self.status.zone_cleaning and render_map_data.active_areas)
                    or (self.status.spot_cleaning and render_map_data.active_points)
                ):
                    render_map_data.zone_cleaning = True

                # App does not render pet obstacles when pet detection turned off
                # App does not render stain obstacles when stain avoidance turned off
                if render_map_data.obstacles:
                    obstacles = copy.deepcopy(render_map_data.obstacles)
                    for k, v in obstacles.items():
                        if (v.type == ObstacleType.PET and self.status.ai_pet_detection == 0) or (
                            self.capability.fluid_detection
                            and (
                                v.type == ObstacleType.LIQUID_STAIN
                                or v.type == ObstacleType.DRIED_STAIN
                                or v.type == ObstacleType.DETECTED_STAIN
                                or v.type == ObstacleType.UNCLEANABLE_STAIN
                            )
                            and not self.status.ai_fluid_detection
                        ):
                            del render_map_data.obstacles[k]

                if render_map_data.furnitures and self.status.ai_furniture_detection == 0:
                    render_map_data.furnitures = {}

                # App adds robot position to paths as last line when map data is line to robot
                if render_map_data.line_to_robot and render_map_data.path and render_map_data.robot_position:
                    render_map_data.path.append(
                        Path(
                            render_map_data.robot_position.x,
                            render_map_data.robot_position.y,
                            PathType.LINE,
                        )
                    )

                if (
                    not render_map_data.cleaning_map
                    and not render_map_data.clean_log
                    and self.status.cleaning_progress_info is not None
                ):
                    render_map_data.cleaning_progress_info = copy.deepcopy(self.status.cleaning_progress_info)

            if render_map_data.segments:
                for segment in render_map_data.segments.values():
                    segment.calculate_coords(render_map_data.dimensions)
                if not self.status.custom_order or render_map_data.saved_map or render_map_data.recovery_map:
                    render_map_data.sequence = False

                render_map_data.change_mop = self.status.auto_change_mop and (
                    self.status.customized_cleaning
                    or self.status.cleaning_mode is not DreameVacuumCleaningMode.SWEEPING
                )

                if self.capability.cleaning_route:
                    for k, v in render_map_data.segments.items():
                        render_map_data.segments[k].custom_mopping_route = None

            if render_map_data.robot_position:
                # Device currently may not be docked but map data can be old and still showing when robot is docked
                render_map_data.docked = bool(render_map_data.docked or self.status.docked)

            if (
                not self.capability.lidar_navigation
                and not render_map_data.saved_map
                and not render_map_data.recovery_map
                and render_map_data.saved_map_status == 1
                and render_map_data.docked
            ):
                # For correct scaling of vslam saved map
                render_map_data.saved_map_status = 2

            if (
                render_map_data.docked
                and render_map_data.robot_position
                and not render_map_data.saved_map
                and not render_map_data.recovery_map
            ):
                if render_map_data.charger_position == None:
                    if not self.status.multi_map:
                        render_map_data.charger_position = copy.deepcopy(render_map_data.robot_position)
                        if (
                            self.capability.robot_type != RobotType.MOPPING
                            and self.capability.robot_type != RobotType.SWEEPING_AND_MOPPING
                        ):
                            render_map_data.charger_position.a = render_map_data.robot_position.a + 180
                elif (
                    not self.status.docked
                    and not self.status.started
                    and render_map_data.robot_position.x == render_map_data.charger_position.x
                    and render_map_data.robot_position.y == render_map_data.charger_position.y
                ):
                    render_map_data.docked = False
                    render_map_data.robot_position = None

            if render_map_data.saved_map or render_map_data.recovery_map:
                render_map_data.active_areas = None
                render_map_data.active_points = None
                render_map_data.active_segments = None
                render_map_data.active_cruise_points = None
                render_map_data.path = None
                render_map_data.cleanset = None
            elif render_map_data.charger_position and render_map_data.docked and not self.status.fast_mapping:
                if not render_map_data.robot_position:
                    render_map_data.robot_position = copy.deepcopy(render_map_data.charger_position)
            return render_map_data
        return map_data

    def get_map(self, map_index: int) -> MapData | None:
        """Get stored map data by index from map manager."""
        if self._map_manager:
            if self.status.multi_map:
                return self._map_manager.get_map(map_index)
            if map_index == 1:
                return self._map_manager.selected_map
            if map_index == 0:
                return self.status.current_map

    def update_map(self) -> None:
        """Trigger a map update.
        This function is used for requesting map data when a image request has been made to renderer
        """

        self._last_change = time.time()
        if self._map_manager:
            now = time.time()
            if now - self._last_map_request > 120:
                self._last_map_request = now
                self._map_manager.set_update_interval(self._map_update_interval)
                self._map_manager.schedule_update(0.01)

    def _get_consumable_properties(self) -> list[DreameVacuumProperty]:
        properties = CONSUMABLE_PROPERTIES.copy()
        capability = self.capability
        if not capability.disable_mop_consumable:
            properties.extend([DreameVacuumProperty.MOP_PAD_LEFT, DreameVacuumProperty.MOP_PAD_TIME_LEFT])
        if not capability.disable_sensor_cleaning:
            properties.extend([DreameVacuumProperty.SENSOR_DIRTY_LEFT, DreameVacuumProperty.SENSOR_DIRTY_TIME_LEFT])
        if capability.detergent:
            properties.extend([DreameVacuumProperty.DETERGENT_LEFT, DreameVacuumProperty.DETERGENT_TIME_LEFT])
        if capability.squeegee:
            properties.extend([DreameVacuumProperty.SQUEEGEE_LEFT, DreameVacuumProperty.SQUEEGEE_TIME_LEFT])
        if capability.onboard_dirty_water_tank:
            properties.extend(
                [
                    DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_LEFT,
                    DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_TIME_LEFT,
                ]
            )
        if capability.deodorizer:
            properties.extend([DreameVacuumProperty.DEODORIZER_LEFT, DreameVacuumProperty.DEODORIZER_TIME_LEFT])
        if capability.wheel:
            properties.extend([DreameVacuumProperty.WHEEL_DIRTY_LEFT, DreameVacuumProperty.WHEEL_DIRTY_TIME_LEFT])
        if capability.scale_inhibitor:
            properties.extend(
                [DreameVacuumProperty.SCALE_INHIBITOR_LEFT, DreameVacuumProperty.SCALE_INHIBITOR_TIME_LEFT]
            )
        if capability.fluffing_roller:
            properties.extend(
                [
                    DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_LEFT,
                    DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_TIME_LEFT,
                ]
            )
        if capability.roller_mop_filter:
            properties.extend(
                [
                    DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_LEFT,
                    DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_TIME_LEFT,
                ]
            )
        if capability.water_outlet_filter:
            properties.extend(
                [
                    DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_LEFT,
                    DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_TIME_LEFT,
                ]
            )
        if capability.washboard_cleaning:
            properties.extend(
                [
                    DreameVacuumProperty.WASHBOARD_CLEANING_LEFT,
                    DreameVacuumProperty.WASHBOARD_CLEANING_TIME_LEFT,
                ]
            )
        return properties

    def update(self, force_request_properties=False) -> None:
        """Get properties from the device."""
        _LOGGER.debug("Device update: %s", self._update_interval)

        if not self.cloud_connected:
            self.connect_cloud()

        if not self.device_connected:
            self.connect_device()
            self._water_tank = False

        if not self.device_connected:
            raise DeviceException(key="device_unavailable") from None

        properties = READ_ONLY_PROPERTIES.copy()

        if self.capability.backup_map:
            properties.append(DreameVacuumProperty.MAP_BACKUP_STATUS)

        now = time.time()
        if self.status.active:
            # Only changed when robot is active
            properties.extend([DreameVacuumProperty.CLEANED_AREA, DreameVacuumProperty.CLEANING_TIME])

        if self._consumable_change:
            consumable_properties = self._get_consumable_properties()
            properties.extend(consumable_properties)

        if now - self._last_settings_request > 9.5:
            self._last_settings_request = now

            if not self._consumable_change and self.status.washing and not self.capability.disable_mop_consumable:
                properties.extend([DreameVacuumProperty.MOP_PAD_LEFT, DreameVacuumProperty.MOP_PAD_TIME_LEFT])

            properties.extend(READ_WRITE_PROPERTIES)

        if self._map_manager and not self.status.running and now - self._last_map_list_request > 60:
            properties.extend([DreameVacuumProperty.MAP_LIST, DreameVacuumProperty.RECOVERY_MAP_LIST])
            self._last_map_list_request = time.time()

        active = bool(
            self.status.active
            or self.status.started
            or self.status.paused
            or self.status.washing
            or self.status.washing_paused
            or self.status.drying
            or self.status.drying_dust_bag
            or self.status.returning
            or self.status.returning_paused
            or self.status.returning_to_wash
            or self.status.returning_to_wash_paused
            or self.status.auto_emptying
            or self.status.returning_to_empty
            or self.status.returning_to_empty_paused
            or self.status.draining
            or self.status.self_repairing
            or self.status.station_cleaning
        )
        if active:
            self._last_active = now

        if self._protocol.dreame_cloud and self.device_connected and not force_request_properties:
            forced_properties = []
            recently_active = active or (not self.status.sleeping and now - self._last_active <= 60)
            
            if (
                self.status.map_backup_status
                and self.status.map_backup_status > DreameVacuumMapBackupStatus.IDLE.value
            ):
                forced_properties.append(DreameVacuumProperty.MAP_BACKUP_STATUS)
            if (
                self.status.map_recovery_status
                and self.status.map_recovery_status > DreameVacuumMapRecoveryStatus.IDLE.value
            ):
                forced_properties.append(DreameVacuumProperty.MAP_RECOVERY_STATUS)

            if self.capability.self_wash_base and (
                recently_active or self.status.self_wash_base_status > DreameVacuumSelfWashBaseStatus.IDLE
            ):
                forced_properties.append(DreameVacuumProperty.SELF_WASH_BASE_STATUS)

            if self.capability.auto_empty_base:
                if recently_active or self.status.auto_empty_status in (
                    DreameVacuumAutoEmptyStatus.ACTIVE,
                    DreameVacuumAutoEmptyStatus.RETURNING,
                ):
                    forced_properties.extend(
                        [DreameVacuumProperty.AUTO_EMPTY_STATUS, DreameVacuumProperty.DUST_COLLECTION]
                    )
                elif self.status.dust_collection is DreameVacuumDustCollection.OVER_USE:
                    forced_properties.append(DreameVacuumProperty.DUST_COLLECTION)

            if (self.capability.dust_bag_drying or self.capability.manual_dust_bag_drying) and recently_active:
                forced_properties.append(DreameVacuumProperty.DUST_BAG_DRYING_STATUS)

            if (
                recently_active
                or (self.status.status > DreameVacuumStatus.IDLE and self.status.status)
                or (self.status.state > 0 and self.status.state)
            ):
                forced_properties.append(DreameVacuumProperty.STATUS)
                forced_properties.append(DreameVacuumProperty.STATE)
                forced_properties.append(DreameVacuumProperty.CHARGING_STATUS)

            if recently_active or self.status.task_status > DreameVacuumTaskStatus.COMPLETED:
                forced_properties.append(DreameVacuumProperty.TASK_STATUS)

            if self.capability.task_type and (recently_active or self.status.task_type > DreameVacuumTaskType.IDLE):
                forced_properties.append(DreameVacuumProperty.TASK_TYPE)

            if recently_active or self.status.has_error or self.status.has_warning or self.status.faults:
                forced_properties.extend([DreameVacuumProperty.ERROR, DreameVacuumProperty.FAULTS])

            if recently_active or self.status.cleaning_paused:
                forced_properties.append(DreameVacuumProperty.CLEANING_PAUSED)

            if recently_active or self.status.draining:
                forced_properties.append(DreameVacuumProperty.DRAINAGE_STATUS)

            if recently_active or self.capability.washboard_cleaning_status and self.status.station_cleaning:
                forced_properties.append(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS)

            if self._consumable_change:
                forced_properties.extend(consumable_properties)

            if forced_properties:
                force_request_properties = True
                properties = forced_properties

        try:
            if self._protocol.dreame_cloud and (not self.device_connected or not self.cloud_connected):
                force_request_properties = True

            if self.get_property(DreameVacuumProperty.KEEP_ALIVE) is not None and not self._water_tank:
                self._request_properties([DreameVacuumProperty.WATER_TANK])
                self._water_tank = True

            if not self._protocol.dreame_cloud or force_request_properties:
                self._request_properties(properties)
        except Exception as ex:
            raise DeviceException(ex) from None

        if self._dirty_data or self._dirty_auto_switch_data or self._dirty_ai_data:
            dirty_now = time.time()
            expired_data: dict[int, DirtyData] = {}
            expired_auto_switch: dict[str, DirtyData] = {}
            expired_ai: dict[str, DirtyData] = {}

            if self._dirty_data:
                for k, v in list(self._dirty_data.items()):
                    if dirty_now - v.update_time >= self._restore_timeout:
                        expired_data[k] = v

            if self._dirty_auto_switch_data:
                for k, v in list(self._dirty_auto_switch_data.items()):
                    if dirty_now - v.update_time >= self._restore_timeout:
                        expired_auto_switch[k] = v

            if self._dirty_ai_data:
                for k, v in list(self._dirty_ai_data.items()):
                    if dirty_now - v.update_time >= self._restore_timeout:
                        expired_ai[k] = v

            if expired_data or expired_auto_switch or expired_ai:
                properties_to_read: list[DreameVacuumProperty] = []
                for k in expired_data:
                    if k in DreameVacuumProperty._value2member_map_:
                        properties_to_read.append(DreameVacuumProperty(k))
                if expired_auto_switch:
                    properties_to_read.append(DreameVacuumProperty.AUTO_SWITCH_SETTINGS)
                if expired_ai:
                    properties_to_read.append(DreameVacuumProperty.AI_OBSTACLE_DETECTION)

                if properties_to_read:
                    try:
                        self._request_properties(properties_to_read)
                    except Exception as ex:
                        _LOGGER.debug("Failed to read dirty properties before restore: %s", ex)

                restored = False
                mopping_setting_changed = False
                for k, v in expired_data.items():
                    if self._dirty_data.get(k) is v and time.time() - v.update_time >= self._restore_timeout:
                        if v.previous_value is not None:
                            value = self.data.get(k)
                            if (value is None or v.value == value) and value != v.previous_value:
                                _LOGGER.info(
                                    "Property %s Value Restored: %s <- %s",
                                    DreameVacuumProperty(k).name,
                                    v.previous_value,
                                    value,
                                )
                                self.data[k] = v.previous_value
                                if k in self._property_update_callback:
                                    for callback in self._property_update_callback[k]:
                                        callback(value)
                                restored = True
                        del self._dirty_data[k]

                for k, v in expired_auto_switch.items():
                    if (
                        self._dirty_auto_switch_data.get(k) is v
                        and time.time() - v.update_time >= self._restore_timeout
                    ):
                        if v.previous_value is not None and self.auto_switch_data is not None:
                            value = self.auto_switch_data.get(k)
                            if (value is None or v.value == value) and value != v.previous_value:
                                _LOGGER.info(
                                    "Property %s Value Restored: %s <- %s",
                                    k,
                                    v.previous_value,
                                    value,
                                )
                                self.auto_switch_data[k] = v.previous_value
                                if (
                                    k == DreameVacuumAutoSwitchProperty.MOPPING_MODE.name
                                    or k == DreameVacuumAutoSwitchProperty.CUSTOM_MOPPING_MODE.name
                                ):
                                    mopping_setting_changed = True
                                elif k == DreameVacuumAutoSwitchProperty.CLEANGENIUS.name and self._map_manager:
                                    self._map_manager.editor.refresh_map()
                                restored = True
                        del self._dirty_auto_switch_data[k]

                for k, v in expired_ai.items():
                    if self._dirty_ai_data.get(k) is v and time.time() - v.update_time >= self._restore_timeout:
                        if v.previous_value is not None and self.ai_data is not None:
                            value = self.ai_data.get(k)
                            if (value is None or v.value == value) and value != v.previous_value:
                                _LOGGER.info(
                                    "AI Property %s Value Restored: %s <- %s",
                                    k,
                                    v.previous_value,
                                    value,
                                )
                                self.ai_data[k] = v.previous_value
                                if (
                                    k == DreameVacuumAIProperty.AI_PET_DETECTION.name
                                    or k == DreameVacuumAIProperty.AI_FLUID_DETECTION.name
                                ):
                                    self._map_property_changed(value)
                                restored = True
                        del self._dirty_ai_data[k]

                if mopping_setting_changed:
                    self._calculate_self_clean_area_limits()

                if restored:
                    self._last_settings_request = 0
                    self._property_changed(False)
                    self.schedule_update(1, True)

        if self._consumable_change:
            self._consumable_change = False

        if self._map_manager:
            if (
                not self.status.started
                and not self.status.running
                and self._last_map_change_time is not None
                and now - self._last_map_change_time > 120
            ):
                self._last_map_change_time = None
                self._map_manager.request_next_map_list()
                self._map_manager.request_next_recovery_map_list()
            self._map_manager.set_update_interval(self._map_update_interval)
            self._map_manager.set_device_running(self.status.running, self.status.docked and not self.status.started)

        # Reset drainage status after 10 minutes
        if self._draining_complete_time is not None and now - self._draining_complete_time > 600:
            self._draining_complete_time = None
            if self.status.draining_complete:
                self.set_property(DreameVacuumProperty.DRAINAGE_STATUS, 0)

        if self.cloud_connected:
            self._request_cleaning_history()

    def call_stream_audio_action(self, property: DreameVacuumProperty, parameters=None):
        return self.call_stream_action(DreameVacuumAction.STREAM_AUDIO, property, parameters)

    def call_stream_video_action(self, property: DreameVacuumProperty, parameters=None):
        return self.call_stream_action(DreameVacuumAction.STREAM_VIDEO, property, parameters)

    def call_stream_property_action(self, property: DreameVacuumProperty, parameters=None):
        return self.call_stream_action(DreameVacuumAction.STREAM_PROPERTY, property, parameters)

    def call_stream_action(
        self,
        action: DreameVacuumAction,
        property: DreameVacuumProperty,
        parameters=None,
    ):
        params = {"session": self.status.stream_session}
        if parameters:
            params.update(parameters)
        return self.call_action(
            action,
            [
                {
                    "piid": PIID(property),
                    "value": str(json.dumps(params, separators=(",", ":"))).replace(" ", ""),
                }
            ],
        )

    def call_shortcut_action(self, command: str, parameters=None):
        if parameters is None:
            parameters = {}
        return self.call_action(
            DreameVacuumAction.SHORTCUTS,
            [
                {
                    "piid": PIID(DreameVacuumProperty.CLEANING_PROPERTIES),
                    "value": str(
                        json.dumps(
                            {"cmd": command, "params": parameters},
                            separators=(",", ":"),
                        )
                    ).replace(" ", ""),
                }
            ],
        )

    def call_shortcut_action_async(self, callback, command: str, parameters=None):
        if parameters is None:
            parameters = {}
        mapping = self.action_mapping[DreameVacuumAction.SHORTCUTS]
        return self._protocol.action_async(
            callback,
            mapping["siid"],
            mapping["aiid"],
            [
                {
                    "piid": PIID(DreameVacuumProperty.CLEANING_PROPERTIES),
                    "value": str(
                        json.dumps(
                            {"cmd": command, "params": parameters},
                            separators=(",", ":"),
                        )
                    ).replace(" ", ""),
                }
            ],
        )

    def call_action(self, action: DreameVacuumAction, parameters: dict[str, Any] = None) -> dict[str, Any] | None:
        """Call an action."""
        if action not in self.action_mapping:
            raise InvalidActionException(key="unknown_action", action=action)

        mapping = self.action_mapping[action]
        if "siid" not in mapping or "aiid" not in mapping:
            raise InvalidActionException(key="unknown_action", action=action)

        if self.status.draining_complete:
            self.set_property(DreameVacuumProperty.DRAINAGE_STATUS, 0)

        map_action = bool(action is DreameVacuumAction.REQUEST_MAP or action is DreameVacuumAction.UPDATE_MAP_DATA)

        if not map_action:
            self.schedule_update(10, True)

        cleaning_action = bool(
            action
            in [
                DreameVacuumAction.START,
                DreameVacuumAction.START_CUSTOM,
                DreameVacuumAction.PAUSE,
                DreameVacuumAction.STOP,
                DreameVacuumAction.CHARGE,
            ]
        )

        if not cleaning_action:
            available_fn = ACTION_AVAILABILITY.get(action.name)
            if available_fn and not available_fn(self):
                raise UnavailableException(action=action.name.lower())
        elif self._map_select_time:
            elapsed = time.time() - self._map_select_time
            self._map_select_time = None
            if elapsed < 5:
                time.sleep(5 - elapsed)

        # Reset consumable on memory
        properties = None
        if action is DreameVacuumAction.RESET_MAIN_BRUSH:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.MAIN_BRUSH_LEFT, DreameVacuumProperty.MAIN_BRUSH_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.MAIN_BRUSH_LEFT, 100)
            self._update_property(DreameVacuumProperty.MAIN_BRUSH_TIME_LEFT, 300)
        elif action is DreameVacuumAction.RESET_SIDE_BRUSH:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.SIDE_BRUSH_LEFT, DreameVacuumProperty.SIDE_BRUSH_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.SIDE_BRUSH_LEFT, 100)
            self._update_property(DreameVacuumProperty.SIDE_BRUSH_TIME_LEFT, 200)
        elif action is DreameVacuumAction.RESET_FILTER:
            self._consumable_change = True
            properties = self.get_properties([DreameVacuumProperty.FILTER_LEFT, DreameVacuumProperty.FILTER_TIME_LEFT])
            self._update_property(DreameVacuumProperty.FILTER_LEFT, 100)
            self._update_property(DreameVacuumProperty.FILTER_TIME_LEFT, 150)
        elif action is DreameVacuumAction.RESET_SENSOR:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.SENSOR_DIRTY_LEFT, DreameVacuumProperty.SENSOR_DIRTY_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.SENSOR_DIRTY_LEFT, 100)
            self._update_property(DreameVacuumProperty.SENSOR_DIRTY_TIME_LEFT, 30)
        elif action is DreameVacuumAction.RESET_TANK_FILTER:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.TANK_FILTER_LEFT, DreameVacuumProperty.TANK_FILTER_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.TANK_FILTER_LEFT, 100)
            self._update_property(DreameVacuumProperty.TANK_FILTER_TIME_LEFT, 30)
        elif action is DreameVacuumAction.RESET_MOP_PAD:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.MOP_PAD_LEFT, DreameVacuumProperty.MOP_PAD_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.MOP_PAD_LEFT, 100)
            self._update_property(DreameVacuumProperty.MOP_PAD_TIME_LEFT, 80)
        elif action is DreameVacuumAction.RESET_SILVER_ION:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.SILVER_ION_LEFT, DreameVacuumProperty.SILVER_ION_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.SILVER_ION_LEFT, 100)
            self._update_property(DreameVacuumProperty.SILVER_ION_TIME_LEFT, 365)
        elif action is DreameVacuumAction.RESET_DETERGENT:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.DETERGENT_LEFT, DreameVacuumProperty.DETERGENT_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.DETERGENT_LEFT, 100)
            self._update_property(DreameVacuumProperty.DETERGENT_TIME_LEFT, 18)
        elif action is DreameVacuumAction.RESET_SQUEEGEE:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.SQUEEGEE_LEFT, DreameVacuumProperty.SQUEEGEE_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.SQUEEGEE_LEFT, 100)
            self._update_property(DreameVacuumProperty.SQUEEGEE_TIME_LEFT, 100)
        elif action is DreameVacuumAction.RESET_ONBOARD_DIRTY_WATER_TANK:
            self._consumable_change = True
            properties = self.get_properties(
                [
                    DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_LEFT,
                    DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_TIME_LEFT,
                ]
            )
            self._update_property(DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_LEFT, 100)
            self._update_property(DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_TIME_LEFT, 30)
        elif action is DreameVacuumAction.RESET_DIRTY_WATER_CHANNEL:
            self._consumable_change = True
            properties = self.get_properties(
                [
                    DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_LEFT,
                    DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_TIME_LEFT,
                ]
            )
            self._update_property(DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_LEFT, 100)
            self._update_property(DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_TIME_LEFT, 100)
        elif action is DreameVacuumAction.RESET_DEODORIZER:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.DEODORIZER_LEFT, DreameVacuumProperty.DEODORIZER_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.DEODORIZER_LEFT, 100)
            self._update_property(DreameVacuumProperty.DEODORIZER_TIME_LEFT, 180)
        elif action is DreameVacuumAction.RESET_WHEEL:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.WHEEL_DIRTY_LEFT, DreameVacuumProperty.WHEEL_DIRTY_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.WHEEL_DIRTY_LEFT, 100)
            self._update_property(DreameVacuumProperty.WHEEL_DIRTY_TIME_LEFT, 30)
        elif action is DreameVacuumAction.RESET_SCALE_INHIBITOR:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.SCALE_INHIBITOR_LEFT, DreameVacuumProperty.SCALE_INHIBITOR_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.SCALE_INHIBITOR_LEFT, 100)
            self._update_property(DreameVacuumProperty.SCALE_INHIBITOR_TIME_LEFT, 1095)
        elif action is DreameVacuumAction.RESET_FLUFFING_ROLLER:
            self._consumable_change = True
            properties = self.get_properties(
                [DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_LEFT, DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_TIME_LEFT]
            )
            self._update_property(DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_LEFT, 100)
            self._update_property(DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_TIME_LEFT, 30)
        elif action is DreameVacuumAction.RESET_ROLLER_MOP_FILTER:
            self._consumable_change = True
            properties = self.get_properties(
                [
                    DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_LEFT,
                    DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_TIME_LEFT,
                ]
            )
            self._update_property(DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_LEFT, 100)
            self._update_property(DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_TIME_LEFT, 100)
        elif action is DreameVacuumAction.RESET_WATER_OUTLET_FILTER:
            self._consumable_change = True
            properties = self.get_properties(
                [
                    DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_LEFT,
                    DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_TIME_LEFT,
                ]
            )
            self._update_property(DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_LEFT, 100)
            self._update_property(DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_TIME_LEFT, 30)
        elif action is DreameVacuumAction.RESET_WASHBOARD_CLEANING:
            self._consumable_change = True
            properties = self.get_properties(
                [
                    DreameVacuumProperty.WASHBOARD_CLEANING_LEFT,
                    DreameVacuumProperty.WASHBOARD_CLEANING_TIME_LEFT,
                ]
            )
            self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_LEFT, 100)
            self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_TIME_LEFT, 30)
        elif action is DreameVacuumAction.START_AUTO_EMPTY:
            properties = self.get_properties([DreameVacuumProperty.AUTO_EMPTY_STATUS, DreameVacuumProperty.STATE])
            if self.status.docked:
                self._update_property(
                    DreameVacuumProperty.AUTO_EMPTY_STATUS,
                    DreameVacuumAutoEmptyStatus.ACTIVE.value,
                )
            else:
                self._update_property(
                    DreameVacuumProperty.STATE,
                    DreameVacuumState.RETURNING_AUTO_EMPTY.value,
                )

        # Update listeners
        if cleaning_action or self._consumable_change:
            self._property_changed(False)

        try:
            result = self._protocol.action(mapping["siid"], mapping["aiid"], parameters)
        except Exception as ex:
            _LOGGER.error("Send action failed %s: %s", action.name, ex)
            if properties:
                self._update_properties(properties)
            self.schedule_update(1, True)
            if self._map_manager and (action is DreameVacuumAction.START or action is DreameVacuumAction.START_CUSTOM):
                self._map_manager.request_next_map(True, 1)
            return

        # Schedule update for retrieving new properties after action sent
        self.schedule_update(6, bool(not map_action and self._protocol.dreame_cloud))
        if result and isinstance(result, list):
            result = result[0]
        if result and result.get("code") == 0:
            _LOGGER.info("Send action %s %s", action.name, parameters)
            self._last_change = time.time()
            if not map_action:
                self._last_settings_request = 0
        else:
            _LOGGER.error("Send action failed %s (%s): %s", action.name, parameters, result)
            if properties:
                self._update_properties(properties)
            self.schedule_update(1, True)
            if self._map_manager and (action is DreameVacuumAction.START or action is DreameVacuumAction.START_CUSTOM):
                self._map_manager.request_next_map(True, 1)
            return

        return result

    def send_command(self, command: str, parameters: dict[str, Any] = None) -> dict[str, Any] | None:
        """Send a raw command to the device. This is mostly useful when trying out
        commands which are not implemented by a given device instance. (Not likely)"""

        if (
            command == "" or command in INVALID_COMMANDS
        ):  ## Commands for other vacuums are unanswered by the device, so they are rejected to prevent timeouts.
            raise InvalidActionException(key="invalid_action", action=command)

        self.schedule_update(10, True)
        response = self._protocol.send(command, parameters, 3)
        if response:
            _LOGGER.info("Send command response: %s", response)
        self.schedule_update(2, True)

    def set_volume(self, volume: int) -> bool:
        """Set volume."""
        result = self.set_property(DreameVacuumProperty.VOLUME, volume)
        if result:
            self.call_action(DreameVacuumAction.PLAY_SOUND)
        return result

    def set_suction_level(self, suction_level: int) -> bool:
        """Set suction level."""
        if self.status.cruising:
            raise UnavailableException(key="unavailable_while_cruising")

        if self.status.started and (
            self.status.customized_cleaning and not (self.status.zone_cleaning or self.status.spot_cleaning)
        ):
            raise UnavailableException(key="unavailable_with_customized_cleaning")
        return self._update_suction_level(suction_level)

    def set_cleaning_mode(self, cleaning_mode: int) -> bool:
        """Set cleaning mode."""
        if self.status.cleaning_mode is None:
            raise NotSupportedException(feature="cleaning_mode")

        if self.status.cruising:
            raise UnavailableException(key="unavailable_while_cruising")

        if self.status.draining:
            raise UnavailableException(key="unavailable_while_draining")

        if self.status.scheduled_clean or self.status.shortcut_task:
            raise UnavailableException(key="unavailable_with_scheduled_task")

        if (
            self.status.started
            and self.capability.custom_cleaning_mode
            and (self.status.customized_cleaning and not (self.status.zone_cleaning or self.status.spot_cleaning))
        ):
            raise UnavailableException(key="unavailable_with_customized_cleaning")

        cleaning_mode = int(cleaning_mode)
        if cleaning_mode == DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING.value and (
            not self.capability.mopping_after_sweeping
            or (
                self.status.started
                and self.status.cleaning_mode is not DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
            )
        ):
            raise UnavailableException(action="mopping_after_sweeping")

        if not self.status.auto_mount_mop or not self.status.mop_in_station:
            if cleaning_mode == DreameVacuumCleaningMode.SWEEPING.value:
                if (
                    self.status.water_tank_or_mop_installed
                    and not self.capability.mop_pad_lifting
                    and not self.capability.sweep_with_mop
                ):
                    if self.capability.self_wash_base:
                        raise UnavailableException(action="sweeping")
                    else:
                        raise UnavailableException(action="sweeping")
            elif not self.status.water_tank_or_mop_installed:
                if self.capability.self_wash_base:
                    raise UnavailableException(action="mopping")
                else:
                    raise UnavailableException(action="mopping")

        if self.status.started and not PROPERTY_AVAILABILITY[DreameVacuumProperty.CLEANING_MODE.name](self):
            raise UnavailableException(action="cleaning_mode")

        return self._update_cleaning_mode(cleaning_mode)

    def set_self_clean_area(self, self_clean_area: int) -> bool:
        """Set self clean area."""
        if self.capability.self_wash_base and (
            not self.capability.self_clean_frequency
            or not (self.status.self_clean_by_time or self.status.self_clean_intelligent)
        ):
            return self.set_self_clean_value(self_clean_area)

    def set_self_clean_time(self, self_clean_time: int) -> bool:
        """Set self clean time."""
        if self.capability.self_wash_base and self.capability.self_clean_frequency and self.status.self_clean_by_time:
            return self.set_self_clean_value(self_clean_time)

    def set_self_clean_value(self, self_clean_value: int) -> bool:
        """Set self clean value."""
        if self.capability.self_wash_base:
            current_self_clean_value = self.status.self_clean_value
            if self._update_self_clean_value(self_clean_value):
                if self_clean_value and self_clean_value != current_self_clean_value:
                    if self.status.self_clean_by_time:
                        self.status.previous_self_clean_time = self_clean_value
                    else:
                        self.status.previous_self_clean_area = self_clean_value
                return True
        return False

    def set_mop_clean_frequency(self, mop_clean_frequency: int) -> bool:
        """Set mop clean frequency."""
        if self.capability.self_wash_base and self.capability.mop_clean_frequency:
            return self.set_self_clean_value(mop_clean_frequency)

    def set_mop_pad_humidity(self, mop_pad_humidity: int) -> bool:
        """Set mop pad humidity."""
        if self.capability.self_wash_base:
            if self.status.cruising:
                raise UnavailableException(key="unavailable_while_cruising")

            if self.status.started and (
                self.status.customized_cleaning and not (self.status.zone_cleaning or self.status.spot_cleaning)
            ):
                raise UnavailableException(key="unavailable_with_customized_cleaning")
            return self._update_water_level(mop_pad_humidity)
        return False

    def set_water_volume(self, water_volume: int) -> bool:
        """Set water volume."""
        if not self.capability.self_wash_base:
            if self.status.cruising:
                raise UnavailableException(key="unavailable_while_cruising")

            if self.status.started and (
                self.status.customized_cleaning and not (self.status.zone_cleaning or self.status.spot_cleaning)
            ):
                raise UnavailableException(key="unavailable_with_customized_cleaning")

            return self._update_water_level(water_volume)
        return False

    def set_wetness_level(self, wetness_level: int) -> bool:
        """Set wetness level."""
        if self.capability.wetness:
            if self.status.started and (
                self.status.customized_cleaning and not (self.status.zone_cleaning or self.status.spot_cleaning)
            ):
                raise UnavailableException(key="unavailable_with_customized_cleaning")

            if self.capability.self_wash_base and self.capability.wetness_level:
                if (
                    wetness_level > 26
                    and self.status.self_clean_value > 20
                    and (
                        not self.capability.self_clean_frequency
                        or (
                            self.status.self_clean_frequency == DreameVacuumSelfCleanFrequency.BY_TIME
                            or self.status.self_clean_frequency == DreameVacuumSelfCleanFrequency.BY_ROOM
                        )
                    )
                ):
                    self.set_self_clean_value(20)

            return self.set_property(
                (
                    DreameVacuumProperty.ONBOARD_WETNESS_LEVEL
                    if self.capability.onboard_wetness_level
                    else DreameVacuumProperty.WETNESS_LEVEL
                ),
                int(wetness_level),
            )
        return False

    def set_dnd_tasks(self, enabled: bool, dnd_start: str, dnd_end: str) -> bool:
        """Set do not disturb tasks"""
        if dnd_start is None or dnd_start == "":
            dnd_start = "22:00"

        if dnd_end is None or dnd_end == "":
            dnd_end = "08:00"

        time_pattern = re.compile("([0-1][0-9]|2[0-3]):[0-5][0-9]$")
        if not re.match(time_pattern, dnd_start):
            raise InvalidActionException(key="invalid_value", parameter="dnd_start", value=dnd_start)
        if not re.match(time_pattern, dnd_end):
            raise InvalidActionException(key="invalid_value", parameter="dnd_end", value=dnd_end)
        if dnd_start == dnd_end:
            raise InvalidActionException(key="invalid_value", parameter="dnd_time", value=f"{dnd_start} == {dnd_end}")

        if self.status.dnd_tasks is None:
            self.status.dnd_tasks = []

        if len(self.status.dnd_tasks) == 0:
            self.status.dnd_tasks.append(DNDTask(1, enabled, dnd_start, dnd_end, 127, 0))
        else:
            self.status.dnd_tasks[0].enabled = enabled
            self.status.dnd_tasks[0].start = dnd_start
            self.status.dnd_tasks[0].end = dnd_end

        return self.set_property(
            DreameVacuumProperty.DND_TASK,
            str(
                json.dumps(
                    [
                        {
                            "id": task.id,
                            "en": task.enabled,
                            "st": task.start,
                            "et": task.end,
                            "wk": task.repeats,
                            "ss": task.ss,
                        }
                        for task in self.status.dnd_tasks
                    ],
                    separators=(",", ":"),
                )
            ).replace(" ", ""),
        )

    def set_dnd(self, enabled: bool) -> bool:
        """Set do not disturb function"""
        return (
            self.set_property(DreameVacuumProperty.DND, bool(enabled))
            if not self.capability.dnd_task
            else self.set_dnd_tasks(bool(enabled), self.status.dnd_start, self.status.dnd_end)
        )

    def set_dnd_start(self, dnd_start: str) -> bool:
        """Set do not disturb function"""
        return (
            self.set_property(DreameVacuumProperty.DND_START, dnd_start)
            if not self.capability.dnd_task
            else self.set_dnd_tasks(self.status.dnd, str(dnd_start), self.status.dnd_end)
        )

    def set_dnd_end(self, dnd_end: str) -> bool:
        """Set do not disturb function"""
        if not self.capability.dnd_task:
            return self.set_property(DreameVacuumProperty.DND_END, dnd_end)
        return self.set_dnd_tasks(self.status.dnd, self.status.dnd_start, str(dnd_end))

    def set_off_peak_charging_config(self, enabled: bool, start: str, end: str) -> bool:
        """Set of peak charging config"""
        if start is None or start == "":
            start = "22:00"

        if end is None or end == "":
            end = "08:00"

        time_pattern = re.compile("([0-1][0-9]|2[0-3]):[0-5][0-9]$")
        if not re.match(time_pattern, start):
            raise InvalidActionException(key="invalid_value", parameter="start_time", value=start)
        if not re.match(time_pattern, end):
            raise InvalidActionException(key="invalid_value", parameter="end_time", value=end)
        if start == end:
            raise InvalidActionException(key="invalid_value", parameter="time", value=f"{start} == {end}")

        self.status.off_peak_charging_config = {
            "enable": enabled,
            "startTime": start,
            "endTime": end,
        }
        return self.set_property(
            DreameVacuumProperty.OFF_PEAK_CHARGING,
            str(json.dumps(self.status.off_peak_charging_config, separators=(",", ":"))).replace(" ", ""),
        )

    def set_off_peak_charging(self, enabled: bool) -> bool:
        """Set off peak charging function"""
        return self.set_off_peak_charging_config(
            bool(enabled),
            self.status.off_peak_charging_start,
            self.status.off_peak_charging_end,
        )

    def set_off_peak_charging_start(self, off_peak_charging_start: str) -> bool:
        """Set off peak charging function"""
        return self.set_off_peak_charging_config(
            self.status.off_peak_charging,
            str(off_peak_charging_start),
            self.status.off_peak_charging_end,
        )

    def set_off_peak_charging_end(self, off_peak_charging_end: str) -> bool:
        """Set off peak charging function"""
        return self.set_off_peak_charging_config(
            self.status.off_peak_charging,
            self.status.off_peak_charging_start,
            str(off_peak_charging_end),
        )

    def set_voice_assistant_language(self, voice_assistant_language: str) -> bool:
        if (
            self.get_property(DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE) is None
            or voice_assistant_language is None
            or len(voice_assistant_language) < 2
            or voice_assistant_language.upper() not in DreameVacuumVoiceAssistantLanguage.__members__
        ):
            raise InvalidActionException(
                key="invalid_value", parameter="voice_assistant_language", value=voice_assistant_language
            )
        return self.set_property(
            DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE,
            DreameVacuumVoiceAssistantLanguage[voice_assistant_language.upper()],
        )

    def set_washing_mode(self, washing_mode: int) -> bool:
        if self.capability.smart_mop_washing:
            properties = {}
            if washing_mode < 3:
                if self.status.ultra_clean_mode:
                    self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.ULTRA_CLEAN_MODE, 0, False)
                if washing_mode != self.status.mop_wash_level.value:
                    properties[DreameVacuumProperty.MOP_WASH_LEVEL] = washing_mode
            elif self.capability.ultra_clean_mode:
                self.set_auto_switch_property(
                    DreameVacuumAutoSwitchProperty.ULTRA_CLEAN_MODE,
                    1 if self.status.auto_water_refilling_enabled else 0,
                    False,
                )

            if self.status.smart_mop_washing:
                properties[DreameVacuumProperty.SMART_MOP_WASHING] = 0

            self.set_properties(properties)

    def set_mop_wash_level(self, mop_wash_level: int) -> bool:
        if not self.capability.smart_mop_washing:
            if self.capability.ultra_clean_mode and (
                self.status.ultra_clean_mode or not self.status.auto_water_refilling_enabled
            ):
                self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.ULTRA_CLEAN_MODE, 0, False)
            self.set_property(DreameVacuumProperty.MOP_WASH_LEVEL, mop_wash_level)

    def set_drying_time(self, drying_time: int) -> bool:
        properties = {DreameVacuumProperty.DRYING_TIME: drying_time}
        if self.capability.silent_drying and self.status.silent_drying:
            properties[DreameVacuumProperty.SILENT_DRYING] = 0
        self.set_properties(properties)

    def set_obstacle_crossing(self, value: int) -> bool:
        if (
            self.capability.clearance_leg_obstacle_crossing
            and self.get_property(DreameVacuumProperty.CLEARANCE_LEG_OBSTACLE_CROSSING) == 0
        ):
            return self.set_properties(
                {
                    DreameVacuumProperty.CLEARANCE_LEG_OBSTACLE_CROSSING: 1,
                    DreameVacuumProperty.OBSTACLE_CROSSING: value,
                }
            )
        return self.set_property(DreameVacuumProperty.OBSTACLE_CROSSING, value)

    def set_stain_recognition(self, value: int) -> bool:
        bit = DreameVacuumAIProperty.AI_FLUID_DETECTION.value
        ai_value = self.get_property(DreameVacuumProperty.AI_OBSTACLE_DETECTION)
        if value > 0:
            ai_value |= bit
        else:
            ai_value &= -(bit + 1)
            if self.capability.active_light_enhanced_detection and not (
                ai_value & DreameVacuumAIProperty.LARGE_PARTICLES_BOOST.value
            ):
                ai_value &= -(DreameVacuumAIProperty.ACTIVE_LIGHT_ENHANCED_DETECTION.value + 1)
        return self.set_properties(
            {
                DreameVacuumProperty.AI_OBSTACLE_DETECTION: ai_value,
                DreameVacuumProperty.STAIN_RECOGNITION: max(value - 1, 0),
            }
        )

    def set_large_particles_boost(self, value: int) -> bool:
        bit = DreameVacuumAIProperty.LARGE_PARTICLES_BOOST.value
        ai_value = self.get_property(DreameVacuumProperty.AI_OBSTACLE_DETECTION)
        if value:
            ai_value |= bit
        else:
            ai_value &= -(bit + 1)
            if self.capability.active_light_enhanced_detection and not (
                ai_value & DreameVacuumAIProperty.AI_FLUID_DETECTION.value
            ):
                ai_value &= -(DreameVacuumAIProperty.ACTIVE_LIGHT_ENHANCED_DETECTION.value + 1)
        return self.set_properties({DreameVacuumProperty.AI_OBSTACLE_DETECTION: ai_value})

    def set_lower_hatch_control(self, value: int) -> bool:
        return self.set_property(DreameVacuumProperty.LOWER_HATCH_CONTROL, 1 if value == 1 else 2)

    def delete_scheduled_task(self, schedule_id) -> dict[str, Any] | None:
        """Delete a scheduled task."""
        found = False
        for schedule in self.status.schedule:
            if str(schedule.id) == str(schedule_id):
                found = True
                break

        if not found:
            raise NotFoundException(item="schedule", id=schedule_id)

        schedule_list = self.get_property(DreameVacuumProperty.SCHEDULE)
        if schedule_list and schedule_list != "":
            tasks = schedule_list.split(";")
            schedule = ""
            for task in tasks:
                props = task.split("-")
                if props[0] != str(schedule_id):
                    if len(schedule) > 1:
                        schedule = f"{schedule};"
                    schedule = f"{schedule}{task}"
            self._update_property(DreameVacuumProperty.SCHEDULE, schedule)

        response = self.call_action(
            DreameVacuumAction.DELETE_SCHEDULED_TASK,
            [
                {
                    "piid": PIID(DreameVacuumProperty.SCHEDULE_ID, self.property_mapping),
                    "value": schedule_id,
                }
            ],
        )
        self.schedule_update(3, True)
        if not response or response.get("code") != 0:
            self._update_property(DreameVacuumProperty.SCHEDULE, schedule_list, False)
            raise CommandFailedException()

        return response

    def delete_dnd_task(self, dnd_id) -> dict[str, Any] | None:
        """Delete a dnd task."""
        found = False
        for dnd in self.status.dnd_tasks:
            if str(dnd.id) == str(dnd_id):
                found = True
                break

        if not found:
            raise NotFoundException(item="dnd_task", id=dnd_id)

        dnd_list = self.get_property(DreameVacuumProperty.DND_TASK)
        if dnd_list and dnd_list != "":
            self._update_property(
                DreameVacuumProperty.DND_TASK,
                str(
                    json.dumps(
                        [task for task in json.loads(dnd_list) if str(task.get("id")) != str(dnd_id)],
                        separators=(",", ":"),
                    )
                ).replace(" ", ""),
            )

        response = self.call_action(
            DreameVacuumAction.DELETE_DND_TASK,
            [
                {
                    "piid": PIID(DreameVacuumProperty.DND_TASK, self.property_mapping),
                    "value": dnd_id,
                }
            ],
        )
        self.schedule_update(3, True)
        if not response or response.get("code") != 0:
            self._update_property(DreameVacuumProperty.DND_TASK, dnd_list, False)
            raise CommandFailedException()
        return response

    def locate(self) -> dict[str, Any] | None:
        """Locate the vacuum cleaner."""
        response = self.call_action(DreameVacuumAction.LOCATE)
        if not response or response.get("code") != 0:
            raise CommandFailedException()
        return response

    def start(self) -> dict[str, Any] | None:
        """Start or resume the cleaning task."""
        properties = self.get_status_properties()
        if self.status.fast_mapping_paused:
            self._update_status(DreameVacuumTaskStatus.FAST_MAPPING, DreameVacuumStatus.FAST_MAPPING)
            self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.BUILDING)
            response = self.start_custom(DreameVacuumStatus.FAST_MAPPING.value)
            if not response or response.get("code") != 0:
                self._update_properties(properties)
                raise CommandFailedException()
            return response

        if self.status.washing_paused or self.status.returning_to_wash_paused:
            return self.start_washing()

        if self.status.returning_paused or self.status.returning_to_empty_paused:
            return self.return_to_base()

        if self.capability.cruising:
            if self.status.cruising_paused:
                response = self.start_custom(self.status.status.value)
                if not response or response.get("code") != 0:
                    self._update_properties(properties)
                    raise CommandFailedException()
                return response
        elif not self.status.paused:
            self._restore_go_to_zone()

        if not self.status.started:
            if self.status.draining or self.status.self_repairing:
                raise UnavailableException(key="unavailable_while_draining")

            if self.status.state is DreameVacuumState.CHANGING_MOP:
                raise UnavailableException(key="unavailable_while_changing_mop")

            if self.status.task_status is DreameVacuumTaskStatus.STATION_CLEANING:
                raise UnavailableException(key="unavailable_while_self_wash")

            if self.status.battery_level <= self.capability.min_battery:
                raise InvalidActionException(key="low_battery")

        self.schedule_update(10, True)

        current_map = copy.deepcopy(self.status.current_map)
        if current_map and not self.status.started:
            self._map_manager.editor.clear_path()

        if not self.status.started:
            self._update_status(DreameVacuumTaskStatus.AUTO_CLEANING, DreameVacuumStatus.CLEANING)
            self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
            self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
            if self.capability.cleaning_progress:
                self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)
        elif self.status.paused and not self.status.cruising:
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.CLEANING.value)

            if self.status.task_status is not DreameVacuumTaskStatus.COMPLETED:
                if self.capability.new_state and self.status.shortcut_task:
                    self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.SHORTCUT)
                elif not self.status.scheduled_clean:
                    new_state = DreameVacuumState.SWEEPING
                    if self.status.cleaning_mode is DreameVacuumCleaningMode.MOPPING:
                        new_state = DreameVacuumState.MOPPING
                    elif self.status.cleaning_mode is DreameVacuumCleaningMode.SWEEPING_AND_MOPPING:
                        new_state = DreameVacuumState.SWEEPING_AND_MOPPING
                    self._update_property(DreameVacuumProperty.STATE, new_state.value)

        status_map = {
            DreameVacuumTaskStatus.AUTO_CLEANING_PAUSED: DreameVacuumTaskStatus.AUTO_CLEANING.value,
            DreameVacuumTaskStatus.ZONE_CLEANING_PAUSED: DreameVacuumTaskStatus.ZONE_CLEANING.value,
            DreameVacuumTaskStatus.SEGMENT_CLEANING_PAUSED: DreameVacuumTaskStatus.SEGMENT_CLEANING.value,
            DreameVacuumTaskStatus.SPOT_CLEANING_PAUSED: DreameVacuumTaskStatus.SPOT_CLEANING.value,
            DreameVacuumTaskStatus.MAP_CLEANING_PAUSED: DreameVacuumTaskStatus.AUTO_CLEANING.value,
            DreameVacuumTaskStatus.DOCKING_PAUSED: DreameVacuumTaskStatus.COMPLETED.value,
            DreameVacuumTaskStatus.MOPPING_PAUSED: DreameVacuumTaskStatus.AUTO_CLEANING.value,
            DreameVacuumTaskStatus.SEGMENT_MOPPING_PAUSED: DreameVacuumTaskStatus.SEGMENT_CLEANING.value,
            DreameVacuumTaskStatus.ZONE_MOPPING_PAUSED: DreameVacuumTaskStatus.ZONE_CLEANING.value,
            DreameVacuumTaskStatus.AUTO_MOPPING_PAUSED: DreameVacuumTaskStatus.AUTO_CLEANING.value,
            DreameVacuumTaskStatus.AUTO_DOCKING_PAUSED: DreameVacuumTaskStatus.COMPLETED.value,
            DreameVacuumTaskStatus.SEGMENT_DOCKING_PAUSED: DreameVacuumTaskStatus.SEGMENT_CLEANING.value,
            DreameVacuumTaskStatus.ZONE_DOCKING_PAUSED: DreameVacuumTaskStatus.ZONE_CLEANING.value,
            DreameVacuumTaskStatus.CRUISING_PATH_PAUSED: DreameVacuumTaskStatus.CRUISING_PATH.value,
            DreameVacuumTaskStatus.CRUISING_POINT_PAUSED: DreameVacuumTaskStatus.CRUISING_POINT.value,
            DreameVacuumTaskStatus.SUMMON_CLEAN_PAUSED: DreameVacuumTaskStatus.COMPLETED.value,
            DreameVacuumTaskStatus.AUTO_CLEANING_WASHING_PAUSED: DreameVacuumTaskStatus.AUTO_CLEANING.value,
            DreameVacuumTaskStatus.AREA_CLEANING_WASHING_PAUSED: DreameVacuumTaskStatus.SEGMENT_CLEANING.value,
            DreameVacuumTaskStatus.CUSTOM_CLEANING_WASHING_PAUSED: DreameVacuumTaskStatus.AUTO_CLEANING.value,
            DreameVacuumTaskStatus.PICKING_UP_ITEM_PAUSED: DreameVacuumTaskStatus.PICKING_UP_ITEM.value,
            DreameVacuumTaskStatus.REMOTE_PICKUP_PAUSED: DreameVacuumTaskStatus.REMOTE_PICKUP_IN_PROGRESS.value,
            DreameVacuumTaskStatus.PLACING_ITEM_PAUSED: DreameVacuumTaskStatus.PLACING_ITEM.value,
        }
        task_status = self.status.task_status
        if task_status in status_map:
            self._update_property(DreameVacuumProperty.TASK_STATUS, status_map[task_status])

        if self.capability.task_type:
            status_map = {
                DreameVacuumTaskType.STANDARD_PAUSED: DreameVacuumTaskType.STANDARD.value,
                DreameVacuumTaskType.CUSTOM_PAUSED: DreameVacuumTaskType.CUSTOM.value,
                DreameVacuumTaskType.SHORTCUT_PAUSED: DreameVacuumTaskType.SHORTCUT.value,
                DreameVacuumTaskType.SCHEDULED_PAUSED: DreameVacuumTaskType.SCHEDULED.value,
                DreameVacuumTaskType.SMART_PAUSED: DreameVacuumTaskType.SMART.value,
                DreameVacuumTaskType.PARTIAL_PAUSED: DreameVacuumTaskType.PARTIAL.value,
                DreameVacuumTaskType.SUMMON_PAUSED: DreameVacuumTaskType.SUMMON.value,
                DreameVacuumTaskType.WATER_STAIN_PAUSED: DreameVacuumTaskType.WATER_STAIN.value,
            }
            task_type = self.status.task_type
            if task_type in status_map:
                self._update_property(DreameVacuumProperty.TASK_TYPE, status_map[task_type])

        response = self.call_action(DreameVacuumAction.START)
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def start_custom(self, status, parameters: dict[str, Any] = None) -> dict[str, Any] | None:
        """Start custom cleaning task."""
        if not self.capability.cruising and status != DreameVacuumStatus.ZONE_CLEANING.value:
            self._restore_go_to_zone()

        if status is not DreameVacuumStatus.FAST_MAPPING.value and self.status.fast_mapping:
            raise UnavailableException(key="unavailable_while_fast_mapping")

        payload = [
            {
                "piid": PIID(DreameVacuumProperty.STATUS, self.property_mapping),
                "value": status,
            }
        ]

        if parameters is not None:
            payload.append(
                {
                    "piid": PIID(DreameVacuumProperty.CLEANING_PROPERTIES, self.property_mapping),
                    "value": parameters,
                }
            )

        return self.call_action(DreameVacuumAction.START_CUSTOM, payload)

    def stop(self) -> dict[str, Any] | None:
        """Stop the vacuum cleaner."""

        if self.status.fast_mapping:
            return self.return_to_base()

        if (
            self.status.station_cleaning
            and self.capability.washboard_cleaning_status
            and self.get_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS) == 1
        ):
            self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS, 0)
            response = self.call_action(DreameVacuumAction.CHARGE)
            if not response or response.get("code") != 0:
                self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS, 1, False)
                raise CommandFailedException()
            return response

        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        self.schedule_update(10, True)

        properties = self.get_status_properties()
        response = None
        if self.status.go_to_zone:
            response = self.call_action(DreameVacuumAction.STOP)
            if not response or response.get("code") != 0:
                self._update_properties(properties)
                raise CommandFailedException()
            return response

        current_map = None
        if self.status.started:
            self._update_status(DreameVacuumTaskStatus.COMPLETED, DreameVacuumStatus.STANDBY)

            # Clear active objects on current map data
            current_map = copy.deepcopy(self.status.current_map)
            if current_map:
                if self.status.go_to_zone:
                    self._map_manager.editor.set_active_areas([])
                self._map_manager.editor.set_cruise_points([])
                self._map_manager.editor.set_active_segments([])
        elif self.status.drying:
            return self.stop_drying()

        if response:
            return response

        response = self.call_action(DreameVacuumAction.STOP)
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def pause(self) -> dict[str, Any] | None:
        """Pause the cleaning task."""
        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        self.schedule_update(10, True)

        if self.status.washing:
            return self.pause_washing()

        properties = self.get_status_properties()
        returning = self.status.returning
        if not self.status.paused:
            if self.status.started:
                if self.status.cruising and not self.capability.cruising:
                    self._update_property(
                        DreameVacuumProperty.STATE,
                        DreameVacuumState.MONITORING_PAUSED.value,
                    )
                else:
                    self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.PAUSED.value)
                self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.PAUSED.value)
                if self.status.go_to_zone:
                    self._update_property(
                        DreameVacuumProperty.TASK_STATUS,
                        DreameVacuumTaskStatus.CRUISING_POINT_PAUSED.value,
                    )
            elif self.status.returning_to_wash:
                self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.PAUSED.value)

        if returning:
            self._update_property(DreameVacuumProperty.TASK_STATUS, DreameVacuumTaskStatus.DOCKING_PAUSED.value)

        response = self.call_action(DreameVacuumAction.PAUSE)
        if not response or response.get("code") != 0:
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def return_to_base(self) -> dict[str, Any] | None:
        """Set the vacuum cleaner to return to the dock."""

        properties = self.get_status_properties()
        if self.info and self.info.version > 1037 and self.status.returning_to_empty_paused:
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.BACK_HOME.value)
            self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.RETURNING_AUTO_EMPTY.value)
            response = self.start_self_wash_base("8,1")
            if not response or response.get("code") != 0:
                self._update_properties(properties)
                raise CommandFailedException()
            return response

        if self.status.status is DreameVacuumStatus.SELF_REPAIR:
            raise UnavailableException(key="unavailable_while_draining")

        if self.status.state is DreameVacuumState.CHANGING_MOP:
            raise UnavailableException(key="unavailable_while_changing_mop")

        current_map = copy.deepcopy(self.status.current_map)
        if current_map:
            self._map_manager.editor.set_cruise_points([])

        if self.status.started or (not self.status.started and self.status.returning_paused):
            self._update_property(DreameVacuumProperty.TASK_STATUS, DreameVacuumTaskStatus.COMPLETED.value)
            # Clear active segments on current map data
            if current_map:
                self._map_manager.editor.set_active_segments([])

        if not self.status.docked:
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.BACK_HOME.value)
            self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.RETURNING.value)
        else:
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.CHARGING.value)
            self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.CHARGING.value)

        if not self.capability.cruising:
            self._restore_go_to_zone()
        response = self.call_action(DreameVacuumAction.CHARGE)
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def clean_zone(
        self,
        zones: list[int] | list[list[int]],
        cleaning_times: int | list[int],
        suction_level: int | list[int],
        water_volume: int | list[int],
        water_stain_cleaning: bool = False,
    ) -> dict[str, Any] | None:
        """Clean selected area."""
        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        if water_stain_cleaning:
            if not (self.capability.water_stain_cleaning and self.capability.mop_pad_lifting):
                raise NotSupportedException(feature="water_stain_cleaning")

            if not self.status.water_tank_or_mop_installed:
                raise UnavailableException(action="mopping")

        if not isinstance(zones, list) or not zones:
            raise InvalidActionException(key="invalid_coordinates", coordinates=zones)

        if not isinstance(zones[0], list):
            zones = [zones]

        if suction_level is None or suction_level == "":
            suction_level = self.status.suction_level.value
        else:
            self._update_suction_level(suction_level[0] if isinstance(suction_level, list) else suction_level)

        if water_volume is None or water_volume == "":
            water_volume = self.status.water_volume.value
        else:
            self._update_water_level(int(water_volume[0] if isinstance(water_volume, list) else water_volume))

        if cleaning_times is None or cleaning_times == "":
            cleaning_times = 1

        areas = []
        index = 0
        for zone in zones:
            if not isinstance(zone, list) or len(zone) != 4:
                raise InvalidActionException(key="invalid_coordinates", coordinates=zone)

            if isinstance(cleaning_times, list):
                if index < len(cleaning_times):
                    repeat = cleaning_times[index]
                else:
                    repeat = 1
            else:
                repeat = cleaning_times

            if isinstance(suction_level, list):
                if index < len(suction_level):
                    fan = suction_level[index]
                else:
                    fan = self.status.suction_level.value
            else:
                fan = suction_level

            if isinstance(water_volume, list):
                if index < len(water_volume):
                    water = water_volume[index]
                else:
                    if self.capability.self_wash_base:
                        water = self.status.mop_pad_humidity
                    else:
                        water = self.status.water_volume.value
            else:
                water = water_volume

            index = index + 1

            x_coords = sorted([zone[0], zone[2]])
            y_coords = sorted([zone[1], zone[3]])

            size = (self.status.current_map.dimensions.grid_size * 2) if self.status.current_map else 100
            w = (x_coords[1] - x_coords[0]) / size
            h = (y_coords[1] - y_coords[0]) / size

            if h <= 1.0 or w <= 1.0:
                raise InvalidActionException(key="zone_too_small", zone=index, width=h, height=w)

            areas.append(
                [
                    int(round(zone[0])),
                    int(round(zone[1])),
                    int(round(zone[2])),
                    int(round(zone[3])),
                    max(1, repeat),
                    fan,
                    water,
                ]
            )

        self.schedule_update(10, True)
        if not self.capability.cruising:
            self._restore_go_to_zone()

        if self.status.cleangenius_cleaning:
            self._previous_cleangenius = self.get_property(DreameVacuumAutoSwitchProperty.CLEANGENIUS)
            self.set_auto_switch_property(
                DreameVacuumAutoSwitchProperty.CLEANGENIUS, DreameVacuumCleanGenius.OFF.value, False
            )
        else:
            self._previous_cleangenius = None

        current_map = copy.deepcopy(self.status.current_map)
        if current_map:
            self._map_manager.editor.clear_path()
            # Set active areas on current map data is implemented on the app
            self._map_manager.editor.set_active_areas(zones)

        properties = self.get_status_properties()
        self._update_status(DreameVacuumTaskStatus.ZONE_CLEANING, DreameVacuumStatus.ZONE_CLEANING)
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        data = {"areas": areas}
        if water_stain_cleaning:
            data["waterstain"] = 1

        response = self.start_custom(
            DreameVacuumStatus.ZONE_CLEANING.value,
            str(json.dumps(data, separators=(",", ":"))).replace(" ", ""),
        )
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def clean_segment(
        self,
        selected_segments: int | list[int],
        cleaning_times: int | list[int] | None = None,
        suction_level: int | list[int] | None = None,
        water_volume: int | list[int] | None = None,
        timestamp: int | None = None,
        water_stain_cleaning: bool = False,
    ) -> dict[str, Any] | None:
        """Clean selected segment using id."""
        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        if water_stain_cleaning:
            if not (self.capability.water_stain_cleaning and self.capability.mop_pad_lifting):
                raise NotSupportedException(feature="water_stain_cleaning")

            if not self.status.water_tank_or_mop_installed:
                raise UnavailableException(action="mopping")

        if self.status.current_map and not self.status.has_saved_map:
            raise UnavailableException(key="unavailable_on_current_map")

        if not isinstance(selected_segments, list):
            selected_segments = [selected_segments]

        if suction_level is None or suction_level == "":
            suction_level = self.status.suction_level.value

        if water_volume is None or water_volume == "":
            water_volume = self.status.water_volume.value

        if cleaning_times is None or cleaning_times == "":
            cleaning_times = 1

        cleanlist = []
        index = 0
        segments = self.status.current_segments

        for segment_id in selected_segments:
            if isinstance(cleaning_times, list):
                if index < len(cleaning_times):
                    repeat = cleaning_times[index]
                else:
                    if segments and segment_id in segments and self.status.customized_cleaning:
                        repeat = segments[segment_id].cleaning_times
                    else:
                        repeat = 1
            else:
                repeat = cleaning_times

            if isinstance(suction_level, list):
                if index < len(suction_level):
                    fan = suction_level[index]
                elif segments and segment_id in segments and self.status.customized_cleaning:
                    fan = segments[segment_id].suction_level
                else:
                    fan = self.status.suction_level.value
            else:
                fan = suction_level

            if isinstance(water_volume, list):
                if index < len(water_volume):
                    water = water_volume[index]
                elif segments and segment_id in segments and self.status.customized_cleaning:
                    water = segments[segment_id].water_volume
                else:
                    if self.capability.self_wash_base:
                        water = self.status.mop_pad_humidity
                    else:
                        water = self.status.water_volume.value
            else:
                water = water_volume

            index = index + 1
            cleanlist.append(
                [segment_id, max(1, repeat), fan, water, 1 if self.capability.customized_cleaning else index]
            )  ## Sending index other than 1 breaks the operation of 5th gen devices

        self.schedule_update(10, True)
        current_map = copy.deepcopy(self.status.current_map)
        if current_map:
            self._map_manager.editor.clear_path()
            # Set active segments on current map data is implemented on the app
            self._map_manager.editor.set_active_segments(selected_segments)

        properties = self.get_status_properties()
        self._update_status(
            DreameVacuumTaskStatus.SEGMENT_CLEANING,
            DreameVacuumStatus.SEGMENT_CLEANING,
        )
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        data = {"selects": cleanlist}
        if timestamp is not None:
            data["timestamp"] = timestamp
        if water_stain_cleaning:
            data["waterstain"] = 1

        response = self.start_custom(
            DreameVacuumStatus.SEGMENT_CLEANING.value,
            str(json.dumps(data, separators=(",", ":"))).replace(" ", ""),
        )
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()

    def clean_spot(
        self,
        points: list[int] | list[list[int]],
        cleaning_times: int | list[int] | None,
        suction_level: int | list[int] | None,
        water_volume: int | list[int] | None,
        water_stain_cleaning: bool = False,
    ) -> dict[str, Any] | None:
        """Clean 1.5 square meters area of selected points."""
        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        if water_stain_cleaning:
            if not (self.capability.water_stain_cleaning and self.capability.mop_pad_lifting):
                raise NotSupportedException(feature="water_stain_cleaning")

            if not self.status.water_tank_or_mop_installed:
                raise UnavailableException(action="mopping")

        if not isinstance(points, list) or not points:
            raise InvalidActionException(key="invalid_coordinates", coordinates=points)

        if not isinstance(points[0], list):
            points = [points]

        if suction_level is None or suction_level == "":
            suction_level = self.status.suction_level.value
        else:
            self._update_suction_level(suction_level[0] if isinstance(suction_level, list) else suction_level)

        if water_volume is None or water_volume == "":
            water_volume = self.status.water_volume.value
        else:
            self._update_water_level(int(water_volume[0] if isinstance(water_volume, list) else water_volume))

        if cleaning_times is None or cleaning_times == "":
            cleaning_times = 1

        cleanlist = []
        index = 0
        for point in points:
            if isinstance(cleaning_times, list):
                if index < len(cleaning_times):
                    repeat = cleaning_times[index]
                else:
                    repeat = 1
            else:
                repeat = cleaning_times

            if isinstance(suction_level, list):
                if index < len(suction_level):
                    fan = suction_level[index]
                else:
                    fan = self.status.suction_level.value
            else:
                fan = suction_level

            if isinstance(water_volume, list):
                if index < len(water_volume):
                    water = water_volume[index]
                else:
                    if self.capability.self_wash_base:
                        water = self.status.mop_pad_humidity
                    else:
                        water = self.status.water_volume.value
            else:
                water = water_volume

            index = index + 1

            if self.status.current_map and not self.status.current_map.check_point(point[0], point[1]):
                raise InvalidActionException(key="coordinate_outside_map", x=point[0], y=point[1])

            cleanlist.append(
                [
                    int(round(point[0])),
                    int(round(point[1])),
                    repeat,
                    fan,
                    water,
                ]
            )

        self.schedule_update(10, True)

        if self.status.cleangenius_cleaning:
            self._previous_cleangenius = self.get_property(DreameVacuumAutoSwitchProperty.CLEANGENIUS)
            self.set_auto_switch_property(
                DreameVacuumAutoSwitchProperty.CLEANGENIUS, DreameVacuumCleanGenius.OFF.value, False
            )
        else:
            self._previous_cleangenius = None

        current_map = copy.deepcopy(self.status.current_map)
        if current_map:
            self._map_manager.editor.clear_path()
            # Set active points on current map data is implemented on the app
            self._map_manager.editor.set_active_points(points)

        properties = self.get_status_properties()
        self._update_status(DreameVacuumTaskStatus.SPOT_CLEANING, DreameVacuumStatus.SPOT_CLEANING)
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        data = {"points": cleanlist}
        if water_stain_cleaning:
            data["waterstain"] = 1

        response = self.start_custom(
            DreameVacuumStatus.SPOT_CLEANING.value,
            str(json.dumps(data, separators=(",", ":"))).replace(" ", ""),
        )
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def go_to(self, x, y) -> dict[str, Any] | None:
        """Go to a point and take pictures around."""
        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        current_map = copy.deepcopy(self.status.current_map)
        if current_map and not current_map.check_point(x, y):
            raise InvalidActionException(key="coordinate_outside_map", x=x, y=y)

        if self.status.battery_level <= self.capability.min_battery:
            raise InvalidActionException(key="low_battery")

        properties = self.get_status_properties()
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        if self.capability.cruising:
            if current_map:
                self._map_manager.editor.clear_path()
                # Set active cruise points on current map data is implemented on the app
                self._map_manager.editor.set_cruise_points([[x, y, 0, 0]])

            self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.MONITORING.value)
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.CRUISING_POINT.value)
            self._update_property(
                DreameVacuumProperty.TASK_STATUS,
                DreameVacuumTaskStatus.CRUISING_POINT.value,
            )

            response = self.start_custom(
                DreameVacuumStatus.CRUISING_POINT.value,
                str(
                    json.dumps(
                        {"tpoint": [[x, y, 0, 0]]},
                        separators=(",", ":"),
                    )
                ).replace(" ", ""),
            )
        else:
            if not (self.status.started or self.status.paused):
                if self.status.cleangenius_cleaning:
                    self._previous_cleangenius = self.get_property(DreameVacuumAutoSwitchProperty.CLEANGENIUS)
                    self.set_auto_switch_property(
                        DreameVacuumAutoSwitchProperty.CLEANGENIUS, DreameVacuumCleanGenius.OFF.value, False
                    )
                else:
                    self._previous_cleangenius = None

            size = (current_map.dimensions.grid_size * 2) if current_map else 100
            if current_map and current_map.robot_position:
                position = current_map.robot_position
                if abs(x - position.x) <= size and abs(y - position.y) <= size:
                    raise InvalidActionException(key="already_at_coordinate")

            self._set_go_to_zone(x, y, size)

            if self._map_manager:
                self._map_manager.editor.clear_path()
                # Set active cruise points on current map data is implemented on the app
                self._map_manager.editor.set_cruise_points([[x, y, 0, 0]])

            self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.MONITORING.value)
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.CRUISING_POINT.value)
            self._update_property(
                DreameVacuumProperty.TASK_STATUS,
                DreameVacuumTaskStatus.CRUISING_POINT.value,
            )

            size = int(size / 2)
            response = self.start_custom(
                DreameVacuumStatus.ZONE_CLEANING.value,
                str(
                    json.dumps(
                        {
                            "areas": [
                                [
                                    int(round(x - size)),
                                    int(round(y - size)),
                                    int(round(x + size)),
                                    int(round(y + size)),
                                    1,
                                    0,
                                    1,
                                ]
                            ]
                        },
                        separators=(",", ":"),
                    )
                ).replace(" ", ""),
            )

        if not response or response.get("code") != 0:
            self._restore_go_to_zone()
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()

        return response

    def follow_path(self, points: list[int] | list[list[int]]) -> dict[str, Any] | None:
        """Start a survaliance job."""
        if not self.capability.cruising:
            raise NotSupportedException(feature="follow_path")

        if self.status.stream_status != DreameVacuumStreamStatus.IDLE:
            raise InvalidActionException(key="follow_path_requires_camera")

        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        if self.status.battery_level <= self.capability.min_battery:
            raise InvalidActionException(key="low_battery")

        if not points:
            points = []

        if points and not isinstance(points[0], list):
            points = [points]

        if self.status.current_map:
            for point in points:
                if not self.status.current_map.check_point(point[0], point[1]):
                    raise InvalidActionException(key="coordinate_outside_map", x=point[0], y=point[1])

        path = []
        for point in points:
            path.append([int(round(point[0])), int(round(point[1])), 0, 1])

        predefined_points = []
        if self.status.current_map and self.status.current_map.predefined_points:
            for point in self.status.current_map.predefined_points:
                predefined_points.append([int(round(point.x)), int(round(point.y)), 0, 1])

        if len(path) == 0:
            path.extend(predefined_points)

        if len(path) == 0:
            raise InvalidActionException(key="coordinate_required")

        properties = self.get_status_properties()
        self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.MONITORING.value)
        self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.CRUISING_PATH.value)
        self._update_property(
            DreameVacuumProperty.TASK_STATUS,
            DreameVacuumTaskStatus.CRUISING_PATH.value,
        )
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        current_map = copy.deepcopy(self.status.current_map)
        if current_map:
            self._map_manager.editor.clear_path()
            # Set active cruise points on current map data is implemented on the app
            self._map_manager.editor.set_cruise_points(path[:20])

        response = self.start_custom(
            DreameVacuumStatus.CRUISING_PATH.value,
            str(
                json.dumps(
                    {"tpoint": path[:20]},
                    separators=(",", ":"),
                )
            ).replace(" ", ""),
        )
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def start_shortcut(self, shortcut_id: int) -> dict[str, Any] | None:
        """Start shortcut job."""
        if not self.capability.shortcuts and not self.status.shortcuts:
            raise NotSupportedException(feature="shortcuts")

        if shortcut_id < 25 or shortcut_id > 128:
            raise NotFoundException(item="shortcut", id=shortcut_id)

        if self.status.draining or self.status.self_repairing:
            raise UnavailableException(key="unavailable_while_draining")

        shortcut = None
        current_map = None
        status = DreameVacuumStatus.CLEANING.value
        if self.status.shortcuts and shortcut_id in self.status.shortcuts:
            shortcut = self.status.shortcuts[shortcut_id]
            current_map = copy.deepcopy(self.status.current_map)
            if current_map:
                self._map_manager.editor.clear_path()
                if shortcut.tasks and len(shortcut.tasks) > 0 and len(shortcut.tasks[0]) > 0:
                    sub_tasks = sorted(shortcut.tasks[0], key=lambda x: x.order)

                    if sub_tasks[0].task_type == 1:
                        status = DreameVacuumStatus.SEGMENT_CLEANING.value
                        self._map_manager.editor.set_active_segments([sub_task.segment_id for sub_task in sub_tasks])
                    elif sub_tasks[0].task_type == 2:
                        status = DreameVacuumStatus.ZONE_CLEANING.value
                        self._map_manager.editor.set_active_areas([sub_task.coords for sub_task in sub_tasks])

        properties = self.get_status_properties()
        self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.SHORTCUT.value)
        self._update_property(DreameVacuumProperty.STATUS, status)
        self._update_property(
            DreameVacuumProperty.TASK_STATUS,
            DreameVacuumTaskStatus.AUTO_CLEANING.value,
        )
        self._update_property(DreameVacuumProperty.SCHEDULED_CLEAN, 2)
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        if shortcut:
            self.status.shortcuts[shortcut_id].running = True
            self._property_changed(True)

        response = self.start_custom(
            DreameVacuumStatus.SHORTCUT.value,
            str(shortcut_id),
        )
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            if shortcut:
                self.status.shortcuts[shortcut_id].running = False
            raise CommandFailedException()
        return response

    def start_fast_mapping(self) -> dict[str, Any] | None:
        """Fast map."""
        if self.status.fast_mapping:
            return

        if self.status.battery_level <= self.capability.min_battery:
            raise InvalidActionException(key="low_battery")

        if (
            self.status.water_tank_or_mop_installed
            and not self.capability.mop_pad_lifting
            and not self.capability.sweep_with_mop
        ):
            raise InvalidActionException(key="fast_mapping_mop_installed")

        self.schedule_update(10, True)
        properties = self.get_status_properties()
        self._update_status(DreameVacuumTaskStatus.FAST_MAPPING, DreameVacuumStatus.FAST_MAPPING)
        self._update_property(DreameVacuumProperty.STATE, DreameVacuumState.BUILDING)
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)

        current_map = None
        if not self.status.started:
            current_map = copy.deepcopy(self.status.current_map)
            if current_map:
                self._map_manager.editor.reset_map()

        response = self.start_custom(DreameVacuumStatus.FAST_MAPPING.value)
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def start_mapping(self) -> dict[str, Any] | None:
        """Create a new map by cleaning whole floor."""
        self.schedule_update(10, True)
        properties = self.get_status_properties()
        self._update_status(DreameVacuumTaskStatus.AUTO_CLEANING, DreameVacuumStatus.CLEANING)
        self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
        self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
        if self.capability.cleaning_progress:
            self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)

        current_map = None
        if not self.status.started:
            current_map = copy.deepcopy(self.status.current_map)
            if current_map:
                self._map_manager.editor.reset_map()

        response = self.start_custom(DreameVacuumStatus.CLEANING.value, "3")
        if not response or response.get("code") != 0:
            if current_map:
                self._map_manager.editor.set_map(current_map)
            self._update_properties(properties)
            raise CommandFailedException()
        return response

    def start_self_wash_base(self, parameters: dict[str, Any] = None) -> dict[str, Any] | None:
        """Start self-wash base for cleaning or drying the mop."""
        if self.info and self.info.version <= 1037:
            parameters = None

        payload = None
        if parameters is not None:
            payload = [
                {
                    "piid": PIID(DreameVacuumProperty.CLEANING_PROPERTIES, self.property_mapping),
                    "value": parameters,
                }
            ]
        return self.call_action(DreameVacuumAction.START_WASHING, payload)

    def toggle_washing(self) -> dict[str, Any] | None:
        """Toggle washing the mop if self-wash base is present."""
        if self.status.washing:
            return self.pause_washing()
        return self.start_washing()

    def start_washing(self) -> dict[str, Any] | None:
        """Start washing the mop if self-wash base is present."""
        current = self.get_properties(
            [
                DreameVacuumProperty.STATUS,
                DreameVacuumProperty.STATE,
                DreameVacuumProperty.TASK_STATUS,
                DreameVacuumProperty.SELF_WASH_BASE_STATUS,
            ]
        )
        task_status = self.status.task_status
        if (
            self.status.returning_to_wash_paused
            or self.status.washing_available
            or task_status is DreameVacuumTaskStatus.AUTO_CLEANING_WASHING_PAUSED
            or task_status is DreameVacuumTaskStatus.AREA_CLEANING_WASHING_PAUSED
            or task_status is DreameVacuumTaskStatus.CUSTOM_CLEANING_WASHING_PAUSED
        ):
            if not self.status.started and self.status.returning_paused:
                self._update_property(DreameVacuumProperty.TASK_STATUS, DreameVacuumTaskStatus.COMPLETED.value)
            if self.status.docked:
                self._update_property(
                    DreameVacuumProperty.SELF_WASH_BASE_STATUS,
                    DreameVacuumSelfWashBaseStatus.WASHING.value,
                )
            else:
                self._update_property(
                    DreameVacuumProperty.SELF_WASH_BASE_STATUS,
                    DreameVacuumSelfWashBaseStatus.RETURNING.value,
                )
                self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.BACK_HOME.value)
                self._update_property(
                    DreameVacuumProperty.STATE,
                    DreameVacuumState.RETURNING_TO_WASH.value,
                )
            response = self.start_self_wash_base("2,1")
            if not response or response.get("code") != 0:
                self._update_properties(current)
                raise CommandFailedException()
            return response

        if self.status.washing_paused:
            self._update_property(
                DreameVacuumProperty.SELF_WASH_BASE_STATUS,
                DreameVacuumSelfWashBaseStatus.WASHING.value,
            )
            if self.info and self.info.version <= 1037:
                response = self.call_action(DreameVacuumAction.START)
            else:
                response = self.start_self_wash_base("1,1")
            if not response or response.get("code") != 0:
                self._update_properties(current)
                raise CommandFailedException()
            return response
        raise UnavailableException(action="washing")

    def pause_washing(self) -> dict[str, Any] | None:
        """Pause washing the mop if self-wash base is present."""
        if self.status.washing:
            current = self.get_properties([DreameVacuumProperty.STATE, DreameVacuumProperty.SELF_WASH_BASE_STATUS])
            if self.status.washing:
                self._update_property(
                    DreameVacuumProperty.SELF_WASH_BASE_STATUS, DreameVacuumSelfWashBaseStatus.PAUSED.value
                )
            elif self.status.returning_to_wash:
                self._update_property(
                    DreameVacuumProperty.STATE,
                    DreameVacuumState.PAUSED.value,
                )

            if self.info and self.info.version <= 1037:
                response = self.call_action(DreameVacuumAction.PAUSE)
                if not response or response.get("code") != 0:
                    self._update_properties(current)
                    raise CommandFailedException()
                return response
            response = self.start_self_wash_base("1,0")
            if not response or response.get("code") != 0:
                self._update_properties(current)
                raise CommandFailedException()
            return response

    def toggle_drying(self) -> dict[str, Any] | None:
        """Toggle drying the mop if self-wash base is present."""
        if self.status.drying_available and self.status.drying:
            return self.stop_drying()
        return self.start_drying()

    def start_drying(self) -> dict[str, Any] | None:
        """Start drying the mop if self-wash base is present."""
        if self.status.drying_available and not self.status.drying:
            current = self.get_property(DreameVacuumProperty.SELF_WASH_BASE_STATUS)
            self._update_property(
                DreameVacuumProperty.SELF_WASH_BASE_STATUS,
                DreameVacuumSelfWashBaseStatus.DRYING.value,
            )
            if self.status.drying_dust_bag:
                self.stop_dust_bag_drying()
            response = self.start_self_wash_base("3,1")
            if not response or response.get("code") != 0:
                self._update_property(DreameVacuumProperty.SELF_WASH_BASE_STATUS, current, False)
                raise CommandFailedException()
            return response

    def stop_drying(self) -> dict[str, Any] | None:
        """Stop drying the mop if self-wash base is present."""
        if self.status.drying_available and self.status.drying:
            current = self.get_property(DreameVacuumProperty.SELF_WASH_BASE_STATUS)
            self._update_property(
                DreameVacuumProperty.SELF_WASH_BASE_STATUS,
                DreameVacuumSelfWashBaseStatus.IDLE.value,
            )
            response = self.start_self_wash_base("3,0")
            if not response or response.get("code") != 0:
                self._update_property(DreameVacuumProperty.SELF_WASH_BASE_STATUS, current, False)
                raise CommandFailedException()
            return response

    def toggle_dust_bag_drying(self) -> dict[str, Any] | None:
        """Toggle drying the dust bag."""
        if self.status.dust_bag_drying_available and self.status.drying_dust_bag:
            return self.stop_dust_bag_drying()
        return self.start_dust_bag_drying()

    def start_dust_bag_drying(self) -> dict[str, Any] | None:
        """Start drying the dust bag."""
        if self.status.dust_bag_drying_available and not self.status.drying_dust_bag:
            current = self.get_property(DreameVacuumProperty.DUST_BAG_DRYING_STATUS)
            self._update_property(
                DreameVacuumProperty.DUST_BAG_DRYING_STATUS,
                DreameVacuumDustBagDryingStatus.DRYING.value,
            )
            if self.status.drying:
                self.stop_drying()
            response = self.start_self_wash_base("14,1")
            if not response or response.get("code") != 0:
                self._update_property(DreameVacuumProperty.DUST_BAG_DRYING_STATUS, current, False)
                raise CommandFailedException()
            return response

    def stop_dust_bag_drying(self) -> dict[str, Any] | None:
        """Stop drying the dust bag."""
        if self.status.dust_bag_drying_available and self.status.drying_dust_bag:
            current = self.get_property(DreameVacuumProperty.DUST_BAG_DRYING_STATUS)
            self._update_property(
                DreameVacuumProperty.DUST_BAG_DRYING_STATUS,
                DreameVacuumDustBagDryingStatus.IDLE.value,
            )
            response = self.start_self_wash_base("14,0")
            if not response or response.get("code") != 0:
                self._update_property(DreameVacuumProperty.DUST_BAG_DRYING_STATUS, current, False)
                raise CommandFailedException()
            return response

    def start_draining(self, clean_water_tank=False) -> dict[str, Any] | None:
        """Start draining water if self-wash base is present."""
        if clean_water_tank:
            if self.status.water_tank_emptying_available:
                response = self.start_self_wash_base("9,1")
                if not response or response.get("code") != 0:
                    raise CommandFailedException()
                return response
        if self.status.water_tank_draining_available:
            response = self.start_self_wash_base("7,1")
            if not response or response.get("code") != 0:
                raise CommandFailedException()
            return response

    def start_self_repairing(self) -> dict[str, Any] | None:
        """Start self repairing if self-wash base is present."""
        if not self.status.draining and not self.status.self_repairing:
            current = self.get_property(DreameVacuumProperty.STATUS)
            self.schedule_update(10)
            self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.SELF_REPAIR.value)
            mapping = self.property_mapping[DreameVacuumProperty.SELF_TEST_STATUS]
            result = self._protocol.set_property(mapping["siid"], mapping["piid"], '{"bittest":[17,0]}')

            self.schedule_update(3)
            if result is None or result[0]["code"] != 0:
                _LOGGER.error("Start self repairing failed")
                self._update_property(DreameVacuumProperty.STATUS, current)
                raise InvalidActionException(key="start_failed", operation="self_repairing")
            return result

    def start_station_cleaning(self) -> dict[str, Any] | None:
        """Start base station cleaning if self-wash base is present."""
        if (
            self.capability.station_cleaning
            and not self.status.draining
            and not self.status.self_repairing
            and not self.status.station_cleaning
        ):
            if (
                self.capability.washboard_cleaning_status
                and self.get_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS) == 1
            ):
                self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS, 0)
                response = self.call_action(DreameVacuumAction.CHARGE)
                if not response or response.get("code") != 0:
                    self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS, 1, False)
                    raise CommandFailedException()
                return response

            current_status = self.status.task_status
            self.schedule_update(10)
            if self.capability.washboard_cleaning_status:
                self._update_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS, 1)

            self._update_property(DreameVacuumProperty.TASK_STATUS, DreameVacuumTaskStatus.STATION_CLEANING.value)
            result = self.start_self_wash_base("5,1")
            self.schedule_update(3)
            if result and result.get("code") == 0:
                return result
            _LOGGER.error("Start base station cleaning failed")
            self._update_property(DreameVacuumProperty.TASK_STATUS, current_status)
            raise InvalidActionException(key="start_failed", operation="base_station_cleaning")

    def start_recleaning(self) -> dict[str, Any] | None:
        """Start self repairing if dirty areas or blocked rooms are present."""
        if self.capability.auto_recleaning and self.status._cleaning_history and self.status.current_map:
            history = self.status._cleaning_history[0]
            map_data = self.status._history_map_data.get(history.object_name) if history.object_name else None
            if map_data and self.status.current_map.map_id == map_data.map_id:
                timestamp = history.multiple_cleaning_time if history.multiple_cleaning_time else ""
                if (
                    history.cleanup_method != CleanupMethod.CLEANGENIUS
                    and not map_data.cleaned_segments
                    and map_data.blocked_segments
                ):
                    return self.clean_segment(list(map_data.blocked_segments.keys()), timestamp=timestamp)
                else:
                    data = {
                        "MopAgain": map_data.dos if map_data.dos is not None else 1,
                        "timestamp": timestamp,
                        "CleanArea": map_data.cleaned_segments if map_data.cleaned_segments else [],
                        "BigArea": list(map_data.blocked_segments.keys()) if map_data.blocked_segments else [],
                    }
                    self.schedule_update(10, True)
                    properties = self.get_status_properties()
                    self._update_property(
                        DreameVacuumProperty.STATE,
                        DreameVacuumState.SECOND_CLEANING.value,
                    )
                    self._update_property(DreameVacuumProperty.STATUS, DreameVacuumStatus.CLEANING.value)
                    self._update_property(
                        DreameVacuumProperty.TASK_STATUS,
                        DreameVacuumTaskStatus.AUTO_CLEANING.value,
                    )
                    self._update_property(DreameVacuumProperty.CLEANING_TIME, 0)
                    self._update_property(DreameVacuumProperty.CLEANED_AREA, 0)
                    if self.capability.cleaning_progress:
                        self._update_property(DreameVacuumProperty.CLEANING_PROGRESS, 0)
                    response = self.start_custom(
                        DreameVacuumStatus.CLEANING.value,
                        str(json.dumps(data, separators=(",", ":"))).replace(" ", ""),
                    )
                    if not response or response.get("code") != 0:
                        self._update_properties(properties)
                        raise CommandFailedException()
                    return response

    def reload_shortcuts(self, sync=False) -> None:
        shortcuts = self.get_property(DreameVacuumProperty.SHORTCUTS)
        if shortcuts is not None:
            if shortcuts and shortcuts != "":
                shortcuts = json.loads(shortcuts)
                if shortcuts:
                    new_shortcuts = {}
                    for i, shortcut in enumerate(shortcuts, 1):
                        id = shortcut["id"]
                        running = (
                            False
                            if "state" not in shortcut
                            else bool(shortcut["state"] == "0" or shortcut["state"] == "1")
                        )
                        name = base64.decodebytes(shortcut["name"].encode("utf8")).decode("utf-8")
                        new_shortcuts[id] = Shortcut(id=id, index=i, name=name, running=running, tasks=[])
                        if self.status.shortcuts is not None:
                            if id in self.status.shortcuts:
                                self.status.shortcuts[id].index = i
                                self.status.shortcuts[id].name = name
                                self.status.shortcuts[id].running = running
                            else:
                                self.status.shortcuts[id] = new_shortcuts[id]

                    if self.status.shortcuts:
                        for id in list(self.status.shortcuts.keys()):
                            if id not in new_shortcuts:
                                del self.status.shortcuts[id]

                    def callback(response):
                        if response is None:
                            return

                        detail = {}
                        if response and "out" in response:
                            data = response["out"]
                            if data and len(data):
                                if "value" in data[0] and data[0]["value"] != "":
                                    for task in json.loads(data[0]["value"]):
                                        detail[task["id"]] = task["mapId"]

                        for s, shortcut in enumerate(shortcuts, 1):
                            try:
                                id = shortcut["id"]
                                running = (
                                    False
                                    if "state" not in shortcut
                                    else bool(shortcut["state"] == "0" or shortcut["state"] == "1")
                                )
                                name = base64.decodebytes(shortcut["name"].encode("utf8")).decode("utf-8")
                                map_id = detail[id] if id in detail else None
                                if id == 25:
                                    tasks = [
                                        [
                                            ShortcutTask(
                                                order=1,
                                                task_type=DreameVacuumShortcutTaskType.CUSTOMIZED_CLEANING,
                                            )
                                        ]
                                    ]
                                else:
                                    tasks = None
                                    response = self.call_shortcut_action("GET_COMMAND_BY_ID", {"id": id})
                                    if response and "out" in response:
                                        data = response["out"]
                                        if data and len(data):
                                            if "value" in data[0] and data[0]["value"] != "":
                                                tasks = []
                                                for task in json.loads(data[0]["value"]):
                                                    items = []
                                                    for o, item in enumerate(task, 1):
                                                        length = len(item)
                                                        index = 5
                                                        order = o
                                                        task_type = None
                                                        segment_id = None
                                                        suction_level = item[1]
                                                        water_volume = (
                                                            item[2] - 1 if item[2] > 1 and item[2] < 5 else 1
                                                        )
                                                        cleaning_times = item[3]
                                                        cleaning_mode = item[4]
                                                        mopping_settings = None
                                                        wetness_level = None
                                                        cleaning_route = None
                                                        custom_mopping_route = None
                                                        mop_temperature = None
                                                        mop_pressure = None
                                                        coords = None
                                                        values = None

                                                        if item[0] == -1:
                                                            task_type = DreameVacuumShortcutTaskType.ALL
                                                        elif item[0] == -2:
                                                            task_type = DreameVacuumShortcutTaskType.ZONE
                                                            coords = item[5:9]
                                                            order = item[9] + 1
                                                            index = 10
                                                        else:
                                                            segment_id = item[0]
                                                            task_type = DreameVacuumShortcutTaskType.SEGMENT

                                                        if length > index:
                                                            mopping_settings = item[index]
                                                            if mopping_settings > 0:
                                                                values = DreameVacuumMapDecoder.split_mopping_settings(
                                                                    mopping_settings
                                                                )
                                                                if values[2] == 0:
                                                                    custom_mopping_route = values[0] - 1
                                                                    water_volume = values[1]
                                                                    cleaning_route = values[0]
                                                                elif values[2] <= 3:
                                                                    custom_mopping_route = -1
                                                                    cleaning_route = 1 if values[2] == 2 else values[2]
                                                                    water_volume = values[2]

                                                                if self.capability.wetness_level:
                                                                    custom_mopping_route = None
                                                                    if values[2] == 0 and values[1] == 0:
                                                                        wetness_level = item[2] if item[2] else 16
                                                                        if wetness_level > 26:
                                                                            water_volume = 3
                                                                        elif wetness_level < 6:
                                                                            water_volume = 1
                                                                        else:
                                                                            water_volume = 2
                                                                    elif water_volume == 1:
                                                                        wetness_level = 5
                                                                    elif water_volume == 3:
                                                                        wetness_level = 27
                                                                    else:
                                                                        wetness_level = 16

                                                                if self.capability.cleaning_route:
                                                                    custom_mopping_route = None

                                                            index = index + 1
                                                            if self.capability.mop_temperature:
                                                                mop_temperature = item[index] if length > index else 0

                                                            index = index + 2
                                                            if self.capability.mop_pressure:
                                                                mop_pressure = item[index] if length > index else 1

                                                        if self.capability.wetness_level and wetness_level is None:
                                                            wetness_level = item[2] if item[2] else 16

                                                        items.append(
                                                            ShortcutTask(
                                                                order=order,
                                                                segment_id=segment_id,
                                                                suction_level=suction_level,
                                                                water_volume=water_volume,
                                                                wetness_level=wetness_level,
                                                                cleaning_times=cleaning_times,
                                                                cleaning_mode=cleaning_mode,
                                                                mopping_settings=mopping_settings,
                                                                cleaning_route=cleaning_route,
                                                                custom_mopping_route=custom_mopping_route,
                                                                mop_temperature=mop_temperature,
                                                                mop_pressure=mop_pressure,
                                                                coords=coords,
                                                                task_type=task_type,
                                                            )
                                                        )
                                                    tasks.append(items)

                                new_shortcuts[id] = Shortcut(
                                    id=id, index=s, name=name, map_id=map_id, running=running, tasks=tasks
                                )
                            except Exception as ex:
                                _LOGGER.error("Failed to parse shortcut task: %s", ex)

                        self.status.shortcuts = new_shortcuts
                        self._property_changed()

                    try:
                        if sync:
                            callback(self.call_shortcut_action("GET_COMMANDS"))
                        else:
                            self.call_shortcut_action_async(callback, "GET_COMMANDS")
                    except:
                        self.status.shortcuts = new_shortcuts
                        self._property_changed()
                elif self.status.shortcuts != {}:
                    self.status.shortcuts = {}
                    self._property_changed()
            elif self.status.shortcuts != {}:
                self.status.shortcuts = {}
                self._property_changed()

    def clear_warning(self, error=None) -> dict[str, Any] | None:
        """Clear warning error code from the vacuum cleaner."""
        if self.status.draining_complete:
            return self.set_property(DreameVacuumProperty.DRAINAGE_STATUS, 0)
        if self.status.has_warning:
            if error is not None:
                value = error
                if isinstance(error, str):
                    error = error.upper().replace(" ", "_")
                    if error.isnumeric():
                        error = int(error)
                    elif error in DreameVacuumErrorCode.__members__:
                        error = DreameVacuumErrorCode[error].value

                if not (isinstance(error, int) and error in DreameVacuumErrorCode._value2member_map_):
                    raise InvalidActionException(key="invalid_value", parameter="error", value=value)
            else:
                error = self.status.error.value

            device_error = error
            if self.capability.legacy_warnings:
                if error == DreameVacuumErrorCode.DIRTY_WATER_TANK_FULL.value:
                    device_error = DreameVacuumErrorCode.CHECK_MOP_INSTALL.value
                elif error == DreameVacuumErrorCode.CHECK_MOP_INSTALL.value:
                    device_error = DreameVacuumErrorCode.UNKNOWN_ERROR.value
            if device_error in [
                ## Only these warnings can be cleared according to the App source code
                DreameVacuumErrorCode.BATTERY_LOW.value,
                DreameVacuumErrorCode.REMOVE_MOP.value,
                DreameVacuumErrorCode.MOP_REMOVED_2.value,
                DreameVacuumErrorCode.SLIPPERY_FLOOR.value,
                DreameVacuumErrorCode.UNKNOWN_ERROR.value,
                DreameVacuumErrorCode.CLEAN_MOP_PAD.value,
                DreameVacuumErrorCode.STATION_DISCONNECTED.value,
                DreameVacuumErrorCode.DUST_BAG_FULL.value,
                DreameVacuumErrorCode.SELF_TEST_FAILED.value,
                DreameVacuumErrorCode.ONBOARD_WATER_TANK_EMPTY.value,
                DreameVacuumErrorCode.ONBOARD_DIRTY_WATER_TANK_FULL.value,
            ]:
                current_faults = copy.copy(self.status.faults)
                if error in self.status.faults:
                    self.status.faults.remove(error)
                current_error = self.get_property(DreameVacuumProperty.ERROR)
                self._update_property(DreameVacuumProperty.ERROR, DreameVacuumErrorCode.NO_ERROR.value)

                response = self.call_action(
                    DreameVacuumAction.CLEAR_WARNING,
                    [
                        {
                            "piid": PIID(
                                DreameVacuumProperty.CLEANING_PROPERTIES,
                                self.property_mapping,
                            ),
                            "value": f"[{device_error}]",
                        }
                    ],
                )
                if not response or response.get("code") != 0:
                    self.status.faults = current_faults
                    self._update_property(DreameVacuumProperty.ERROR, current_error, False)
                return response
        else:
            return self.clear_low_water_warning()

    def clear_low_water_warning(self) -> dict[str, Any] | None:
        """Clear low water warning error code from the vacuum cleaner."""
        if self.status.low_water:
            result = self.set_property(DreameVacuumProperty.LOW_WATER_WARNING, 1)
            if result:
                try:
                    self._request_properties([DreameVacuumProperty.LOW_WATER_WARNING])
                except:
                    pass
            return result

    def remote_control_move_step(
        self, rotation: int = 0, velocity: int = 0, prompt: bool | None = None
    ) -> dict[str, Any] | None:
        """Send remote control command to device."""
        if self.status.fast_mapping:
            raise UnavailableException(key="unavailable_while_fast_mapping")

        if self.status.washing:
            raise UnavailableException(key="unavailable_while_self_wash")

        payload = '{"spdv":%(velocity)d,"spdw":%(rotation)d,"audio":"%(audio)s","random":%(random)d}' % {
            "velocity": velocity,
            "rotation": rotation,
            "audio": (
                "true"
                if prompt == True
                else (
                    "false"
                    if prompt == False or self._remote_control or self.status.status is DreameVacuumStatus.SLEEPING
                    else "true"
                )
            ),
            "random": randrange(65535),
        }
        self._remote_control = True
        mapping = self.property_mapping[DreameVacuumProperty.REMOTE_CONTROL]
        return self._protocol.set_property(mapping["siid"], mapping["piid"], payload, 1)

    def install_voice_pack(self, lang_id: int, url: str, md5: str, size: int) -> dict[str, Any] | None:
        """install a custom language pack"""
        payload = '{"id":"%(lang_id)s","url":"%(url)s","md5":"%(md5)s","size":%(size)d}' % {
            "lang_id": lang_id,
            "url": url,
            "md5": md5,
            "size": size,
        }
        mapping = self.property_mapping[DreameVacuumProperty.VOICE_CHANGE]
        return self._protocol.set_property(mapping["siid"], mapping["piid"], payload, 3)

    def obstacle_image(self, index):
        if self.capability.map and self.status.current_map:
            map_data = self.status.current_map
            if map_data:
                return self._map_manager.get_obstacle_image(map_data, index)
        return (None, None)

    def obstacle_history_image(self, index, history_index, cruising=False):
        if self.capability.map:
            map_data = self.history_map(history_index, cruising)
            if map_data:
                return self._map_manager.get_obstacle_image(map_data, index)
        return (None, None)

    def history_map(self, index, cruising=False):
        if self.capability.map and index and str(index).isnumeric():
            item = None
            index = int(index) - 1
            if cruising:
                if self.status._cruising_history and len(self.status._cruising_history) > index:
                    item = self.status._cruising_history[index]
            elif self.status._cleaning_history and len(self.status._cleaning_history) > index:
                item = self.status._cleaning_history[index]

            if item and item.object_name:
                if item.object_name not in self.status._history_map_data:
                    map_data = self._map_manager.get_history_map(item.object_name, item.key)
                    if map_data is None:
                        return None
                    map_data.last_updated = item.date.timestamp()
                    map_data.completed = item.completed
                    map_data.second_cleaning = item.second_cleaning
                    map_data.second_mopping = item.second_mopping
                    map_data.cleaned_area = item.cleaned_area
                    map_data.cleaning_time = item.cleaning_time
                    map_data.task_interrupt_reason = item.task_interrupt_reason
                    map_data.cleaning_status = item.cleaning_status
                    map_data.cleanup_method = item.cleanup_method
                    if map_data.cleaning_map_data:
                        map_data.cleaning_map_data.last_updated = item.date.timestamp()
                        map_data.cleaning_map_data.completed = item.completed
                        map_data.cleaning_map_data.second_cleaning = item.second_cleaning
                        map_data.cleaning_map_data.cleaned_area = item.cleaned_area
                        map_data.cleaning_map_data.cleaning_time = item.cleaning_time
                    self.status._history_map_data[item.object_name] = map_data
                return self.status._history_map_data[item.object_name]

    def recovery_map(self, map_id, index):
        if self.capability.map and map_id and index and str(index).isnumeric():
            if (map_id is None or map_id == "") and self.status.selected_map:
                map_id = self.status.selected_map.map_id

            return self._map_manager.get_recovery_map(map_id, index)

    def recovery_map_file(self, map_id, index):
        if self.capability.map and map_id and index and str(index).isnumeric():
            if (map_id is None or map_id == "") and self.status.selected_map:
                map_id = self.status.selected_map.map_id

            return self._map_manager.get_recovery_map_file(map_id, index)

    def set_ai_detection(self, settings: dict[str, bool] | int) -> dict[str, Any] | None:
        """Send ai detection parameters to the device."""
        if self.capability.ai_detection:
            # if (self.status.ai_obstacle_detection or self.status.ai_obstacle_image_upload) and (
            #    self._protocol.cloud and not self.status.ai_policy_accepted
            # ):
            #    prop = "prop.s_ai_config"
            #    response = self._protocol.cloud.get_batch_device_datas([prop])
            #    if response and prop in response and response[prop]:
            #        try:
            #            self.status.ai_policy_accepted = json.loads(response[prop]).get("privacyAuthed")
            #        except:
            #            pass
            #    if not self.status.ai_policy_accepted:
            #        if self.status.ai_obstacle_detection:
            #            self.set_ai_property(DreameVacuumAIProperty.AI_OBSTACLE_DETECTION, False)
            #        if self.status.ai_obstacle_image_upload:
            #            self.set_ai_property(DreameVacuumAIProperty.AI_OBSTACLE_IMAGE_UPLOAD, False)
            #        self._property_changed(False)
            #        raise InvalidActionException(
            #            "You need to accept privacy policy from the App before enabling AI obstacle detection feature"
            #        )
            mapping = self.property_mapping[DreameVacuumProperty.AI_OBSTACLE_DETECTION]
            if isinstance(settings, int):
                return self._protocol.set_property(mapping["siid"], mapping["piid"], settings, 3)
            return self._protocol.set_property(
                mapping["siid"],
                mapping["piid"],
                str(json.dumps(settings, separators=(",", ":"))).replace(" ", ""),
                3,
            )

    def set_ai_property(
        self, prop: DreameVacuumStrAIProperty | DreameVacuumAIProperty, value: bool
    ) -> dict[str, Any] | None:
        if self.capability.ai_detection:
            if prop.name not in self.ai_data:
                raise NotSupportedException(feature="ai_property")
            current_value = self.get_ai_property(prop)

            previous_dirty = self._dirty_ai_data.get(prop.name)
            previous_value = previous_dirty.previous_value if previous_dirty is not None else current_value
            dirty = DirtyData(value, previous_value, time.time())
            self._dirty_ai_data[prop.name] = dirty
            self.ai_data[prop.name] = value
            self._last_change = time.time()
            ai_value = self.get_property(DreameVacuumProperty.AI_OBSTACLE_DETECTION)
            self._property_changed(False)
            result = None
            try:
                if isinstance(ai_value, int):
                    bit = DreameVacuumAIProperty[prop.name].value
                    result = self.set_ai_detection((ai_value | bit) if value else (ai_value & -(bit + 1)))
                else:
                    result = self.set_ai_detection({DreameVacuumStrAIProperty[prop.name].value: bool(value)})

                if result is None or result[0]["code"] != 0:
                    _LOGGER.error(
                        "AI Property not updated: %s: %s -> %s",
                        prop.name,
                        current_value,
                        value,
                    )
                    if self._dirty_ai_data.get(prop.name) is dirty:
                        if previous_dirty is not None:
                            previous_dirty.previous_value = dirty.previous_value
                            self._dirty_ai_data[prop.name] = previous_dirty
                        else:
                            del self._dirty_ai_data[prop.name]
                        self.ai_data[prop.name] = current_value
                        self._property_changed(False)
                else:
                    if self._dirty_ai_data.get(prop.name) is dirty:
                        dirty.update_time = time.time()
            except Exception as ex:
                if self._dirty_ai_data.get(prop.name) is dirty:
                    if previous_dirty is not None:
                        previous_dirty.previous_value = dirty.previous_value
                        self._dirty_ai_data[prop.name] = previous_dirty
                    else:
                        del self._dirty_ai_data[prop.name]
                    self.ai_data[prop.name] = current_value
                    self._property_changed(False)
            return result

    def set_auto_switch_property(
        self, prop: DreameVacuumAutoSwitchProperty, value: int, sync=True
    ) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings:
            if prop.name not in self.auto_switch_data:
                raise NotSupportedException(feature="ai_property")
            current_value = self.get_auto_switch_property(prop)
            if current_value != value:
                previous_dirty = self._dirty_auto_switch_data.get(prop.name)
                previous_value = previous_dirty.previous_value if previous_dirty is not None else current_value
                dirty = DirtyData(value, previous_value, time.time())
                self._dirty_auto_switch_data[prop.name] = dirty
                self.auto_switch_data[prop.name] = value
                self._last_change = time.time()
                self._property_changed(True)
                result = None
                if prop is DreameVacuumAutoSwitchProperty.CLEANGENIUS and self._map_manager:
                    self._map_manager.editor.refresh_map()
                try:
                    new_value = str(json.dumps({"k": prop.value, "v": int(value)}, separators=(",", ":"))).replace(
                        " ", ""
                    )
                    mapping = self.property_mapping[DreameVacuumProperty.AUTO_SWITCH_SETTINGS]
                    if sync:
                        result = self._protocol.set_property(
                            mapping["siid"],
                            mapping["piid"],
                            new_value,
                            1,
                        )
                    else:
                        self._protocol.set_property_async(
                            None,
                            mapping["siid"],
                            mapping["piid"],
                            new_value,
                            1,
                        )
                        result = True
                    if result is None or (result != True and result[0]["code"] != 0):
                        _LOGGER.error(
                            "Auto Switch Property not updated: %s: %s -> %s",
                            prop.name,
                            current_value,
                            value,
                        )
                        if self._dirty_auto_switch_data.get(prop.name) is dirty:
                            if previous_dirty is not None:
                                previous_dirty.previous_value = dirty.previous_value
                                self._dirty_auto_switch_data[prop.name] = previous_dirty
                            else:
                                del self._dirty_auto_switch_data[prop.name]
                            self.auto_switch_data[prop.name] = current_value
                            self._property_changed(False)
                    else:
                        _LOGGER.info("Update Property: %s: %s -> %s", prop.name, current_value, value)
                        if self._dirty_auto_switch_data.get(prop.name) is dirty:
                            dirty.update_time = time.time()
                except:
                    if self._dirty_auto_switch_data.get(prop.name) is dirty:
                        if previous_dirty is not None:
                            previous_dirty.previous_value = dirty.previous_value
                            self._dirty_auto_switch_data[prop.name] = previous_dirty
                        else:
                            del self._dirty_auto_switch_data[prop.name]
                        self.auto_switch_data[prop.name] = current_value
                        self._property_changed(False)
                return result
        elif self.capability.self_wash_base and prop == DreameVacuumAutoSwitchProperty.AUTO_DRYING:
            return self.set_property(DreameVacuumProperty.INTELLIGENT_RECOGNITION, int(value))

    def set_camera_light_brightness(self, brightness: int) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings:
            if brightness < 40:
                brightness = 40
            current_value = self.status.camera_light_brightness
            self._update_property(DreameVacuumProperty.CAMERA_LIGHT_BRIGHTNESS, str(brightness))
            result = self.call_stream_property_action(
                DreameVacuumProperty.CAMERA_LIGHT_BRIGHTNESS, {"value": str(brightness)}
            )
            if result is None or result.get("code") != 0:
                self._update_property(DreameVacuumProperty.CAMERA_LIGHT_BRIGHTNESS, str(current_value))
            return result

    def set_wider_corner_coverage(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings:
            if self.capability.wider_corner_coverage_frequency:
                current_value = self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.WIDER_CORNER_COVERAGE)
                if current_value is not None and current_value > 0 and value <= 0:
                    value = -current_value
            return self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.WIDER_CORNER_COVERAGE, value)

    def set_mop_pad_swing(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings:
            current_value = self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOP_PAD_SWING)
            if current_value is not None and current_value > 0 and value <= 0:
                value = -current_value
            return self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.MOP_PAD_SWING, value)

    def set_auto_recleaning(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings and self.capability.auto_recleaning:
            current_value = self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_RECLEANING)
            if current_value is not None and current_value > 0 and value <= 0:
                value = -current_value
            return self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_RECLEANING, value)

    def set_auto_rewashing(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings and self.capability.auto_rewashing:
            current_value = self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_REWASHING)
            if current_value is not None and current_value > 0 and value <= 0:
                value = -current_value
            return self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_REWASHING, value)

    def set_self_clean_frequency(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_switch_settings:
            if value != DreameVacuumSelfCleanFrequency.INTELLIGENT.value and self.capability.self_clean_frequency:
                current_value = self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY)
                if (
                    current_value is not None
                    and current_value != DreameVacuumSelfCleanFrequency.BY_ROOM.value
                    and value == DreameVacuumSelfCleanFrequency.BY_ROOM.value
                ):
                    if current_value == DreameVacuumSelfCleanFrequency.BY_TIME.value:
                        self.status.previous_self_clean_time = self.status.self_clean_value
                    elif current_value == DreameVacuumSelfCleanFrequency.BY_AREA.value:
                        self.status.previous_self_clean_area = self.status.self_clean_value

            if self.capability.self_clean_frequency:
                self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY, value, False)

            if value != DreameVacuumSelfCleanFrequency.INTELLIGENT.value:
                if value != DreameVacuumSelfCleanFrequency.BY_ROOM.value:
                    if self.capability.self_clean_frequency and value == DreameVacuumSelfCleanFrequency.BY_TIME.value:
                        self.set_self_clean_value(
                            self.status.previous_self_clean_time
                            if self.status.previous_self_clean_time
                            else self.status.self_clean_time_default
                        )
                    else:
                        self.set_self_clean_value(
                            self.status.previous_self_clean_area
                            if self.status.previous_self_clean_area
                            else self.status.self_clean_area_default
                        )
                else:
                    self.set_self_clean_value(0)

    def set_auto_empty_mode(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_empty_mode:
            return self.set_property(DreameVacuumProperty.AUTO_DUST_COLLECTING, value)

    def set_custom_mopping_route(self, value: int) -> dict[str, Any] | None:
        if self.capability.custom_mopping_route:
            if value < 0:
                self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.CUSTOM_MOPPING_MODE, 0, False)
                return self._update_water_level(
                    self.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOPPING_MODE)
                )
            if not self.status.custom_mopping_mode:
                self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.CUSTOM_MOPPING_MODE, 1, False)
                self._update_water_level(
                    self.status.mop_pad_humidity if self.capability.self_wash_base else self.status.water_volume.value
                )
            return self.set_auto_switch_property(DreameVacuumAutoSwitchProperty.MOPPING_TYPE, value)

    def set_resume_cleaning(self, value: int) -> dict[str, Any] | None:
        if self.capability.auto_charging and bool(value):
            value = 2
        return self.set_property(DreameVacuumProperty.RESUME_CLEANING, value)

    def set_carpet_avoidance(self, value: bool) -> dict[str, Any] | None:
        return self.set_property(DreameVacuumProperty.CARPET_CLEANING, 1 if value else 2)

    def set_carpet_cleaning(self, value: int) -> dict[str, Any] | None:
        if self.get_property(DreameVacuumProperty.CARPET_CLEANING) is not None:
            if (
                value == DreameVacuumCarpetCleaning.ADAPTATION_WITHOUT_ROUTE.value
                and (
                    not self.capability.mop_pad_lifting_plus
                    or self.capability.auto_carpet_cleaning
                    or self.capability.carpet_crossing
                )
            ) or (
                value == DreameVacuumCarpetCleaning.IGNORE.value
                and (not self.capability.mop_pad_lifting_plus and not self.capability.auto_carpet_cleaning)
            ):
                raise NotSupportedException(feature="carpet_cleaning_setting")

            properties = {}
            if value == DreameVacuumCarpetCleaning.IGNORE.value:
                return self.set_carpet_recognition(0)
            elif not self.status.carpet_recognition:
                properties[DreameVacuumProperty.CARPET_RECOGNITION] = 1
                if self.get_property(DreameVacuumProperty.CARPET_RECOGNITION) == 3:
                    properties[DreameVacuumProperty.CARPET_BOOST] = 1
            properties[DreameVacuumProperty.CARPET_CLEANING] = value
            if (
                self.capability.mop_pad_unmounting
                and value == DreameVacuumCarpetCleaning.REMOVE_MOP.value
                and not self.status.auto_mount_mop
            ):
                properties[DreameVacuumProperty.AUTO_MOUNT_MOP] = 1
            self.set_properties(properties)

    def set_carpet_recognition(self, value: int) -> dict[str, Any] | None:
        if self.capability.carpet_recognition:
            current_value = self.get_property(DreameVacuumProperty.CARPET_RECOGNITION)
            if current_value is not None:
                value = 1 if bool(value) else 3 if self.get_property(DreameVacuumProperty.CARPET_BOOST) == 1 else 0
                if current_value != value:
                    self.set_properties(
                        {
                            DreameVacuumProperty.CARPET_RECOGNITION: value,
                            DreameVacuumProperty.CARPET_BOOST: int(value == 1 and current_value == 3),
                        }
                    )

    def rename_shortcut(self, shortcut_id: int, shortcut_name: str = "") -> dict[str, Any] | None:
        """Rename a shortcut"""
        shortcut_id = int(shortcut_id)

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if not self.capability.shortcuts or not self.status.shortcuts:
            raise NotSupportedException(feature="shortcuts")

        if shortcut_id < 25 or shortcut_id > 128:
            raise NotFoundException(item="shortcut", id=shortcut_id)

        if shortcut_id not in self.status.shortcuts:
            raise NotFoundException(item="shortcut", id=shortcut_id)

        if shortcut_name and len(shortcut_name) > 0:
            current_name = self.status.shortcuts[shortcut_id]
            if current_name != shortcut_name:
                counter = 1
                for id, shortcut in self.status.shortcuts.items():
                    if shortcut.name == shortcut_name and id != shortcut_id:
                        counter = counter + 1

                if counter > 1:
                    shortcut_name = f"{shortcut_name}{counter}"

                self.status.shortcuts[shortcut_id].name = shortcut_name
                shortcut_name = base64.b64encode(shortcut_name.encode("utf-8")).decode("utf-8")
                self._property_changed(False)

                success = False
                response = self.call_shortcut_action(
                    "EDIT_COMMAND",
                    {"id": shortcut_id, "name": shortcut_name, "type": 3},
                )
                if response and "out" in response:
                    data = response["out"]
                    if data and len(data):
                        if "value" in data[0] and data[0]["value"] != "":
                            success = data[0]["value"] == "0"
                if not success:
                    self.status.shortcuts[shortcut_id].name = current_name
                    self._property_changed(False)
                    raise CommandFailedException()
                return response

    def delete_shortcut(self, shortcut_id: int) -> dict[str, Any] | None:
        """Delete a shortcut"""
        shortcut_id = int(shortcut_id)

        if not self.capability.shortcuts or not self.status.shortcuts:
            raise NotSupportedException(feature="shortcuts")

        if shortcut_id < 25 or shortcut_id > 128:
            raise NotFoundException(item="shortcut", id=shortcut_id)

        if shortcut_id not in self.status.shortcuts:
            raise NotFoundException(item="shortcut", id=shortcut_id)

        current_shortcut = copy.deepcopy(self.status.shortcuts[shortcut_id])

        if self.status.started and current_shortcut.running:
            raise UnavailableException(key="unavailable_while_running")

        del self.status.shortcuts[shortcut_id]
        self._property_changed(False)

        success = False
        response = self.call_shortcut_action(
            "EDIT_COMMAND",
            {"id": shortcut_id, "type": 4},
        )
        if response and "out" in response:
            data = response["out"]
            if data and len(data):
                if "value" in data[0] and data[0]["value"] != "":
                    success = data[0]["value"] == "0"
        if not success:
            self.status.shortcuts[shortcut_id] = current_shortcut
            self._property_changed(False)
            raise CommandFailedException()

        return response

    def set_obstacle_ignore(self, x, y, obstacle_ignored) -> dict[str, Any] | None:
        if not self.capability.ai_detection:
            raise NotSupportedException(feature="obstacle_detection")

        if not self._map_manager:
            raise InvalidActionException(key="cloud_required", feature="obstacle_ignore")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if not self.status.current_map and not self.status.current_map.obstacles:
            raise NotFoundException(item="obstacle", id="current_map")

        if self.status.current_map.obstacles is None or (
            len(self.status.current_map.obstacles)
            and next(iter(self.status.current_map.obstacles.values())).ignore_status is None
        ):
            raise NotSupportedException(feature="obstacle_ignore")

        obstacle = None
        for k, v in self.status.current_map.obstacles.items():
            if int(v.x) == int(x) and int(v.y) == int(y):
                if v.ignore_status.value == 2:
                    raise UnavailableException(action="ignore_obstacle")
                obstacle = v
                break

        if not obstacle:
            raise NotFoundException(item="obstacle", id="current_map")

        self._map_manager.editor.set_obstacle_ignore(x, y, obstacle_ignored)
        return self.update_map_data_async(
            {
                "obstacleignore": (
                    [
                        str(obstacle.key),
                        1 if bool(obstacle_ignored) else 0,
                    ]
                    if self.capability.map_v2
                    else [
                        int(x),
                        int(y),
                        obstacle.type.value,
                        1 if bool(obstacle_ignored) else 0,
                    ]
                )
            }
        )

    def set_router_position(self, x, y):
        if not self.capability.wifi_map:
            raise NotSupportedException(feature="wifi_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager:
            self._map_manager.editor.set_router_position(x, y)
        return self.update_map_data_async({"wrp": [int(x), int(y)]})

    def request_map(self) -> dict[str, Any] | None:
        """Send map request action to the device.
        Device will upload a new map on cloud after this command if it has a saved map on memory.
        Otherwise this action will timeout when device is spot cleaning or a restored map exists on memory.
        """

        if self._map_manager:
            return self._map_manager.request_new_map()
        return self.call_action(
            DreameVacuumAction.REQUEST_MAP,
            [
                {
                    "piid": PIID(DreameVacuumProperty.FRAME_INFO, self.property_mapping),
                    "value": '{"frame_type":"I"}',
                }
            ],
        )

    def update_map_data_async(self, parameters: dict[str, Any] | list[dict[str, Any]], cb=None):
        """Send update map action to the device."""
        if self._map_manager:
            self._map_manager.schedule_update(10)
            self._property_changed(False)
            self._last_map_request = time.time()

        parameters = [
            {
                "piid": PIID(DreameVacuumProperty.MAP_EXTEND_DATA, self.property_mapping),
                "value": str(json.dumps(value, separators=(",", ":"))),
            }
            for value in (parameters if isinstance(parameters, list) else [parameters])
        ]

        def callback(result):
            if result and result.get("code") == 0:
                _LOGGER.info("Send action UPDATE_MAP_DATA async %s", parameters)
                self._last_change = time.time()
                if cb:
                    cb()
            else:
                _LOGGER.error(
                    "Send action failed UPDATE_MAP_DATA async (%s): %s",
                    parameters,
                    result,
                )

            self.schedule_update(5)

            if self._map_manager:
                if self._protocol.dreame_cloud:
                    self._map_manager.schedule_update(3)
                    self._map_manager.request_next_map_list()
                else:
                    self._last_map_change_time = self._last_change
                    self._map_manager.request_next_map(True)
                    self._map_manager.request_next_map_list()
                    self._last_map_list_request = 0

        mapping = self.action_mapping[DreameVacuumAction.UPDATE_MAP_DATA]
        self._protocol.action_async(callback, mapping["siid"], mapping["aiid"], parameters)

    def update_map_data(self, parameters: dict[str, Any]) -> dict[str, Any] | None:
        """Send update map action to the device."""
        if self._map_manager:
            self._map_manager.schedule_update(10)
            self._property_changed(False)
            self._last_map_request = time.time()

        response = self.call_action(
            DreameVacuumAction.UPDATE_MAP_DATA,
            [
                {
                    "piid": PIID(DreameVacuumProperty.MAP_EXTEND_DATA, self.property_mapping),
                    "value": str(json.dumps(parameters, separators=(",", ":"))),
                }
            ],
        )

        self.schedule_update(5, True)

        if self._map_manager:
            if self._protocol.dreame_cloud:
                self._map_manager.schedule_update(3)
                self._map_manager.request_next_map_list()
            else:
                self._last_map_change_time = self._last_change
                self._map_manager.request_next_map(True)
                self._map_manager.request_next_map_list()
                self._last_map_list_request = 0

        return response

    def rename_map(self, map_id: int, map_name: str = "") -> dict[str, Any] | None:
        """Set custom name for a map"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if map_name is None:
            map_name = ""

        if self._map_manager:
            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)
            self._map_manager.editor.set_map_name(map_id, map_name)
        return self.update_map_data_async({"nrism": {map_id: {"name": map_name if len(map_name) else None}}})

    def set_map_rotation(self, rotation: int, map_id: int = None) -> dict[str, Any] | None:
        """Set rotation of a map"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if rotation is not None:
            rotation = int(rotation)
            if rotation >= 360:
                rotation = rotation - 360
            elif rotation < 0:
                rotation = rotation + 360

            if self._map_manager:
                if map_id is None:
                    map_id = self.status.selected_map.map_id
                self._map_manager.editor.set_rotation(map_id, rotation)

            if map_id is not None:
                return self.update_map_data_async({"smra": {map_id: {"ra": rotation}}})

    def set_restricted_zone(self, walls=None, zones=None, no_mops=None) -> dict[str, Any] | None:
        """Set restricted zones on current saved map."""
        if walls is None or walls == "":
            walls = []
        if zones is None or zones == "":
            zones = []
        if no_mops is None or no_mops == "":
            no_mops = []

        if self._map_manager:
            self._map_manager.editor.set_zones(walls, zones, no_mops)

        payload = {"line": walls, "rect": zones, "mop": no_mops}
        current_map = self.status.current_map
        if current_map and current_map.saved_map_status != 2:  # and self.capability.lidar_navigation:
            payload["temp"] = {}

        return self.update_map_data_async({"vw": payload})

    def set_carpet_area(self, carpets=None, deleted_carpets=None) -> dict[str, Any] | None:
        """Set carpet areas on current saved map."""
        if carpets is None or carpets == "":
            carpets = []
        if deleted_carpets is None or deleted_carpets == "":
            deleted_carpets = []

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager:
            if self.status.current_map and not (
                self.status.current_map.carpets is not None
                or self.status.current_map.detected_carpets is not None
                or self.status.current_map.deleted_carpets is not None
            ):
                raise NotSupportedException(feature="carpets")

            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")

            carpets, deleted_carpets, carpet_type, carpet_tassel = self._map_manager.editor.set_carpet_area(
                carpets, deleted_carpets
            )
        else:
            if not self.capability.carpet_recognition:
                raise NotSupportedException(feature="carpets")

        data = {"cpt": {"addcpt": carpets, "nocpt": deleted_carpets}}

        def callback():
            data = {}
            if carpet_type:
                data["carpetmaterial"] = {"addcpt": carpet_type}
            if carpet_tassel:
                data["carpettassel"] = {"addcpt": carpet_tassel}
            if data:
                self.update_map_data(data)

        self.update_map_data_async(data, callback)

    def set_carpet_type(
        self,
        id: int | list[int],
        object_type: int | list[int],
        type: int | list[int] = None,
    ) -> dict[str, Any] | None:
        """Set carpet types on current map."""
        if not self.capability.carpet_type:
            raise NotSupportedException(feature="carpet_type")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if id is None or object_type is None:
            raise MissingParameterException(parameter="id_or_object_type")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if not isinstance(id, list):
            id = [id]

        carpet_types = {}
        index = 0
        for carpet_id in id:
            if isinstance(object_type, list):
                if index < len(object_type):
                    carpet_object_type = object_type[index]
                else:
                    raise MissingParameterException(parameter="object_type")
            else:
                carpet_object_type = object_type

            if isinstance(type, list):
                if index < len(type):
                    carpet_type = type[index]
                else:
                    raise MissingParameterException(parameter="carpet_cleaning")
            else:
                carpet_type = type

            if not (carpet_object_type == 0 or carpet_object_type == 1 or carpet_object_type == 2):
                raise InvalidActionException(
                    key="invalid_option",
                    parameter="object_type",
                    value=carpet_object_type,
                    options="0 = Automatically Detected Carpet, 1 = Manually Created Carpet, 2 = Room Carpet",
                )

            if carpet_object_type == 2 and not self.capability.carpet_material:
                raise NotSupportedException(feature="room_carpets")

            if carpet_type is None or carpet_type == 0:
                carpet_type = 7

            if not (
                (carpet_type >= 5 and carpet_type <= 8)
                or (carpet_object_type == 2 and (carpet_type == 0 or carpet_type == 8))
            ) or (carpet_type == 8 and not self.capability.floor_mats):
                raise InvalidActionException(key="invalid_value", parameter="carpet_type", value=carpet_type)
            index = index + 1

            if carpet_object_type == 0:
                key = "origincpt"
            elif carpet_object_type == 1:
                key = "addcpt"
            elif carpet_object_type == 2:
                key = "roomcpt"

            if key not in carpet_types:
                carpet_types[key] = []
            carpet_types[key].append([carpet_id, carpet_type])

        if carpet_types:
            if self.capability.map:
                current_map = self.status.current_map
                if current_map:
                    carpet_types = self._map_manager.editor.set_carpet_type(carpet_types)
                    if not carpet_types:
                        raise NotFoundException(item="carpet", id="selected")

            return self.update_map_data_async({"carpetmaterial": carpet_types})

    def set_virtual_threshold(self, virtual_thresholds=None) -> dict[str, Any] | None:
        """Set virtual thresholds on current saved map."""
        if virtual_thresholds is None or virtual_thresholds == "" or not virtual_thresholds:
            virtual_thresholds = []

        if self._map_manager:
            if self.status.current_map and not (
                self.status.current_map.virtual_thresholds is not None
                or self.status.current_map.passable_thresholds is not None
                or self.capability.floor_material
            ):
                raise NotSupportedException(feature="virtual_thresholds")

            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")
            self._map_manager.editor.set_virtual_thresholds(virtual_thresholds)
        else:
            if not (
                self.get_property(DreameVacuumProperty.CARPET_RECOGNITION) is not None
                or self.get_property(DreameVacuumProperty.CARPET_CLEANING) is not None
            ):
                raise NotSupportedException(feature="virtual_thresholds")
        return self.update_map_data_async({"vws": {"vwsl": virtual_thresholds}})

    def set_threshold(self, passable_thresholds=None, impassable_thresholds=None, ramps=None) -> dict[str, Any] | None:
        """Set thresholds on current saved map."""
        if passable_thresholds is None or passable_thresholds == "" or not passable_thresholds:
            passable_thresholds = []
        if impassable_thresholds is None or impassable_thresholds == "" or not impassable_thresholds:
            impassable_thresholds = []
        if ramps is None or ramps == "" or not ramps:
            ramps = []

        if self._map_manager:
            if self.status.current_map and not (
                self.status.current_map.passable_thresholds is not None
                or self.status.current_map.impassable_thresholds is not None
                or self.status.current_map.ramps is not None
            ):
                raise NotSupportedException(feature="thresholds")

            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")
            self._map_manager.editor.set_thresholds(passable_thresholds, impassable_thresholds, ramps)
        return self.update_map_data_async(
            {"vws": {"vwsl": passable_thresholds, "npthrsd": impassable_thresholds, "ramp": ramps}}
        )

    def set_furniture(self, furnitures=None) -> dict[str, Any] | None:
        """Set furnitures on current saved map."""
        if furnitures is None or furnitures == "" or not furnitures:
            furnitures = []

        if self._map_manager:
            if self.status.current_map and not self.status.current_map.furniture_version:
                raise NotSupportedException(feature="furnitures")

            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")

            return self.update_map_data_async(self._map_manager.editor.set_furnitures(furnitures))

    def set_curtain(self, curtains=None) -> dict[str, Any] | None:
        """Set curtains on current saved map."""
        if curtains is None or curtains == "" or not curtains:
            curtains = []

        if self._map_manager:
            if self.status.current_map and self.status.current_map.curtains is None:
                raise NotSupportedException(feature="curtains")

            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")
            self._map_manager.editor.set_curtains(curtains)
        return self.update_map_data_async({"curtain": {"line": curtains}})

    def set_low_lying_area(self, areas=None) -> dict[str, Any] | None:
        """Set low lying areas on current saved map."""
        if areas is None or areas == "" or not areas:
            areas = []

        if self._map_manager:
            if self.status.current_map and self.status.current_map.low_lying_areas is None:
                raise NotSupportedException(feature="low_lying_areas")

            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")

            raise NotSupportedException(feature="low_lying_area_editing")

    def set_predefined_points(self, points=None) -> dict[str, Any] | None:
        """Set predefined points on current saved map."""
        if points is None or points == "" or not points:
            points = []

        if not self.capability.cruising:
            raise NotSupportedException(feature="predefined_points")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager and self.status.current_map:
            for point in points:
                if not self.status.current_map.check_point(point[0], point[1]):
                    raise InvalidActionException(key="coordinate_outside_map", x=point[0], y=point[1])

        predefined_points = []
        for point in points:
            predefined_points.append([point[0], point[1], 0, 1])

        if self._map_manager:
            if self.status.current_map and not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")
            self._map_manager.editor.set_predefined_points(predefined_points[:20])

        return self.update_map_data_async({"spoint": predefined_points[:20], "tpoint": []})

    def set_walls(self, walls, doors, map_id=None) -> dict[str, Any] | None:
        """Set walls and doors on current saved map."""
        if walls == "" or not walls:
            raise MissingParameterException(parameter="walls")

        if doors == "" or doors is None:
            raise MissingParameterException(parameter="doors")

        if not self.capability.walls:
            raise NotSupportedException(feature="walls")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager:
            if not map_id:
                if not self.status.selected_map:
                    raise MissingParameterException(parameter="map_id")

                map_id = self.status.selected_map.map_id

            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)

            if map_id != self._map_manager.selected_map.map_id:
                if not self.set_selected_map(map_id):
                    raise MapSelectFailedException()

            current_map = self.status.current_map
            if current_map and (not self.status.has_saved_map or not current_map.segments or not current_map.walls):
                raise UnavailableException(key="unavailable_on_current_map")

            walls_info = self._map_manager.editor.set_walls(walls, doors, map_id)
            if walls_info:
                return self.update_map_data_async(walls_info)

    def set_selected_map(self, map_id: int) -> dict[str, Any] | None:
        """Change currently selected map when multi floor map is enabled."""
        if self._map_manager:
            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)
            self._map_manager.editor.set_selected_map(map_id)
        self._map_select_time = time.time()
        return self.update_map_data({"sm": {}, "mapid": map_id})

    def delete_map(self, map_id: int = None) -> dict[str, Any] | None:
        """Delete a map."""
        map_id = int(map_id)

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager:
            if map_id is not None and map_id != 0:
                map_data_list = self.status.map_data_list
                if not map_data_list or map_id not in map_data_list:
                    raise NotFoundException(item="map", id=map_id)

            if map_id == 0:
                map_id = None

            # Device do not deletes saved maps when you disable multi floor map feature
            # but it deletes all maps if you delete any map when multi floor map is disabled.
            if self.status.multi_map:
                if not map_id and self._map_manager.selected_map:
                    map_id = self._map_manager.selected_map.map_id
                self._map_manager.editor.delete_map(map_id)
            else:
                if self._map_manager.selected_map and map_id == self._map_manager.selected_map.map_id:
                    self._map_manager.editor.delete_map()
                else:
                    self._map_manager.editor.delete_map(map_id)
        parameters = {"cm": {}}
        if map_id:
            parameters["mapid"] = map_id
        return self.update_map_data(parameters)

    def save_temporary_map(self) -> dict[str, Any] | None:
        """Replace new map with an old one when multi floor map is disabled."""
        if self.status.has_temporary_map:
            if self._map_manager:
                self._map_manager.editor.save_temporary_map()
            return self.update_map_data({"cw": 5})

    def discard_temporary_map(self) -> dict[str, Any] | None:
        """Discard new map when device have reached maximum number of maps it can store."""
        if self.status.has_temporary_map:
            if self._map_manager:
                self._map_manager.editor.discard_temporary_map()
            return self.update_map_data({"cw": 0})

    def replace_temporary_map(self, map_id: int = None) -> dict[str, Any] | None:
        """Replace new map with an old one when device have reached maximum number of maps it can store."""
        if self.status.has_temporary_map:
            if self._map_manager:
                self._map_manager.editor.replace_temporary_map(map_id)
            parameters = {"cw": 1}
            if map_id:
                parameters["mapid"] = map_id
            return self.update_map_data(parameters)

    def restore_map_from_file(self, map_url: int, map_id: int = None) -> dict[str, Any] | None:
        map_recovery_status = self.status.map_recovery_status
        if map_recovery_status is None:
            raise NotSupportedException(feature="map_recovery")

        if map_recovery_status == DreameVacuumMapRecoveryStatus.RUNNING.value:
            raise InvalidActionException(key="map_recovery_in_progress")

        if map_id is None or map_id == "":
            if self.status.selected_map is None:
                raise MissingParameterException(parameter="map_id")

            map_id = self.status.selected_map.map_id

        if self.status.map_data_list and not (map_id in self.status.map_data_list):
            raise NotFoundException(item="map", id=map_id)

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        self.schedule_update(15)
        if self._map_manager:
            self._last_map_request = time.time()
            self._map_manager.schedule_update(15)

        self._update_property(
            DreameVacuumProperty.MAP_RECOVERY_STATUS,
            DreameVacuumMapRecoveryStatus.RUNNING.value,
        )

        current_map = copy.deepcopy(self.status.current_map)
        if self._map_manager and map_id != self._map_manager.selected_map.map_id and self.capability.lidar_navigation:
            if not self.set_selected_map(map_id):
                raise MapSelectFailedException()

        mapping = self.property_mapping[DreameVacuumProperty.MAP_RECOVERY]
        response = self._protocol.set_property(
            mapping["siid"],
            mapping["piid"],
            str(json.dumps({"map_id": map_id, "map_url": map_url}, separators=(",", ":"))).replace(" ", ""),
        )
        if not response or response[0]["code"] != 0:
            self._update_property(DreameVacuumProperty.MAP_RECOVERY_STATUS, map_recovery_status, False)
            if current_map:
                self._map_manager.editor.set_map(current_map)
            raise InvalidActionException(key="map_recovery_failed", error=response[0]["code"])
        self._map_manager.schedule_update(5)
        self.schedule_update(1)
        return response

    def restore_map(self, recovery_map_index: int, map_id: int = None) -> dict[str, Any] | None:
        """Replace a map with previously saved version by device."""
        map_recovery_status = self.status.map_recovery_status
        if map_recovery_status is None:
            raise NotSupportedException(feature="map_recovery")

        if not self._map_manager:
            raise InvalidActionException(key="cloud_required", feature="map_recovery")

        if map_recovery_status == DreameVacuumMapRecoveryStatus.RUNNING.value:
            raise InvalidActionException(key="map_recovery_in_progress")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if (map_id is None or map_id == "") and self.status.selected_map:
            map_id = self.status.selected_map.map_id

        if not map_id or map_id not in self.status.map_data_list:
            raise NotFoundException(item="map", id=map_id)

        if self._map_manager:
            if len(self.status.map_data_list[map_id].recovery_map_list) <= int(recovery_map_index) - 1:
                raise InvalidActionException(key="invalid_recovery_map", parameter="index", value=recovery_map_index)

            recovery_map_info = self.status.map_data_list[map_id].recovery_map_list[int(recovery_map_index) - 1]
            object_name = recovery_map_info.object_name
            if object_name and object_name != "":
                file, map_url, object_name = self.recovery_map_file(map_id, recovery_map_index)
                if map_url == None:
                    raise InvalidActionException(key="map_recovery_failed", error=f"file url {object_name}")

                if file == None:
                    raise InvalidActionException(key="map_recovery_failed", error=f"download {map_url}")

                response = self.restore_map_from_file(map_url, map_id)
                if response and response[0]["code"] == 0:
                    self._map_manager.editor.restore_map(recovery_map_info)
                return response
            raise InvalidActionException(key="invalid_recovery_map", parameter="object_name", value=object_name)

    def backup_map(self, map_id: int = None) -> dict[str, Any] | None:
        """Save a map map to cloud for later use of restoring."""
        if not self.capability.backup_map:
            raise NotSupportedException(feature="map_backup")

        if self.status.map_backup_status == DreameVacuumMapBackupStatus.RUNNING.value:
            raise InvalidActionException(key="map_backup_in_progress")

        if map_id is None or map_id == "":
            if self.status.selected_map is None:
                raise MissingParameterException(parameter="map_id")

            map_id = self.status.selected_map.map_id

        map_data_list = self.status.map_data_list
        if not map_data_list or map_id not in map_data_list:
            raise NotFoundException(item="map", id=map_id)

        if map_id != self._map_manager.selected_map.map_id:
            if not self.set_selected_map(map_id):
                raise MapSelectFailedException()

        current_map = self.status.current_map
        if current_map and (not self.status.has_saved_map or not current_map.segments or not current_map.walls):
            raise UnavailableException(key="unavailable_on_current_map")

        current = self.get_property(DreameVacuumProperty.MAP_BACKUP_STATUS)
        self._update_property(DreameVacuumProperty.MAP_BACKUP_STATUS, DreameVacuumMapBackupStatus.RUNNING.value)
        self._last_map_change_time = time.time()
        response = self.call_action(
            DreameVacuumAction.BACKUP_MAP,
            [
                {
                    "piid": PIID(DreameVacuumProperty.MAP_EXTEND_DATA, self.property_mapping),
                    "value": str(map_id),
                }
            ],
        )
        self.schedule_update(3, True)
        if not response or response.get("code") != 0:
            self._update_property(DreameVacuumProperty.MAP_BACKUP_STATUS, current, False)
            raise CommandFailedException()
        return response

    def merge_segments(self, map_id: int, segments: list[int]) -> dict[str, Any] | None:
        """Merge segments on a map"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if segments:
            if map_id == "":
                map_id = None

            if self._map_manager:
                if not map_id:
                    if self.capability.lidar_navigation and self._map_manager.selected_map:
                        map_id = self._map_manager.selected_map.map_id
                    else:
                        map_id = 0

                if map_id != self._map_manager.selected_map.map_id and self.capability.lidar_navigation:
                    if not self.set_selected_map(map_id):
                        raise MapSelectFailedException()

            if not map_id and self.capability.lidar_navigation:
                raise MissingParameterException(parameter="map_id")

            return self.update_map_data({"msr": [segments[0], segments[1]], "mapid": map_id})

    def split_segments(self, map_id: int, segment: int, line: list[int]) -> dict[str, Any] | None:
        """Split segments on a map"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if segment and line is not None:
            if map_id == "":
                map_id = None

            if self._map_manager:
                if not map_id:
                    if self.capability.lidar_navigation and self._map_manager.selected_map:
                        map_id = self._map_manager.selected_map.map_id
                    else:
                        map_id = 0

                if map_id != self._map_manager.selected_map.map_id and self.capability.lidar_navigation:
                    if not self.set_selected_map(map_id):
                        raise MapSelectFailedException()

                if len(self.status.segments) >= (29 if self.capability.map_v2 else 49):
                    raise InvalidActionException(key="max_rooms_reached")

            if not map_id and self.capability.lidar_navigation:
                raise MissingParameterException(parameter="map_id")

            line.append(segment)
            return self.update_map_data({"dsrid": line, "mapid": map_id})

    def set_cleaning_sequence(self, cleaning_sequence: list[int]) -> dict[str, Any] | None:
        """Set cleaning sequence on current map.
        Device will use this order even you specify order in segment cleaning."""

        if not self.capability.customized_cleaning:
            raise NotSupportedException(feature="cleaning_sequence")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if cleaning_sequence == "" or not cleaning_sequence:
            cleaning_sequence = []

        cleaning_sequence_v2 = self.status.cleaning_sequence_v2
        if self._map_manager:
            if not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")

            if cleaning_sequence_v2 and not cleaning_sequence:
                raise NotSupportedException(feature="disable_cleaning_sequence")

            if cleaning_sequence and self.status.segments:
                for k in cleaning_sequence:
                    if int(k) not in self.status.segments.keys():
                        raise NotFoundException(item="segment", id=k)

            map_data = self.status.current_map
            if map_data and map_data.segments and not map_data.temporary_map:
                if not cleaning_sequence and not cleaning_sequence_v2:
                    current = self._map_manager.cleaning_sequence
                    if current and len(current):
                        self.status._previous_cleaning_sequence[map_data.map_id] = current
                    elif map_data.map_id in self.status._previous_cleaning_sequence:
                        del self.status._previous_cleaning_sequence[map_data.map_id]

                cleaning_sequence = self._map_manager.editor.set_cleaning_sequence(cleaning_sequence)
            else:
                raise UnavailableException(key="unavailable_on_current_map")
        elif cleaning_sequence_v2:
            raise UnavailableException(key="unavailable_without_map")

        if cleaning_sequence_v2 and not cleaning_sequence:
            raise MissingParameterException(parameter="cleaning_sequence")

        return self.update_map_data_async(
            {"cleanareaorder": [{str(item): i} for i, item in enumerate(cleaning_sequence, 1)]}
            if cleaning_sequence_v2
            else {"cleanOrder": cleaning_sequence}
        )

    def set_cleanset(self, cleanset: dict[str, list[int]]) -> dict[str, Any] | None:
        """Set customized cleaning settings on current map. Device will use these settings even you pass another setting for custom segment cleaning."""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if cleanset is not None:
            return self.update_map_data_async({"customeClean": cleanset})

    def set_custom_cleaning(
        self,
        segment_id: list[int],
        suction_level: list[int],
        water_volume: list[int],
        cleaning_times: list[int],
        cleaning_mode: list[int] = None,
        custom_mopping_route: list[int] = None,
        cleaning_route: list[int] = None,
        wetness_level: list[int] = None,
        mop_temperature: list[int] = None,
        mop_pressure: list[int] = None,
    ) -> dict[str, Any] | None:
        """Set customized cleaning settings on current map.
        Device will use these settings even you pass another setting for custom segment cleaning.
        """

        if not self.capability.customized_cleaning:
            raise NotSupportedException(feature="customized_cleaning")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if suction_level is not None:
            for v in suction_level:
                if int(v) < 0 or int(v) > 3:
                    raise InvalidActionException(key="invalid_value", parameter="suction_level", value=v)

        if water_volume is not None:
            for v in water_volume:
                if int(v) < 1 or int(v) > 3:
                    raise InvalidActionException(key="invalid_value", parameter="water_volume", value=v)

        if cleaning_times is not None:
            for v in cleaning_times:
                if int(v) < 1 or int(v) > 3:
                    raise InvalidActionException(key="invalid_value", parameter="cleaning_times", value=v)

        if cleaning_mode is not None:
            for v in cleaning_mode:
                if int(v) < 0 or int(v) > 2:
                    raise InvalidActionException(key="invalid_value", parameter="cleaning_mode", value=v)

        if custom_mopping_route is not None:
            if self.capability.segment_mopping_settings and not self.capability.cleaning_route:
                if not self.capability.map:
                    raise UnavailableException(key="unavailable_without_map")
                for v in custom_mopping_route:
                    if int(v) < -1 or int(v) > 2:
                        raise InvalidActionException(key="invalid_value", parameter="custom_mopping_route", value=v)
            else:
                raise NotSupportedException(feature="custom_mopping_route")

        if cleaning_route is not None:
            if self.capability.cleaning_route:
                if not self.capability.map:
                    raise UnavailableException(key="unavailable_without_map")
                for v in cleaning_route:
                    if int(v) < 1 or int(v) > (3 if self.capability.segment_slow_clean_route else 4):
                        raise InvalidActionException(key="invalid_value", parameter="cleaning_route", value=v)
            else:
                raise NotSupportedException(feature="cleaning_route")

        if wetness_level is not None:
            if self.capability.wetness_level:
                if not self.capability.map:
                    raise UnavailableException(key="unavailable_without_map")
                for v in wetness_level:
                    if int(v) < 1 or int(v) > 32:
                        raise InvalidActionException(key="invalid_value", parameter="wetness_level", value=v)
            else:
                raise NotSupportedException(feature="wetness_level")

        if mop_temperature is not None:
            if self.capability.mop_temperature:
                for v in mop_temperature:
                    if not self.capability.map:
                        raise UnavailableException(key="unavailable_without_map")
                    if int(v) < 0 or int(v) > 1:
                        raise InvalidActionException(key="invalid_value", parameter="mop_temperature", value=v)
            else:
                raise NotSupportedException(feature="mop_temperature")

        if mop_pressure is not None:
            if self.capability.mop_pressure:
                for v in mop_pressure:
                    if not self.capability.map:
                        raise UnavailableException(key="unavailable_without_map")
                    if int(v) != 0 and int(v) != 2:
                        raise InvalidActionException(key="invalid_value", parameter="mop_pressure", value=v)
            else:
                raise NotSupportedException(feature="mop_pressure")

        if self.capability.map:
            if not self.status.has_saved_map:
                raise UnavailableException(key="unavailable_on_current_map")

            current_map = self.status.current_map
            if current_map:
                segments = self.status.segments
                index = 0
                if not segment_id or segment_id == "":
                    raise MissingParameterException(parameter="segment_id")

                for k in segment_id:
                    id = int(k)
                    if not segments or id not in segments:
                        raise InvalidActionException(key="invalid_value", parameter="segment_id", value=id)
                    self._map_manager.editor.set_segment_suction_level(id, int(suction_level[index]), False)
                    if self.capability.wetness_level and wetness_level is not None:
                        self._map_manager.editor.set_segment_wetness_level(id, int(wetness_level[index]), False)
                    elif water_volume is not None:
                        if self.capability.wetness_level:
                            self._map_manager.editor.set_segment_wetness_level(
                                id, self._water_volume_to_wetness(int(water_volume[index])), False
                            )
                        else:
                            self._map_manager.editor.set_segment_water_volume(id, int(water_volume[index]), False)
                    if self.capability.mop_temperature and mop_temperature is not None:
                        self._map_manager.editor.set_segment_mop_temperature(id, int(mop_temperature[index]), False)
                    if self.capability.mop_pressure and mop_pressure is not None:
                        self._map_manager.editor.set_segment_mop_pressure(id, int(mop_pressure[index]), False)
                    self._map_manager.editor.set_segment_cleaning_times(id, int(cleaning_times[index]), False)
                    if self.capability.custom_cleaning_mode and cleaning_mode is not None:
                        self._map_manager.editor.set_segment_cleaning_mode(id, int(cleaning_mode[index]), False)
                    if (
                        self.capability.segment_mopping_settings
                        and not self.capability.cleaning_route
                        and custom_mopping_route is not None
                    ):
                        self._map_manager.editor.set_segment_custom_mopping_route(
                            id, int(custom_mopping_route[index]), False
                        )
                    elif self.capability.cleaning_route and cleaning_route is not None:
                        self._map_manager.editor.set_segment_cleaning_route(id, int(cleaning_route[index]), False)
                    index = index + 1
                self._map_manager.editor.refresh_map()
                return self.set_cleanset(self._map_manager.editor.cleanset(current_map))

        custom_cleaning_mode = self.capability.custom_cleaning_mode
        has_cleaning_mode = cleaning_mode != "" and cleaning_mode is not None
        if (
            segment_id != ""
            and segment_id
            and suction_level != ""
            and suction_level
            and cleaning_times != ""
            and cleaning_times is not None
        ):
            if not water_volume:
                raise MissingParameterException(parameter="water_volume")

            if has_cleaning_mode and not custom_cleaning_mode:
                raise NotSupportedException(feature="segment_cleaning_mode")
            elif not has_cleaning_mode and custom_cleaning_mode:
                raise MissingParameterException(parameter="cleaning_mode")

            if segments:
                count = len(segments.items())
                if (
                    len(segment_id) != count
                    or len(suction_level) != count
                    or len(water_volume) != count
                    or len(cleaning_times) != count
                    or (custom_cleaning_mode and cleaning_mode is not None and len(cleaning_mode) != count)
                ):
                    raise InvalidActionException(key="invalid_value", parameter="parameters", value="count_mismatch")

            custom_cleaning = []
            index = 0
            water_level = water_volume[index]
            if self.capability.wetness_level:
                if water_level == 1:
                    water_level = 5
                elif water_level == 3:
                    water_level = 27
                else:
                    water_level = 16
            else:
                water_level = water_level + 1

            for id in segment_id:
                # for some reason cleanset uses different int values for water volume
                values = [
                    id,
                    suction_level[index],
                    water_level,
                    cleaning_times[index],
                ]
                if custom_cleaning_mode:
                    values.append(cleaning_mode[index])
                    if segments:
                        if id not in segments:
                            raise InvalidActionException(key="invalid_value", parameter="segment_id", value=id)

                        if segments[id].custom_mopping_route is not None:
                            mopping_values = DreameVacuumMapDecoder.split_mopping_settings(
                                segments[id].mopping_settings
                            )
                            if mopping_values:
                                if self.capability.wetness_level:
                                    mopping_values[1] = 0
                                    mopping_values[2] = 0
                                else:
                                    # Set mopping mode or water volume according to the mopping effect switch
                                    mopping_values[2 if segments[id].custom_mopping_route == -1 else 1] = water_volume[
                                        index
                                    ]
                                    values.append(DreameVacuumMapDecoder.combine_mopping_settings(mopping_values))
                            else:
                                values.append(segments[id].mopping_settings)
                custom_cleaning.append(values)
                index = index + 1

            return self.set_cleanset(custom_cleaning)

        raise MissingParameterException(parameter="parameters")

    def set_custom_carpet_cleaning(
        self,
        id: int | list[int],
        object_type: int | list[int],
        carpet_cleaning: int | list[int] = None,
        carpet_preferences: list[int] | list[list[int]] = None,
    ) -> dict[str, Any] | None:
        """Set customized carpet cleaning settings on current map."""
        if not self.capability.carpet_recognition:
            raise NotSupportedException(feature="carpet_cleaning")

        if carpet_preferences is not None and not self.capability.carpet_cleanset_v3:
            raise NotSupportedException(feature="carpet_preferences")

        if id is None or object_type is None:
            raise MissingParameterException(parameter="id_or_object_type")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if not isinstance(id, list):
            id = [id]

        carpet_cleanset = []
        index = 0
        for carpet_id in id:
            if isinstance(object_type, list):
                if index < len(object_type):
                    carpet_object_type = object_type[index]
                else:
                    raise MissingParameterException(parameter="object_type")
            else:
                carpet_object_type = object_type

            if isinstance(carpet_cleaning, list):
                if index < len(carpet_cleaning):
                    cleaning_setting = carpet_cleaning[index]
                else:
                    raise MissingParameterException(parameter="carpet_cleaning")
            else:
                cleaning_setting = carpet_cleaning

            if (
                carpet_preferences is not None
                and isinstance(carpet_preferences, list)
                and carpet_preferences
                and isinstance(carpet_preferences[0], list)
            ):
                if index < len(carpet_preferences):
                    enabled_settings = carpet_preferences[index]
                else:
                    enabled_settings = None
            else:
                enabled_settings = carpet_preferences

            if not (carpet_object_type == 0 or carpet_object_type == 1 or carpet_object_type == 2):
                raise InvalidActionException(
                    key="invalid_option",
                    parameter="object_type",
                    value=carpet_object_type,
                    options="0 = Automatically Detected Carpet, 1 = Manually Created Carpet, 2 = Room Carpet",
                )

            if carpet_object_type == 2 and not self.capability.carpet_material:
                raise NotSupportedException(feature="room_carpets")

            if cleaning_setting is None or cleaning_setting == 0:
                cleaning_setting = -1

            if not (cleaning_setting >= -1 and cleaning_setting <= 7):
                raise InvalidActionException(key="invalid_value", parameter="carpet_cleaning", value=cleaning_setting)

            if (
                cleaning_setting == 4
                and (
                    not self.capability.mop_pad_lifting_plus
                    or self.capability.auto_carpet_cleaning
                    or self.capability.carpet_crossing
                )
            ) or (
                cleaning_setting == 6
                and (not self.capability.mop_pad_lifting_plus and not self.capability.auto_carpet_cleaning)
            ):
                raise NotSupportedException(feature="carpet_cleaning_setting")

            index = index + 1
            cleanset = [carpet_object_type, carpet_id, cleaning_setting]

            if self.capability.carpet_cleanset_v3:
                if cleaning_setting == -1 or enabled_settings is None:
                    settings = -1
                else:
                    settings = 0
                    if self.capability.clean_carpets_first and "clean_carpets_first" in enabled_settings:
                        settings |= 1
                    if (
                        self.get_property(DreameVacuumProperty.CARPET_BOOST) is not None
                        and "carpet_boost" in enabled_settings
                    ):
                        settings |= 2
                    if self.capability.intensive_carpet_cleaning and "intensive_carpet_cleaning" in enabled_settings:
                        settings |= 4
                    if self.capability.side_brush_carpet_rotate and "side_brush_carpet_rotate" in enabled_settings:
                        settings |= 8
                    if self.capability.lift_chassis_on_carpet and "lift_chassis_on_carpet" in enabled_settings:
                        settings |= 16

                cleanset.append(settings)
            carpet_cleanset.append(cleanset)

        if carpet_cleanset:
            if self.capability.map:
                current_map = self.status.current_map
                if current_map:
                    if current_map.carpet_cleanset is None:
                        raise UnavailableException(key="unavailable_on_current_map")
                    carpet_cleanset = self._map_manager.editor.set_custom_carpet_cleaning(carpet_cleanset)
                    if not carpet_cleanset:
                        raise NotFoundException(item="carpet", id="selected")

            return self.update_map_data_async({"carpetcleanset": carpet_cleanset})

    def set_floor_material(
        self,
        material: dict[str, list[int]],
        map_id: int = None,
    ) -> dict[str, Any] | None:
        """Update segment floor materials"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager:
            if not map_id:
                if not self.status.selected_map:
                    raise MissingParameterException(parameter="map_id")

                map_id = self.status.selected_map.map_id

            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)

            changed = []
            current_map = self.status.current_map
            current_segments = (
                (current_map.segments or {}) if current_map and map_id == self._map_manager.selected_map.map_id else {}
            )
            for segment_id, segment in (map_data_list[map_id].segments or {}).items():
                key = str(segment_id)
                if key in material and len(material[key]) == 2:
                    value = material[key][0]
                    direction = material[key][1] if self.capability.floor_direction_cleaning and value == 1 else None
                else:
                    value = 0
                    direction = None

                current = current_segments.get(segment_id, segment)
                if (segment.floor_material, segment.floor_material_direction) != (value, direction) or (
                    current.floor_material,
                    current.floor_material_direction,
                ) != (value, direction):
                    changed.append(key)

            if not changed:
                return

            if map_id != self._map_manager.selected_map.map_id:
                if not self.set_selected_map(map_id):
                    raise MapSelectFailedException()

            material_info, carpet_type = self._map_manager.editor.set_floor_material(material, map_id)

            if len(material_info) > 1 and not self.capability.multi_segment_floor_material:
                steps = []
                for key, value in material_info.items():
                    roomcpt = [v for v in (carpet_type or []) if str(v[0]) == key]
                    if not steps:
                        roomcpt = roomcpt + [v for v in (carpet_type or []) if str(v[0]) not in material_info]

                    step = {"nsm": {key: value}, "mapid": map_id}
                    if roomcpt:
                        step["carpetmaterial"] = {"roomcpt": roomcpt}
                    steps.append(step)

                return self.update_map_data_async(steps)

            data = {"nsm": material_info, "mapid": map_id}
            if carpet_type:
                data["carpetmaterial"] = {"roomcpt": carpet_type}
            self.update_map_data_async(data)

    def set_hidden_segments(self, hidden_segments: list[int], map_id=None):
        if not self.capability.segment_visibility:
            raise NotSupportedException(feature="segment_visibility")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if hidden_segments == "" or not hidden_segments:
            hidden_segments = []

        if self._map_manager:
            if not map_id:
                if not self.status.selected_map:
                    raise MissingParameterException(parameter="map_id")

                map_id = self.status.selected_map.map_id

            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)

            if map_id != self._map_manager.selected_map.map_id:
                if not self.set_selected_map(map_id):
                    raise MapSelectFailedException()

            return self.update_map_data_async(
                {"delsr": self._map_manager.editor.set_hidden_segments(hidden_segments, map_id), "mapid": map_id}
            )

    def set_mop_type(
        self,
        mop_type: dict[int, str],
        map_id: int = None,
    ) -> dict[str, Any] | None:
        """Update segment mop types"""
        if not self.capability.auto_change_mop:
            raise NotSupportedException(feature="segment_mop_type")

        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager:
            if not map_id:
                if not self.status.selected_map:
                    raise MissingParameterException(parameter="map_id")

                map_id = self.status.selected_map.map_id

            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)

            if map_id != self._map_manager.selected_map.map_id:
                if not self.set_selected_map(map_id):
                    raise MapSelectFailedException()

            self.update_map_data_async({"RoomMopType": self._map_manager.editor.set_mop_type(mop_type, map_id)})

    def set_segment_type(
        self,
        segment_type: dict[int, int],
        map_id: int = None,
    ) -> dict[str, Any] | None:
        """Update type of segments"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if self._map_manager:
            if not map_id:
                if not self.status.selected_map:
                    raise MissingParameterException(parameter="map_id")

                map_id = self.status.selected_map.map_id

            map_data_list = self.status.map_data_list
            if not map_data_list or map_id not in map_data_list:
                raise NotFoundException(item="map", id=map_id)

            if map_id != self._map_manager.selected_map.map_id and self.capability.lidar_navigation:
                if not self.set_selected_map(map_id):
                    raise MapSelectFailedException()

            segment_info = self._map_manager.editor.set_segment_type(segment_type, map_id)
            if segment_info:
                data = {"nsr": segment_info, "mapid": map_id}
                if (
                    self.capability.auto_rename_segment
                    and not self._protocol.dreame_cloud
                    and all(
                        v.get(MAP_REQUEST_PARAMETER_TYPE) and MAP_PARAMETER_NAME not in v
                        for v in segment_info.values()
                    )
                ):
                    data["autonsr"] = True
                return self.update_map_data_async(data)

    def set_segment_name(self, segment_id: int, segment_type: int, custom_name: str = None) -> dict[str, Any] | None:
        """Update name of a segment on current map"""
        if self.status.has_temporary_map:
            raise UnavailableException(key="unavailable_with_temporary_map")

        if int(segment_type) == 0 and not custom_name:
            raise MissingParameterException(parameter="segment_name")

        if self._map_manager:
            segment_info = self._map_manager.editor.set_segment_name(segment_id, segment_type, custom_name)
            if segment_info:
                data = {"nsr": segment_info}
                if self.status.current_map:
                    data["mapid"] = self.status.current_map.map_id
                return self.update_map_data_async(data)

    def set_segment_order(self, segment_id: int, order: int) -> dict[str, Any] | None:
        """Update cleaning order of a segment on current map"""
        if self._map_manager and not self.status.has_temporary_map:
            cleaning_sequence = self._map_manager.editor.set_segment_order(segment_id, order)
            return self.update_map_data_async(
                {"cleanareaorder": [{str(item): i} for i, item in enumerate(cleaning_sequence, 1)]}
                if self.status.cleaning_sequence_v2
                else {"cleanOrder": cleaning_sequence}
            )

    def set_segment_suction_level(self, segment_id: int, suction_level: int) -> dict[str, Any] | None:
        """Update suction level of a segment on current map"""
        if self._map_manager and not self.status.has_temporary_map:
            return self.set_cleanset(self._map_manager.editor.set_segment_suction_level(segment_id, suction_level))

    def _water_volume_to_wetness(self, water_volume: int) -> int:
        """Convert water volume or mop pad humidity of a segment to its wetness level"""
        if self.capability.mop_clean_frequency:
            low, high, mid = (2, 14, 8) if self.capability.self_wash_base else (5, 15, 10)
        else:
            low, high, mid = 5, 27, 16

        if water_volume == 1:
            return low
        if water_volume == 3:
            return high
        return mid

    def set_segment_water_volume(self, segment_id: int, water_volume: int) -> dict[str, Any] | None:
        """Update water volume of a segment on current map"""
        if not self.capability.self_wash_base and self._map_manager and not self.status.has_temporary_map:
            if self.capability.wetness_level:
                return self.set_cleanset(
                    self._map_manager.editor.set_segment_wetness_level(
                        segment_id, self._water_volume_to_wetness(water_volume)
                    )
                )

            return self.set_cleanset(self._map_manager.editor.set_segment_water_volume(segment_id, water_volume))

    def set_segment_mop_pad_humidity(self, segment_id: int, mop_pad_humidity: int) -> dict[str, Any] | None:
        """Update mop pad humidity of a segment on current map"""
        if self.capability.self_wash_base and self._map_manager and not self.status.has_temporary_map:
            if self.capability.wetness_level:
                return self.set_cleanset(
                    self._map_manager.editor.set_segment_wetness_level(
                        segment_id, self._water_volume_to_wetness(mop_pad_humidity)
                    )
                )

            return self.set_cleanset(self._map_manager.editor.set_segment_water_volume(segment_id, mop_pad_humidity))

    def set_segment_wetness_level(self, segment_id: int, wetness_level: int) -> dict[str, Any] | None:
        """Update wetness level of a segment on current map"""
        if self.capability.wetness_level and self._map_manager and not self.status.has_temporary_map:
            return self.set_cleanset(
                self._map_manager.editor.set_segment_wetness_level(segment_id, int(wetness_level))
            )

    def set_segment_cleaning_mode(self, segment_id: int, cleaning_mode: int) -> dict[str, Any] | None:
        """Update mop pad humidity of a segment on current map"""
        if self._map_manager and not self.status.has_temporary_map:
            return self.set_cleanset(self._map_manager.editor.set_segment_cleaning_mode(segment_id, cleaning_mode))

    def set_segment_custom_mopping_route(self, segment_id: int, custom_mopping_route: int) -> dict[str, Any] | None:
        """Update custom mopping route of a segment on current map"""
        if (
            self.capability.self_wash_base
            and self.capability.custom_mopping_route
            and self._map_manager
            and not self.status.has_temporary_map
        ):
            return self.set_cleanset(
                self._map_manager.editor.set_segment_custom_mopping_route(segment_id, custom_mopping_route)
            )

    def set_segment_cleaning_route(self, segment_id: int, cleaning_route: int) -> dict[str, Any] | None:
        """Update cleaning route of a segment on current map"""
        if (
            self.capability.self_wash_base
            and self.capability.cleaning_route
            and self._map_manager
            and not self.status.has_temporary_map
        ):
            return self.set_cleanset(self._map_manager.editor.set_segment_cleaning_route(segment_id, cleaning_route))

    def set_segment_cleaning_times(self, segment_id: int, cleaning_times: int) -> dict[str, Any] | None:
        """Update cleaning times of a segment on current map."""
        if self.status.started:
            raise UnavailableException(key="unavailable_while_running")

        if self._map_manager and not self.status.has_temporary_map:
            return self.set_cleanset(self._map_manager.editor.set_segment_cleaning_times(segment_id, cleaning_times))

    def set_segment_mop_temperature(self, segment_id: int, mop_temperature: int) -> dict[str, Any] | None:
        """Update mop temperature of a segment on current map"""
        if self._map_manager and not self.status.has_temporary_map:
            return self.set_cleanset(self._map_manager.editor.set_segment_mop_temperature(segment_id, mop_temperature))

    def set_segment_mop_pressure(self, segment_id: int, mop_pressure: int) -> dict[str, Any] | None:
        """Update mop pressure of a segment on current map"""
        if self._map_manager and not self.status.has_temporary_map:
            return self.set_cleanset(self._map_manager.editor.set_segment_mop_pressure(segment_id, mop_pressure))

    def set_segment_floor_material(
        self, segment_id: int, floor_material: int, direction: int = None
    ) -> dict[str, Any] | None:
        """Update floor material of a segment on current map"""
        if self._map_manager and not self.status.has_temporary_map:
            if (
                floor_material > 4
                and floor_material < 8
                and not (self.capability.carpet_material and self.capability.carpet_type)
            ):
                raise NotSupportedException(feature="carpet_floor_material")

            if not self.status.segments or segment_id not in self.status.segments:
                raise NotFoundException(item="segment", id=segment_id)

            if not self.capability.floor_direction_cleaning:
                direction = None
            else:
                if floor_material != 1:
                    direction = None
                elif direction is None:
                    segment = self.status.segments[segment_id]
                    direction = (
                        segment.floor_material_rotated_direction
                        if segment.floor_material_rotated_direction is not None
                        else (
                            0
                            if self.status.current_map.rotation == 0 or self.status.current_map.rotation == 90
                            else 90
                        )
                    )

            floor_material, carpet_type = self._map_manager.editor.set_segment_floor_material(
                segment_id, floor_material, direction
            )

            data = {"nsm": floor_material}
            if self.status.selected_map:
                data["mapid"] = self.status.selected_map.map_id
            if carpet_type:
                data["carpetmaterial"] = {"roomcpt": carpet_type}
            self.update_map_data_async(data)

    def set_segment_floor_material_direction(
        self, segment_id: int, floor_material_direction: int
    ) -> dict[str, Any] | None:
        """Update floor material direction of a segment on current map"""
        if self.capability.floor_direction_cleaning and self._map_manager and not self.status.has_temporary_map:
            if not self.status.segments or segment_id not in self.status.segments:
                raise NotFoundException(item="segment", id=segment_id)

            floor_material, carpet_type = self._map_manager.editor.set_segment_floor_material(
                segment_id, 1, floor_material_direction
            )

            data = {"nsm": floor_material}
            if self.status.selected_map:
                data["mapid"] = self.status.selected_map.map_id
            if carpet_type:
                data["carpetmaterial"] = {"roomcpt": carpet_type}
            self.update_map_data_async(data)

    def set_segment_visibility(self, segment_id: int, visibility: int) -> dict[str, Any] | None:
        """Update visibility of a segment on current map"""
        if self.capability.segment_visibility and self._map_manager and not self.status.has_temporary_map:
            return self.update_map_data_async(
                {"delsr": self._map_manager.editor.set_segment_visibility(segment_id, int(visibility))}
            )

    def set_segment_mop_type(self, segment_id: int, mop_type: str) -> dict[str, Any] | None:
        """Update mop type of a segment on current map"""
        if self.capability.auto_change_mop and self._map_manager and not self.status.has_temporary_map:
            return self.update_map_data_async(
                {"RoomMopType": self._map_manager.editor.set_segment_mop_type(segment_id, mop_type)}
            )

    @property
    def _update_interval(self) -> float:
        """Dynamic update interval of the device for the timer."""
        now = time.time()
        if self._last_update_failed:
            dt = now - self._last_update_failed
            if dt <= 60:
                return 5
            if dt <= 300:
                return 10
            return 30

        if (
            self.status.map_backup_status == DreameVacuumMapBackupStatus.RUNNING.value
            or self.status.map_recovery_status == DreameVacuumMapRecoveryStatus.RUNNING.value
        ):
            return 2

        if now - self._last_change <= 60 or self.status.active or self.status.started:
            return 3 if self.status.active or not self._protocol.prefer_cloud else 5

        interval = 10 if self._protocol.prefer_cloud else 5
        return min(self._map_update_interval, interval) if self._map_manager else interval

    @property
    def _map_update_interval(self) -> float:
        """Dynamic map update interval for the map manager."""
        if self._map_manager:
            if self._protocol.dreame_cloud:
                return 5 if self.status.active else 30
            now = time.time()
            if now - self._last_map_request <= 120 or now - self._last_change <= 60:
                return 2.5 if self.status.active or self.status.started else 5
            return 3 if self.status.running else 10 if self.status.active else 30
        return -1

    @property
    def name(self) -> str:
        """Return the name of the device."""
        return self._name

    @property
    def device_connected(self) -> bool:
        """Return connection status of the device."""
        return self._protocol.connected

    @property
    def cloud_connected(self) -> bool:
        """Return connection status of the device."""
        return (
            self._protocol.cloud
            and self._protocol.cloud.connected
            and (not self._protocol.prefer_cloud or self.device_connected)
        )


_NAMED_ATTRIBUTES = {
    "ERROR": NamedAttribute(),
    "LOW_WATER_WARNING": NamedAttribute(),
    "STATUS": NamedAttribute(format=str),
    "AUTO_EMPTY_STATUS": NamedAttribute(),
    "MAP_RECOVERY_STATUS": NamedAttribute(),
    "MAP_BACKUP_STATUS": NamedAttribute(),
    "CLEAN_WATER_TANK_STATUS": NamedAttribute(),
    "DIRTY_WATER_TANK_STATUS": NamedAttribute(),
    "DUST_BAG_STATUS": NamedAttribute(),
    "DETERGENT_STATUS": NamedAttribute(),
    "STATION_DRAINAGE_STATUS": NamedAttribute(),
    "HOT_WATER_STATUS": NamedAttribute(),
    "DUST_BAG_DRYING_STATUS": NamedAttribute(),
    "RELOCATION_STATUS": NamedAttribute(),
    "WATER_VOLUME": NamedAttribute("customized", format=str.capitalize),
    "SUCTION_LEVEL": NamedAttribute("customized", format=str.capitalize),
    "CLEANING_MODE": NamedAttribute("customized"),
    "MOP_WASH_LEVEL": NamedAttribute("available"),
    "VOICE_ASSISTANT_LANGUAGE": NamedAttribute("always", "voice_assistant"),
    "CLEANGENIUS_MODE": NamedAttribute("available"),
    "WATER_TEMPERATURE": NamedAttribute("available"),
    "CLEANING_ROUTE": NamedAttribute("customized"),
    "CLEANGENIUS": NamedAttribute("available"),
    "MOPPING_TYPE": NamedAttribute("available"),
    "WIDER_CORNER_COVERAGE": NamedAttribute("available"),
    "CARPET_CLEANING": NamedAttribute("available"),
    "CARPET_SENSITIVITY": NamedAttribute("available"),
    "MOP_PAD_SWING": NamedAttribute("available"),
    "MOP_EXTEND_FREQUENCY": NamedAttribute("available"),
    "AUTO_REWASHING": NamedAttribute("available", options="second_cleaning_list"),
    "AUTO_RECLEANING": NamedAttribute("available", options="second_cleaning_list"),
    "MOP_PRESSURE": NamedAttribute("available", "mop_pressure"),
    "MOP_TEMPERATURE": NamedAttribute("available", "mop_temperature"),
    "LOW_LYING_AREA_FREQUENCY": NamedAttribute("always", "low_lying_area_frequency"),
    "SCRAPER_FREQUENCY": NamedAttribute("always", "scraper_frequency"),
    "AUTO_LDS_COVERAGE": NamedAttribute("available"),
    "SELF_CLEAN_FREQUENCY": NamedAttribute("available"),
    "OBSTACLE_CROSSING": NamedAttribute("always"),
    "STREAMING_VOICE_PROMPT": NamedAttribute("always"),
    "STAIN_RECOGNITION": NamedAttribute("available", "stain_recognition"),
}


class DreameVacuumDeviceStatus:
    """Helper class for device status and int enum type properties.
    This class is used for determining various states of the device by its properties.
    Determined states are used by multiple validation and rendering condition checks.
    Almost of the rules are extracted from mobile app that has a similar class with same purpose.
    """

    def __init__(self, device):
        self._device: DreameVacuumDevice = device
        self._cleaning_history = None
        self._cleaning_history_attrs = None
        self._last_cleaning_time = None
        self._cruising_history = None
        self._cruising_history_attrs = None
        self._last_cruising_time = None
        self._history_map_data: dict[str, MapData] = {}
        self._previous_cleaning_sequence: dict[int, list[int]] = {}
        self._last_updated_time: dict[str, int] = {}
        self._drying_time = None

        self.suction_level_list = {v: k for k, v in SUCTION_LEVEL_CODE_TO_NAME.items()}
        self.water_volume_list = {v: k for k, v in WATER_VOLUME_CODE_TO_NAME.items()}
        self.mop_pad_humidity_list = {v: k for k, v in MOP_PAD_HUMIDITY_CODE_TO_NAME.items()}
        self.cleaning_mode_list = {v: k for k, v in CLEANING_MODE_CODE_TO_NAME.items()}
        self.carpet_sensitivity_list = {v: k for k, v in CARPET_SENSITIVITY_CODE_TO_NAME.items()}
        self.carpet_cleaning_list = {v: k for k, v in CARPET_CLEANING_CODE_TO_NAME.items()}
        self.mop_wash_level_list = {v: k for k, v in MOP_WASH_LEVEL_TO_NAME.items()}
        self.mop_clean_frequency_list = {v: k for k, v in MOP_CLEAN_FREQUENCY_TO_NAME.items()}
        self.mopping_type_list = {v: k for k, v in MOPPING_TYPE_TO_NAME.items()}
        self.wider_corner_coverage_list = {v: k for k, v in WIDER_CORNER_COVERAGE_TO_NAME.items()}
        self.mop_pad_swing_list = {v: k for k, v in MOP_PAD_SWING_TO_NAME.items()}
        self.mop_extend_frequency_list = {v: k for k, v in MOP_EXTEND_FREQUENCY_TO_NAME.items()}
        self.second_cleaning_list = {v: k for k, v in SECOND_CLEANING_TO_NAME.items()}
        self.cleaning_route_list = {v: k for k, v in CLEANING_ROUTE_TO_NAME.items()}
        self.custom_mopping_route_list = {v: k for k, v in CUSTOM_MOPPING_ROUTE_TO_NAME.items()}
        self.cleangenius_list = {v: k for k, v in CLEANGENIUS_TO_NAME.items()}
        self.washing_mode_list = {v: k for k, v in WASHING_MODE_TO_NAME.items()}
        self.cleangenius_mode_list = {v: k for k, v in CLEANGENIUS_MODE_TO_NAME.items()}
        self.water_temperature_list = {v: k for k, v in WATER_TEMPERATURE_TO_NAME.items()}
        self.self_clean_frequency_list = {v: k for k, v in SELF_CLEAN_FREQUENCY_TO_NAME.items()}
        self.floor_material_list = {v: k for k, v in FLOOR_MATERIAL_CODE_TO_NAME.items()}
        self.floor_material_direction_list = {v: k for k, v in FLOOR_MATERIAL_DIRECTION_CODE_TO_NAME.items()}
        self.visibility_list = {v: k for k, v in SEGMENT_VISIBILITY_CODE_TO_NAME.items()}
        self.voice_assistant_language_list = {v: k for k, v in VOICE_ASSISTANT_LANGUAGE_TO_NAME.items()}
        self.mop_pressure_list = {v: k for k, v in MOP_PRESSURE_TO_NAME.items()}
        self.mop_temperature_list = {v: k for k, v in MOP_TEMPERATURE_TO_NAME.items()}
        self.low_lying_area_frequency_list = {v: k for k, v in LOW_LYING_AREA_FREQUENCY_TO_NAME.items()}
        self.scraper_frequency_list = {v: k for k, v in SCRAPER_FREQUENCY_TO_NAME.items()}
        self.auto_lds_coverage_list = {v: k for k, v in AUTO_LDS_COVERAGE_TO_NAME.items()}
        self.obstacle_crossing_list = {v: k for k, v in OBSTACLE_CROSSING_TO_NAME.items()}
        self.streaming_voice_prompt_list = {v: k for k, v in STREAMING_VOICE_PROMPT_TO_NAME.items()}
        self.stain_recognition_list = {v: k for k, v in STAIN_RECOGNITION_TO_NAME.items()}
        self.drying_time_list = {f"{i}h": i for i in range(2, 5)}
        self.auto_empty_mode_list = {}
        self.segment_cleaning_mode_list = {}
        self.segment_cleaning_route_list = {}
        self.cleaning_mode = None
        self.mop_pad_humidity = 1
        self.previous_self_clean_area = None
        self.previous_self_clean_time = 25
        self.self_clean_area_min = 10
        self.self_clean_area_max = 35
        self.self_clean_area_default = 20
        self.self_clean_time_min = 10
        self.self_clean_time_max = 50
        self.self_clean_time_default = None
        self.self_clean_value = None
        self.ai_policy_accepted = False
        self.go_to_zone: GoToZoneSettings = None
        self.cleanup_completed: bool = False
        self.cleanup_started: bool = False

        self.stream_status = None
        self.stream_session = None

        self.faults = []
        self.dnd_tasks = None
        self.schedule = []
        self.off_peak_charging_config = None
        self.shortcuts = None
        self.cleaning_progress_info = None

    def _get_property(self, prop: DreameVacuumProperty) -> Any:
        """Helper function for accessing a property from device"""
        return self._device.get_property(prop)

    @property
    def _capability(self) -> DreameVacuumDeviceCapability:
        """Helper property for accessing device capabilities"""
        return self._device.capability

    @property
    def _map_manager(self) -> DreameMapVacuumMapManager | None:
        """Helper property for accessing map manager from device"""
        return self._device._map_manager

    @property
    def _device_connected(self) -> bool:
        """Helper property for accessing device connection status"""
        return self._device.device_connected

    @property
    def serial_number(self) -> int:
        """Return serial number of the device."""
        return self._get_property(DreameVacuumProperty.SERIAL_NUMBER)

    @property
    def battery_level(self) -> int:
        """Return battery level of the device."""
        battery_level = self._get_property(DreameVacuumProperty.BATTERY_LEVEL)
        return int(battery_level) if battery_level else 100

    @property
    def battery_charge_level(self) -> int:
        """Return max battery charge level of the device."""
        battery_charge_level = self._get_property(DreameVacuumProperty.BATTERY_CHARGE_LEVEL)
        return int(battery_charge_level) if battery_charge_level else 100

    @property
    def volume(self) -> int:
        """Return sound volume level of the device."""
        volume = self._get_property(DreameVacuumProperty.VOLUME)
        return int(volume) if volume else 0

    @property
    def suction_level(self) -> DreameVacuumSuctionLevel:
        """Return suction level of the device."""
        value = self._get_property(DreameVacuumProperty.SUCTION_LEVEL)
        if value is not None and value in DreameVacuumSuctionLevel._value2member_map_:
            return DreameVacuumSuctionLevel(value)
        if value is not None:
            _LOGGER.debug("SUCTION_LEVEL not supported: %s", value)
        return DreameVacuumSuctionLevel.UNKNOWN

    @property
    def suction_level_name(self) -> str:
        """Return suction level as string for translation."""
        return SUCTION_LEVEL_CODE_TO_NAME.get(self.suction_level, STATE_UNKNOWN)

    @property
    def water_volume(self) -> DreameVacuumWaterVolume:
        """Return water volume of the device."""
        if self._capability.self_wash_base:
            if self.mop_pad_humidity is None:
                if self._capability.wetness_level:
                    wetness_level = self.wetness_level
                    if wetness_level > 32:
                        if wetness_level > 200:
                            return DreameVacuumMopPadHumidity.WET
                        elif wetness_level < 200:
                            return DreameVacuumMopPadHumidity.SLIGHTLY_DRY
                    else:
                        if wetness_level > (14 if self._capability.mop_clean_frequency else 26):
                            return DreameVacuumMopPadHumidity.WET
                        elif wetness_level < 6:
                            return DreameVacuumMopPadHumidity.SLIGHTLY_DRY
                    return DreameVacuumMopPadHumidity.MOIST
                return DreameVacuumMopPadHumidity.UNKNOWN
            return DreameVacuumMopPadHumidity(self.mop_pad_humidity)

        value = self._get_property(DreameVacuumProperty.WATER_VOLUME)
        if value is not None and value in DreameVacuumWaterVolume._value2member_map_:
            return DreameVacuumWaterVolume(value)
        if value is not None:
            _LOGGER.debug("WATER_VOLUME not supported: %s", value)
        return DreameVacuumWaterVolume.UNKNOWN

    @property
    def water_volume_name(self) -> str:
        """Return water volume as string for translation."""
        return WATER_VOLUME_CODE_TO_NAME.get(self.water_volume, STATE_UNKNOWN)

    @property
    def mop_pad_humidity_name(self) -> str:
        """Return mop pad humidity as string for translation."""
        return MOP_PAD_HUMIDITY_CODE_TO_NAME.get(DreameVacuumMopPadHumidity(self.mop_pad_humidity), STATE_UNKNOWN)

    @property
    def cleaning_mode_name(self) -> str:
        """Return cleaning mode as string for translation."""
        return CLEANING_MODE_CODE_TO_NAME.get(self.cleaning_mode, STATE_UNKNOWN)

    @property
    def wetness_level(self) -> int:
        """Return wetness level of the device."""
        if self._capability.wetness:
            level = self._get_property(
                DreameVacuumProperty.ONBOARD_WETNESS_LEVEL
                if self._capability.onboard_wetness_level
                else DreameVacuumProperty.WETNESS_LEVEL
            )
            return level if level else 16

    @property
    def status(self) -> DreameVacuumStatus:
        """Return status of the device."""
        value = self._get_property(DreameVacuumProperty.STATUS)
        if value is not None and value in DreameVacuumStatus._value2member_map_:
            if self.go_to_zone and value == DreameVacuumStatus.ZONE_CLEANING.value:
                return DreameVacuumStatus.CRUISING_POINT
            if value == DreameVacuumStatus.CHARGING.value and not self.charging:
                return DreameVacuumStatus.IDLE
            return DreameVacuumStatus(value)
        if value is not None:
            _LOGGER.debug("STATUS not supported: %s", value)
        return DreameVacuumStatus.UNKNOWN

    @property
    def status_name(self) -> str:
        """Return status as string for translation."""
        return STATUS_CODE_TO_NAME.get(self.status, STATE_UNKNOWN)

    @property
    def task_status(self) -> DreameVacuumTaskStatus:
        """Return task status of the device."""
        value = self._get_property(DreameVacuumProperty.TASK_STATUS)
        if value is not None and value in DreameVacuumTaskStatus._value2member_map_:
            if self.go_to_zone:
                if value == DreameVacuumTaskStatus.ZONE_CLEANING.value:
                    return DreameVacuumTaskStatus.CRUISING_POINT
                if value == DreameVacuumTaskStatus.ZONE_CLEANING_PAUSED.value:
                    return DreameVacuumTaskStatus.CRUISING_POINT_PAUSED
            return DreameVacuumTaskStatus(value)
        if value is not None:
            _LOGGER.debug("TASK_STATUS not supported: %s", value)
        return DreameVacuumTaskStatus.UNKNOWN

    @property
    def task_status_name(self) -> str:
        """Return task status as string for translation."""
        return TASK_STATUS_CODE_TO_NAME.get(self.task_status, STATE_UNKNOWN)

    @property
    def water_tank(self) -> DreameVacuumWaterTank:
        """Return water tank of the device."""
        value = self._get_property(DreameVacuumProperty.WATER_TANK)
        if value is not None:
            if value == 3:
                return DreameVacuumWaterTank.INSTALLED
            if self.mop_in_station:
                return DreameVacuumWaterTank.IN_STATION
            if value == 2:
                return DreameVacuumWaterTank.MOP_INSTALLED

            if value in DreameVacuumWaterTank._value2member_map_:
                return DreameVacuumWaterTank(value)
        if value is not None:
            _LOGGER.debug("WATER_TANK not supported: %s", value)
        return DreameVacuumWaterTank.UNKNOWN

    @property
    def water_tank_name(self) -> str:
        """Return water tank as string for translation."""
        return WATER_TANK_CODE_TO_NAME.get(self.water_tank, STATE_UNKNOWN)

    @property
    def mop_pad_name(self) -> str:
        """Return mop pad as string for translation."""
        return self.water_tank_name

    @property
    def charging_status(self) -> DreameVacuumChargingStatus:
        """Return charging status of the device."""
        value = self._get_property(DreameVacuumProperty.CHARGING_STATUS)
        if value is not None and value in DreameVacuumChargingStatus._value2member_map_:
            value = DreameVacuumChargingStatus(value)
            # Charging status complete is not present on older firmwares
            if value is DreameVacuumChargingStatus.CHARGING and self.battery_level == self.battery_charge_level:
                return DreameVacuumChargingStatus.CHARGING_COMPLETED
            return value
        if value is not None:
            _LOGGER.debug("CHARGING_STATUS not supported: %s", value)
        return DreameVacuumChargingStatus.UNKNOWN

    @property
    def charging_status_name(self) -> str:
        """Return charging status as string for translation."""
        return CHARGING_STATUS_CODE_TO_NAME.get(self.charging_status, STATE_UNKNOWN)

    @property
    def auto_empty_status(self) -> DreameVacuumAutoEmptyStatus:
        """Return auto empty status of the device."""
        value = self._get_property(DreameVacuumProperty.AUTO_EMPTY_STATUS)
        if value is not None and value in DreameVacuumAutoEmptyStatus._value2member_map_:
            if value is DreameVacuumAutoEmptyStatus.ACTIVE.value and not self.docked:
                return DreameVacuumAutoEmptyStatus.IDLE
            return DreameVacuumAutoEmptyStatus(value)
        if value is not None:
            _LOGGER.debug("AUTO_EMPTY_STATUS not supported: %s", value)
        return DreameVacuumAutoEmptyStatus.UNKNOWN

    @property
    def auto_empty_status_name(self) -> str:
        """Return auto empty status as string for translation."""
        return AUTO_EMPTY_STATUS_TO_NAME.get(self.auto_empty_status, STATE_UNKNOWN)

    @property
    def relocation_status(self) -> DreameVacuumRelocationStatus:
        """Return relocation status of the device."""
        value = self._get_property(DreameVacuumProperty.RELOCATION_STATUS)
        if value is not None and value in DreameVacuumRelocationStatus._value2member_map_:
            return DreameVacuumRelocationStatus(value)
        if value is not None:
            _LOGGER.debug("RELOCATION_STATUS not supported: %s", value)
        return DreameVacuumRelocationStatus.UNKNOWN

    @property
    def relocation_status_name(self) -> str:
        """Return relocation status as string for translation."""
        return RELOCATION_STATUS_CODE_TO_NAME.get(self.relocation_status, STATE_UNKNOWN)

    @property
    def self_wash_base_status(self) -> DreameVacuumSelfWashBaseStatus:
        """Return self-wash base status of the device."""
        value = self._get_property(DreameVacuumProperty.SELF_WASH_BASE_STATUS)
        if value is not None and value in DreameVacuumSelfWashBaseStatus._value2member_map_:
            return DreameVacuumSelfWashBaseStatus(value)
        if value is not None:
            _LOGGER.debug("SELF_WASH_BASE_STATUS not supported: %s", value)
        return DreameVacuumSelfWashBaseStatus.UNKNOWN

    @property
    def self_wash_base_status_name(self) -> str:
        """Return self-wash base status as string for translation."""
        return SELF_WASH_BASE_STATUS_TO_NAME.get(self.self_wash_base_status, STATE_UNKNOWN)

    @property
    def dust_collection(self) -> DreameVacuumDustCollection:
        value = self._get_property(DreameVacuumProperty.DUST_COLLECTION)
        if value is not None and value in DreameVacuumDustCollection._value2member_map_:
            return DreameVacuumDustCollection(value)
        if value is not None:
            _LOGGER.debug("DUST_COLLECTION not supported: %s", value)
        return DreameVacuumDustCollection.UNKNOWN

    @property
    def dust_collection_name(self) -> str:
        """Return dust collection as string for translation."""
        return DUST_COLLECTION_TO_NAME.get(self.dust_collection, STATE_UNKNOWN)

    @property
    def carpet_sensitivity(self) -> DreameVacuumCarpetSensitivity:
        """Return carpet sensitivity of the device."""
        value = self._get_property(DreameVacuumProperty.CARPET_SENSITIVITY)
        if value is not None and value in DreameVacuumCarpetSensitivity._value2member_map_:
            return DreameVacuumCarpetSensitivity(value)
        if value is not None:
            _LOGGER.debug("CARPET_SENSITIVITY not supported: %s", value)
        return DreameVacuumCarpetSensitivity.UNKNOWN

    @property
    def carpet_sensitivity_name(self) -> str:
        """Return carpet sensitivity as string for translation."""
        return CARPET_SENSITIVITY_CODE_TO_NAME.get(self.carpet_sensitivity, STATE_UNKNOWN)

    @property
    def carpet_cleaning(self) -> DreameVacuumCarpetCleaning:
        """Return carpet cleaning of the device."""
        value = self._get_property(DreameVacuumProperty.CARPET_CLEANING)

        if (
            not self.carpet_recognition
            and self._capability.mop_pad_lifting_plus
            and self._capability.auto_carpet_cleaning
        ):
            return DreameVacuumCarpetCleaning.IGNORE
        elif value == 6 or (value == 3 and self._capability.mop_pad_unmounting and not self.auto_mount_mop):
            return DreameVacuumCarpetCleaning.ADAPTATION

        if value is not None and value in DreameVacuumCarpetCleaning._value2member_map_:
            return DreameVacuumCarpetCleaning(value)
        if value is not None:
            _LOGGER.debug("CARPET_CLEANING not supported: %s", value)
        return DreameVacuumCarpetCleaning.UNKNOWN

    @property
    def carpet_cleaning_name(self) -> str:
        """Return carpet cleaning as string for translation."""
        return CARPET_CLEANING_CODE_TO_NAME.get(self.carpet_cleaning, STATE_UNKNOWN)

    @property
    def state(self) -> DreameVacuumState:
        """Return state of the device."""
        if self.has_error:
            return DreameVacuumState.ERROR

        value = self._get_property(DreameVacuumProperty.STATE)
        if value == 0:
            value = DreameVacuumState.CHARGING_COMPLETED.value
        if (
            value is not None
            and int(value) > 18
            and not self._capability.new_state
            and value in DreameVacuumStateOld._value2member_map_
        ):
            value = DreameVacuumState[DreameVacuumStateOld(value).name].value

        if value is not None and value in DreameVacuumState._value2member_map_:
            if self.go_to_zone and (
                value == DreameVacuumState.IDLE
                or value == DreameVacuumState.SWEEPING.value
                or value == DreameVacuumState.MOPPING.value
                or value == DreameVacuumState.SWEEPING_AND_MOPPING.value
            ):
                if self.paused:
                    return DreameVacuumState.MONITORING_PAUSED
                return DreameVacuumState.MONITORING
            vacuum_state = DreameVacuumState(value)
            ## Determine state as implemented on the app
            if vacuum_state is DreameVacuumState.IDLE:
                if self.started or self.cleaning_paused or self.fast_mapping_paused:
                    return DreameVacuumState.PAUSED
                elif self.docked:
                    if self.washing:
                        return DreameVacuumState.WASHING
                    if self.washing_paused:
                        return DreameVacuumState.WASHING_PAUSED
                    if self.drying:
                        return DreameVacuumState.DRYING
                    if self.charging:
                        return DreameVacuumState.CHARGING
                    ## This is for compatibility with various lovelace vacuum cards
                    ## Device will report idle when charging is completed and vacuum card will display return to dock icon even when robot is docked
                    if self.charging_status is DreameVacuumChargingStatus.CHARGING_COMPLETED:
                        return DreameVacuumState.CHARGING_COMPLETED
            return vacuum_state

        if value is not None:
            _LOGGER.debug("STATE not supported: %s", value)
        return DreameVacuumState.UNKNOWN

    @property
    def state_name(self) -> str:
        """Return state as string for translation."""
        return STATE_CODE_TO_STATE.get(self.state, STATE_UNKNOWN)

    @property
    def mop_wash_level(self) -> DreameVacuumMopWashLevel:
        """Return mop wash level of the device."""
        if self._capability.self_wash_base:
            value = self._get_property(DreameVacuumProperty.MOP_WASH_LEVEL)
            if value is not None and value in DreameVacuumMopWashLevel._value2member_map_:
                return DreameVacuumMopWashLevel(value)
            if value is not None:
                _LOGGER.debug("MOP_WASH_LEVEL not supported: %s", value)
            return DreameVacuumMopWashLevel.UNKNOWN

    @property
    def mop_wash_level_name(self) -> str:
        """Return mop wash level as string for translation."""
        return MOP_WASH_LEVEL_TO_NAME.get(self.mop_wash_level, STATE_UNKNOWN)

    @property
    def mop_clean_frequency(self) -> DreameVacuumMopCleanFrequency:
        """Return mop clean frequency of the device."""
        if self._capability.self_wash_base and self._capability.mop_clean_frequency:
            value = self.self_clean_value
            if value == 0:
                return DreameVacuumMopCleanFrequency.BY_ROOM
            if value is not None and value in DreameVacuumMopCleanFrequency._value2member_map_:
                return DreameVacuumMopCleanFrequency(value)
            if value is not None:
                _LOGGER.debug("MOP_CLEAN_FREQUENCY not supported: %s", value)
            return DreameVacuumMopCleanFrequency.UNKNOWN

    @property
    def mop_clean_frequency_name(self) -> str:
        """Return mop clean frequency as string for translation."""
        return MOP_CLEAN_FREQUENCY_TO_NAME.get(self.mop_clean_frequency, STATE_UNKNOWN)

    @property
    def mopping_type(self) -> DreameVacuumMoppingType:
        value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOPPING_TYPE)
        if value is not None:
            if value in DreameVacuumMoppingType._value2member_map_:
                return DreameVacuumMoppingType(value)
            _LOGGER.debug("MOPPING_TYPE not supported: %s", value)
            return DreameVacuumMoppingType.UNKNOWN
        return None

    @property
    def mopping_type_name(self) -> str:
        """Return moping type as string for translation."""
        if self.mopping_type is not None and self.mopping_type in DreameVacuumMoppingType._value2member_map_:
            return MOPPING_TYPE_TO_NAME.get(DreameVacuumMoppingType(self.mopping_type), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def stream_status_name(self) -> str:
        """Return camera stream status as string for translation."""
        return STREAM_STATUS_TO_NAME.get(self.stream_status, STATE_UNKNOWN)

    @property
    def wider_corner_coverage(self) -> DreameVacuumWiderCornerCoverage:
        value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.WIDER_CORNER_COVERAGE)
        if value is not None and value < 0:
            value = 0
        if value is not None and value in DreameVacuumWiderCornerCoverage._value2member_map_:
            return DreameVacuumWiderCornerCoverage(value)
        if value is not None:
            _LOGGER.debug("WIDER_CORNER_COVERAGE not supported: %s", value)
        return DreameVacuumWiderCornerCoverage.UNKNOWN

    @property
    def wider_corner_coverage_name(self) -> str:
        """Return wider corner coverage as string for translation."""
        wider_corner_coverage = 0 if self.wider_corner_coverage < 0 else self.wider_corner_coverage
        if (
            wider_corner_coverage is not None
            and wider_corner_coverage in DreameVacuumWiderCornerCoverage._value2member_map_
        ):
            return WIDER_CORNER_COVERAGE_TO_NAME.get(
                DreameVacuumWiderCornerCoverage(wider_corner_coverage), STATE_UNKNOWN
            )
        return STATE_UNKNOWN

    @property
    def mop_pad_swing(self) -> DreameVacuumMopPadSwing:
        if self._capability.mop_pad_swing:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOP_PAD_SWING)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumMopPadSwing._value2member_map_:
                return DreameVacuumMopPadSwing(value)
            if value is not None:
                _LOGGER.debug("MOP_PAD_SWING not supported: %s", value)
            return DreameVacuumMopPadSwing.UNKNOWN

    @property
    def mop_pad_swing_name(self) -> str:
        """Return mop pad swing as string for translation."""
        mop_pad_swing = 0 if self.mop_pad_swing < 0 else self.mop_pad_swing
        if mop_pad_swing is not None and mop_pad_swing in DreameVacuumMopPadSwing._value2member_map_:
            return MOP_PAD_SWING_TO_NAME.get(DreameVacuumMopPadSwing(mop_pad_swing), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def mop_extend_frequency(self) -> DreameVacuumMopExtendFrequency:
        if self._capability.mop_extend:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOP_EXTEND_FREQUENCY)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumMopExtendFrequency._value2member_map_:
                return DreameVacuumMopExtendFrequency(value)
            if value is not None:
                _LOGGER.debug("MOP_EXTEND_FREQUENCY not supported: %s", value)
            return DreameVacuumMopExtendFrequency.UNKNOWN

    @property
    def mop_extend_frequency_name(self) -> str:
        """Return mop extend frequency as string for translation."""
        mop_extend_frequency = 0 if self.mop_extend_frequency < 0 else self.mop_extend_frequency
        if (
            mop_extend_frequency is not None
            and mop_extend_frequency in DreameVacuumMopExtendFrequency._value2member_map_
        ):
            return MOP_EXTEND_FREQUENCY_TO_NAME.get(
                DreameVacuumMopExtendFrequency(mop_extend_frequency), STATE_UNKNOWN
            )
        return STATE_UNKNOWN

    @property
    def auto_recleaning(self) -> DreameVacuumSecondCleaning:
        if self._capability.auto_recleaning:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_RECLEANING)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumSecondCleaning._value2member_map_:
                return DreameVacuumSecondCleaning(value)
            if value is not None:
                _LOGGER.debug("AUTO_RECLEANING not supported: %s", value)
            return DreameVacuumSecondCleaning.UNKNOWN

    @property
    def auto_recleaning_name(self) -> str:
        """Return auto recleaning as string for translation."""
        auto_recleaning = 0 if self.auto_recleaning < 0 else self.auto_recleaning
        if auto_recleaning is not None and auto_recleaning in DreameVacuumSecondCleaning._value2member_map_:
            return SECOND_CLEANING_TO_NAME.get(DreameVacuumSecondCleaning(auto_recleaning), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def auto_rewashing(self) -> DreameVacuumSecondCleaning:
        if self._capability.auto_rewashing:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_REWASHING)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumSecondCleaning._value2member_map_:
                return DreameVacuumSecondCleaning(value)
            if value is not None:
                _LOGGER.debug("AUTO_REWASHING not supported: %s", value)
            return DreameVacuumSecondCleaning.UNKNOWN

    @property
    def auto_rewashing_name(self) -> str:
        """Return auto rewashing as string for translation."""
        auto_rewashing = 0 if self.auto_rewashing < 0 else self.auto_rewashing
        if auto_rewashing is not None and auto_rewashing in DreameVacuumSecondCleaning._value2member_map_:
            return SECOND_CLEANING_TO_NAME.get(DreameVacuumSecondCleaning(auto_rewashing), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def cleaning_route(self) -> DreameVacuumCleaningRoute:
        if self._capability.cleaning_route:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.CLEANING_ROUTE)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumCleaningRoute._value2member_map_:
                if (
                    not self._capability.cleaning_route_v2
                    and (
                        value == DreameVacuumCleaningRoute.DEEP.value
                        or value == DreameVacuumCleaningRoute.INTENSIVE.value
                    )
                    and (
                        self.cleaning_mode == DreameVacuumCleaningMode.SWEEPING
                        or self.cleaning_mode == DreameVacuumCleaningMode.SWEEPING_AND_MOPPING
                    )
                ):
                    return DreameVacuumCleaningRoute.STANDARD
                return DreameVacuumCleaningRoute(value)
            if value is not None:
                _LOGGER.debug("CLEANING_ROUTE not supported: %s", value)
            return DreameVacuumCleaningRoute.UNKNOWN

    @property
    def cleaning_route_name(self) -> str:
        """Return cleaning route as string for translation."""
        cleaning_route = 0 if self.cleaning_route < 0 else self.cleaning_route
        if cleaning_route is not None and cleaning_route in DreameVacuumCleaningRoute._value2member_map_:
            return CLEANING_ROUTE_TO_NAME.get(DreameVacuumCleaningRoute(cleaning_route), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def custom_mopping_route(self) -> DreameVacuumCustomMoppingRoute:
        if self._capability.custom_mopping_route:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.MOPPING_TYPE)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumCustomMoppingRoute._value2member_map_:
                if not self.custom_mopping_mode:
                    return DreameVacuumCustomMoppingRoute.OFF
                return DreameVacuumCustomMoppingRoute(value)
            if value is not None:
                _LOGGER.debug("CUSTOM_MOPPING_ROUTE not supported: %s", value)
            return DreameVacuumCustomMoppingRoute.UNKNOWN

    @property
    def custom_mopping_route_name(self) -> str:
        """Return mopping route as string for translation."""
        mopping_route = -2 if self.custom_mopping_route < -2 else self.custom_mopping_route
        if mopping_route is not None and mopping_route in DreameVacuumCustomMoppingRoute._value2member_map_:
            return CUSTOM_MOPPING_ROUTE_TO_NAME.get(DreameVacuumCustomMoppingRoute(mopping_route), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def cleangenius(self) -> DreameVacuumCleanGenius:
        if self._capability.cleangenius:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.CLEANGENIUS)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumCleanGenius._value2member_map_:
                return DreameVacuumCleanGenius(value)
            if value is not None:
                _LOGGER.debug("CLEANGENIUS not supported: %s", value)
        return DreameVacuumCleanGenius.UNKNOWN

    @property
    def cleangenius_name(self) -> str:
        """Return CleanGenius as string for translation."""
        cleangenius = 0 if not self.cleangenius or self.cleangenius < 0 else self.cleangenius
        if cleangenius is not None and cleangenius in DreameVacuumCleanGenius._value2member_map_:
            return CLEANGENIUS_TO_NAME.get(DreameVacuumCleanGenius(cleangenius), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def cleangenius_mode(self) -> DreameVacuumCleanGeniusMode:
        if self._capability.cleangenius_mode:
            value = self._device.get_property(DreameVacuumProperty.CLEANGENIUS_MODE)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumCleanGeniusMode._value2member_map_:
                return DreameVacuumCleanGeniusMode(value)
            if value is not None:
                _LOGGER.debug("CLEANGENIUS_MODE not supported: %s", value)
        return DreameVacuumCleanGeniusMode.UNKNOWN

    @property
    def cleangenius_mode_name(self) -> str:
        """Return Smart Clean Mode as string for translation."""
        cleangenius_mode = 2 if not self.cleangenius_mode or self.cleangenius_mode < 1 else self.cleangenius_mode
        if cleangenius_mode is not None and cleangenius_mode in DreameVacuumCleanGeniusMode._value2member_map_:
            return CLEANGENIUS_MODE_TO_NAME.get(DreameVacuumCleanGeniusMode(cleangenius_mode), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def water_temperature(self) -> DreameVacuumWaterTemperature:
        if self._capability.water_temperature:
            value = self._device.get_property(DreameVacuumProperty.WATER_TEMPERATURE)
            if value is not None and value < 0:
                value = 0
            if value is not None and value in DreameVacuumWaterTemperature._value2member_map_:
                return DreameVacuumWaterTemperature(value)
            if value is not None:
                _LOGGER.debug("WATER_TEMPERATURE not supported: %s", value)
        return DreameVacuumWaterTemperature.UNKNOWN

    @property
    def water_temperature_name(self) -> str:
        """Return Water Temperature as string for translation."""
        water_temperature = self.water_temperature
        if water_temperature is not None and water_temperature in DreameVacuumWaterTemperature._value2member_map_:
            return WATER_TEMPERATURE_TO_NAME.get(DreameVacuumWaterTemperature(water_temperature), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def washing_mode(self) -> DreameVacuumWashingMode:
        if self._capability.cleangenius_mode:
            if self.ultra_clean_mode and self.auto_water_refilling_enabled:
                return DreameVacuumWashingMode.ULTRA_WASHING
            value = self.mop_wash_level.value
            if value is not None and value < 0:
                value = 1
            if value is not None and value in DreameVacuumWashingMode._value2member_map_:
                return DreameVacuumWashingMode(value)
            if value is not None:
                _LOGGER.debug("WASHING_MODE not supported: %s", value)
        return DreameVacuumWashingMode.UNKNOWN

    @property
    def washing_mode_name(self) -> str:
        """Return Washing Mode as string for translation."""
        washing_mode = self.washing_mode
        if washing_mode is not None and washing_mode in DreameVacuumWashingMode._value2member_map_:
            return WASHING_MODE_TO_NAME.get(DreameVacuumWashingMode(washing_mode), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def self_clean_frequency(self) -> DreameVacuumSelfCleanFrequency:
        if self._capability.self_clean_frequency:
            value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY)
            if not self.self_clean_value and value != DreameVacuumSelfCleanFrequency.INTELLIGENT:
                return DreameVacuumSelfCleanFrequency.BY_ROOM
            if value is not None and value < 1:
                value = 3
            if value is not None and value in DreameVacuumSelfCleanFrequency._value2member_map_:
                if value == DreameVacuumSelfCleanFrequency.BY_ROOM.value and (
                    self.current_map and not self.has_saved_map
                ):
                    return DreameVacuumSelfCleanFrequency.BY_AREA
                return DreameVacuumSelfCleanFrequency(value)
            if value is not None:
                _LOGGER.debug("SELF_CLEAN_FREQUENCY not supported: %s", value)
            return DreameVacuumSelfCleanFrequency.UNKNOWN

    @property
    def self_clean_frequency_name(self) -> str:
        """Return self clean frequency as string for translation."""
        self_clean_frequency = self.self_clean_frequency
        if (
            self_clean_frequency is not None
            and self_clean_frequency in DreameVacuumSelfCleanFrequency._value2member_map_
        ):
            return SELF_CLEAN_FREQUENCY_TO_NAME.get(
                DreameVacuumSelfCleanFrequency(self_clean_frequency), STATE_UNKNOWN
            )
        return STATE_UNKNOWN

    @property
    def auto_empty_mode(self) -> DreameVacuumAutoEmptyMode | DreameVacuumAutoEmptyModeV2:
        if self._capability.auto_empty_mode:
            value = self._get_property(DreameVacuumProperty.AUTO_DUST_COLLECTING)
            if self._capability.intelligent_auto_empty:
                if value is not None and value in DreameVacuumAutoEmptyModeV2._value2member_map_:
                    return DreameVacuumAutoEmptyModeV2(value)
                if value is not None:
                    _LOGGER.debug("AUTO_EMPTY_MODE not supported: %s", value)
                return DreameVacuumAutoEmptyModeV2.UNKNOWN
            else:
                if value is not None and value in DreameVacuumAutoEmptyMode._value2member_map_:
                    return DreameVacuumAutoEmptyMode(value)
                if value is not None:
                    _LOGGER.debug("AUTO_EMPTY_MODE not supported: %s", value)
                return DreameVacuumAutoEmptyMode.UNKNOWN

    @property
    def auto_empty_mode_name(self) -> str:
        """Return auto empty mode as string for translation."""
        if self._capability.auto_empty_mode:
            auto_empty_mode = self._get_property(DreameVacuumProperty.AUTO_DUST_COLLECTING)
            if auto_empty_mode is not None:
                if self._capability.intelligent_auto_empty:
                    if auto_empty_mode in DreameVacuumAutoEmptyModeV2._value2member_map_:
                        return AUTO_EMPTY_MODE_V2_TO_NAME.get(
                            DreameVacuumAutoEmptyModeV2(auto_empty_mode), STATE_UNKNOWN
                        )
                else:
                    if auto_empty_mode is not None and auto_empty_mode in DreameVacuumAutoEmptyMode._value2member_map_:
                        return AUTO_EMPTY_MODE_TO_NAME.get(DreameVacuumAutoEmptyMode(auto_empty_mode), STATE_UNKNOWN)
            return STATE_UNKNOWN

    @property
    def low_water_warning(self) -> DreameVacuumLowWaterWarning:
        """Return low water warning of the device."""
        value = self._get_property(DreameVacuumProperty.LOW_WATER_WARNING)
        if value == 1:
            return DreameVacuumLowWaterWarning.NO_WARNING
        if value is not None and value in DreameVacuumLowWaterWarning._value2member_map_:
            return DreameVacuumLowWaterWarning(value)
        if value is not None:
            _LOGGER.debug("LOW_WATER_WARNING not supported: %s", value)
        return DreameVacuumLowWaterWarning.UNKNOWN

    @property
    def low_water_warning_name(self) -> str:
        """Return low water warning as string for translation."""
        return LOW_WATER_WARNING_TO_NAME.get(self.low_water_warning, STATE_UNKNOWN)

    @property
    def voice_assistant_language(self) -> DreameVacuumVoiceAssistantLanguage:
        """Return voice assistant language of the device."""
        value = self._get_property(DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE)
        if value is not None and value in DreameVacuumVoiceAssistantLanguage._value2member_map_:
            return DreameVacuumVoiceAssistantLanguage(value)
        if value is not None:
            _LOGGER.debug("VOICE_ASSISTANT_LANGUAGE not supported: %s", value)
        return DreameVacuumVoiceAssistantLanguage.DEFAULT

    @property
    def voice_assistant_language_name(self) -> str:
        """Return voice assistant language as string for translation."""
        return VOICE_ASSISTANT_LANGUAGE_TO_NAME.get(self.voice_assistant_language, STATE_UNKNOWN)

    @property
    def mop_pressure(self) -> DreameVacuumMopPressure:
        """Return mop pressure of the device."""
        value = self._get_property(DreameVacuumProperty.MOP_PRESSURE)
        if value is not None and value in DreameVacuumMopPressure._value2member_map_:
            return DreameVacuumMopPressure(value)
        if value is not None:
            _LOGGER.debug("MOP_PRESSURE not supported: %s", value)
        return DreameVacuumMopPressure.UNKNOWN

    @property
    def mop_pressure_name(self) -> str:
        """Return mop pressure as string for translation."""
        return MOP_PRESSURE_TO_NAME.get(self.mop_pressure, STATE_UNKNOWN)

    @property
    def mop_temperature(self) -> DreameVacuumMopTemperature:
        """Return mop temperature of the device."""
        value = self._get_property(DreameVacuumProperty.MOP_TEMPERATURE)
        if value is not None and value in DreameVacuumMopTemperature._value2member_map_:
            return DreameVacuumMopTemperature(value)
        if value is not None:
            _LOGGER.debug("MOP_TEMPERATURE not supported: %s", value)
        return DreameVacuumMopTemperature.UNKNOWN

    @property
    def mop_temperature_name(self) -> str:
        """Return mop temperature as string for translation."""
        return MOP_TEMPERATURE_TO_NAME.get(self.mop_temperature, STATE_UNKNOWN)

    @property
    def low_lying_area_frequency(self) -> DreameVacuumLowLyingAreaFrequency:
        """Return low lying area frequency of the device."""
        value = self._get_property(DreameVacuumProperty.LOW_LYING_AREA_FREQUENCY)
        if value is not None and value in DreameVacuumLowLyingAreaFrequency._value2member_map_:
            return DreameVacuumLowLyingAreaFrequency(value)
        if value is not None:
            _LOGGER.debug("LOW_LYING_AREA_FREQUENCY not supported: %s", value)
        return DreameVacuumLowLyingAreaFrequency.UNKNOWN

    @property
    def low_lying_area_frequency_name(self) -> str:
        """Return low lying area frequency as string for translation."""
        return LOW_LYING_AREA_FREQUENCY_TO_NAME.get(self.low_lying_area_frequency, STATE_UNKNOWN)

    @property
    def scraper_frequency(self) -> DreameVacuumScraperFrequency:
        """Return scraper frequency of the device."""
        value = self._get_property(DreameVacuumProperty.SCRAPER_FREQUENCY)
        if value is not None and value in DreameVacuumScraperFrequency._value2member_map_:
            return DreameVacuumScraperFrequency(value)
        if value is not None:
            _LOGGER.debug("SCRAPER_FREQUENCY not supported: %s", value)
        return DreameVacuumScraperFrequency.UNKNOWN

    @property
    def scraper_frequency_name(self) -> str:
        """Return scraper frequency as string for translation."""
        return SCRAPER_FREQUENCY_TO_NAME.get(self.scraper_frequency, STATE_UNKNOWN)

    @property
    def drainage_status(self) -> DreameVacuumDrainageStatus:
        """Return drainage status of the device."""
        value = self._get_property(DreameVacuumProperty.DRAINAGE_STATUS)
        if value is not None and value in DreameVacuumDrainageStatus._value2member_map_:
            if self.state == DreameVacuumState.AUTO_WATER_DRAINING or self.state == DreameVacuumState.DRAINING:
                return DreameVacuumDrainageStatus.DRAINING
            return DreameVacuumDrainageStatus(value)
        if value is not None:
            _LOGGER.debug("DRAINAGE_STATUS not supported: %s", value)
        return DreameVacuumDrainageStatus.UNKNOWN

    @property
    def drainage_status_name(self) -> str:
        """Return drainage status as string for translation."""
        return DRAINAGE_STATUS_TO_NAME.get(self.drainage_status, STATE_UNKNOWN)

    @property
    def task_type(self) -> DreameVacuumTaskType:
        """Return drainage status of the device."""
        value = self._get_property(DreameVacuumProperty.TASK_TYPE)
        if value is not None and value in DreameVacuumTaskType._value2member_map_:
            return DreameVacuumTaskType(value)
        if value is not None:
            _LOGGER.debug("TASK_TYPE not supported: %s", value)
        return DreameVacuumTaskType.UNKNOWN

    @property
    def task_type_name(self) -> str:
        """Return drainage status as string for translation."""
        return TASK_TYPE_TO_NAME.get(self.task_type, STATE_UNKNOWN)

    @property
    def error(self) -> DreameVacuumErrorCode:
        """Return error of the device."""
        if self.faults:
            value = self.faults[0]
        else:
            value = self._get_property(DreameVacuumProperty.ERROR)
            if value is not None and value in self._capability.ignored_warnings:
                return DreameVacuumErrorCode.NO_ERROR
            if value is not None and self._capability.legacy_warnings:
                if value == DreameVacuumErrorCode.UNKNOWN_ERROR.value:
                    value = DreameVacuumErrorCode.CHECK_MOP_INSTALL.value
                elif value == DreameVacuumErrorCode.CHECK_MOP_INSTALL.value:
                    value = DreameVacuumErrorCode.DIRTY_WATER_TANK_FULL.value
        if value is not None and value in DreameVacuumErrorCode._value2member_map_:
            if (
                value == DreameVacuumErrorCode.UNKNOWN_ERROR.value
                or value == DreameVacuumErrorCode.UNKNOWN_WARNING.value
                or (value == DreameVacuumErrorCode.BATTERY_LOW.value and self.charging)
                or (value == DreameVacuumErrorCode.REMOVE_MOP.value and self._capability.self_wash_base)
            ):
                return DreameVacuumErrorCode.NO_ERROR
            return DreameVacuumErrorCode(value)
        if value is not None:
            _LOGGER.debug("ERROR_CODE not supported: %s", value)
        return DreameVacuumErrorCode.NO_ERROR

    @property
    def error_name(self) -> str:
        """Return error as string for translation."""
        return ERROR_CODE_TO_ERROR_NAME.get(self.error, STATE_UNKNOWN)

    @property
    def error_image(self) -> str:
        """Return error image of the device as base64 string."""
        error = self.error
        if error is not DreameVacuumErrorCode.NO_ERROR:
            return (ERROR_IMAGE_GEN5 if self._capability.gen5 else ERROR_IMAGE).get(
                (ERROR_CODE_GEN5_TO_IMAGE_INDEX if self._capability.gen5 else ERROR_CODE_TO_IMAGE_INDEX).get(
                    error, 0 if error in WARNING_ERROR_CODE else 19
                )
            )

    @property
    def drainage_status_image(self) -> str:
        """Return drainage status image of the device as base64 string."""
        return DRAINAGE_STATUS_SUCCESS if self.drainage_status.value == 2 else DRAINAGE_STATUS_FAIL

    @property
    def low_water(self) -> bool:
        """Returns true when water level in the clean water tank is low."""
        if self._capability.self_wash_base and not self.auto_water_refilling_enabled:
            warning = self.low_water_warning
            return warning and warning.value > 0
        return False

    @property
    def robot_status(self) -> int:
        """Device status for robot icon rendering."""
        value = 0
        if self.running and not self.returning and not self.fast_mapping and not self.cruising:
            value = 1
        elif self.charging:
            value = 2
        elif self.sleeping:
            value = 3
        if self.has_error:
            value += 10
        if self.started and (self.sweeping or self.cruising):
            value += 100
        return value

    @property
    def station_status(self) -> int:
        """Station status for charger icon rendering."""
        if self._capability.auto_empty_base and self.auto_emptying:
            return 1
        if self._capability.self_wash_base:
            value = 0
            if self.washing:
                value = 2
            if self.washing_paused:
                value = 3
            if self.drying:
                value = 4
            elif self.drying_dust_bag:
                value = 6 if self.drying_dust_bag_paused else 5
            if value and self.hot_washing:
                value = value + 10
            return value
        return 0

    @property
    def has_error(self) -> bool:
        """Returns true when an error is present."""
        error = self.error
        return bool(error != DreameVacuumErrorCode.NO_ERROR and not self.has_warning)

    @property
    def has_warning(self) -> bool:
        """Returns true when a warning is present and available for dismiss."""
        error = self.error
        return bool(error in WARNING_ERROR_CODE)

    @property
    def problem_source(self) -> tuple[str, str] | None:
        """Returns type and code of the current problem."""
        error = self.error
        if error is not DreameVacuumErrorCode.NO_ERROR:
            return (
                PROBLEM_TYPE_WARNING if error in WARNING_ERROR_CODE else PROBLEM_TYPE_ERROR,
                self.error_name,
            )

        low_water_warning = self.low_water_warning
        if self.low_water and low_water_warning.value > DreameVacuumLowWaterWarning.NO_WATER_LEFT_DISMISS.value:
            return (PROBLEM_TYPE_LOW_WATER, self.low_water_warning_name)

        if self._capability.dock_status:
            if self._capability.self_wash_base:
                clean_water_tank_status = self.clean_water_tank_status
                if (
                    clean_water_tank_status is DreameVacuumCleanWaterTankStatus.NOT_INSTALLED
                    or clean_water_tank_status is DreameVacuumCleanWaterTankStatus.LOW_WATER
                ):
                    return (PROBLEM_TYPE_DOCK, f"clean_water_tank_{self.clean_water_tank_status_name}")

                if self.dirty_water_tank_status is DreameVacuumDirtyWaterTankStatus.NOT_INSTALLED_OR_FULL:
                    return (PROBLEM_TYPE_DOCK, f"dirty_water_tank_{self.dirty_water_tank_status_name}")

                if not self._capability.no_detergent:
                    if self.detergent_status is DreameVacuumDetergentStatus.LOW_DETERGENT:
                        return (PROBLEM_TYPE_DOCK, f"detergent_{self.detergent_status_name}")

            if self._capability.auto_empty_base:
                dust_bag_status = self.dust_bag_status
                if (
                    dust_bag_status is DreameVacuumDustBagStatus.NOT_INSTALLED
                    or dust_bag_status is DreameVacuumDustBagStatus.CHECK
                ):
                    return (PROBLEM_TYPE_DOCK, f"dust_bag_{self.dust_bag_status_name}")

    @property
    def problem(self) -> bool:
        """Returns true when an error, a warning or a station condition needs attention."""
        return bool(self.problem_source)

    @property
    def problem_type(self) -> str | None:
        """Returns type of the current problem."""
        problem_source = self.problem_source
        return problem_source[0] if problem_source else None

    @property
    def problem_code(self) -> str | None:
        """Returns code of the current problem."""
        problem_source = self.problem_source
        return problem_source[1] if problem_source else None

    @property
    def dust_collection_available(self) -> bool:
        """Returns true when robot can start auto emptying."""
        return bool(
            self._get_property(DreameVacuumProperty.DUST_COLLECTION) == 1
            and self.state is not DreameVacuumState.RETURNING_AUTO_EMPTY
            and (not self.washing or self.washing_paused)
            and not self.draining
            and not self.self_repairing
            and not self.auto_emptying
            and not self.station_cleaning
        )

    @property
    def self_clean(self) -> bool:
        return bool(self._get_property(DreameVacuumProperty.SELF_CLEAN) == 1)

    @property
    def settings_locked(self) -> bool:
        if self.started:
            if self._get_property(DreameVacuumProperty.SCHEDULED_CLEAN) in (1, 2, 5, 6, 7):
                return True
            if (
                self.task_type is DreameVacuumTaskType.SCHEDULED
                or self.task_type is DreameVacuumTaskType.SCHEDULED_PAUSED
            ):
                return True
            current_map = self.current_map
            return bool(current_map and current_map.startup_method is StartupMethod.SCHEDULED_ACTIVATION)
        return False

    @property
    def scheduled_clean(self) -> bool:
        return bool(
            self.settings_locked or (self.started and self._get_property(DreameVacuumProperty.SCHEDULED_CLEAN) == 4)
        )

    @property
    def suction_unavailable(self) -> bool:
        if self.scheduled_clean and self._capability.max_suction_power_extended and not self.settings_locked:
            current_map = self.current_map
            return bool(current_map and current_map.current_mop_type == 1)
        return self.scheduled_clean

    @property
    def auto_mount_mop(self) -> bool:
        return bool(
            self._capability.mop_pad_unmounting and self._get_property(DreameVacuumProperty.AUTO_MOUNT_MOP) == 1
        )

    @property
    def camera_light_brightness(self) -> int:
        if self._capability.camera_streaming:
            brightness = self._get_property(DreameVacuumProperty.CAMERA_LIGHT_BRIGHTNESS)
            if brightness and str(brightness).isnumeric():
                return int(brightness)

    @property
    def dnd_remaining(self) -> bool:
        """Returns remaining seconds to DND period to end."""
        if self.dnd:
            dnd_start = self.dnd_start
            dnd_end = self.dnd_end
            if dnd_start and dnd_end:
                end_time = dnd_end.split(":")
                if len(end_time) == 2:
                    now = datetime.now()
                    hour = now.hour
                    minute = now.minute
                    if minute < 10:
                        minute = f"0{minute}"

                    time = int(f"{hour}{minute}")
                    start = int(dnd_start.replace(":", ""))
                    end = int(dnd_end.replace(":", ""))
                    current_seconds = hour * 3600 + int(minute) * 60
                    end_seconds = int(end_time[0]) * 3600 + int(end_time[1]) * 60

                    if (
                        start < end
                        and start < time
                        and time < end
                        or end < start
                        and (2400 > time and time > start or end > time and time > 0)
                        or time == start
                        or time == end
                    ):
                        return (
                            (end_seconds + 86400 - current_seconds)
                            if current_seconds > end_seconds
                            else (end_seconds - current_seconds)
                        )
                return 0
        return None

    @property
    def water_tank_or_mop_installed(self) -> bool:
        """Returns true when water tank or additional mop is installed to the device."""
        tank = self._get_property(DreameVacuumProperty.WATER_TANK)
        installed = (
            tank == DreameVacuumWaterTank.INSTALLED.value
            or tank == DreameVacuumWaterTank.MOP_INSTALLED.value
            or tank == 2
            or tank == 3
        )
        if installed and self._capability.waterbox_extend:
            status = self._get_property(DreameVacuumProperty.WATER_TANK_STATUS)
            if status is not None and status >= 0:
                installed = status == 1
        if self._capability.mop_pad_unmounting:
            value = self._get_property(DreameVacuumProperty.MOP_PAD_INSTALLED)
            if value is not None:
                return bool(value == 0 or installed)
        return bool(installed or self._capability.embedded_tank)

    @property
    def mop_pad_installed(self) -> bool:
        """Returns true when mop is installed on vacuums with mop pad unmounting feature."""
        if self._capability.mop_pad_unmounting:
            value = self._get_property(DreameVacuumProperty.MOP_PAD_INSTALLED)
            return self.water_tank_or_mop_installed if value is None else bool(value == 0)
        return self.water_tank_or_mop_installed

    @property
    def located(self) -> bool:
        """Returns true when robot knows its position on current map."""
        relocation_status = self.relocation_status
        return bool(
            relocation_status is DreameVacuumRelocationStatus.LOCATED
            or relocation_status is DreameVacuumRelocationStatus.UNKNOWN
            or self.fast_mapping
        )

    @property
    def sweeping(self) -> bool:
        """Returns true when cleaning mode is sweeping therefore cannot set its water volume."""
        cleaning_mode = self.cleaning_mode
        if cleaning_mode is None:
            return not self.water_tank_or_mop_installed
        return bool(
            cleaning_mode is not DreameVacuumCleaningMode.MOPPING
            and cleaning_mode is not DreameVacuumCleaningMode.SWEEPING_AND_MOPPING
            and cleaning_mode is not DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING
        )

    @property
    def mopping(self) -> bool:
        """Returns true when cleaning mode is mopping therefore cannot set its suction level."""
        return bool(self.cleaning_mode is DreameVacuumCleaningMode.MOPPING)

    @property
    def mopping_after_sweeping(self) -> bool:
        """Returns true when cleaning mode is mopping after sweeping therefore cannot change the cleaning mode when active."""
        return bool(self.cleaning_mode is DreameVacuumCleaningMode.MOPPING_AFTER_SWEEPING)

    @property
    def sweeping_and_mopping(self) -> bool:
        """Returns true when cleaning mode is sweeping and mopping."""
        return bool(self.cleaning_mode is DreameVacuumCleaningMode.SWEEPING_AND_MOPPING)

    @property
    def zone_cleaning(self) -> bool:
        """Returns true when device is currently performing a zone cleaning task."""
        task_status = self.task_status
        return bool(
            self.started
            and (
                task_status is DreameVacuumTaskStatus.ZONE_CLEANING
                or task_status is DreameVacuumTaskStatus.ZONE_CLEANING_PAUSED
                or task_status is DreameVacuumTaskStatus.ZONE_MOPPING_PAUSED
                or task_status is DreameVacuumTaskStatus.ZONE_DOCKING_PAUSED
            )
        )

    @property
    def spot_cleaning(self) -> bool:
        """Returns true when device is currently performing a spot cleaning task."""
        task_status = self.task_status
        return bool(
            self.started
            and (
                task_status is DreameVacuumTaskStatus.SPOT_CLEANING
                or task_status is DreameVacuumTaskStatus.SPOT_CLEANING_PAUSED
                or self.status is DreameVacuumStatus.SPOT_CLEANING
            )
        )

    @property
    def segment_cleaning(self) -> bool:
        """Returns true when device is currently performing a custom segment cleaning task."""
        task_status = self.task_status
        return bool(
            self.started
            and (
                task_status is DreameVacuumTaskStatus.SEGMENT_CLEANING
                or task_status is DreameVacuumTaskStatus.SEGMENT_CLEANING_PAUSED
                or task_status is DreameVacuumTaskStatus.SEGMENT_MOPPING_PAUSED
                or task_status is DreameVacuumTaskStatus.SEGMENT_DOCKING_PAUSED
            )
        )

    @property
    def auto_cleaning(self) -> bool:
        """Returns true when device is currently performing a complete map cleaning task."""
        task_status = self.task_status
        return bool(
            self.started
            and (
                task_status is DreameVacuumTaskStatus.AUTO_CLEANING
                or task_status is DreameVacuumTaskStatus.AUTO_CLEANING_PAUSED
                or task_status is DreameVacuumTaskStatus.AUTO_MOPPING_PAUSED
                or task_status is DreameVacuumTaskStatus.AUTO_DOCKING_PAUSED
            )
        )

    @property
    def fast_mapping(self) -> bool:
        """Returns true when device is creating a new map."""
        return bool(
            self.task_status is DreameVacuumTaskStatus.FAST_MAPPING
            or self.status is DreameVacuumStatus.FAST_MAPPING
            or self.fast_mapping_paused
        )

    @property
    def fast_mapping_paused(self) -> bool:
        """Returns true when creating a new map paused by user.
        Used for resuming fast cleaning on start because standard start action can not be used for resuming fast mapping.
        """

        state = self._get_property(DreameVacuumProperty.STATE)
        task_status = self.task_status
        return bool(
            (
                task_status is DreameVacuumTaskStatus.FAST_MAPPING
                or task_status is DreameVacuumTaskStatus.MAP_CLEANING_PAUSED
            )
            and (
                state == DreameVacuumState.PAUSED.value
                or state == DreameVacuumState.ERROR.value
                or state == DreameVacuumState.IDLE.value
            )
        )

    @property
    def draining(self) -> bool:
        """Returns true when device has a self-wash base and draining is performing."""
        return bool(self._capability.drainage and self.drainage_status is DreameVacuumDrainageStatus.DRAINING)

    @property
    def draining_complete(self) -> bool:
        """Returns true when device has a self-wash base and draining is performing."""
        return bool(
            self._capability.drainage
            and (
                self.drainage_status is DreameVacuumDrainageStatus.DRAINING_FAILED
                or self.drainage_status is DreameVacuumDrainageStatus.DRAINING_SUCCESS
            )
        )

    @property
    def self_repairing(self) -> bool:
        """Returns true when device is self repairing/testing or water checking."""
        status = self.status
        return bool(
            status is DreameVacuumStatus.SELF_REPAIR
            or status is DreameVacuumStatus.WATER_CHECK
            or self.state is DreameVacuumState.WATER_CHECK
        )

    @property
    def station_cleaning(self) -> bool:
        """Returns true when base station is cleaning."""
        task_status = self.task_status
        return bool(
            task_status is DreameVacuumTaskStatus.STATION_CLEANING
            or (
                self._capability.washboard_cleaning_status
                and self._get_property(DreameVacuumProperty.WASHBOARD_CLEANING_STATUS) == 1
            )
        )

    @property
    def add_cleaning_area(self) -> bool:
        """Returns true when device is heading to an extra cleaning area."""
        return bool(self._get_property(DreameVacuumProperty.ADD_CLEANING_AREA_STATUS) == 1)

    @property
    def skip_area_available(self) -> bool:
        """Returns true when the area that device is currently cleaning can be skipped."""
        status = self.status
        task_type = self.task_type
        return bool(
            self._capability.skip_area
            and self.task_status is not DreameVacuumTaskStatus.COMPLETED
            and status is not DreameVacuumStatus.PARTIAL_CLEANING
            and status is not DreameVacuumStatus.REMOTE_CONTROL
            and status is not DreameVacuumStatus.SUMMON_CLEAN
            and self.task_status is not DreameVacuumTaskStatus.SUMMON_CLEAN_PAUSED
            and task_type is not DreameVacuumTaskType.SUMMON
            and task_type is not DreameVacuumTaskType.SUMMON_PAUSED
            and not self.cruising
            and not self.station_cleaning
            and not self.returning
            and not self.returning_paused
            and not self.washing
            and not self.washing_paused
            and not self.fast_mapping
            and not self.add_cleaning_area
            and self.current_map is not None
            and not (self._capability.auto_lds_lifting and self.has_temporary_map)
        )

    @property
    def cruising(self) -> bool:
        """Returns true when device is cruising."""
        if self._capability.cruising:
            task_status = self.task_status
            status = self.status
            return bool(
                task_status is DreameVacuumTaskStatus.CRUISING_PATH
                or task_status is DreameVacuumTaskStatus.CRUISING_POINT
                or task_status is DreameVacuumTaskStatus.CRUISING_PATH_PAUSED
                or task_status is DreameVacuumTaskStatus.CRUISING_POINT_PAUSED
                or status is DreameVacuumStatus.CRUISING_PATH
                or status is DreameVacuumStatus.CRUISING_POINT
            )
        return bool(self.go_to_zone)

    @property
    def cruising_paused(self) -> bool:
        """Returns true when cruising paused."""
        if self._capability.cruising:
            task_status = self.task_status
            return bool(
                task_status is DreameVacuumTaskStatus.CRUISING_PATH_PAUSED
                or task_status is DreameVacuumTaskStatus.CRUISING_POINT_PAUSED
            )
        if self.go_to_zone:
            status = self.status
            if self.started and (
                status is DreameVacuumStatus.PAUSED
                or status is DreameVacuumStatus.SLEEPING
                or status is DreameVacuumStatus.IDLE
                or status is DreameVacuumStatus.STANDBY
            ):
                return True
        return False

    @property
    def carpet_avoidance(self) -> bool:
        """Returns true when carpet avoidance is enabled."""
        return bool(
            self._capability.carpet_recognition
            and (
                self.carpet_cleaning is DreameVacuumCarpetCleaning.AVOIDANCE
                or self.carpet_cleaning is DreameVacuumCarpetCleaning.IGNORE
            )
        )

    @property
    def resume_cleaning(self) -> bool:
        """Returns true when resume_cleaning is enabled."""
        return bool(
            self._get_property(DreameVacuumProperty.RESUME_CLEANING) == (2 if self._capability.auto_charging else 1)
        )

    @property
    def carpet_recognition(self) -> bool:
        """Returns true when carpet recognition is enabled."""
        return bool(
            self._capability.carpet_recognition and self._get_property(DreameVacuumProperty.CARPET_RECOGNITION) == 1
        )

    @property
    def mop_in_station(self) -> bool:
        """Returns true when the mop pad is in the station."""
        if self.water_tank_or_mop_installed:
            return False
        value = self._get_property(DreameVacuumProperty.MOP_IN_STATION)
        return bool(value == 1 or value == 4)

    @property
    def auto_add_detergent(self) -> bool:
        """Returns true when auto-add detergent feature is enabled."""
        value = self._get_property(DreameVacuumProperty.AUTO_ADD_DETERGENT)
        return bool(value == 1 or value == 3)

    @property
    def cleaning_paused(self) -> bool:
        """Returns true when device battery is too low for resuming its task and needs to be charged before continuing."""
        return bool(self._get_property(DreameVacuumProperty.CLEANING_PAUSED))

    @property
    def charging(self) -> bool:
        """Returns true when device is currently charging."""
        return bool(
            self.charging_status is DreameVacuumChargingStatus.CHARGING
            and self.battery_level < self.battery_charge_level
        )

    @property
    def docked(self) -> bool:
        """Returns true when device is docked."""
        return bool(
            (
                self.charging_status is DreameVacuumChargingStatus.CHARGING
                or self.charging_status is DreameVacuumChargingStatus.CHARGING_COMPLETED
                or self.washing
                or self.drying
                or self.washing_paused
            )
            and (
                self.status is not DreameVacuumStatus.BACK_HOME
                and not self.running
                and not self.returning_to_wash
                and not self.fast_mapping
                and not self.cruising
            )
        )

    @property
    def sleeping(self) -> bool:
        """Returns true when device is sleeping."""
        return bool(self.status is DreameVacuumStatus.SLEEPING)

    @property
    def returning_paused(self) -> bool:
        """Returns true when returning to dock is paused."""
        task_status = self.task_status
        return bool(
            not self.docked
            and (
                task_status is DreameVacuumTaskStatus.DOCKING_PAUSED
                or task_status is DreameVacuumTaskStatus.AUTO_DOCKING_PAUSED
                or task_status is DreameVacuumTaskStatus.SEGMENT_DOCKING_PAUSED
                or task_status is DreameVacuumTaskStatus.ZONE_DOCKING_PAUSED
            )
        )

    @property
    def returning(self) -> bool:
        """Returns true when returning to dock for charging or washing."""
        return bool((self.status is DreameVacuumStatus.BACK_HOME or self.returning_to_wash) and not self.docked)

    @property
    def started(self) -> bool:
        """Returns true when device has an active task.
        Used for preventing updates on settings that relates to currently performing task.
        """
        status = self.status
        return bool(
            (
                self.task_status is not DreameVacuumTaskStatus.COMPLETED
                and self.task_status is not DreameVacuumTaskStatus.DOCKING_PAUSED
            )
            or self.cleaning_paused
            or status is DreameVacuumStatus.CLEANING
            or status is DreameVacuumStatus.SEGMENT_CLEANING
            or status is DreameVacuumStatus.ZONE_CLEANING
            or status is DreameVacuumStatus.SPOT_CLEANING
            or status is DreameVacuumStatus.PARTIAL_CLEANING
            or status is DreameVacuumStatus.FAST_MAPPING
            or status is DreameVacuumStatus.CRUISING_PATH
            or status is DreameVacuumStatus.CRUISING_POINT
            or status is DreameVacuumStatus.SHORTCUT
        )

    @property
    def paused(self) -> bool:
        """Returns true when device has an active paused task."""
        state = self._get_property(DreameVacuumProperty.STATE)
        status = self.status
        task_type = self.task_type
        task_status = self.task_status
        return bool(
            self.cleaning_paused
            or self.cruising_paused
            or self.fast_mapping_paused
            or (
                self.started
                and (
                    state == DreameVacuumState.IDLE.value
                    or status is DreameVacuumStatus.PAUSED
                    or status is DreameVacuumStatus.SLEEPING
                    or status is DreameVacuumStatus.IDLE
                    or status is DreameVacuumStatus.STANDBY
                    or status is DreameVacuumStatus.REMOTE_CONTROL
                    or (
                        status is DreameVacuumStatus.ERROR
                        and state == DreameVacuumState.ERROR.value
                        and not self.washing_paused
                    )
                    or task_status is DreameVacuumTaskStatus.AUTO_CLEANING_PAUSED
                    or task_status is DreameVacuumTaskStatus.ZONE_CLEANING_PAUSED
                    or task_status is DreameVacuumTaskStatus.SEGMENT_CLEANING_PAUSED
                    or task_status is DreameVacuumTaskStatus.SPOT_CLEANING_PAUSED
                    or task_status is DreameVacuumTaskStatus.MAP_CLEANING_PAUSED
                    or task_status is DreameVacuumTaskStatus.DOCKING_PAUSED
                    or task_status is DreameVacuumTaskStatus.MOPPING_PAUSED
                    or task_status is DreameVacuumTaskStatus.SEGMENT_MOPPING_PAUSED
                    or task_status is DreameVacuumTaskStatus.ZONE_MOPPING_PAUSED
                    or task_status is DreameVacuumTaskStatus.AUTO_MOPPING_PAUSED
                    or task_status is DreameVacuumTaskStatus.AUTO_DOCKING_PAUSED
                    or task_status is DreameVacuumTaskStatus.SEGMENT_DOCKING_PAUSED
                    or task_status is DreameVacuumTaskStatus.ZONE_DOCKING_PAUSED
                    or task_status is DreameVacuumTaskStatus.CRUISING_PATH_PAUSED
                    or task_status is DreameVacuumTaskStatus.CRUISING_POINT_PAUSED
                    or task_status is DreameVacuumTaskStatus.SUMMON_CLEAN_PAUSED
                    or task_status is DreameVacuumTaskStatus.AUTO_CLEANING_WASHING_PAUSED
                    or task_status is DreameVacuumTaskStatus.AREA_CLEANING_WASHING_PAUSED
                    or task_status is DreameVacuumTaskStatus.CUSTOM_CLEANING_WASHING_PAUSED
                    or task_status is DreameVacuumTaskStatus.PICKING_UP_ITEM_PAUSED
                    or task_status is DreameVacuumTaskStatus.REMOTE_PICKUP_PAUSED
                    or task_status is DreameVacuumTaskStatus.PLACING_ITEM_PAUSED
                )
            )
            or (
                self._capability.task_type
                and (
                    task_type is DreameVacuumTaskType.STANDARD_PAUSED
                    or task_type is DreameVacuumTaskType.CUSTOM_PAUSED
                    or task_type is DreameVacuumTaskType.SHORTCUT_PAUSED
                    or task_type is DreameVacuumTaskType.SCHEDULED_PAUSED
                    or task_type is DreameVacuumTaskType.SMART_PAUSED
                    or task_type is DreameVacuumTaskType.PARTIAL_PAUSED
                    or task_type is DreameVacuumTaskType.SUMMON_PAUSED
                    or task_type is DreameVacuumTaskType.WATER_STAIN_PAUSED
                )
            )
        )

    @property
    def active(self) -> bool:
        """Returns true when device is moving or not sleeping."""
        return self.status is DreameVacuumStatus.STANDBY or self.running

    @property
    def running(self) -> bool:
        """Returns true when device is moving."""
        status = self.status
        return bool(
            not (
                self.charging
                or self.charging_status is DreameVacuumChargingStatus.CHARGING_COMPLETED
                or self.washing
                or self.drying
                or self.washing_paused
            )
            and (
                status is DreameVacuumStatus.CLEANING
                or status is DreameVacuumStatus.BACK_HOME
                or status is DreameVacuumStatus.PARTIAL_CLEANING
                or status is DreameVacuumStatus.FOLLOW_WALL
                or status is DreameVacuumStatus.SEGMENT_CLEANING
                or status is DreameVacuumStatus.ZONE_CLEANING
                or status is DreameVacuumStatus.SPOT_CLEANING
                or status is DreameVacuumStatus.FAST_MAPPING
                or status is DreameVacuumStatus.CRUISING_PATH
                or status is DreameVacuumStatus.CRUISING_POINT
                or status is DreameVacuumStatus.SUMMON_CLEAN
                or status is DreameVacuumStatus.SHORTCUT
                or status is DreameVacuumStatus.PERSON_FOLLOW
            )
        )

    @property
    def shortcut_task(self) -> bool:
        """Returns true when device has an active shortcut task."""
        if self.started and self.shortcuts:
            for k, v in self.shortcuts.items():
                if v.running:
                    return True
        return False

    @property
    def auto_emptying(self) -> bool:
        """Returns true when device is auto emptying."""
        return bool(self.auto_empty_status is DreameVacuumAutoEmptyStatus.ACTIVE)

    @property
    def auto_emptying_not_performed(self) -> bool:
        """Returns true when auto emptying is not performed due to DND settings."""
        return bool(self.auto_empty_status is DreameVacuumAutoEmptyStatus.NOT_PERFORMED)

    @property
    def customized_cleaning(self) -> bool:
        """Returns true when customized cleaning feature is enabled."""
        return bool(
            self._get_property(DreameVacuumProperty.CUSTOMIZED_CLEANING)
            and self.has_saved_map
            and not self.cleangenius_cleaning
        )

    @property
    def cleangenius_cleaning(self) -> bool:
        """Returns true when CleanGenius feature is enabled."""
        return bool(
            self._capability.cleangenius
            and self._get_property(DreameVacuumAutoSwitchProperty.CLEANGENIUS)
            and self.mop_pad_installed
            and not self.zone_cleaning
            and not self.spot_cleaning
        )

    @property
    def custom_mopping_mode(self) -> bool:
        """Returns true when custom mopping mode feature is enabled."""
        return bool(
            self._capability.mopping_settings
            and self._get_property(DreameVacuumAutoSwitchProperty.CUSTOM_MOPPING_MODE) != 0
        )

    @property
    def max_suction_power(self) -> bool:
        """Returns true when max suction power feature is enabled."""
        return bool(
            self._capability.max_suction_power
            and self._get_property(DreameVacuumAutoSwitchProperty.MAX_SUCTION_POWER) == 1
        )

    @property
    def ultra_clean_mode(self) -> bool:
        """Returns true when ultra clean mode is enabled."""
        return bool(
            self._capability.ultra_clean_mode
            and self._get_property(DreameVacuumAutoSwitchProperty.ULTRA_CLEAN_MODE) == 1
        )

    @property
    def mop_extend(self) -> bool:
        """Returns true when mop extend feature is enabled."""
        return bool(self._capability.mop_extend and self._get_property(DreameVacuumAutoSwitchProperty.MOP_EXTEND) == 1)

    @property
    def smart_mop_washing(self) -> bool:
        """Returns true when smart mop washing feature is enabled."""
        return bool(
            self._capability.smart_mop_washing and self._get_property(DreameVacuumProperty.SMART_MOP_WASHING) == 1
        )

    @property
    def multi_map(self) -> bool:
        """Returns true when multi floor map feature is enabled."""
        return bool(self._get_property(DreameVacuumProperty.MULTI_FLOOR_MAP))

    @property
    def last_cleaning_time(self) -> datetime | None:
        if self._cleaning_history:
            return self._last_cleaning_time

    @property
    def last_cruising_time(self) -> datetime | None:
        if self._cruising_history:
            return self._last_cruising_time

    @property
    def cleaning_history(self) -> dict[str, Any] | None:
        """Returns the cleaning history list as dict."""
        if self._cleaning_history:
            if self._cleaning_history_attrs is None:
                list = {}
                for history in self._cleaning_history:
                    date = time.strftime(
                        "%Y-%m-%d %H:%M" if datetime.now().year != history.date.year else "%m-%d %H:%M",
                        time.localtime(history.date.timestamp()),
                    )
                    list[date] = {
                        ATTR_TIMESTAMP: history.date.timestamp(),
                        ATTR_CLEANING_TIME: f"{history.cleaning_time} min",
                        ATTR_CLEANED_AREA: f"{history.cleaned_area} m²",
                    }
                    if history.status is not None:
                        list[date][ATTR_STATUS] = (
                            STATUS_CODE_TO_NAME.get(history.status, STATE_UNKNOWN).replace("_", " ").capitalize()
                        )
                    if history.suction_level is not None:
                        list[date][ATTR_SUCTION_LEVEL] = (
                            SUCTION_LEVEL_CODE_TO_NAME.get(history.suction_level, STATE_UNKNOWN)
                            .replace("_", " ")
                            .capitalize()
                        )
                    if history.completed is not None:
                        list[date][ATTR_COMPLETED] = history.completed
                    if history.water_tank_or_mop is not None:
                        list[date][ATTR_MOP_PAD if self._capability.self_wash_base else ATTR_WATER_TANK] = (
                            WATER_TANK_CODE_TO_NAME.get(history.water_tank_or_mop, STATE_UNKNOWN)
                            .replace("_", " ")
                            .capitalize()
                        )
                    if isinstance(history.blocked_segments, dict):
                        list[date][ATTR_BLOCKED_SEGMENTS] = {
                            k: v[0].name.replace("_", " ").capitalize() for k, v in history.blocked_segments.items()
                        }
                    if history.cleanup_method is not None:
                        list[date][ATTR_CLEANUP_METHOD] = history.cleanup_method.name.replace("_", " ").capitalize()
                    if history.task_interrupt_reason is not None:
                        list[date][ATTR_INTERRUPT_REASON] = history.task_interrupt_reason.name.replace(
                            "_", " "
                        ).capitalize()
                    if history.multiple_cleaning_time is not None:
                        list[date][ATTR_MULTIPLE_CLEANING_TIME] = history.multiple_cleaning_time
                    if self._capability.pet_detective or history.pet is not None:
                        list[date][ATTR_PET] = bool(history.pet)

                self._cleaning_history_attrs = list
            return self._cleaning_history_attrs

    @property
    def cruising_history(self) -> dict[str, Any] | None:
        """Returns the cruising history list as dict."""
        if self._cruising_history:
            if self._cruising_history_attrs is None:
                list = {}
                for history in self._cruising_history:
                    date = time.strftime(
                        "%Y-%m-%d %H:%M" if datetime.now().year != history.date.year else "%m-%d %H:%M",
                        time.localtime(history.date.timestamp()),
                    )
                    list[date] = {
                        ATTR_TIMESTAMP: history.date.timestamp(),
                        ATTR_CRUISING_TIME: f"{history.cleaning_time} min",
                    }
                    if history.status is not None:
                        list[date][ATTR_STATUS] = (
                            STATUS_CODE_TO_NAME.get(history.status, STATE_UNKNOWN).replace("_", " ").capitalize()
                        )
                    if history.cruise_type is not None:
                        list[date][ATTR_CRUISING_TYPE] = history.cruise_type
                    if history.map_index is not None:
                        list[date][ATTR_MAP_INDEX] = history.map_index
                    if history.map_name is not None and len(history.map_name) > 1:
                        list[date][ATTR_MAP_NAME] = history.map_name
                    if history.completed is not None:
                        list[date][ATTR_COMPLETED] = history.completed
                self._cruising_history_attrs = list
            return self._cruising_history_attrs

    @property
    def washing(self) -> bool:
        """Returns true the when device is currently performing mop washing."""
        return bool(
            self._capability.self_wash_base
            and (
                self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.WASHING
                or self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.CLEAN_ADD_WATER
            )
        )

    @property
    def drying(self) -> bool:
        """Returns true the when device is currently performing mop drying."""
        return bool(
            self._capability.self_wash_base and self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.DRYING
        )

    @property
    def drying_dust_bag(self) -> bool:
        """Returns true the when device is currently performing dust bag drying."""
        return bool(
            (self._capability.dust_bag_drying or self._capability.manual_dust_bag_drying)
            and (
                self.dust_bag_drying_status is DreameVacuumDustBagDryingStatus.DRYING
                or self.dust_bag_drying_status is DreameVacuumDustBagDryingStatus.PAUSED
            )
        )

    @property
    def drying_dust_bag_paused(self) -> bool:
        """Returns true the when dust bag drying is paused."""
        return bool(
            (self._capability.dust_bag_drying or self._capability.manual_dust_bag_drying)
            and self.dust_bag_drying_status is DreameVacuumDustBagDryingStatus.PAUSED
        )

    @property
    def dust_bag_drying_available(self) -> bool:
        """Returns true the when dust bag drying is available."""
        return bool(
            (self._capability.dust_bag_drying or self._capability.manual_dust_bag_drying)
            and self.task_status is not DreameVacuumTaskStatus.STATION_CLEANING
            and self.docked
            and not self.auto_emptying
            and not self.washing
            and not self.washing_paused
            and self.dust_bag_status is not DreameVacuumDustBagStatus.NOT_INSTALLED
            and self._get_property(DreameVacuumProperty.DUST_BOX_STATUS) != 1
        )

    @property
    def washing_paused(self) -> bool:
        """Returns true when mop washing paused."""
        return bool(
            self._capability.self_wash_base and self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.PAUSED
        )

    @property
    def returning_to_wash(self) -> bool:
        """Returns true when the device returning to self-wash base to wash or dry its mop."""
        state = self._get_property(DreameVacuumProperty.STATE)
        return bool(
            self._capability.self_wash_base
            and (
                self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.RETURNING
                or self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.RETURNING_TO_DRAIN
                or self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.RETURNING_FOR_DRY_MOP
            )
            and (state == DreameVacuumState.RETURNING.value or state == DreameVacuumState.RETURNING_TO_WASH.value)
        )

    @property
    def returning_to_wash_paused(self) -> bool:
        """Returns true when the device returning to self-wash base to wash or dry its mop."""
        return bool(
            self._capability.self_wash_base
            and (
                self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.RETURNING
                or self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.RETURNING_TO_DRAIN
                or self.self_wash_base_status is DreameVacuumSelfWashBaseStatus.RETURNING_FOR_DRY_MOP
            )
            and (self.state is DreameVacuumState.PAUSED or self.status is DreameVacuumStatus.PAUSED)
        )

    @property
    def washing_available(self) -> bool:
        """Returns true when device has a self-wash base and washing mop can be performed."""
        return bool(
            self._capability.self_wash_base
            and (self.water_tank_or_mop_installed or self.mop_in_station)
            and not (
                self.washing
                or self.washing_paused
                or self.returning_to_wash_paused
                or self.returning_to_wash
                or self.returning
                or self.returning_paused
                or self.cleaning_paused
                or self.auto_emptying
                or self.station_cleaning
                or self.self_repairing
                or self.draining
                or self.has_error
            )
        )

    @property
    def drying_available(self) -> bool:
        """Returns true when device has a self-wash base and drying mop can be performed."""
        return bool(
            self._capability.self_wash_base
            and self.water_tank_or_mop_installed
            and self.docked
            and not self.washing
            and not self.washing_paused
            and not self.started
            and not self.draining
            and not self.self_repairing
        )

    @property
    def water_tank_emptying_available(self) -> bool:
        """Returns true when device has a self-wash base and water tank draining be performed."""
        return bool(
            self._capability.water_tank_draining
            and not (
                self.draining
                or self.self_repairing
                or self.washing
                or self.washing_paused
                or self.returning_to_wash_paused
                or self.returning_to_wash
                or self.started
            )
        )

    @property
    def returning_to_empty(self) -> bool:
        """Returns true when the device returning to auto empty."""
        return bool(
            self._capability.auto_emptying
            and (
                self.state is DreameVacuumState.RETURNING_AUTO_EMPTY
                or self.auto_empty_status is DreameVacuumAutoEmptyStatus.RETURNING
            )
        )

    @property
    def returning_to_empty_paused(self) -> bool:
        """Returns true when returning to auto empty is paused."""
        return bool(
            self._capability.auto_emptying
            and self.auto_empty_status is DreameVacuumAutoEmptyStatus.RETURNING
            and self.status is DreameVacuumStatus.PAUSED
        )

    @property
    def maximum_maps(self) -> int:
        return (
            1 if not self._capability.lidar_navigation or not self.multi_map else 4 if self._capability.wifi_map else 3
        )

    @property
    def mapping_available(self) -> bool:
        """Returns true when creating a new map is possible."""
        return bool(
            not self.started
            and not self.fast_mapping
            and (not self._device.capability.map or self.maximum_maps > len(self.map_list))
        )

    @property
    def second_cleaning_available(self) -> bool:
        if self._cleaning_history and self.current_map:
            history = self._cleaning_history[0]
            if history.object_name:
                map_data = self._history_map_data.get(history.object_name)
                return bool(
                    (map_data is not None and self.current_map.map_id == map_data.map_id)
                    and (
                        bool(history.blocked_segments)
                        or bool(
                            history.cleanup_method.value == 2
                            and not (history.mopping_mode != 2 and not self.mop_pad_installed)
                            and (history.second_mopping == 2 or map_data.cleaned_segments)
                            and map_data.cleaning_map_data is not None
                            and (map_data.cleaning_map_data.has_dirty_area and not self._capability.cleangenius_auto)
                        )
                    )
                )
        return False

    @property
    def main_brush_life(self) -> int:
        """Returns main brush remaining life in percent."""
        return self._get_property(DreameVacuumProperty.MAIN_BRUSH_LEFT)

    @property
    def side_brush_life(self) -> int:
        """Returns side brush remaining life in percent."""
        return self._get_property(DreameVacuumProperty.SIDE_BRUSH_LEFT)

    @property
    def filter_life(self) -> int:
        """Returns filter remaining life in percent."""
        return self._get_property(DreameVacuumProperty.FILTER_LEFT)

    @property
    def sensor_dirty_life(self) -> int:
        """Returns sensor clean remaining time in percent."""
        if not self._capability.disable_sensor_cleaning:
            return self._get_property(DreameVacuumProperty.SENSOR_DIRTY_LEFT)

    @property
    def tank_filter_life(self) -> int:
        """Returns tank filter remaining life in percent."""
        return self._get_property(DreameVacuumProperty.TANK_FILTER_LEFT)

    @property
    def mop_life(self) -> int:
        """Returns mop remaining life in percent."""
        if not self._capability.disable_mop_consumable:
            return self._get_property(DreameVacuumProperty.MOP_PAD_LEFT)

    @property
    def silver_ion_life(self) -> int:
        """Returns silver-ion life in percent."""
        if self._capability.self_wash_base:
            return self._get_property(DreameVacuumProperty.SILVER_ION_LEFT)

    @property
    def detergent_life(self) -> int:
        """Returns detergent life in percent."""
        if self._capability.detergent:
            return self._get_property(DreameVacuumProperty.DETERGENT_LEFT)

    @property
    def squeegee_life(self) -> int:
        """Returns squeegee life in percent."""
        if self._capability.squeegee:
            return self._get_property(DreameVacuumProperty.SQUEEGEE_LEFT)

    @property
    def onboard_dirty_water_tank_life(self) -> int:
        """Returns onboard dirty water tank life in percent."""
        if self._capability.onboard_dirty_water_tank:
            return self._get_property(DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_LEFT)

    @property
    def dirty_water_channel_dirty_life(self) -> int:
        """Returns dirty water channel life in percent."""
        return self._get_property(DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_LEFT)

    @property
    def deodorizer_life(self) -> int:
        """Returns deodorizer life in percent."""
        if self._capability.deodorizer:
            return self._get_property(DreameVacuumProperty.DEODORIZER_LEFT)

    @property
    def wheel_dirty_life(self) -> int:
        """Returns wheel life in percent."""
        if self._capability.wheel:
            return self._get_property(DreameVacuumProperty.WHEEL_DIRTY_LEFT)

    @property
    def scale_inhibitor_life(self) -> int:
        """Returns scale inhibitor life in percent."""
        if self._capability.scale_inhibitor:
            return self._get_property(DreameVacuumProperty.SCALE_INHIBITOR_LEFT)

    @property
    def fluffing_roller_dirty_life(self) -> int:
        """Returns fluffing roller life in percent."""
        if self._capability.fluffing_roller:
            return self._get_property(DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_LEFT)

    @property
    def roller_mop_filter_dirty_life(self) -> int:
        """Returns roller mop filter life in percent."""
        if self._capability.roller_mop_filter:
            return self._get_property(DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_LEFT)

    @property
    def water_outlet_filter_dirty_life(self) -> int:
        """Returns water outlet filter life in percent."""
        if self._capability.water_outlet_filter:
            return self._get_property(DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_LEFT)

    @property
    def washboard_cleaning_life(self) -> int:
        """Returns washboard cleaning life in percent."""
        if self._capability.washboard_cleaning:
            return self._get_property(DreameVacuumProperty.WASHBOARD_CLEANING_LEFT)

    @property
    def dnd(self) -> bool | None:
        """Returns DND is enabled."""
        if self._capability.dnd:
            return (
                bool(self._get_property(DreameVacuumProperty.DND))
                if not self._capability.dnd_task
                else self.dnd_tasks[0].enabled if self.dnd_tasks and len(self.dnd_tasks) else False
            )

    @property
    def dnd_start(self) -> str | None:
        """Returns DND start time."""
        if self._capability.dnd:
            return (
                self._get_property(DreameVacuumProperty.DND_START)
                if not self._capability.dnd_task
                else self.dnd_tasks[0].start if self.dnd_tasks and len(self.dnd_tasks) else "22:00"
            )

    @property
    def dnd_end(self) -> str | None:
        """Returns DND end time."""
        if self._capability.dnd:
            return (
                self._get_property(DreameVacuumProperty.DND_END)
                if not self._capability.dnd_task
                else self.dnd_tasks[0].end if self.dnd_tasks and len(self.dnd_tasks) else "08:00"
            )

    @property
    def off_peak_charging(self) -> bool | None:
        """Returns Off-Peak charging is enabled."""
        if self._capability.off_peak_charging:
            return bool(
                self._capability.off_peak_charging
                and self.off_peak_charging_config
                and self.off_peak_charging_config.get("enable")
            )

    @property
    def off_peak_charging_start(self) -> str | None:
        """Returns Off-Peak charging start time."""
        if self._capability.off_peak_charging:
            return self.off_peak_charging_config.get("startTime") if self.off_peak_charging_config else "22:00"

    @property
    def off_peak_charging_end(self) -> str | None:
        """Returns Off-Peak charging end time."""
        if self._capability.off_peak_charging:
            return self.off_peak_charging_config.get("endTime") if self.off_peak_charging_config else "08:00"

    @property
    def auto_water_refilling_enabled(self) -> bool:
        """Returns true when auto water refilling is enabled."""
        return bool(self._get_property(DreameVacuumProperty.AUTO_WATER_REFILLING) == 1)

    @property
    def water_tank_draining_available(self) -> bool:
        """Returns true when water tank draining is possible."""
        return bool(
            self._capability.drainage
            and self.auto_water_refilling_enabled
            and not self.self_repairing
            and not self.draining
            and not self.drying
            and not self.washing
            and not self.washing_paused
            and not self.started
        )

    @property
    def floor_direction_cleaning_available(self) -> bool:
        """Returns true when water tank draining is possible."""
        return bool(
            self._capability.floor_direction_cleaning
            and not self.started
            and not self.has_temporary_map
            and not self.fast_mapping
            and self.segments
            and len(
                [
                    k
                    for k, v in self.segments.items()
                    if v.floor_material == 1 and v.floor_material_direction is not None
                ]
            )
        )

    @property
    def ai_obstacle_detection(self) -> bool:
        return self._device.get_ai_property(DreameVacuumAIProperty.AI_OBSTACLE_DETECTION)

    @property
    def ai_obstacle_image_upload(self) -> bool:
        return self._device.get_ai_property(DreameVacuumAIProperty.AI_OBSTACLE_IMAGE_UPLOAD)

    @property
    def ai_pet_detection(self) -> bool:
        return self._device.get_ai_property(DreameVacuumAIProperty.AI_PET_DETECTION)

    @property
    def ai_furniture_detection(self) -> bool:
        return self._device.get_ai_property(DreameVacuumAIProperty.AI_FURNITURE_DETECTION)

    @property
    def ai_fluid_detection(self) -> bool:
        return self._device.get_ai_property(DreameVacuumAIProperty.AI_FLUID_DETECTION)

    @property
    def ai_obstacle_picture(self) -> bool:
        return self._device.get_ai_property(DreameVacuumAIProperty.AI_OBSTACLE_PICTURE)

    @property
    def fill_light(self) -> bool:
        return self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.FILL_LIGHT)

    @property
    def hot_washing(self) -> bool:
        if self._capability.water_temperature:
            return self.hot_water_status.value == 1
        return (
            self._capability.hot_washing
            and self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.HOT_WASHING) == 1
        )

    @property
    def auto_drying(self) -> bool:
        if self._device.capability.self_wash_base:
            if not self._device.capability.auto_switch_settings:
                return bool(self._get_property(DreameVacuumProperty.INTELLIGENT_RECOGNITION))
            return bool(self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.AUTO_DRYING) == 1)
        return False

    @property
    def smart_drying(self) -> bool:
        return bool(
            self._device.capability.smart_drying
            and self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.SMART_DRYING) == 1
        )

    @property
    def silent_drying(self) -> bool:
        return bool(
            self._device.capability.silent_drying
            and self._device.get_property(DreameVacuumProperty.SILENT_DRYING) == 1
        )

    @property
    def stain_avoidance(self) -> bool:
        return bool(self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.STAIN_AVOIDANCE) == 2)

    @property
    def pet_focused_cleaning(self) -> bool:
        return self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.PET_FOCUSED_CLEANING)

    @property
    def auto_change_mop(self) -> bool:
        return (
            self._capability.auto_change_mop and self._device.get_property(DreameVacuumProperty.AUTO_CHANGE_MOP) == 1
        )

    @property
    def self_clean_by_time(self) -> bool:
        return (
            self.self_clean_value
            and self._capability.self_clean_frequency
            and self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY)
            == DreameVacuumSelfCleanFrequency.BY_TIME.value
        )

    @property
    def self_clean_intelligent(self) -> bool:
        return (
            self._capability.self_clean_frequency
            and self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY)
            == DreameVacuumSelfCleanFrequency.INTELLIGENT.value
        )

    @property
    def map_backup_status(self) -> int | None:
        value = self._get_property(DreameVacuumProperty.MAP_BACKUP_STATUS)
        if value == 1:
            return 2
        return value

    @property
    def map_backup_status_name(self) -> str:
        """Return map backup status as string for translation."""
        return MAP_BACKUP_STATUS_TO_NAME.get(self.map_backup_status, STATE_UNKNOWN)

    @property
    def map_recovery_status(self) -> int | None:
        value = self._get_property(DreameVacuumProperty.MAP_RECOVERY_STATUS)
        if value == 1:
            return 2
        return value

    @property
    def map_recovery_status_name(self) -> str:
        """Return map recovery status as string for translation."""
        return MAP_RECOVERY_STATUS_TO_NAME.get(self.map_recovery_status, STATE_UNKNOWN)

    @property
    def clean_water_tank_status(self) -> DreameVacuumCleanWaterTankStatus:
        """Return clean water tank status of the device."""
        value = self._get_property(DreameVacuumProperty.CLEAN_WATER_TANK_STATUS)
        if value is not None and value in DreameVacuumCleanWaterTankStatus._value2member_map_:
            if value == DreameVacuumCleanWaterTankStatus.CHECKING.value:
                value = DreameVacuumCleanWaterTankStatus.INSTALLED.value
            return DreameVacuumCleanWaterTankStatus(value)
        if value is not None:
            _LOGGER.debug("CLEAN_WATER_TANK_STATUS not supported: %s", value)
        return DreameVacuumCleanWaterTankStatus.UNKNOWN

    @property
    def clean_water_tank_status_name(self) -> str:
        """Return clean water tank status as string for translation."""
        return CLEAN_WATER_TANK_STATUS_TO_NAME.get(self.clean_water_tank_status, STATE_UNKNOWN)

    @property
    def dirty_water_tank_status(self) -> DreameVacuumDirtyWaterTankStatus:
        """Return dirty water tank status of the device."""
        value = self._get_property(DreameVacuumProperty.DIRTY_WATER_TANK_STATUS)
        if value is not None and value in DreameVacuumDirtyWaterTankStatus._value2member_map_:
            return DreameVacuumDirtyWaterTankStatus(value)
        if value is not None:
            _LOGGER.debug("DIRTY_WATER_TANK_STATUS not supported: %s", value)
        return DreameVacuumDirtyWaterTankStatus.UNKNOWN

    @property
    def dirty_water_tank_status_name(self) -> str:
        """Return dirty water tank status as string for translation."""
        return DIRTY_WATER_TANK_STATUS_TO_NAME.get(self.dirty_water_tank_status, STATE_UNKNOWN)

    @property
    def dust_bag_status(self) -> DreameVacuumDustBagStatus:
        """Return dust bag status of the device."""
        value = self._get_property(DreameVacuumProperty.DUST_BAG_STATUS)
        if value is not None and value in DreameVacuumDustBagStatus._value2member_map_:
            return DreameVacuumDustBagStatus(value)
        if value is not None:
            _LOGGER.debug("DUST_BAG_STATUS not supported: %s", value)
        return DreameVacuumDustBagStatus.UNKNOWN

    @property
    def dust_bag_status_name(self) -> str:
        """Return dust bag status as string for translation."""
        return DUST_BAG_STATUS_TO_NAME.get(self.dust_bag_status, STATE_UNKNOWN)

    @property
    def auto_lds_coverage(self) -> DreameVacuumAutoLDSCoverage:
        if self._capability.auto_lds_lifting:
            value = self._device.get_property(DreameVacuumProperty.AUTO_LDS_COVERAGE)
            if value is not None and value in DreameVacuumAutoLDSCoverage._value2member_map_:
                return DreameVacuumAutoLDSCoverage(value)
            if value is not None:
                _LOGGER.debug("AUTO_LDS_COVERAGE not supported: %s", value)
        return DreameVacuumAutoLDSCoverage.UNKNOWN

    @property
    def auto_lds_coverage_name(self) -> str:
        """Return Auto LDS coverage as string for translation."""
        auto_lds_coverage = self.auto_lds_coverage
        if auto_lds_coverage in DreameVacuumAutoLDSCoverage._value2member_map_:
            return AUTO_LDS_COVERAGE_TO_NAME.get(DreameVacuumAutoLDSCoverage(auto_lds_coverage), STATE_UNKNOWN)
        return STATE_UNKNOWN

    @property
    def obstacle_crossing(self) -> DreameVacuumObstacleCrossing:
        value = self._get_property(DreameVacuumProperty.OBSTACLE_CROSSING)
        if value is not None and value in DreameVacuumObstacleCrossing._value2member_map_:
            return DreameVacuumObstacleCrossing(value)
        return DreameVacuumObstacleCrossing.UNKNOWN

    @property
    def obstacle_crossing_name(self) -> str:
        return OBSTACLE_CROSSING_TO_NAME.get(self.obstacle_crossing, STATE_UNKNOWN)

    @property
    def streaming_voice_prompt(self) -> DreameVacuumStreamingVoicePrompt:
        value = self._device.get_auto_switch_property(DreameVacuumAutoSwitchProperty.STREAMING_VOICE_PROMPT)
        if value is not None and value in DreameVacuumStreamingVoicePrompt._value2member_map_:
            return DreameVacuumStreamingVoicePrompt(value)
        return DreameVacuumStreamingVoicePrompt.UNKNOWN

    @property
    def streaming_voice_prompt_name(self) -> str:
        return STREAMING_VOICE_PROMPT_TO_NAME.get(self.streaming_voice_prompt, STATE_UNKNOWN)

    @property
    def stain_recognition(self) -> DreameVacuumStainRecognition:
        fluid_detection = self.ai_fluid_detection
        if fluid_detection is None:
            return DreameVacuumStainRecognition.UNKNOWN
        if not fluid_detection:
            return DreameVacuumStainRecognition.OFF
        value = self._get_property(DreameVacuumProperty.STAIN_RECOGNITION)
        if value is not None and value >= 0 and value + 1 in DreameVacuumStainRecognition._value2member_map_:
            return DreameVacuumStainRecognition(value + 1)
        return DreameVacuumStainRecognition.UNKNOWN

    @property
    def stain_recognition_name(self) -> str:
        return STAIN_RECOGNITION_TO_NAME.get(self.stain_recognition, STATE_UNKNOWN)

    @property
    def detergent_status(self) -> DreameVacuumDetergentStatus:
        """Return detergent status of the device."""
        value = self._get_property(DreameVacuumProperty.DETERGENT_STATUS)
        if value is not None and value in DreameVacuumDetergentStatus._value2member_map_:
            return DreameVacuumDetergentStatus(value)
        if value is not None:
            _LOGGER.debug("DETERGENT_STATUS not supported: %s", value)
        return DreameVacuumDetergentStatus.UNKNOWN

    @property
    def detergent_status_name(self) -> str:
        """Return detergent status as string for translation."""
        return DETERGENT_STATUS_TO_NAME.get(self.detergent_status, STATE_UNKNOWN)

    @property
    def hot_water_status(self) -> DreameVacuumHotWaterStatus:
        """Return hot water status of the device."""
        value = self._get_property(DreameVacuumProperty.HOT_WATER_STATUS)
        if value is not None and value in DreameVacuumHotWaterStatus._value2member_map_:
            return DreameVacuumHotWaterStatus(value)
        if value is not None:
            _LOGGER.debug("HOT_WATER_STATUS not supported: %s", value)
        return DreameVacuumHotWaterStatus.UNKNOWN

    @property
    def hot_water_status_name(self) -> str:
        """Return hot water status as string for translation."""
        return HOT_WATER_STATUS_TO_NAME.get(self.hot_water_status, STATE_UNKNOWN)

    @property
    def station_drainage_status(self) -> DreameVacuumStationDrainageStatus:
        """Return station drainage status of the device."""
        value = self._get_property(DreameVacuumProperty.STATION_DRAINAGE_STATUS)
        if value is not None and value in DreameVacuumStationDrainageStatus._value2member_map_:
            return DreameVacuumStationDrainageStatus(value)
        if value is not None:
            _LOGGER.debug("STATION_DRAINAGE_STATUS not supported: %s", value)
        return DreameVacuumStationDrainageStatus.UNKNOWN

    @property
    def station_drainage_status_name(self) -> str:
        """Return station drainage status as string for translation."""
        return STATION_DRAINAGE_STATUS_TO_NAME.get(self.station_drainage_status, STATE_UNKNOWN)

    @property
    def dust_bag_drying_status(self) -> DreameVacuumDustBagDryingStatus:
        """Return dust bag drying status of the device."""
        value = self._get_property(DreameVacuumProperty.DUST_BAG_DRYING_STATUS)
        if value is not None and value in DreameVacuumDustBagDryingStatus._value2member_map_:
            return DreameVacuumDustBagDryingStatus(value)
        if value is not None:
            _LOGGER.debug("DUST_BAG_DRYING_STATUS_STATUS not supported: %s", value)
        return DreameVacuumDustBagDryingStatus.UNKNOWN

    @property
    def dust_bag_drying_status_name(self) -> str:
        """Return dust bag drying status as string for translation."""
        return DUST_BAG_DRYING_STATUS_TO_NAME.get(self.dust_bag_drying_status, STATE_UNKNOWN)

    @property
    def drying_left_time(self) -> int:
        """Return drying left time calculated from progress."""
        progress = self._get_property(DreameVacuumProperty.DRYING_PROGRESS)
        if progress is not None and progress >= 0 and self.drying:
            drying_time = (
                int(self._capability.silent_drying_time)
                if self.silent_drying
                else (self._drying_time if self._drying_time else self._get_property(DreameVacuumProperty.DRYING_TIME))
            ) * 60
            if progress == 0:
                return drying_time
            return int((1 - (progress / 100)) * drying_time)
        return 0

    @property
    def cleaning_sequence_v2(self) -> bool:
        return bool(self.selected_map.version > 1) if self.selected_map else self._capability.cleaning_sequence_v2

    @property
    def custom_order(self) -> bool:
        """Returns true when custom cleaning sequence is set."""
        if self.cleaning_sequence_v2:
            return True
        if self.cleangenius_cleaning and not self._capability.cleangenius_mode:
            return False
        segments = self.current_segments
        if segments:
            for v in segments.values():
                if v.order:
                    return True
        return False

    @property
    def segment_order(self) -> list[int] | None:
        """Returns cleaning order list."""
        segments = self.current_segments
        if segments:
            return (
                list(
                    sorted(
                        segments,
                        key=lambda segment_id: segments[segment_id].order if segments[segment_id].order else 99,
                    )
                )
                if self.custom_order
                else None
            )
        return [] if self.custom_order else None

    @property
    def has_saved_map(self) -> bool:
        """Returns true when device has saved map and knowns its location on saved map."""
        if self._map_manager is None:
            return True

        current_map = self.current_map
        return bool(
            current_map is not None
            and current_map.saved_map_status == 2
            and not self.has_temporary_map
            and not self.has_new_map
            and not current_map.empty_map
        )

    @property
    def has_temporary_map(self) -> bool:
        """Returns true when device cannot store the newly created map and waits prompt for restoring or discarding it."""
        if self._map_manager is None:
            return False

        current_map = self.current_map
        return bool(current_map is not None and current_map.temporary_map and not current_map.empty_map)

    @property
    def has_new_map(self) -> bool:
        """Returns true when fast mapping from empty map."""
        if self._map_manager is None:
            return False

        current_map = self.current_map
        return bool(
            current_map is not None
            and not current_map.temporary_map
            and not current_map.empty_map
            and current_map.new_map
        )

    @property
    def selected_map(self) -> MapData | None:
        """Return the selected map data"""
        if self._map_manager and not self.has_temporary_map and not self.has_new_map:
            return self._map_manager.selected_map

    @property
    def current_map(self) -> MapData | None:
        """Return the current map data"""
        if self._map_manager:
            return self._map_manager.get_map()

    @property
    def map_list(self) -> list[int] | None:
        """Return the saved map id list if multi floor map is enabled"""
        if self._map_manager:
            if self.multi_map:
                return self._map_manager.map_list

            selected_map = self._map_manager.selected_map
            if selected_map:
                return [selected_map.map_id]
        return []

    @property
    def map_data_list(self) -> dict[int, MapData] | None:
        """Return the saved map data list if multi floor map is enabled"""
        if self._map_manager:
            if self.multi_map:
                return self._map_manager.map_data_list
            selected_map = self.selected_map
            if selected_map:
                return {selected_map.map_id: selected_map}
        return {}

    @property
    def current_segments(self) -> dict[int, Segment] | None:
        """Return the segments of current map"""
        current_map = self.current_map
        if current_map and current_map.segments and not current_map.empty_map:
            return {k: v for k, v in current_map.segments.items() if v.visibility != False and not v.unmapped}
        return {}

    @property
    def segments(self) -> dict[int, Segment] | None:
        """Return the segments of selected map"""
        current_map = self.selected_map
        if current_map and current_map.segments and not current_map.empty_map:
            return current_map.segments
        return {}

    @property
    def current_room(self) -> Segment | None:
        """Return the segment that device is currently on"""
        if self._capability.lidar_navigation:
            current_map = self.current_map
            if current_map and current_map.segments and current_map.robot_segment and not current_map.empty_map:
                return current_map.segments[current_map.robot_segment]

    @property
    def station_room(self) -> Segment | None:
        """Returns segment that the station is currently on"""
        if self._capability.lidar_navigation:
            current_map = self.selected_map
            if current_map and current_map.segments and current_map.station_segment and not current_map.empty_map:
                return current_map.segments[current_map.station_segment]

    @property
    def previous_cleaning_sequence(self):
        if self.current_map and self.current_map.map_id in self._previous_cleaning_sequence:
            return self._previous_cleaning_sequence[self.current_map.map_id]

    @property
    def active_segments(self) -> list[int] | None:
        map_data = self.current_map
        if map_data and self.started and not self.fast_mapping:
            if self.segment_cleaning:
                if map_data.active_segments:
                    return map_data.active_segments
            elif (
                not self.zone_cleaning
                and not self.spot_cleaning
                and map_data.segments
                and not self.docked
                and not self.returning
                and not self.returning_paused
            ):
                return list(map_data.segments.keys())
            return []

    @property
    def skipped_segments(self) -> list[int] | None:
        map_data = self.current_map
        if map_data and self.started and not self.fast_mapping:
            return map_data.skipped_segments

    @property
    def completed_segments(self) -> list[int] | None:
        map_data = self.current_map
        if map_data and self.started and not self.fast_mapping:
            return map_data.completed_segments

    @property
    def job(self) -> dict[str, Any] | None:
        details = {
            ATTR_STATUS: self.status.name,
        }
        if self._device._protocol.cloud:
            details[ATTR_DID] = self._device._protocol.cloud.device_id
        if self._capability.custom_cleaning_mode:
            details[ATTR_CLEANING_MODE] = self.cleaning_mode.name
        details[ATTR_WATER_TANK if not self._capability.self_wash_base else ATTR_MOP_PAD] = (
            self.water_tank_or_mop_installed
        )

        if self.cleanup_completed:
            details.update(
                {
                    ATTR_CLEANED_AREA: self._get_property(DreameVacuumProperty.CLEANED_AREA),
                    ATTR_CLEANING_TIME: self._get_property(DreameVacuumProperty.CLEANING_TIME),
                    ATTR_COMPLETED: True,
                }
            )
        else:
            details[ATTR_COMPLETED] = False

        map_data = self.current_map
        if map_data:
            if map_data.active_segments:
                details[ATTR_ACTIVE_SEGMENTS] = map_data.active_segments
            elif map_data.active_areas is not None:
                if self.go_to_zone:
                    details[ATTR_ACTIVE_CRUISE_POINTS] = {
                        1: Coordinate(self.go_to_zone.x, self.go_to_zone.y, False, 0)
                    }
                else:
                    details[ATTR_ACTIVE_AREAS] = map_data.active_areas
            elif map_data.active_points is not None:
                details[ATTR_ACTIVE_POINTS] = map_data.active_points
            elif map_data.predefined_points is not None:
                details[ATTR_PREDEFINED_POINTS] = map_data.predefined_points
            elif map_data.active_cruise_points is not None:
                details[ATTR_ACTIVE_CRUISE_POINTS] = map_data.active_cruise_points
            if map_data.skipped_segments:
                details[ATTR_SKIPPED_SEGMENTS] = map_data.skipped_segments
        return details

    @property
    def attributes(self) -> dict[str, Any] | None:
        """Return the attributes of the device."""
        properties = [
            (DreameVacuumProperty.STATUS, False),
            (DreameVacuumProperty.CLEANING_MODE, False),
            (DreameVacuumProperty.SUCTION_LEVEL, False),
            (DreameVacuumProperty.TIGHT_MOPPING, True),
            (DreameVacuumProperty.ERROR, False),
            (DreameVacuumProperty.CLEANING_PAUSED, False),
            (DreameVacuumProperty.RELOCATION_STATUS, False),
            (DreameVacuumProperty.LOW_WATER_WARNING, False),
            (DreameVacuumProperty.CLEANING_TIME, False),
            (DreameVacuumProperty.CLEANED_AREA, False),
            (DreameVacuumProperty.VOICE_PACKET_ID, False),
            (DreameVacuumProperty.TIMEZONE, False),
            (DreameVacuumProperty.MAIN_BRUSH_TIME_LEFT, False),
            (DreameVacuumProperty.MAIN_BRUSH_LEFT, False),
            (DreameVacuumProperty.SIDE_BRUSH_TIME_LEFT, False),
            (DreameVacuumProperty.SIDE_BRUSH_LEFT, False),
            (DreameVacuumProperty.FILTER_LEFT, False),
            (DreameVacuumProperty.FILTER_TIME_LEFT, False),
            (DreameVacuumProperty.TANK_FILTER_LEFT, False),
            (DreameVacuumProperty.TANK_FILTER_TIME_LEFT, False),
            (DreameVacuumProperty.SILVER_ION_LEFT, False),
            (DreameVacuumProperty.SILVER_ION_TIME_LEFT, False),
            (DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_LEFT, False),
            (DreameVacuumProperty.DIRTY_WATER_CHANNEL_DIRTY_TIME_LEFT, False),
            (DreameVacuumProperty.TOTAL_CLEANED_AREA, False),
            (DreameVacuumProperty.TOTAL_CLEANING_TIME, False),
            (DreameVacuumProperty.CLEANING_COUNT, False),
            (DreameVacuumProperty.CUSTOMIZED_CLEANING, True),
            (DreameVacuumProperty.NATION_MATCHED, False),
            (DreameVacuumProperty.TOTAL_RUNTIME, False),
            (DreameVacuumProperty.TOTAL_CRUISE_TIME, False),
            (DreameVacuumProperty.MULTI_FLOOR_MAP, True),
            (DreameVacuumProperty.SCHEDULED_CLEAN, False),
            (DreameVacuumProperty.VOICE_ASSISTANT, True),
            (DreameVacuumProperty.VOICE_ASSISTANT_LANGUAGE, False),
            (DreameVacuumProperty.SELF_CLEAN, True),
            (DreameVacuumProperty.OBSTACLE_AVOIDANCE, True),
            (DreameVacuumProperty.VOLUME, False),
            (DreameVacuumProperty.CHILD_LOCK, True),
            (DreameVacuumProperty.RESUME_CLEANING, True),
            (DreameVacuumProperty.MAP_SAVING, True),
            (DreameVacuumProperty.CARPET_BOOST, True),
            (DreameVacuumProperty.SCHEDULE, False),
            (DreameVacuumProperty.MAP_RECOVERY_STATUS, False),
            (DreameVacuumProperty.AUTO_WATER_REFILLING, True),
            (DreameVacuumProperty.BATTERY_CHARGE_LEVEL, False),
            (DreameVacuumProperty.RING_LIGHT_ALWAYS_ON, True),
        ]

        capability = self._capability

        def add(condition, *items):
            if condition:
                properties.extend(items)

        add(
            capability.auto_emptying,
            (DreameVacuumProperty.AUTO_DUST_COLLECTING, False),
            (DreameVacuumProperty.AUTO_EMPTY_STATUS, False),
        )
        add(capability.cleaning_progress, (DreameVacuumProperty.CLEANING_PROGRESS, False))
        add(capability.task_type, (DreameVacuumProperty.TASK_TYPE, False))
        add(capability.intelligent_recognition, (DreameVacuumProperty.INTELLIGENT_RECOGNITION, True))
        add(
            capability.deodorizer,
            (DreameVacuumProperty.DEODORIZER_LEFT, False),
            (DreameVacuumProperty.DEODORIZER_TIME_LEFT, False),
        )
        add(
            capability.wheel,
            (DreameVacuumProperty.WHEEL_DIRTY_LEFT, False),
            (DreameVacuumProperty.WHEEL_DIRTY_TIME_LEFT, False),
        )
        add(
            capability.onboard_dirty_water_tank,
            (DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_LEFT, False),
            (DreameVacuumProperty.ONBOARD_DIRTY_WATER_TANK_TIME_LEFT, False),
        )
        add(
            capability.scale_inhibitor,
            (DreameVacuumProperty.SCALE_INHIBITOR_LEFT, False),
            (DreameVacuumProperty.SCALE_INHIBITOR_TIME_LEFT, False),
        )
        add(
            capability.fluffing_roller,
            (DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_LEFT, False),
            (DreameVacuumProperty.FLUFFING_ROLLER_DIRTY_TIME_LEFT, False),
        )
        add(
            capability.roller_mop_filter,
            (DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_LEFT, False),
            (DreameVacuumProperty.ROLLER_MOP_FILTER_DIRTY_TIME_LEFT, False),
        )
        add(
            capability.water_outlet_filter,
            (DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_LEFT, False),
            (DreameVacuumProperty.WATER_OUTLET_FILTER_DIRTY_TIME_LEFT, False),
        )
        add(
            capability.washboard_cleaning,
            (DreameVacuumProperty.WASHBOARD_CLEANING_LEFT, False),
            (DreameVacuumProperty.WASHBOARD_CLEANING_TIME_LEFT, False),
        )
        add(
            capability.squeegee,
            (DreameVacuumProperty.SQUEEGEE_LEFT, False),
            (DreameVacuumProperty.SQUEEGEE_TIME_LEFT, False),
        )
        add(
            not capability.disable_mop_consumable,
            (DreameVacuumProperty.MOP_PAD_LEFT, False),
            (DreameVacuumProperty.MOP_PAD_TIME_LEFT, False),
        )
        add(
            capability.detergent,
            (DreameVacuumProperty.DETERGENT_LEFT, False),
            (DreameVacuumProperty.DETERGENT_TIME_LEFT, False),
        )
        add(capability.backup_map, (DreameVacuumProperty.MAP_BACKUP_STATUS, False))
        add(
            not capability.disable_sensor_cleaning,
            (DreameVacuumProperty.SENSOR_DIRTY_LEFT, False),
            (DreameVacuumProperty.SENSOR_DIRTY_TIME_LEFT, False),
        )
        add(
            not capability.dnd_task,
            (DreameVacuumProperty.DND_START, False),
            (DreameVacuumProperty.DND_END, False),
        )
        properties.append(
            (DreameVacuumProperty.CARPET_RECOGNITION, False)
            if capability.carpet_recognition
            else (DreameVacuumProperty.CARPET_SENSITIVITY, False)
        )
        add(
            capability.mop_pad_unmounting or capability.auto_carpet_cleaning or capability.mop_pad_lifting_plus,
            (DreameVacuumProperty.CARPET_CLEANING, False),
        )
        add(not capability.auto_empty_mode, (DreameVacuumProperty.AUTO_EMPTY_FREQUENCY, False))
        add(capability.mop_pad_unmounting, (DreameVacuumProperty.AUTO_MOUNT_MOP, True))
        add(capability.auto_add_detergent, (DreameVacuumProperty.AUTO_ADD_DETERGENT, False))
        add(capability.clean_carpets_first, (DreameVacuumProperty.CLEAN_CARPETS_FIRST, True))
        add(
            capability.auto_empty_base and capability.dock_status,
            (DreameVacuumProperty.DUST_BAG_STATUS, False),
        )
        add(
            capability.self_wash_base,
            (DreameVacuumProperty.DRYING_TIME, False),
            (DreameVacuumProperty.DRYING_PROGRESS, False),
        )
        add(
            capability.self_wash_base and capability.dock_status and not capability.no_detergent,
            (DreameVacuumProperty.DETERGENT_STATUS, False),
        )
        add(capability.drainage, (DreameVacuumProperty.STATION_DRAINAGE_STATUS, False))
        add(
            capability.hot_washing or capability.water_temperature,
            (DreameVacuumProperty.HOT_WATER_STATUS, False),
        )

        attributes = {}

        timing_clean = self._get_property(DreameVacuumProperty.SCHEDULED_CLEAN)
        if timing_clean is not None:
            attributes[ATTR_TIMING_CLEAN] = timing_clean

        current_map = self.current_map
        if current_map:
            if current_map.startup_method is not None:
                attributes[ATTR_STARTUP_METHOD] = current_map.startup_method.name.replace("_", " ").title()
            if current_map.current_mop_type is not None:
                attributes[ATTR_CURRENT_MOP_TYPE] = current_map.current_mop_type

        customized = (
            not self.zone_cleaning
            and not self.spot_cleaning
            and (self.cleangenius_cleaning or (self.customized_cleaning and self.has_saved_map))
        )
        if not self._capability.self_wash_base:
            if not self._capability.embedded_tank:
                attributes[ATTR_WATER_TANK] = self.water_tank_or_mop_installed
                properties.append((DreameVacuumProperty.WATER_VOLUME, False))
        else:
            attributes[ATTR_MOP_PAD] = self.water_tank_or_mop_installed
            attributes[ATTR_MOP_PAD_HUMIDITY] = self.mop_pad_humidity_name.replace("_", " ").capitalize()
            attributes[f"{ATTR_MOP_PAD_HUMIDITY}_list"] = (
                [v.replace("_", " ").capitalize() for v in self.mop_pad_humidity_list.keys()]
                if PROPERTY_AVAILABILITY["mop_pad_humidity"](self._device) or customized
                else []
            )
            if self._capability.dock_status:
                properties.extend(
                    [
                        (DreameVacuumProperty.CLEAN_WATER_TANK_STATUS, False),
                        (DreameVacuumProperty.DIRTY_WATER_TANK_STATUS, False),
                    ]
                )

            if self._capability.mop_clean_frequency:
                attributes[ATTR_MOP_CLEAN_FREQUENCY] = self.self_clean_value
            else:
                if self.self_clean_value is not None:
                    attributes[ATTR_SELF_CLEAN_TIME if self.self_clean_by_time else ATTR_SELF_CLEAN_AREA] = (
                        self.self_clean_value
                    )
                attributes[ATTR_SELF_CLEAN_AREA_MIN] = self.self_clean_area_min
                attributes[ATTR_SELF_CLEAN_AREA_MAX] = self.self_clean_area_max
                attributes[ATTR_SELF_CLEAN_AREA_DEFAULT] = self.self_clean_area_default
                attributes[ATTR_PREVIOUS_SELF_CLEAN_AREA] = self.previous_self_clean_area
                if self._capability.self_clean_frequency:
                    attributes[ATTR_SELF_CLEAN_TIME_MIN] = self.self_clean_time_min
                    attributes[ATTR_SELF_CLEAN_TIME_MAX] = self.self_clean_time_max
                    attributes[ATTR_SELF_CLEAN_TIME_DEFAULT] = self.self_clean_time_default
                    attributes[ATTR_PREVIOUS_SELF_CLEAN_TIME] = self.previous_self_clean_time

            if not self._capability.smart_mop_washing:
                if self._capability.ultra_clean_mode:
                    properties.append((DreameVacuumAutoSwitchProperty.ULTRA_CLEAN_MODE, True))

                properties.append((DreameVacuumProperty.MOP_WASH_LEVEL, False))
            else:
                properties.append((DreameVacuumProperty.SMART_MOP_WASHING, True))

                attributes[ATTR_WASHING_MODE] = self.washing_mode_name.replace("_", " ").capitalize()
                attributes[f"{ATTR_WASHING_MODE}_list"] = (
                    [v.replace("_", " ").capitalize() for v in self.washing_mode_list.keys()]
                    if PROPERTY_AVAILABILITY["washing_mode"](self._device)
                    else []
                )

            if self._capability.mopping_with_detergent:
                properties.append((DreameVacuumProperty.MOPPING_WITH_DETERGENT, True))

        add(
            capability.auto_switch_settings,
            (DreameVacuumAutoSwitchProperty.MOPPING_MODE, False),
            (DreameVacuumAutoSwitchProperty.AUTO_DRYING, True),
            (DreameVacuumAutoSwitchProperty.COLLISION_AVOIDANCE, True),
            (DreameVacuumAutoSwitchProperty.FILL_LIGHT, True),
        )
        add(
            capability.camera_streaming,
            (DreameVacuumAIProperty.AI_OBSTACLE_DETECTION, True),
            (DreameVacuumAIProperty.AI_PET_DETECTION, True),
            (DreameVacuumAIProperty.AI_OBSTACLE_PICTURE, True),
            (DreameVacuumAIProperty.AI_OBSTACLE_IMAGE_UPLOAD, True),
            (DreameVacuumAIProperty.PET_FOCUSED_DETECTION, True),
            (DreameVacuumAutoSwitchProperty.STREAMING_VOICE_PROMPT, not capability.quiet_streaming_voice_prompt),
        )
        add(capability.large_particles_boost, (DreameVacuumAIProperty.LARGE_PARTICLES_BOOST, True))
        add(
            capability.fluid_detection and capability.stain_recognition,
            (DreameVacuumProperty.STAIN_RECOGNITION, False),
        )
        add(
            capability.self_wash_base and capability.hot_washing and not capability.smart_mop_washing,
            (DreameVacuumAutoSwitchProperty.HOT_WASHING, True),
        )
        add(capability.pet_furniture, (DreameVacuumAutoSwitchProperty.PET_FOCUSED_CLEANING, True))
        add(capability.max_suction_power, (DreameVacuumAutoSwitchProperty.MAX_SUCTION_POWER, True))
        add(capability.uv_sterilization, (DreameVacuumAutoSwitchProperty.UV_STERILIZATION, True))
        add(capability.custom_cleaning_mode, (DreameVacuumAutoSwitchProperty.CUSTOM_MOPPING_MODE, False))
        add(capability.cleaning_route, (DreameVacuumAutoSwitchProperty.CLEANING_ROUTE, False))
        add(capability.cleangenius, (DreameVacuumAutoSwitchProperty.CLEANGENIUS, False))
        add(capability.cleangenius_mode, (DreameVacuumProperty.CLEANGENIUS_MODE, False))
        add(capability.water_temperature, (DreameVacuumProperty.WATER_TEMPERATURE, False))
        add(capability.silent_drying, (DreameVacuumProperty.SILENT_DRYING, True))
        add(capability.hair_compression, (DreameVacuumProperty.HAIR_COMPRESSION, True))
        add(capability.side_brush_carpet_rotate, (DreameVacuumProperty.SIDE_BRUSH_CARPET_ROTATE, True))
        add(capability.lift_chassis_on_carpet, (DreameVacuumProperty.LIFT_CHASSIS_ON_CARPET, True))
        add(capability.roller_cover, (DreameVacuumProperty.CLOSE_ROLLER_COVER_ON_CARPET, True))
        add(
            capability.auto_lds_lifting,
            (DreameVacuumProperty.LDS_STATE, True),
            (DreameVacuumProperty.AUTO_LDS_COVERAGE, False),
        )
        add(capability.mop_pressure, (DreameVacuumProperty.MOP_PRESSURE, False))
        add(capability.mop_temperature, (DreameVacuumProperty.MOP_TEMPERATURE, False))
        add(
            capability.obstacle_crossing,
            (DreameVacuumProperty.OBSTACLE_CROSSING, not capability.intelligent_obstacle_crossing),
        )
        add(
            capability.clearance_leg_obstacle_crossing,
            (DreameVacuumProperty.CLEARANCE_LEG_OBSTACLE_CROSSING, True),
        )
        add(
            capability.dust_bag_drying or capability.manual_dust_bag_drying,
            (DreameVacuumProperty.DUST_BAG_DRYING_STATUS, False),
            (DreameVacuumProperty.DUST_BAG_DRYING_LEFT, False),
        )
        add(
            self._device.capability.dnd_functions,
            (DreameVacuumProperty.DND_DISABLE_RESUME_CLEANING, True),
            (DreameVacuumProperty.DND_DISABLE_AUTO_EMPTY, True),
            (DreameVacuumProperty.DND_REDUCE_VOLUME, True),
        )
        add(
            capability.self_wash_base and not capability.custom_mopping_route and not capability.cleaning_route,
            (DreameVacuumAutoSwitchProperty.MOPPING_TYPE, False),
        )
        add(
            capability.self_wash_base and capability.self_clean_frequency,
            (DreameVacuumAutoSwitchProperty.SELF_CLEAN_FREQUENCY, False),
        )
        add(capability.floor_direction_cleaning, (DreameVacuumAutoSwitchProperty.FLOOR_DIRECTION_CLEANING, True))
        add(capability.intensive_carpet_cleaning, (DreameVacuumAutoSwitchProperty.INTENSIVE_CARPET_CLEANING, True))
        add(
            capability.mop_extend,
            (DreameVacuumAutoSwitchProperty.MOP_EXTEND, True),
            (DreameVacuumAutoSwitchProperty.MOP_EXTEND_FREQUENCY, False),
        )
        add(
            not capability.mop_extend and capability.mop_pad_swing,
            (DreameVacuumAutoSwitchProperty.MOP_PAD_SWING, False),
        )
        add(
            capability.mop_pad_swing_plus,
            (DreameVacuumAutoSwitchProperty.GAP_CLEANING_EXTENSION, True),
            (DreameVacuumAutoSwitchProperty.MOPPING_UNDER_FURNITURES, True),
        )
        add(capability.auto_recleaning, (DreameVacuumAutoSwitchProperty.AUTO_RECLEANING, False))
        add(capability.auto_rewashing, (DreameVacuumAutoSwitchProperty.AUTO_REWASHING, False))
        add(
            capability.wider_corner_coverage and not capability.mop_pad_swing and not capability.mop_clean_frequency,
            (
                DreameVacuumAutoSwitchProperty.WIDER_CORNER_COVERAGE,
                not capability.wider_corner_coverage_frequency,
            ),
        )
        add(capability.self_wash_base, (DreameVacuumProperty.SELF_CLEAN, True))
        add(capability.manual_dust_bag_drying, (DreameVacuumProperty.DUST_BAG_DRYING, True))
        add(capability.active_suspension, (DreameVacuumProperty.ACTIVE_SUSPENSION_CROSSING, True))
        add(capability.auto_change_mop, (DreameVacuumProperty.AUTO_CHANGE_MOP, True))
        add(capability.dynamic_obstacle_cleaning, (DreameVacuumProperty.DYNAMIC_OBSTACLE_CLEANING, True))
        add(capability.pressurized_cleaning, (DreameVacuumProperty.PRESSURIZED_CLEANING, True))
        add(capability.low_lying_area_frequency, (DreameVacuumProperty.LOW_LYING_AREA_FREQUENCY, False))
        add(capability.scraper_frequency, (DreameVacuumProperty.SCRAPER_FREQUENCY, False))
        add(capability.battery_charge_level, (DreameVacuumProperty.BATTERY_CHARGE_LEVEL, False))
        add(capability.auto_empty_area, (DreameVacuumProperty.AUTO_EMPTY_AREA, False))
        add(capability.power_saving, (DreameVacuumProperty.POWER_SAVING, True))
        add(capability.minimal_voice_prompts, (DreameVacuumProperty.MINIMAL_VOICE_PROMPTS, True))
        add(
            capability.active_light_enhanced_detection,
            (DreameVacuumAIProperty.ACTIVE_LIGHT_ENHANCED_DETECTION, True),
        )
        add(capability.hatch_control, (DreameVacuumProperty.LOWER_HATCH_CONTROL, False))
        add(capability.customize_wake_word, (DreameVacuumProperty.DISABLE_VOICE_WAKE_UP, True))

        for prop in properties:
            property = prop[0]
            value = self._get_property(property)
            if value is not None:
                prop_name = property.name.lower()

                if prop[1] == True:
                    value = bool(value > 0)
                elif property.name in _NAMED_ATTRIBUTES:
                    named = _NAMED_ATTRIBUTES[property.name]
                    if named.capability and not getattr(self._capability, named.capability):
                        continue
                    value = named.format(getattr(self, f"{prop_name}_name"))
                    if named.options_gate:
                        attributes[f"{prop_name}_list"] = (
                            [named.format(v) for v in getattr(self, named.options or f"{prop_name}_list").keys()]
                            if named.options_gate == "always"
                            or PROPERTY_AVAILABILITY[property.name](self._device)
                            or (named.options_gate == "customized" and customized)
                            else []
                        )
                elif property is DreameVacuumProperty.LOWER_HATCH_CONTROL:
                    value = bool(value == 1)
                elif property is DreameVacuumProperty.CUSTOMIZED_CLEANING:
                    value = bool(value and not self.zone_cleaning and not self.spot_cleaning and self.has_saved_map)
                elif property is DreameVacuumProperty.SCHEDULED_CLEAN:
                    value = self.scheduled_clean
                elif property is DreameVacuumProperty.AUTO_DUST_COLLECTING:
                    if self._capability.auto_empty_mode:
                        attributes[ATTR_AUTO_EMPTY_MODE] = self.auto_empty_mode_name.replace("_", " ").capitalize()
                        attributes[f"{ATTR_AUTO_EMPTY_MODE}_list"] = [
                            v.replace("_", " ").capitalize() for v in self.auto_empty_mode_list.keys()
                        ]
                    value = bool(value > 0)
                elif (
                    property is DreameVacuumProperty.DRYING_TIME
                    and not self._capability.mop_clean_frequency
                    and not self._capability.long_drying_time
                ):
                    attributes[f"{prop_name}_list"] = list(self.drying_time_list.values())
                elif property is DreameVacuumProperty.SCHEDULE:
                    value = self.schedule
                attributes[prop_name] = value

        attributes[ATTR_DND] = (self.dnd_tasks or []) if capability.dnd_task else self.dnd

        if self._capability.off_peak_charging:
            attributes[ATTR_OFF_PEAK_CHARGING] = self.off_peak_charging
            attributes[ATTR_OFF_PEAK_CHARGING_START] = self.off_peak_charging_start
            attributes[ATTR_OFF_PEAK_CHARGING_END] = self.off_peak_charging_end

        if self._capability.shortcuts:
            attributes[ATTR_SHORTCUTS] = (
                {str(k): v.as_dict() for k, v in self.shortcuts.items() if v is not None}
                if self.shortcuts is not None
                else {}
            )

        attributes[ATTR_BATTERY] = self.battery_level
        attributes[ATTR_CLEANING_SEQUENCE] = self.segment_order
        attributes[ATTR_CHARGING] = self.charging
        attributes[ATTR_DOCKED] = self.docked
        attributes[ATTR_LOCATED] = self.located
        attributes[ATTR_STARTED] = self.started
        attributes[ATTR_PAUSED] = self.paused
        attributes[ATTR_RUNNING] = self.running
        attributes[ATTR_RETURNING_PAUSED] = self.returning_paused
        attributes[ATTR_RETURNING] = self.returning
        attributes[ATTR_SEGMENT_CLEANING] = self.segment_cleaning
        attributes[ATTR_ZONE_CLEANING] = self.zone_cleaning
        attributes[ATTR_SPOT_CLEANING] = self.spot_cleaning
        attributes[ATTR_CRUSING] = self.cruising
        attributes[ATTR_VACUUM_STATE] = self.state_name.lower()
        attributes[ATTR_HAS_SAVED_MAP] = self._map_manager is not None and self.has_saved_map
        attributes[ATTR_HAS_TEMPORARY_MAP] = self.has_temporary_map

        attributes[ATTR_HAS_ERROR] = self.has_error
        if self.faults is not None:
            attributes[ATTR_FAULTS] = {
                int(fault): ERROR_CODE_TO_ERROR_NAME.get(DreameVacuumErrorCode(fault), STATE_UNKNOWN)
                .replace("_", " ")
                .capitalize()
                for fault in self.faults
            }

        if self._capability.lidar_navigation:
            attributes[ATTR_MAPPING] = self.fast_mapping
            attributes[ATTR_MAPPING_AVAILABLE] = self.mapping_available
        if self._capability.auto_empty_base:
            attributes[ATTR_DUST_COLLECTION_AVAILABLE] = self.dust_collection_available
            attributes[ATTR_RETURNING_TO_EMPTY] = self.returning_to_empty
            attributes[ATTR_RETURNING_TO_EMPTY_PAUSED] = self.returning_to_empty_paused

        if self._capability.self_wash_base:
            attributes[ATTR_WASHING] = self.washing
            attributes[ATTR_WASHING_PAUSED] = self.washing_paused
            attributes[ATTR_DRYING] = self.drying
            if not self.auto_water_refilling_enabled:
                attributes[ATTR_LOW_WATER] = bool(self.low_water_warning)
            else:
                attributes[ATTR_DRAINING] = self.draining
            attributes[ATTR_WASHING_AVAILABLE] = bool(
                (self.washing_available or self.washing or self.returning_to_wash_paused or self.washing_paused)
                and not self.draining
                and not self.self_repairing
            )
            attributes[ATTR_RETURNING_TO_WASH] = self.returning_to_wash
            attributes[ATTR_RETURNING_TO_WASH_PAUSED] = self.returning_to_wash_paused
            attributes[ATTR_DRYING_AVAILABLE] = self.drying_available
            attributes[ATTR_DRAINING_AVAILABLE] = (
                self.water_tank_draining_available or self.water_tank_emptying_available
            )
            attributes[ATTR_DRYING_LEFT] = self.drying_left_time

        if self._capability.dust_bag_drying or self._capability.manual_dust_bag_drying:
            attributes[ATTR_DUST_BAG_DRYING_AVAILABLE] = self.dust_bag_drying_available

        if self._capability.cleangenius:
            attributes[ATTR_CLEANGENIUS] = bool(
                self.cleangenius_cleaning and not self.zone_cleaning and not self.spot_cleaning
            )

        if self._capability.wetness_level:
            attributes[ATTR_WETNESS_LEVEL] = self.wetness_level

        if self._map_manager:
            map_list = self._map_manager.map_list
            attributes[ATTR_MAP_COUNT] = len(self._map_manager.map_list) if map_list is not None else 0

        if self.map_list:
            attributes[ATTR_ACTIVE_SEGMENTS] = self.active_segments
            if self._capability.skip_area:
                attributes[ATTR_SKIP_AREA_AVAILABLE] = self.skip_area_available
                attributes[ATTR_SKIPPED_SEGMENTS] = self.skipped_segments
                attributes[ATTR_COMPLETED_SEGMENTS] = self.completed_segments
            if self._capability.lidar_navigation:
                attributes[ATTR_CURRENT_SEGMENT] = self.current_room.id if self.current_room else 0
            attributes[ATTR_SELECTED_MAP] = self.selected_map.map_name if self.selected_map else None
            attributes[ATTR_SELECTED_MAP_ID] = self.selected_map.map_id if self.selected_map else None
            attributes[ATTR_SELECTED_MAP_INDEX] = self.current_map.map_index if self.current_map else None
            attributes[ATTR_ROOMS] = {}
            attributes[ATTR_MAPS] = []
            for v in self.map_data_list.values():
                attributes[ATTR_ROOMS][v.map_name] = [
                    {ATTR_ID: j, ATTR_NAME: s.name, ATTR_ICON: s.icon, ATTR_TYPE: s.type, ATTR_INDEX: s.index}
                    for (j, s) in sorted(v.segments.items())
                    if s.visibility != False
                ]
                attributes[ATTR_MAPS].append(
                    {
                        ATTR_ID: v.map_id,
                        ATTR_DATE: (
                            datetime.fromtimestamp(int(v.last_updated))
                            if v.last_updated
                            else datetime.fromtimestamp(v.timestamp_ms) if v.timestamp_ms else datetime.now()
                        ),
                        ATTR_INDEX: v.map_index if self.multi_map else 1,
                        ATTR_NAME: v.map_name,
                        ATTR_CUSTOM_NAME: v.custom_name,
                        ATTR_RECOVERY_MAP: (
                            [
                                f"{time.strftime('%x %X', time.localtime(item.date.timestamp()))}: Map{index + 1} ({item.map_type.name.title()})"
                                for index, item in enumerate(v.recovery_map_list)
                            ]
                            if v.recovery_map_list
                            else None
                        ),
                    }
                )

        if self._capability.carpet_recognition:
            attributes[ATTR_CARPET_AVOIDANCE] = self.carpet_avoidance

        if self._capability.floor_direction_cleaning:
            attributes[ATTR_FLOOR_DIRECTION_CLEANING_AVAILABLE] = self.floor_direction_cleaning_available

        if self._capability.shortcuts:
            attributes[ATTR_SHORTCUT_TASK] = self.shortcut_task
        attributes[ATTR_FIRMWARE_VERSION] = str(self._device.info.version)
        attributes[ATTR_AP] = self._device.info.ap
        attributes[ATTR_LAST_UPDATED_TIME] = self._last_updated_time
        capability_list = self._capability.list
        if self._capability.walls and "walls" not in capability_list:
            capability_list.append("walls")
        attributes[ATTR_CAPABILITIES] = capability_list
        return attributes

    def segment_order_list(self, segment) -> list[int] | None:
        order = []
        segments = self.segments if self.cleaning_sequence_v2 else self.current_segments
        if segments:
            order = [
                v.order
                for k, v in sorted(
                    segments.items(),
                    key=lambda s: s[1].order if s[1].order != None else 0,
                )
                if v.order
            ]
            if not segment.order and len(order):
                order = order + [max(order) + 1]
        return list(map(str, order))


class DreameVacuumDeviceInfo:
    """Container of device information."""

    def __init__(self, data):
        self.data = data
        self.version = 0
        firmware_version = self.firmware_version
        if firmware_version is not None:
            firmware_version = firmware_version.split("_")
            if len(firmware_version) == 2:
                self.version = int(firmware_version[1])

    def __repr__(self):
        return "%s v%s (%s) @ %s - token: %s" % (
            self.model,
            self.version,
            self.mac,
            self.network_interface["localIp"] if self.network_interface else "",
        )

    @property
    def network_interface(self) -> str:
        """Information about network configuration."""
        if "netif" in self.data:
            return self.data["netif"]
        return None

    @property
    def ap(self) -> str:
        """Information about wifi configuration."""
        if "ap" in self.data:
            ap = self.data["ap"]
            return {
                "ssid": ap.get("ssid", ap.get("siid")),
                "bssid": ap.get("bssid"),
                "rssi": ap.get("rssi"),
                "ip": self.ip_address,
            }
        return None

    @property
    def model(self) -> Optional[str]:
        """Model string if available."""
        if "model" in self.data:
            return self.data["model"]
        return None

    @property
    def firmware_version(self) -> Optional[str]:
        """Firmware version if available."""
        if "fw_ver" in self.data and self.data["fw_ver"] is not None:
            return self.data["fw_ver"]
        if "ver" in self.data and self.data["ver"] is not None:
            return self.data["ver"]
        return None

    @property
    def hardware_version(self) -> Optional[str]:
        """Hardware version if available."""
        if "hw_ver" in self.data:
            return self.data["hw_ver"]
        return "Linux"

    @property
    def mac_address(self) -> Optional[str]:
        """MAC address if available."""
        if "mac" in self.data:
            return self.data["mac"]
        return None

    @property
    def ip_address(self) -> Optional[str]:
        """IP address if available."""
        if self.network_interface:
            return self.network_interface.get("localIp")
        return None

    @property
    def manufacturer(self) -> str:
        """Manufacturer name."""
        return "Dreametech™"

    @property
    def raw(self) -> dict[str, Any]:
        """Raw data as returned by the device."""
        return self.data
