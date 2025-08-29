from aiogram.fsm.state import State, StatesGroup


class AdminAuthStates(StatesGroup):
    AWAITING_LOGIN = State()
    AWAITING_PASSWORD = State()
    AWAITING_2FA_CODE = State()


class DentistManagementStates(StatesGroup):
    VIEWING_DENTIST = State()
    AWAITING_REJECTION_REASON = State()
    EDITING_DENTIST_INFO = State()
    AWAITING_DENTIST_SEARCH = State()


class UserManagementStates(StatesGroup):
    AWAITING_USER_SEARCH = State()
    VIEWING_USER = State()
    AWAITING_BLOCK_REASON = State()


class AppointmentManagementStates(StatesGroup):
    VIEWING_APPOINTMENTS = State()
    FILTERING_APPOINTMENTS = State()
    AWAITING_APPOINTMENT_SEARCH = State()


class BroadcastStates(StatesGroup):
    SELECTING_TARGET = State()
    AWAITING_MESSAGE = State()
    AWAITING_CONFIRMATION = State()
    SENDING_BROADCAST = State()


class StatisticsStates(StatesGroup):
    GENERATING_REPORT = State()
    EXPORTING_DATA = State()
    AWAITING_EXPORT_FORMAT = State()


class SystemManagementStates(StatesGroup):
    AWAITING_SETTING_VALUE = State()
    AWAITING_MAINTENANCE_MESSAGE = State()
    CREATING_ADMIN = State()
    AWAITING_ADMIN_INFO = State()