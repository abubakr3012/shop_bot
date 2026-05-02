ADMIN_STATES = {}


def set_admin_state(telegram_id, payload):
    ADMIN_STATES[telegram_id] = payload


def get_admin_state(telegram_id):
    return ADMIN_STATES.get(telegram_id)


def clear_admin_state(telegram_id):
    ADMIN_STATES.pop(telegram_id, None)
