"""Offline fixture. Replace this function with a model call for real work."""
import json
import sys


def generate(request):
    if request["best"] is None:
        return "The museum opens Saturday"
    if "time" in request["feedback"]:
        return request["best"] + " at 10:00"
    return request["best"]


sys.stdout.write(generate(json.load(sys.stdin)))
