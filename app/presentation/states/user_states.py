from aiogram.fsm.state import State, StatesGroup


class UserRegistrationStates(StatesGroup):
    LANGUAGE_SELECTION = State()
    AWAITING_PHONE = State()
    AWAITING_LOCATION = State()
    AWAITING_REGION = State()
    AWAITING_DISTRICT = State()
    AWAITING_OPTIONAL_INFO = State()
    AWAITING_NAME = State()
    AWAITING_AGE = State()
    AWAITING_GENDER = State()


class UserProfileStates(StatesGroup):
    AWAITING_NAME_EDIT = State()
    AWAITING_PHONE_EDIT = State()
    AWAITING_LOCATION_EDIT = State()
    AWAITING_AGE_EDIT = State()
    AWAITING_GENDER_EDIT = State()


class AppointmentBookingStates(StatesGroup):
    SELECTING_DENTIST_TYPE = State()
    SELECTING_DENTIST = State()
    SELECTING_DATE = State()
    SELECTING_TIME = State()
    CONFIRMING_APPOINTMENT = State()
    AWAITING_PATIENT_INFO = State()


class ReviewStates(StatesGroup):
    AWAITING_RATING = State()
    AWAITING_COMMENT = State()
    EDITING_REVIEW = State()


class SupportStates(StatesGroup):
    AWAITING_COMPLAINT = State()
    AWAITING_SUGGESTION = State()
    AWAITING_SUPPORT_MESSAGE = State()