import json
import sys

words = json.load(sys.stdin)["candidate"].lower().split()
checks = {
    "subject": "museum" in words or "Mention the museum",
    "day": "saturday" in words or "Specify Saturday",
    "time": "10:00" in words or "Include 10:00",
    "length": len(words) <= 6 or f"Cut {len(words) - 6} words",
}
print(json.dumps(dict(eligible=checks["length"] is True, checks=checks)))
