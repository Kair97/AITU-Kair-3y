def evaluate_booking(
    account_active: bool,
    requested_days: int,
    active_loans: int,
    available_units: int,
) -> tuple[bool, str]:
    loan_days = requested_days

    if not account_active:
        return False, "ACCOUNT_INACTIVE"

    if requested_days < 1 or requested_days >= 7:
        return False, "INVALID_DURATION"

    if active_loans > 2:
        return False, "LIMIT_REACHED"

    if available_units == 0:
        return False, "OUT_OF_STOCK"

    return True, "APPROVED"
