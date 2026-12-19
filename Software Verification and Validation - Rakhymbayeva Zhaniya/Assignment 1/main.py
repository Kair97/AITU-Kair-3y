from booking import evaluate_booking


def main():
    
    account_active = True
    requested_days = 7
    active_loans = 0
    available_units = 1

    result = evaluate_booking(account_active, requested_days, active_loans, available_units)

    print("Input:  active =", account_active, "| days =", requested_days,
          "| loans =", active_loans, "| units =", available_units)
    print("Result:", result)


if __name__ == "__main__":
    main()
