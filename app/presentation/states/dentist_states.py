from aiogram.fsm.state import State, StatesGroup


class DentistRegistrationStates(StatesGroup):
    LANGUAGE_SELECTION = State()
    AWAITING_NAME = State()
    AWAITING_PHONE = State()
    AWAITING_SPECIALIZATION = State()
    AWAITING_EXPERIENCE = State()
    AWAITING_LICENSE = State()
    AWAITING_CLINIC_NAME = State()
    AWAITING_CLINIC_ADDRESS = State()
    AWAITING_LOCATION = State()
    AWAITING_WORKING_HOURS = State()
    AWAITING_SCHEDULE = State()
    AWAITING_SERVICES = State()
    AWAITING_PRICING = State()
    AWAITING_BIO = State()
    AWAITING_PHOTO = State()


class DentistProfileStates(StatesGroup):
    AWAITING_CLINIC_UPDATE = State()
    AWAITING_SERVICES_UPDATE = State()
    AWAITING_SCHEDULE_UPDATE = State()
    AWAITING_BIO_UPDATE = State()
    AWAITING_PRICING_UPDATE = State()
    AWAITING_PHOTO_UPDATE = State()


class ScheduleManagementStates(StatesGroup):
    SELECTING_DATE = State()
    AWAITING_TIME_SLOTS = State()
    EDITING_SCHEDULE = State()
    DELETING_SCHEDULE = State()


class AppointmentManagementStates(StatesGroup):
    AWAITING_REJECTION_REASON = State()
    AWAITING_CUSTOM_REJECTION = State()
    AWAITING_RESCHEDULE_DATE = State()
    AWAITING_RESCHEDULE_TIME = State()
    AWAITING_COMPLETION_NOTES = State()


class PaymentStates(StatesGroup):
    SELECTING_PAYMENT_METHOD = State()
    PROCESSING_PAYMENT = State()
    CONFIRMING_PAYMENT = State()