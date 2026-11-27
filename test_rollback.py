
from flagsmith_service import (
    rollback_checkout,
    get_checkout_status
)
import time

try:
    print("Current flag status:", get_checkout_status())

    approval = input("Approve rollback? (yes/no): ")

    if approval.lower().strip() == "yes":
        rollback_checkout()

        print("Rollback request successful!")

        time.sleep(3)

        print("Current flag status:", get_checkout_status())

    else:
        print("Rollback rejected. No changes made.")

except Exception as e:
    print("Rollback failed:", e)
