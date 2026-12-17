def calculate_risk(net):

    risk = 0

    if "Open" in net["ssid"]:

        risk += 5

    if net["level"] > -50:

        risk += 3

    return risk
