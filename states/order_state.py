ORDER_STATES = {}


def set_order_state(telegram_id, payload):
    ORDER_STATES[telegram_id] = payload


def get_order_state(telegram_id):
    return ORDER_STATES.get(telegram_id)


def clear_order_state(telegram_id):
    ORDER_STATES.pop(telegram_id, None)
